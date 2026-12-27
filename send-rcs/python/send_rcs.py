"""Send an RCS message with two reply buttons."""

import sys

from vobiz import request, send_message, setting


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python send_rcs.py +1YYYYYYYYYY")
    sender, phone = setting("VOBIZ_RCS_SENDER"), sys.argv[1]

    check = request("GET", "/Message/RcsReachability/", params={"from": sender, "to": phone})
    if not check.ok:
        sys.exit(f"Couldn't check the phone ({check.status_code}): {check.text}")
    if not check.json()["reachable"]:
        sys.exit("This phone can't get RCS from your sender. Nothing was sent.")

    response = send_message({
        "from": sender,
        "to": [phone],
        "channel": "rcs",
        "text": "Your order 4821 is ready for pickup. What would you like to do?",
        # The text of each button is what comes back when someone taps it.
        "rcsSuggestions": [
            {"type": "REPLY", "text": "On my way", "postbackData": "pickup_now"},
            {"type": "REPLY", "text": "Hold it", "postbackData": "pickup_later"},
        ],
    })
    if not response.ok:
        sys.exit(f"Not sent ({response.status_code}): {response.text}")
    message = response.json()
    if message["status"] == "failed":
        sys.exit(f"Not sent: {message.get('errorMessage')}")
    print(f"Message {message['id']}: {message['status']}")


if __name__ == "__main__":
    main()
