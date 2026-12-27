// Sends an RCS message with two reply buttons.

import { exit, request, sendMessage, setting } from "./vobiz.js";

const phone = process.argv[2];
if (!phone) exit("Usage: node send-rcs.js +1YYYYYYYYYY");
const sender = setting("VOBIZ_RCS_SENDER");

const check = await request("GET", `/Message/RcsReachability/?${new URLSearchParams({ from: sender, to: phone })}`);
if (!check.ok) exit(`Couldn't check the phone (${check.status}): ${await check.text()}`);
if (!(await check.json()).reachable) exit("This phone can't get RCS from your sender. Nothing was sent.");

const response = await sendMessage({
  from: sender,
  to: [phone],
  channel: "rcs",
  text: "Your order 4821 is ready for pickup. What would you like to do?",
  // The text of each button is what comes back when someone taps it.
  rcsSuggestions: [
    { type: "REPLY", text: "On my way", postbackData: "pickup_now" },
    { type: "REPLY", text: "Hold it", postbackData: "pickup_later" },
  ],
});
if (!response.ok) exit(`Not sent (${response.status}): ${await response.text()}`);
const message = await response.json();
if (message.status === "failed") exit(`Not sent: ${message.errorMessage}`);
console.log(`Message ${message.id}: ${message.status}`);
