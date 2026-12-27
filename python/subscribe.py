"""Tell Vobiz to send incoming messages to your webhook server."""

import sys

from vobiz import request, setting


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        sys.exit("Usage: python subscribe.py https://YOUR_TUNNEL")
    subscription = {
        "url": sys.argv[1].rstrip("/") + "/webhooks/vobiz-messaging",
        "secret": setting("VOBIZ_WEBHOOK_SECRET"),
        "events": ["message.received"],
    }

    existing = request("GET", "/Webhook/")
    existing.raise_for_status()
    match = next((s for s in existing.json() or [] if s["url"] == subscription["url"]), None)
    if match:
        response = request("PUT", f"/Webhook/{match['id']}/", json={**subscription, "active": True})
    else:
        response = request("POST", "/Webhook/", json=subscription)
    if not response.ok:
        sys.exit(f"Not subscribed ({response.status_code}): {response.text}")
    print(f"Incoming messages now go to {subscription['url']}")


if __name__ == "__main__":
    main()
