// Sends one SMS and waits for the delivery result.

import { setTimeout as sleep } from "node:timers/promises";
import { exit, request, sendMessage, setting } from "./vobiz.js";

const [to, text = "Hello from Vobiz"] = process.argv.slice(2);
if (!to) exit('Usage: node send-sms.js +1YYYYYYYYYY ["Your message"]');

let response = await sendMessage({ from: setting("VOBIZ_NUMBER"), to: [to], channel: "sms", text });
if (response.status !== 201) exit(`Not sent (${response.status}): ${await response.text()}`);
let message = await response.json();
console.log(`Message ${message.id}: ${message.status}`);

for (let i = 0; i < 12 && !["delivered", "failed"].includes(message.status); i++) {
  await sleep(5000);
  response = await request("GET", `/Message/${message.id}/`);
  if (!response.ok) exit(`Couldn't check the message (${response.status}): ${await response.text()}`);
  message = await response.json();
}
console.log(`Result: ${message.status} ${message.errorMessage ?? ""}`.trim());
