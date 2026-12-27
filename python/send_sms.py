"""Send one SMS and wait for the delivery result."""

import sys
import time

from vobiz import request, send_message, setting


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit('Usage: python send_sms.py +1YYYYYYYYYY ["Your message"]')
    text = sys.argv[2] if len(sys.argv) == 3 else "Hello from Vobiz"

    response = send_message({"from": setting("VOBIZ_NUMBER"), "to": [sys.argv[1]], "channel": "sms", "text": text})
    if response.status_code != 201:
        sys.exit(f"Not sent ({response.status_code}): {response.text}")
    message = response.json()
    print(f"Message {message['id']}: {message['status']}")

    for _ in range(12):
        if message["status"] in ("delivered", "failed"):
            break
        time.sleep(5)
        response = request("GET", f"/Message/{message['id']}/")
        response.raise_for_status()
        message = response.json()
    print(f"Result: {message['status']} {message.get('errorMessage') or ''}".rstrip())


if __name__ == "__main__":
    main()
