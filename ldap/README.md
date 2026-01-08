# Phonebook

## About
This service provides a centralized phonebook from FritzBox
to VoIP devices such as the OpenScape CP400.

## Quickstart

### Run without Docker

Set required environment variables.

```sh
export API_USERNAME=XXXXXXXXXXXXXXX
export API_PASSWORD=XXXXXXXXXXXXXXX
export FRITZBOX_HOSTNAME=XXXXXXXXXXXXXXX
export FRITZBOX_USERNAME=XXXXXXXXXXXXXXX
export FRITZBOX_PASSWORD=XXXXXXXXXXXXXXX
```

Run the main script to launch a ldap server on port 389.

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

## Development

### Run Tests

Launch two terminals. Run the server in one terminal
and the client in another terminal.

```sh
python main.py
```

```sh
python test_client.py
```

### Run Linter

```sh
pylint main.py
```
