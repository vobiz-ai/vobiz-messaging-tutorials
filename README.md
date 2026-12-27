# Vobiz messaging tutorials

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Node.js 20.12+](https://img.shields.io/badge/Node.js-20.12%2B-5FA04E.svg)](https://nodejs.org/)
[![Vobiz docs](https://img.shields.io/badge/Vobiz-docs-E83C00.svg)](https://www.vobiz.ai/docs/sms/quickstart)

Small, complete examples for the Vobiz Messaging API. Each folder is one tutorial, in Python and Node.js, and works on its own.

| Tutorial | What you build | Code |
|---|---|---|
| [Send an SMS](./send-sms) | Send one message and wait for the delivery result | [Python](./send-sms/python/send_sms.py) · [Node.js](./send-sms/node/send-sms.js) |
| [Receive messages and reply](./receive-sms) | A server that replies to each text your number gets | [Python](./receive-sms/python/app.py) · [Node.js](./receive-sms/node/app.js) |
| [Send RCS with buttons](./send-rcs) | A branded message with two buttons, and an answer for each tap | [Python](./send-rcs/python/send_rcs.py) · [Node.js](./send-rcs/node/send-rcs.js) |

**Built with:** the Vobiz Messaging API, Python with Flask, Node.js with Express

New to Vobiz messaging? Start with [Send an SMS](./send-sms).

## Get started

```bash
git clone https://github.com/vobiz-ai/vobiz-messaging-tutorials.git
cd vobiz-messaging-tutorials
```

Open the folder of the tutorial you want and follow its README. You need a Vobiz account that has completed KYC, and a [messaging number](https://www.vobiz.ai/docs/sms/numbers) or an [RCS sender](https://www.vobiz.ai/docs/sms/rcs-senders).

> [!WARNING]
> The tutorials send real, billed messages. While you test, send only to your own phone.

## Run the tests

The tests run every tutorial in both languages against a fake Vobiz API on your computer. They send no real messages.

```bash
npm ci --prefix receive-sms/node
npm ci --prefix send-rcs/node
pip install -r tests/requirements.txt
pytest
```

## Support

- **A problem with an example:** [open an issue](https://github.com/vobiz-ai/vobiz-messaging-tutorials/issues).
- **Your account, your numbers or a message:** in the [Vobiz Console](https://console.vobiz.ai), click **Support** > **Submit a Ticket**. Include the message ID and the time it was sent. Never share your Auth Token.
- **Platform status:** [status.vobiz.ai](https://status.vobiz.ai)

## License

[MIT](./LICENSE) © Vobiz
