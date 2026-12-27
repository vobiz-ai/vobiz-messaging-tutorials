# Receive messages and reply

A small server that gets each text sent to your Vobiz number and replies automatically.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/how-it-works-dark.svg">
  <img src="./assets/how-it-works-light.svg" alt="A contact texts your number, Vobiz sends the message to your server as a signed event, your server checks the signature and sends a reply, and Vobiz delivers it to the contact.">
</picture>

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz account with a [messaging number](https://www.vobiz.ai/docs/sms/numbers) that can send.
- A public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).

> [!WARNING]
> This sends real, billed messages. While you test, send only to your own phone.

## Run it

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-messaging-tutorials.git
cd vobiz-messaging-tutorials/receive-sms
```

### 2. Configure

```bash
cp .env.example .env
```

Fill in `.env` with the values under [Configuration](#configuration).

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

### 4. Start the server

Python:

```bash
python app.py
```

Node.js:

```bash
node app.js
```

### 5. Start a tunnel

In a second terminal:

```bash
ngrok http 3000
```

Copy the `https://` address it shows.

### 6. Tell Vobiz where to send messages

In a third terminal, from the same folder as the server:

Python:

```bash
source venv/bin/activate
python subscribe.py https://YOUR_TUNNEL
```

Node.js:

```bash
node subscribe.js https://YOUR_TUNNEL
```

### 7. Test it

Text your Vobiz number from your phone. You get "Thanks, we got your message", and the server prints:

```text
Message received
Reply: 201
```

The server doesn't reply to words such as STOP, START and HELP, because Vobiz answers those itself.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `VOBIZ_AUTH_ID` | Yes | | Your Auth ID, from the [Vobiz Console](https://console.vobiz.ai) dashboard. |
| `VOBIZ_AUTH_TOKEN` | Yes | | Your Auth Token, from the same page. |
| `VOBIZ_WEBHOOK_SECRET` | Yes | | A long random value. Make one with `openssl rand -hex 32`. Vobiz signs each event with it, so your server knows it's genuine. |
| `PORT` | No | `3000` | Port the server listens on. |

## Endpoint

| Method | Path | Description |
|---|---|---|
| POST | `/webhooks/vobiz-messaging` | Receives messages, checks their signature and replies. |

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| The server prints nothing when a message arrives | The tunnel address changed, or the server isn't subscribed | Run the `subscribe` script again with the current address. |
| The server returns `401` | The secret in `.env` changed after you subscribed | Restart the server, then run the `subscribe` script again. |
| `Reply: 403` | The number they texted can't send, such as an unregistered US number | Register the number, or test with one that can send. |

## Before you go to production

- **Remember handled messages in a shared store,** such as Redis. The example keeps them in memory, so it forgets them when it restarts.
- **Use a production web server** for Python, such as Gunicorn. `python app.py` runs Flask's development server.
- **Protect your Auth Token.** Anyone who has it can also read your webhook secret through the API.

## Learn more

- [Messaging webhooks](https://www.vobiz.ai/docs/sms/webhooks)
- Next: [send RCS with buttons](../send-rcs)
