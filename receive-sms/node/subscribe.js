// Tells Vobiz to send incoming messages to your webhook server.

import { exit, request, setting } from "./vobiz.js";

const address = process.argv[2];
if (!address?.startsWith("https://")) exit("Usage: node subscribe.js https://YOUR_TUNNEL");
const subscription = {
  url: `${address.replace(/\/+$/, "")}/webhooks/vobiz-messaging`,
  secret: setting("VOBIZ_WEBHOOK_SECRET"),
  events: ["message.received"],
};

const existing = await request("GET", "/Webhook/");
if (!existing.ok) exit(`Couldn't list your webhooks (${existing.status}): ${await existing.text()}`);
const match = ((await existing.json()) ?? []).find((s) => s.url === subscription.url);
const response = match
  ? await request("PUT", `/Webhook/${match.id}/`, { ...subscription, active: true })
  : await request("POST", "/Webhook/", subscription);
if (!response.ok) exit(`Not subscribed (${response.status}): ${await response.text()}`);
console.log(`Incoming messages now go to ${subscription.url}`);
