# Messaging tutorials: SMS and RCS

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Node.js 20.12+](https://img.shields.io/badge/Node.js-20.12%2B-5FA04E.svg)](https://nodejs.org/)
[![Vobiz docs](https://img.shields.io/badge/Vobiz-docs-E83C00.svg)](https://www.vobiz.ai/docs/sms/quickstart)

Send an SMS, reply to incoming messages, and send an RCS message with buttons. Each tutorial is in Python and Node.js.

**Built with:** the Vobiz Messaging API, Python with Flask, Node.js with Express

| Tutorial | Python | Node.js |
|---|---|---|
| [1. Send an SMS](#1-send-an-sms) | `send_sms.py` | `send-sms.js` |
| [2. Receive messages and reply](#2-receive-messages-and-reply) | `webhook_server.py`, `subscribe.py` | `webhook-server.js`, `subscribe.js` |
| [3. Send RCS with buttons](#3-send-rcs-with-buttons) | `send_rcs.py` | `send-rcs.js` |

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz account that has completed KYC.
- A [messaging number](https://www.vobiz.ai/docs/sms/numbers). A US number must be registered before it can send: see the [US rules](https://www.vobiz.ai/docs/sms/compliance/overview).
- For tutorial 2, a public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).
- For tutorial 3, an [RCS sender](https://www.vobiz.ai/docs/sms/rcs-senders) and an Android phone with RCS turned on.

> [!WARNING]
> These tutorials send real, billed messages. While you test, send only to your own phone.

## Set up

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-messaging-tutorials.git
cd vobiz-messaging-tutorials
```

### 2. Configure

```bash
cp .env.example .env
```

Fill in `.env` with the values under [Configuration](#configuration). Both languages use the same file.

### 3. Install the dependencies

Python:

```bash
cd python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Node.js:

```bash
cd node
npm install
```

Run the commands below from the same folder.

## 1. Send an SMS

Put your own phone number after the command, with `+` and the country code.

Python:

```bash
python send_sms.py +1YYYYYYYYYY "Hello from Vobiz"
```

Node.js:

```bash
node send-sms.js +1YYYYYYYYYY "Hello from Vobiz"
```

Your phone gets the message, and the script prints:

```text
Message <message ID>: sent
Result: delivered
```

`sent` means the phone network accepted the message. `delivered` means it reached the phone. The script waits up to a minute for the result.

If the connection drops, the script tries again with the same `idempotencyKey`, so the message can't be sent twice.

## 2. Receive messages and reply

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/receive-sms-dark.svg">
  <img src="./assets/receive-sms-light.svg" alt="A contact texts your number, Vobiz sends the message to your server as a signed event, your server checks the signature and sends a reply, and Vobiz delivers it to the contact.">
</picture>

1. Set `VOBIZ_WEBHOOK_SECRET` in `.env` to a long random value. You can make one with `openssl rand -hex 32`.

2. Start the server.

   Python:

   ```bash
   python webhook_server.py
   ```

   Node.js:

   ```bash
   node webhook-server.js
   ```

3. In a second terminal, start a tunnel and copy the `https://` address it shows:

   ```bash
   ngrok http 3000
   ```

4. In a third terminal, tell Vobiz to send incoming messages to that address.

   Python (run `source venv/bin/activate` first):

   ```bash
   python subscribe.py https://YOUR_TUNNEL
   ```

   Node.js:

   ```bash
   node subscribe.js https://YOUR_TUNNEL
   ```

5. Text your Vobiz number from your phone. You get "Thanks, we got your message", and the server prints:

   ```text
   Message received
   Reply: 201
   ```

The server doesn't reply to words such as STOP, START and HELP, because Vobiz answers those itself.

## 3. Send RCS with buttons

RCS messages show your brand name, logo and buttons. Keep the server from tutorial 2 running, so it can answer when you tap a button.

Python:

```bash
python send_rcs.py +1YYYYYYYYYY
```

Node.js:

```bash
node send-rcs.js +1YYYYYYYYYY
```

The script checks that the phone can get RCS from your sender, then sends a message with two buttons. Tap **On my way**, and you get "Great, see you soon."

To change the answers, edit `ANSWERS` in the webhook server. Each one must match the button's text exactly.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `VOBIZ_AUTH_ID` | Yes | | Your Auth ID, from the [Vobiz Console](https://console.vobiz.ai) dashboard. |
| `VOBIZ_AUTH_TOKEN` | Yes | | Your Auth Token, from the same page. |
| `VOBIZ_NUMBER` | To send SMS | | Your messaging number, with `+` and the country code. |
| `VOBIZ_RCS_SENDER` | To send RCS | | Your RCS sender's ID. |
| `VOBIZ_WEBHOOK_SECRET` | To receive messages | | A long random value. Vobiz signs each message with it, so your server knows it's genuine. |
| `PORT` | No | `3000` | Port the webhook server listens on. |

## Endpoint

| Method | Path | Description |
|---|---|---|
| POST | `/webhooks/vobiz-messaging` | Receives messages, checks their signature and replies. |

## Run the tests

The tests run both versions against a fake Vobiz API on your computer. They send no real messages. From the main folder, with the Node.js packages installed:

```bash
pip install -r tests/requirements.txt
pytest
```

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `403` with `kyc_required` | Your account hasn't completed KYC | Complete KYC in the console, then send again. |
| `403` that names `from` | The number or RCS sender isn't on your account | Check `VOBIZ_NUMBER` or `VOBIZ_RCS_SENDER` in `.env`. |
| `422` with `recipient has opted out` | The phone replied STOP earlier | Reply START from that phone, then send again. |
| `502` with `routing failed` | The message can't be routed between those two numbers | Check that `VOBIZ_NUMBER` is a messaging number and the phone number is a valid mobile. |
| `Result: failed` | The phone network refused the message | Read the reason next to it. For a US number, check its registration. |
| `Result: sent` after a minute | The delivery report hasn't arrived yet | Check the message in the console later. |
| Your server prints nothing when you text it | The tunnel address changed, or the server isn't subscribed | Run the `subscribe` script again with the current address. |
| Your server returns `401` | The secret in `.env` changed after you subscribed | Restart the server, then run the `subscribe` script again. |
| A button tap gets the default answer | The text doesn't match an entry in `ANSWERS` | Use exactly the button's text, including capitals. |

## Before you go to production

- **Message only people who agreed to it,** and stop when they opt out. Vobiz blocks messages to people who reply STOP to you. If someone opts out another way, [record it yourself](https://www.vobiz.ai/docs/sms/opt-outs).
- **Remember handled messages in a shared store,** such as Redis. The example keeps them in memory, so it forgets them when it restarts.
- **Use a production web server** for Python, such as Gunicorn. `python webhook_server.py` runs Flask's development server.
- **Protect your Auth Token.** Anyone who has it can also read your webhook secret through the API.

## Learn more

- [SMS quickstart](https://www.vobiz.ai/docs/sms/quickstart)
- [Messaging webhooks](https://www.vobiz.ai/docs/sms/webhooks)
- [RCS messages](https://www.vobiz.ai/docs/sms/channels/rcs)

## Support

- **A problem with this example:** [open an issue](https://github.com/vobiz-ai/vobiz-messaging-tutorials/issues).
- **Your account, your numbers or a message:** in the [Vobiz Console](https://console.vobiz.ai), click **Support** > **Submit a Ticket**. Include the message ID and the time it was sent. Never share your Auth Token.
- **Platform status:** [status.vobiz.ai](https://status.vobiz.ai)

## License

[MIT](./LICENSE) © Vobiz
