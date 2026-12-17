// Local Node host only — Adrien D. Thomas / ProCityHub.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const script = fileURLToPath(new URL("../../../genesis-x/local_socket.py", import.meta.url));
export function thinkLocal(envelope) {
  const result = spawnSync("python3", [script], {
    input: JSON.stringify(envelope) + "\n", encoding: "utf8",
    timeout: 5000, maxBuffer: 65536, shell: false
  });
  if (result.error || result.status !== 0) throw new Error("Local mathematical runtime failed");
  return JSON.parse(result.stdout);
}
