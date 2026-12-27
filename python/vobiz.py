"""Shared by the tutorials: settings and requests to the Vobiz Messaging API."""

import os
import sys
import time
import uuid
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
API_URL = os.getenv("VOBIZ_API_URL", "https://api.vobiz.ai/api/v1")


def setting(name):
    value = os.getenv(name)
    if not value:
        sys.exit(f"Set {name} in .env.")
    return value


def request(method, path, **kwargs):
    auth_id = setting("VOBIZ_AUTH_ID")
    headers = {"X-Auth-ID": auth_id, "X-Auth-Token": setting("VOBIZ_AUTH_TOKEN")}
    return requests.request(method, f"{API_URL}/Account/{auth_id}/Sms{path}", headers=headers, timeout=30, **kwargs)


def send_message(message, key=None):
    """Send a message. If the connection drops, try again with the same key, so it can't be sent twice."""
    body = {**message, "idempotencyKey": key or str(uuid.uuid4())}
    for attempt in range(3):
        try:
            return request("POST", "/Message/", json=body)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 2:
                raise
            time.sleep(1)
