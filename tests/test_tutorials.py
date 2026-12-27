"""Runs the Python and Node.js versions against a fake Vobiz API on this computer. No real message is sent."""

import hashlib
import hmac
import json
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).parent.parent
US, PHONE, SENDER, SECRET = "+15550000001", "+15550000002", "test-sender", "test-secret"
COMMANDS = {
    "python": lambda tutorial, name: [sys.executable, str(ROOT / tutorial / "python" / f"{name.replace('-', '_')}.py")],
    "node": lambda tutorial, name: ["node", str(ROOT / tutorial / "node" / f"{name}.js")],
}


class FakeVobiz(BaseHTTPRequestHandler):
    def handle_any(self):
        api = self.server
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or "null")
        path = self.path.split("?")[0].removeprefix("/Account/MA_TEST/Sms")
        api.seen.append((self.command, path, body))
        if (self.headers["X-Auth-ID"], self.headers["X-Auth-Token"]) != ("MA_TEST", "test-token"):
            return self.reply(401, {"error": "unauthorized"})
        if self.command == "POST" and path == "/Message/":
            if api.drop:
                api.drop -= 1
                self.connection.shutdown(socket.SHUT_RDWR)
                self.close_connection = True
                return None
            return self.reply(*api.send)
        if path == "/Message/m1/":
            return self.reply(200, {"id": "m1", "status": "delivered"})
        if path == "/Message/RcsReachability/":
            return self.reply(200, {"reachable": api.reachable})
        if path.startswith("/Webhook/"):
            return self.reply(201 if self.command == "POST" else 200, api.webhooks if self.command == "GET" else {"id": "w1"})
        return self.reply(404, {"error": path})

    do_GET = do_POST = do_PUT = handle_any

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def api():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeVobiz)
    server.seen, server.drop, server.reachable, server.webhooks = [], 0, True, None
    server.send = (201, {"id": "m1", "status": "sent"})
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


@pytest.fixture(params=COMMANDS)
def language(request):
    return request.param


def environment(api, **extra):
    return {
        **os.environ,
        "VOBIZ_API_URL": f"http://127.0.0.1:{api.server_port}",
        "VOBIZ_AUTH_ID": "MA_TEST",
        "VOBIZ_AUTH_TOKEN": "test-token",
        "VOBIZ_NUMBER": US,
        "VOBIZ_RCS_SENDER": SENDER,
        "VOBIZ_WEBHOOK_SECRET": SECRET,
        **extra,
    }


def run(api, language, tutorial, name, *args, **extra):
    command = COMMANDS[language](tutorial, name) + list(args)
    return subprocess.run(command, env=environment(api, **extra), capture_output=True, text=True, timeout=60)


def sent(api):
    return [body for method, path, body in api.seen if (method, path) == ("POST", "/Message/")]


def test_send_sms(api, language):
    result = run(api, language, "send-sms", "send-sms", PHONE, "Hi")
    assert result.returncode == 0, result.stderr
    assert "Message m1: sent" in result.stdout and "Result: delivered" in result.stdout
    (body,) = sent(api)
    assert body.pop("idempotencyKey")
    assert body == {"from": US, "to": [PHONE], "channel": "sms", "text": "Hi"}


def test_dropped_connection_retries_with_the_same_key(api, language):
    api.drop = 1
    assert run(api, language, "send-sms", "send-sms", PHONE).returncode == 0
    first, second = sent(api)
    assert first["idempotencyKey"] == second["idempotencyKey"]


def test_each_run_sends_a_new_message(api, language):
    run(api, language, "send-sms", "send-sms", PHONE)
    run(api, language, "send-sms", "send-sms", PHONE)
    first, second = sent(api)
    assert first["idempotencyKey"] != second["idempotencyKey"]


def test_send_errors_are_shown_without_the_token(api, language):
    api.send = (403, {"error": "kyc_required"})
    result = run(api, language, "send-sms", "send-sms", PHONE)
    assert result.returncode == 1 and "kyc_required" in result.stderr
    assert "test-token" not in result.stdout + result.stderr
    result = run(api, language, "send-sms", "send-sms", PHONE, VOBIZ_AUTH_TOKEN="")
    assert "Set VOBIZ_AUTH_TOKEN in .env" in result.stderr


def test_send_rcs(api, language):
    result = run(api, language, "send-rcs", "send-rcs", PHONE)
    assert result.returncode == 0, result.stderr
    (body,) = sent(api)
    assert (body["from"], body["channel"]) == (SENDER, "rcs")
    assert [button["text"] for button in body["rcsSuggestions"]] == ["On my way", "Hold it"]


def test_rcs_is_not_sent_to_a_phone_without_it(api, language):
    api.reachable = False
    assert "Nothing was sent" in run(api, language, "send-rcs", "send-rcs", PHONE).stderr
    assert sent(api) == []


def test_rejected_rcs_is_an_error(api, language):
    api.send = (202, {"id": "m1", "status": "failed", "errorMessage": "not launched"})
    result = run(api, language, "send-rcs", "send-rcs", PHONE)
    assert result.returncode == 1 and "not launched" in result.stderr


@pytest.mark.parametrize("tutorial", ["receive-sms", "send-rcs"])
def test_subscribe_creates_then_updates(api, language, tutorial):
    url = "https://example.com/webhooks/vobiz-messaging"
    assert run(api, language, tutorial, "subscribe", "https://example.com/").returncode == 0
    assert api.seen[-1] == ("POST", "/Webhook/", {"url": url, "secret": SECRET, "events": ["message.received"]})
    api.webhooks = [{"id": "w1", "url": url}]
    assert run(api, language, tutorial, "subscribe", "https://example.com").returncode == 0
    assert api.seen[-1][:2] == ("PUT", "/Webhook/w1/")


def start_server(api, language, tutorial):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    process = subprocess.Popen(COMMANDS[language](tutorial, "app"), env=environment(api, PORT=str(port)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}/webhooks/vobiz-messaging"
    for _ in range(100):
        try:
            requests.post(url, timeout=1)
            break
        except requests.ConnectionError:
            time.sleep(0.1)

    def post(data, event_id="e1", event="message.received", signature=None):
        channel = "sms" if data["to"] == US else "rcs"
        body = json.dumps({"event": event, "data": {"direction": "in", "status": "received", "channel": channel, **data}}).encode()
        signature = signature or hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
        headers = {"Content-Type": "application/json", "X-Webhook-ID": event_id, "X-Webhook-Signature": signature}
        status = requests.post(url, data=body, headers=headers, timeout=5).status_code
        time.sleep(0.5)  # The reply is sent in the background.
        return status

    yield post
    process.terminate()
    process.wait()


@pytest.fixture
def webhook(api, language):
    yield from start_server(api, language, "receive-sms")


@pytest.fixture
def rcs_webhook(api, language):
    yield from start_server(api, language, "send-rcs")


def test_replies_to_sms(api, webhook):
    assert webhook({"from": PHONE, "to": US, "text": "Hello"}) == 200
    (body,) = sent(api)
    assert (body["from"], body["to"], body["channel"]) == (US, [PHONE], "sms")
    assert body["idempotencyKey"] == "auto-reply-e1"


def test_answers_an_rcs_button(api, rcs_webhook):
    rcs_webhook({"from": PHONE, "to": SENDER, "text": "On my way"})
    (body,) = sent(api)
    assert (body["from"], body["channel"]) == (SENDER, "rcs")
    assert body["text"].startswith("Great, see you soon")


def test_repeated_events_get_one_reply(api, webhook):
    message = {"from": PHONE, "to": US, "text": "Hello"}
    assert [webhook(message), webhook(message)] == [200, 200]
    assert len(sent(api)) == 1


def test_no_reply_to_keywords_other_events_or_bad_signatures(api, webhook):
    message = {"from": PHONE, "to": US}
    assert webhook({**message, "text": "Stop!"}, "e1") == 200
    assert webhook({**message, "text": "help"}, "e2") == 200
    assert webhook({**message, "text": "Hello"}, "e3", event="message.delivered") == 200
    assert webhook({**message, "text": "Hello"}, "e4", signature="0" * 64) == 401
    assert webhook({**message, "text": "Hello"}, "e5", signature="wrong") == 401
    assert sent(api) == []


@pytest.mark.parametrize("file", ["python/vobiz.py", "node/vobiz.js"])
def test_shared_file_is_the_same_in_every_tutorial(file):
    assert len({(ROOT / tutorial / file).read_text() for tutorial in ("send-sms", "receive-sms", "send-rcs")}) == 1
