import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
const source = await readFile(new URL("../src/modules/brainAdapter.js", import.meta.url), "utf8");
const { think } = await import("data:text/javascript;base64," + Buffer.from(source).toString("base64"));
const result = await think({ request_id: "test", operation: "mathematical_exploration",
  inputs: { O: 2, A: 2, B: 2, R: 1 } });
assert.equal(result.status, "THEORETICAL");
assert.equal(result.request_id, "test");
assert.ok(Math.abs(result.output.coherence - 4) < 1e-12);
assert.ok(Math.abs(result.output.proposed - 4 ** (2 / (1 + Math.sqrt(5)))) < 1e-12);
assert.equal((await think({ operation: "external_action" })).status, "NOT_IMPLEMENTED");
assert.equal((await think({ operation: "mathematical_exploration", inputs: { O: 0 } })).status, "INVALID_INPUT");
console.log("GARVIS mathematical socket assertions passed");
