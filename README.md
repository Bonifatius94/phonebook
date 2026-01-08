# Phonebook

## About
This project provides solutions to access a centralized phonebook
from FritzBox on various VoIP devices.

## HTTP API
Some VoIP devices support downloading contacts as an XML file via HTTP.
An HTTP server provides contacts for those kinds of devices.
See [HTTP API](./http_api/README.md).

## LDAP
Other VoIP devices fetch contacts via LDAP over TCP.
An LDAP server provides contacts for those kinds of devices.
See [LDAP](./ldap/README.md).

### Run without Docker

Set required environment variables.

```sh
export API_USERNAME=XXXXXXXXXXXXXXX
export API_PASSWORD=XXXXXXXXXXXXXXX
export FRITZBOX_HOSTNAME=XXXXXXXXXXXXXXX
export FRITZBOX_USERNAME=XXXXXXXXXXXXXXX
export FRITZBOX_PASSWORD=XXXXXXXXXXXXXXX
```

Run the main script to launch a http server on port 8000.

```sh
python main.py
```

### Run with Docker

Create a file named `.env` and set the variables.

```text
API_USERNAME=XXXXXXXXXXXXXXX
API_PASSWORD=XXXXXXXXXXXXXXX
FRITZBOX_HOSTNAME=XXXXXXXXXXXXXXX
FRITZBOX_USERNAME=XXXXXXXXXXXXXXX
FRITZBOX_PASSWORD=XXXXXXXXXXXXXXX
```

Launch a docker container running the server.

```sh
docker compose up -d --build
```
