import os
import socketserver
import threading
import logging
import signal
from dataclasses import dataclass
from functools import partial
from pyasn1.codec.ber import decoder, encoder
from pyasn1_ldap import rfc4511
from fritzconnection.lib.fritzphonebook import FritzPhonebook

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)

FritzBoxPhonebook = list[tuple[str, list[str]]]

@dataclass
class FritzBoxLogin:
    hostname: str
    username: str
    password: str

# @dataclass
# class ApiLogin:
#     username: str
#     password: str

@dataclass
class ApiHosting:
    allowed_hosts: str
    port: int

@dataclass
class Settings:
    # api_login: ApiLogin
    api_hosting: ApiHosting
    fritz_login: FritzBoxLogin

def load_config() -> Settings:
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            env_file = f.read()
        lines = env_file.splitlines()
        for line in lines:
            parts = line.split("=")
            key = parts[0]
            value = "=".join(parts[1:])
            os.environ[key] = value

    return Settings(
        # ApiLogin(
        #     os.getenv("API_USERNAME", "admin"),
        #     os.getenv("API_PASSWORD", "admin")
        # ),
        ApiHosting(
            os.getenv("API_ALLOWED_HOSTS", "0.0.0.0"),
            int(os.getenv("API_HTTP_PORT", "389"))
        ),
        FritzBoxLogin(
             os.getenv("FRITZBOX_HOSTNAME", "192.168.178.1"),
             os.getenv("FRITZBOX_USERNAME"),
             os.getenv("FRITZBOX_PASSWORD")
        )
    )

class ContactsFetcher:
    def __init__(self, login: FritzBoxLogin, interval_in_seconds: int = 5 * 60):
        self.login = login
        self.interval_in_seconds = interval_in_seconds
        self.contacts: FritzBoxPhonebook = []
        self.lock = threading.Lock()
        self.shutdown_event = threading.Event()
        self.thread: threading.Thread = None

    def start(self):
        self.thread = threading.Thread(target=self.fetch_contacts_task, daemon=True)
        self.thread.start()

    def stop(self):
        self.shutdown_event.set()
        self.thread.join()

    def fetch_contacts_task(self):
        while not self.shutdown_event.is_set():
            phonebook = FritzPhonebook(
                address=self.login.hostname,
                user=self.login.username,
                password=self.login.password
            )
            new_data = phonebook.get_all_name_numbers(0)
            logging.info("fetched %i contacts", len(new_data))

            with self.lock:
                self.contacts = new_data

            self.shutdown_event.wait(self.interval_in_seconds)

class LDAPHandler(socketserver.BaseRequestHandler):
    def __init__(self, request, client_address, server, fetcher: ContactsFetcher):
        self.contacts_fetcher: ContactsFetcher = fetcher
        super().__init__(request, client_address, server)

    def handle(self):
        while True:
            try:
                data = self.request.recv(4096)
                if not data:
                    break

                ldap_msg, _ = decoder.decode(data, asn1Spec=rfc4511.LDAPMessage())
                msg_id = ldap_msg.getComponentByName('messageID')
                protocol_op = ldap_msg.getComponentByName('protocolOp')
                op_name = protocol_op.getName()

                if op_name == 'bindRequest':
                    logging.info("received bind request with msg_id %s", msg_id)
                    self.send_bind_success(msg_id)
                elif op_name == 'searchRequest':
                    logging.info("received search request with msg_id %s", msg_id)
                    self.send_search_results(msg_id)
                elif op_name == 'unbindRequest':
                    logging.info("received unknown request with msg_id %s", msg_id)
                    break
            # pylint: disable=W0718
            except Exception:
                logging.exception("message")
                break

    def send_bind_success(self, msg_id):
        response = rfc4511.LDAPMessage()
        response.setComponentByName('messageID', msg_id)

        bind_resp = rfc4511.BindResponse()
        bind_resp.setComponentByName('resultCode', 0)
        bind_resp.setComponentByName('matchedDN', '')
        bind_resp.setComponentByName('diagnosticMessage', 'Success')

        response.getComponentByName('protocolOp').setComponentByName('bindResponse', bind_resp)
        self.request.sendall(encoder.encode(response))

    def send_search_results(self, msg_id):
        with self.contacts_fetcher.lock:
            contacts = list(self.contacts_fetcher.contacts)

        for name, numbers in contacts:
            res_entry = self.create_contact_entry(name, numbers)
            self.send_result_entry(msg_id, res_entry)

        self.send_search_done(msg_id)

    def create_contact_entry(self, name: str, numbers: list[str]):
        res_entry = rfc4511.SearchResultEntry()
        res_entry.setComponentByName('objectName', f"cn={name},dc=localhost".encode("utf-8"))
        attrs = res_entry.getComponentByName('attributes')

        # TODO: add sn (last name) and givenName (first name)

        attr_cn = rfc4511.PartialAttribute()
        attr_cn.setComponentByName('type', 'cn')
        attr_cn.getComponentByName('vals').setComponentByPosition(0, name.encode("utf-8"))
        attrs.setComponentByPosition(len(attrs), attr_cn)

        attr_tel = rfc4511.PartialAttribute()
        attr_tel.setComponentByName('type', 'telephoneNumber')
        for i, number in enumerate(numbers):
            attr_tel.getComponentByName('vals').setComponentByPosition(i, number)
            attrs.setComponentByPosition(len(attrs), attr_tel)

        return res_entry

    def send_result_entry(self, msg_id, res_entry):
        msg = rfc4511.LDAPMessage()
        msg.setComponentByName('messageID', msg_id)
        msg.getComponentByName('protocolOp').setComponentByName('searchResEntry', res_entry)
        self.request.sendall(encoder.encode(msg))

    def send_search_done(self, msg_id):
        done = rfc4511.SearchResultDone()
        done.setComponentByName('resultCode', 0)
        done.setComponentByName('matchedDN', '')
        done.setComponentByName('diagnosticMessage', 'Success')

        msg = rfc4511.LDAPMessage()
        msg.setComponentByName('messageID', msg_id)
        msg.getComponentByName('protocolOp').setComponentByName('searchResDone', done)
        self.request.sendall(encoder.encode(msg))

def main():
    config = load_config()

    fetcher = ContactsFetcher(
        login=config.fritz_login,
        interval_in_seconds=5*60
    )

    handler_factory = partial(LDAPHandler, fetcher=fetcher)
    hosting = (config.api_hosting.allowed_hosts, config.api_hosting.port)
    server = socketserver.TCPServer(hosting, handler_factory)

    def graceful_shutdown(signum, _):
        logging.info("Received signal %i. Shutting down...", signum)
        threading.Thread(target=server.shutdown).start()
        fetcher.stop()
        logging.info("Shutdown complete. Exiting.")

    signal.signal(signal.SIGINT, graceful_shutdown)
    signal.signal(signal.SIGTERM, graceful_shutdown)

    try:
        logging.info(
            "LDAP Server listening on %s:%i",
            config.api_hosting.allowed_hosts,
            config.api_hosting.port
        )
        fetcher.start()
        server.serve_forever()
    finally:
        server.server_close()
        logging.info("LDAP Server closed")

if __name__ == "__main__":
    main()
