// Shared by the tutorials: settings and requests to the Vobiz Messaging API.

import { randomUUID } from "node:crypto";
import { existsSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import { fileURLToPath } from "node:url";

const envFile = fileURLToPath(new URL("../.env", import.meta.url));
if (existsSync(envFile)) process.loadEnvFile(envFile);
const API_URL = process.env.VOBIZ_API_URL || "https://api.vobiz.ai/api/v1";

export function exit(message) {
  console.error(message);
  process.exit(1);
}

export function setting(name) {
  return process.env[name] || exit(`Set ${name} in .env.`);
}

export function request(method, path, body) {
  const authId = setting("VOBIZ_AUTH_ID");
  return fetch(`${API_URL}/Account/${authId}/Sms${path}`, {
    method,
    headers: {
      "X-Auth-ID": authId,
      "X-Auth-Token": setting("VOBIZ_AUTH_TOKEN"),
      "Content-Type": "application/json",
    },
    body: body && JSON.stringify(body),
    signal: AbortSignal.timeout(30_000),
  });
}

// Sends a message. If the connection drops, tries again with the same key, so it can't be sent twice.
export async function sendMessage(message, key = randomUUID()) {
  const body = { ...message, idempotencyKey: key };
  for (let attempt = 0; ; attempt++) {
    try {
      return await request("POST", "/Message/", body);
    } catch (error) {
      if (attempt === 2) throw error;
      await sleep(1000);
    }
  }
}
