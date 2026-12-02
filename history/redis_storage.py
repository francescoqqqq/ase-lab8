"""history on Redis: password + TLS towards the db, record encrypted with Fernet."""
import json
import os

import redis # type: ignore
from cryptography.fernet import Fernet, InvalidToken # type: ignore


def _read(path):
    with open(path) as f:
        return f.read().strip()


SECRETS = os.environ.get("SECRETS_DIR", "/run/secrets")

_fernet = Fernet(_read(f"{SECRETS}/data_key"))

_client = redis.Redis(
    host=os.environ.get("REDIS_HOST", "db"),
    port=6379,
    password=_read(f"{SECRETS}/redis_password"),
    ssl=True,
    ssl_ca_certs=f"{SECRETS}/ca",
    ssl_cert_reqs="required",
    ssl_check_hostname=True,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)


def save_last(operation):
    data = json.dumps(operation).encode()
    token = _fernet.encrypt(data).decode()
    _client.set("last", token)


def load_last():
    token = _client.get("last")
    if token is None:
        return None
    try:
        data = _fernet.decrypt(token.encode())
        return json.loads(data)
    except InvalidToken:
        return None