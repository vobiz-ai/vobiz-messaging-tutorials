// Receives messages from Vobiz and replies to each one.

import { createHmac, timingSafeEqual } from "node:crypto";
import express from "express";
import { sendMessage, setting } from "./vobiz.js";

const SECRET = setting("VOBIZ_WEBHOOK_SECRET");
const ANSWERS = new Map([
  ["On my way", "Great, see you soon. Your order is at the front desk."],
  ["Hold it", "No problem, we'll keep it for 3 days."],
]);
const DEFAULT_ANSWER = "Thanks, we got your message. Reply STOP to opt out.";
// Vobiz answers these by itself.
const KEYWORDS = new Set(["STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END", "QUIT", "OPTOUT", "START", "UNSTOP", "SUBSCRIBE", "HELP", "INFO"]);

const seen = new Set(); // In production, use a shared store such as Redis.

function signatureMatches(rawBody, signature = "") {
  const expected = Buffer.from(createHmac("sha256", SECRET).update(rawBody).digest("hex"));
  const received = Buffer.from(signature);
  return expected.length === received.length && timingSafeEqual(expected, received);
}

async function reply(eventId, data) {
  const text = data.text.trim();
  if (KEYWORDS.has(text.replace(/^["'.!? ]+|["'.!? ]+$/g, "").toUpperCase())) {
    console.log("No reply: Vobiz answers this keyword");
    return;
  }
  const response = await sendMessage(
    {
      from: data.to, // your number or RCS sender
      to: [data.from], // the person who wrote to you
      channel: data.channel === "rcs" ? "rcs" : "sms",
      text: ANSWERS.get(text) ?? DEFAULT_ANSWER,
    },
    `auto-reply-${eventId}`,
  );
  if (response.status === 422) console.log("No reply: this person has opted out");
  else console.log(`Reply: ${response.status}`);
}

const app = express();
// The signature covers the raw bytes, so read them before parsing.
app.post("/webhooks/vobiz-messaging", express.raw({ type: "application/json" }), (req, res) => {
  if (!Buffer.isBuffer(req.body) || !signatureMatches(req.body, req.get("X-Webhook-Signature"))) {
    return res.status(401).end();
  }
  res.status(200).end(); // Answer fast. The reply is sent in the background.

  const eventId = req.get("X-Webhook-ID");
  if (seen.has(eventId)) return; // Vobiz can send the same event more than once.
  seen.add(eventId);
  const event = JSON.parse(req.body);
  if (event.event === "message.received") {
    console.log("Message received");
    reply(eventId, event.data).catch((error) => console.error("Reply failed:", error.message));
  }
});

const port = process.env.PORT || 3000;
app.listen(port, () => console.log(`Listening on port ${port}`));
