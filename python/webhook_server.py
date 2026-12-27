"""Receive messages from Vobiz and reply to each one."""

import hashlib
import hmac
import os
import threading

from flask import Flask, request

from vobiz import send_message, setting

SECRET = setting("VOBIZ_WEBHOOK_SECRET").encode()
ANSWERS = {
    "On my way": "Great, see you soon. Your order is at the front desk.",
    "Hold it": "No problem, we'll keep it for 3 days.",
}
DEFAULT_ANSWER = "Thanks, we got your message. Reply STOP to opt out."
# Vobiz answers these by itself.
KEYWORDS = {"STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END", "QUIT", "OPTOUT", "START", "UNSTOP", "SUBSCRIBE", "HELP", "INFO"}

seen = set()  # In production, use a shared store such as Redis.
app = Flask(__name__)


def reply(event_id, data):
    text = data["text"].strip()
    if text.strip("\"'.!? ").upper() in KEYWORDS:
        print("No reply: Vobiz answers this keyword", flush=True)
        return
    response = send_message(
        {
            "from": data["to"],  # your number or RCS sender
            "to": [data["from"]],  # the person who wrote to you
            "channel": "rcs" if data["channel"] == "rcs" else "sms",
            "text": ANSWERS.get(text, DEFAULT_ANSWER),
        },
        key=f"auto-reply-{event_id}",
    )
    if response.status_code == 422:
        print("No reply: this person has opted out", flush=True)
    else:
        print(f"Reply: {response.status_code}", flush=True)


@app.post("/webhooks/vobiz-messaging")
def webhook():
    raw = request.get_data()  # The signature covers the raw bytes, so read them before parsing.
    expected = hmac.new(SECRET, raw, hashlib.sha256).hexdigest()
    received = request.headers.get("X-Webhook-Signature", "")
    if not hmac.compare_digest(expected.encode(), received.encode()):
        return "", 401

    event_id = request.headers["X-Webhook-ID"]
    if event_id not in seen:  # Vobiz can send the same event more than once.
        seen.add(event_id)
        event = request.get_json()
        if event["event"] == "message.received":
            print("Message received", flush=True)
            threading.Thread(target=reply, args=(event_id, event["data"])).start()
    return "", 200  # Answer fast. The reply is sent in the background.


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT") or 3000))
