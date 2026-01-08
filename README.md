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

### Run all with Docker

Configure the `.env` files according to the instructions from README.md.

- [HTTP API](./http_api/README.md)
- [LDAP](./ldap/README.md)

Then lauch the services as Docker-Compose deployment.

```sh
docker compose up -d --build
```
