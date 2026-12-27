# Send an SMS

Send one SMS to your phone and wait for the delivery result.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/how-it-works-dark.svg">
  <img src="./assets/how-it-works-light.svg" alt="You send a message, Vobiz passes it to the phone network, the phone network delivers it to your phone, and Vobiz updates its status to delivered.">
</picture>

## Before you start

- Python 3.9 or newer, or Node.js 20.12 or newer.
- A Vobiz account that has completed KYC.
- A [messaging number](https://www.vobiz.ai/docs/sms/numbers). A US number must be registered before it can send in the US: see the [US rules](https://www.vobiz.ai/docs/sms/compliance/overview).

> [!WARNING]
> This sends real, billed messages. While you test, send only to your own phone.

## Run it

### 1. Clone the repo

```bash
git clone https://github.com/vobiz-ai/vobiz-messaging-tutorials.git
cd vobiz-messaging-tutorials/send-sms
```

### 2. Configure

```bash
cp .env.example .env
```

Fill in `.env` with the values under [Configuration](#configuration).

### 3. Install and send

Put your own phone number after the command, with `+` and the country code.

Python:

```bash
cd python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python send_sms.py +1YYYYYYYYYY "Hello from Vobiz"
```

Node.js, with nothing to install:

```bash
cd node
node send-sms.js +1YYYYYYYYYY "Hello from Vobiz"
```

### 4. Check the result

Your phone gets the message, and the script prints:

```text
Message <message ID>: sent
Result: delivered
```

`sent` means the phone network accepted the message. `delivered` means it reached the phone. The script waits up to a minute for the result.

If the connection drops, the script tries again with the same `idempotencyKey`, so the message can't be sent twice.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `VOBIZ_AUTH_ID` | Yes | | Your Auth ID, from the [Vobiz Console](https://console.vobiz.ai) dashboard. |
| `VOBIZ_AUTH_TOKEN` | Yes | | Your Auth Token, from the same page. |
| `VOBIZ_NUMBER` | Yes | | Your messaging number, with `+` and the country code. |

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `403` with `kyc_required` | Your account hasn't completed KYC | Complete KYC in the console, then send again. |
| `403` that names `from` | The number isn't on your account | Check `VOBIZ_NUMBER` in `.env`. |
| `422` with `recipient has opted out` | The phone replied STOP earlier | Reply START from that phone, then send again. |
| `502` with `routing failed` | The message can't be routed between those two numbers | Check that `VOBIZ_NUMBER` is a messaging number and the phone number is a valid mobile. |
| `Result: failed` | The phone network refused the message | Read the reason next to it. For a US number, check its registration. |
| `Result: sent` after a minute | The delivery report hasn't arrived yet | Check the message in the console later. |

## Before you go to production

- **Message only people who agreed to it,** and stop when they opt out. If someone opts out without replying STOP, [record it yourself](https://www.vobiz.ai/docs/sms/opt-outs).
- **Keep your Auth Token on your server,** never in an app or a web page.

## Learn more

- [SMS quickstart](https://www.vobiz.ai/docs/sms/quickstart)
- Next: [reply to incoming messages](../receive-sms)
