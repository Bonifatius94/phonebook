import os
import xml.etree.ElementTree as ET
import secrets
import logging
from dataclasses import dataclass
import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fritzconnection.lib.fritzphonebook import FritzPhonebook

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)

app = FastAPI()
security = HTTPBasic()

@dataclass
class FritzBoxLogin:
    hostname: str
    username: str
    password: str

@dataclass
class ApiLogin:
    username: str
    password: str

@dataclass
class ApiHosting:
    allowed_hosts: str
    port: int

@dataclass
class Settings:
    api_login: ApiLogin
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
        ApiLogin(
            os.getenv("API_USERNAME", "admin"),
            os.getenv("API_PASSWORD", "admin")
        ),
        ApiHosting(
            os.getenv("API_ALLOWED_HOSTS", "0.0.0.0"),
            int(os.getenv("API_HTTP_PORT", "8000"))
        ),
        FritzBoxLogin(
             os.getenv("FRITZBOX_HOSTNAME", "192.168.178.1"),
             os.getenv("FRITZBOX_USERNAME"),
             os.getenv("FRITZBOX_PASSWORD")
        )
    )

FritzBoxPhonebook = list[tuple[str, list[str]]]

def download_fritzbox_phonebook(login: FritzBoxLogin) -> FritzBoxPhonebook:
    phonebook = FritzPhonebook(
        address=login.hostname,
        user=login.username,
        password=login.password
    )
    return phonebook.get_all_name_numbers(0)

def transform_to_grandstream_xml(contacts: FritzBoxPhonebook) -> bytes:
    root = ET.Element("AddressBook")
    for name, numbers in contacts:
        contact = ET.SubElement(root, "Contact")
        lastname = name.split(" ")[0] if " " in name else name
        firstname = " ".join(name.split(" ")[1:]) if " " in name else ""
        ET.SubElement(contact, "LastName").text = lastname
        ET.SubElement(contact, "FirstName").text = firstname
        for num in numbers:
            phone = ET.SubElement(contact, "Phone")
            ET.SubElement(phone, "phonenumber").text = str(num)
            ET.SubElement(phone, "accountindex").text = "1"
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)

def transform_to_openscape_xml(contacts: FritzBoxPhonebook) -> bytes:
    root = ET.Element("list")
    title = ET.SubElement(root, "Title")
    title.text = "FritzBox Contacts"
    for name, numbers in contacts:
        for number in numbers:
            menu_item = ET.SubElement(root, "MenuItem")
            prompt = ET.SubElement(menu_item, "Prompt")
            prompt.text = name
            uri = ET.SubElement(menu_item, "URI")
            uri.text = f"dial:{number}"
    return ET.tostring(root, encoding="utf-8", method="xml", xml_declaration=True)

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    login = load_config().api_login
    correct_username = secrets.compare_digest(
        credentials.username.encode("utf8"),
        login.username.encode("utf8")
    )
    correct_password = secrets.compare_digest(
        credentials.password.encode("utf8"),
        login.password.encode("utf8")
    )

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    else:
        return credentials.username

@app.get("/phonebook/grandstream/{file_name}")
async def get_phonebook_grandstream(file_name: str, username: str = Depends(authenticate)):
    logging.info("user %s requested grandstream phonebook named %s", username, file_name)
    config = load_config()
    raw_data = download_fritzbox_phonebook(config.fritz_login)
    xml_content = transform_to_grandstream_xml(raw_data)
    return Response(content=xml_content, media_type="application/xml")

@app.get("/phonebook/openscape", response_class=Response)
async def get_phonebook_openscape():
    logging.info("user requested openscape phonebook")
    config = load_config()
    raw_data = download_fritzbox_phonebook(config.fritz_login)
    xml_bytes = transform_to_openscape_xml(raw_data)
    return Response(
        content=xml_bytes,
        media_type="text/xml",
        headers={"Content-Type": "text/xml; charset=utf-8"}
    )

if __name__ == "__main__":
    hosting = load_config().api_hosting
    uvicorn.run(app, host=hosting.allowed_hosts, port=hosting.port)
