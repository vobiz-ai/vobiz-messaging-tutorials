# Send an RCS message with buttons

Send a message that shows your brand name, logo and two buttons, and answer when someone taps one. RCS stands for Rich Communication Services.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/how-it-works-dark.svg">
  <img src="./assets/how-it-works-light.svg" alt="Your script sends an RCS message with two buttons, the person taps one, Vobiz sends the tap to your server, and your server sends the matching answer.">
</picture>

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz account with an [RCS sender](https://www.vobiz.ai/docs/sms/rcs-senders) that can reach your phone.
- An Android phone with RCS turned on.
- A public HTTPS address for your server. Locally, use a tunnel such as [ngrok](https://ngrok.com).

> [!WARNING]
> This sends real, billed messages. While you test, send only to your own phone.

## Run it

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-messaging-tutorials.git
cd vobiz-messaging-tutorials/send-rcs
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

### 7. Send the message

In the third terminal, send it to your own phone, with `+` and the country code.

Python:

```bash
python send_rcs.py +1YYYYYYYYYY
```

Node.js:

```bash
node send-rcs.js +1YYYYYYYYYY
```

The script first checks that the phone can get RCS from your sender.

### 8. Test it

Tap **On my way** on your phone. You get "Great, see you soon", and the server prints `Message received`, then `Reply: 201`.

To change the answers, edit `ANSWERS` in `app.py` or `app.js`. Each one must match the button's text exactly.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `VOBIZ_AUTH_ID` | Yes | | Your Auth ID, from the [Vobiz Console](https://console.vobiz.ai) dashboard. |
| `VOBIZ_AUTH_TOKEN` | Yes | | Your Auth Token, from the same page. |
| `VOBIZ_RCS_SENDER` | Yes | | Your RCS sender's ID. |
| `VOBIZ_WEBHOOK_SECRET` | Yes | | A long random value. Make one with `openssl rand -hex 32`. Vobiz signs each event with it, so your server knows it's genuine. |
| `PORT` | No | `3000` | Port the server listens on. |

## Endpoint

| Method | Path | Description |
|---|---|---|
| POST | `/webhooks/vobiz-messaging` | Receives button taps and messages, checks their signature and replies. |

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `This phone can't get RCS from your sender` | RCS is off on the phone, or your sender isn't launched in that country | Turn on RCS, or add the phone as a test device for your sender. |
| `403` that names `from` | The RCS sender isn't on your account | Check `VOBIZ_RCS_SENDER` in `.env`. |
| A tap gets the default answer | The text doesn't match an entry in `ANSWERS` | Use exactly the button's text, including capitals. |
| The server prints nothing when a message arrives | The tunnel address changed, or the server isn't subscribed | Run the `subscribe` script again with the current address. |
| The server returns `401` | The secret in `.env` changed after you subscribed | Restart the server, then run the `subscribe` script again. |

## Before you go to production

- **Message only people who agreed to it,** and stop when they opt out.
- **Remember handled messages in a shared store,** such as Redis. The example keeps them in memory, so it forgets them when it restarts.
- **Use a production web server** for Python, such as Gunicorn. `python app.py` runs Flask's development server.
- **Protect your Auth Token.** Anyone who has it can also read your webhook secret through the API.

## Learn more

- [RCS messages](https://www.vobiz.ai/docs/sms/channels/rcs)
- [Messaging webhooks](https://www.vobiz.ai/docs/sms/webhooks)
