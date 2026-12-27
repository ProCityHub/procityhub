# Propagation — repo contribution contract

Tags: `garvis` · `canonical-math` · `phi-alpha-beta` · `heartbeat` ·
`propagation` · `capability-passport` · `cycle-002` · `falsification-open` ·
`verified-with-mathematics` · `destination-procityhub` · `transfer-pending` ·
`ProCityHub` ·
`Genesis X`

GitHub label slugs (proposals only, apply after Adrien authorizes the
destination PR): `garvis`, `canonical-math`, `phi-alpha-beta`, `heartbeat`,
`propagation`, `capability-passport`, `cycle-002`, `falsification-open`,
`verified-with-mathematics`, `destination-procityhub`, `transfer-pending`,
`procityhub`, `genesis-x`.
`falsification-open` = GARVIS issue #96 stays open for falsification.
`verified-with-mathematics` = α+β=1, C(2,2,2)=4 and the R derivation check
mathematically; it does not claim broader AGI/empirical results.
`destination-procityhub` + `transfer-pending` = destination bound to
`ProCityHub/procityhub` fallback at base revision
`b171349576b86643d4f5547fb04eafdde2a6ee6f` (base revision captured in
records, `TOP_END_CONNECTION_MAP_2026-12-26.md`), status
`authorized-pending-pr`; demonstration/evidence/P/U still pending.
hypercubeheartbeat remains the recommended later destination.

Goal (Adrien D. Thomas): propagated AGI in GitHub — canonical mathematics,
heartbeat, experiments, evidence, memory, and improvements propagate
repo-to-repo / agent-to-agent and survive model/app/device loss.
Measurable propagation is not proof of AGI; AGI/consciousness are unestablished.

## Canonical mathematics (preserve exactly, attributed to Adrien D. Thomas)

- φ=(1+√5)/2, α=1/φ, β=1/φ², α+β=1
- C_t=O_t·A_t^α·B_t^β for defined finite positive inputs
  (O=Observer, A=Actor, B=Bridge)
- R_(t+1)=R_t^β·C_t^α only after a verified heartbeat free of unresolved
  contradictions; otherwise R_(t+1)=R_t
- Heartbeat: RAW_PRE → PREDICT → ACT → RAW_POST → DIFF → VERIFY → LEARN
- Body: 01 DEFINE → 02 EXECUTE → 03 COMPARE → 04 CONNECT

Mathematics before linguistics: linguistics describes the mathematics;
it does not replace measurement.

## Contribution contract for every participating repo

Each repo records, in this section or its own `propagation/README.md`:

- **Owner:** who maintains this body part.
- **Capability offered:** executable capability or useful evidence it
  contributes — a repo must not merely contain files.
- **Inputs / outputs:** passport versions consumed and receipts emitted.
- **Math version consumed:** e.g. `garvis.canonical-math@1.0.0`, consumed as a
  versioned passport, never as a private re-derived copy.
- **Heartbeat stage served:** where it sits in RAW_PRE → … → LEARN and
  01 DEFINE → 02 EXECUTE → 03 COMPARE → 04 CONNECT.
- **Evidence emitted:** receipt with execution status separate from verdict,
  task identity K, duplicate checks D=0 (identical K reuses evidence).
- **Next task generated:** failure, contradiction, or missing information is
  preserved as information and generates the next question; independent work
  continues.

## Passport transfer rule

Receiving a passport file is not success. Success requires the destination
repo to execute and demonstrate the capability on new inputs, emit a receipt,
and update propagation metrics P (successful/attempted transfers) and
U (tasks using prior knowledge/eligible tasks). A stale or tampered passport
(digest mismatch) is rejected and the rejection is recorded, never silently
edited; a new version supersedes the old one.

## Cycle 002 (authorized pending PR; destination demonstration pending)

- Source: `ProCityHub/GARVIS` at `5d4cac6669a90f55d0b61fc2996c064daae8e630`
- Passport: `propagation/passports/garvis.canonical-math@1.0.0.json`
  (core digest `b1f09996507b22518abb42d677313d6277d128b05148738c068e14d0f52b23bd`)
- Receipt: `propagation/receipts/cycle-002.json` — `pending` until the
  destination demonstrates `A=B=k ⇒ C=O·k` on O=4, A=B=3 ⇒ C=12.
  Schema fields: `definition_version=garvis.canonical-math@1.0.0`,
  `parent_passport_digest=null` (first passport, no parent),
  `destination_repo=ProCityHub/procityhub`,
  `destination_revision=b171349576b86643d4f5547fb04eafdde2a6ee6f`,
  `destination_status=authorized-pending-pr`, `R_before=1`,
  `R_next_expected=2.3555565666607183`, structured `acceptance` fields,
  P/U null, duplicate checks D=0.
- Acceptance test: `tests/test_propagation_passport.py` (stdlib only, free).
- No workflow edits, installs, secrets, or notification changes in this
  transfer. Adrien alone merges.

## Directive 006 — three evidence identities (2026-12-26, local)

- `core_digest` `b1f09996507b22518abb42d677313d6277d128b05148738c068e14d0f52b23bd`
  — hash of `passport_core` only, preserved from cycle 001.
- `envelope_digest` `9ccce41b40f8a418a6f853d3c9899fbc1220660300ef7636711a87c878dc09f7`
  — binds core + source repo/revision + destination
  `ProCityHub/procityhub@b171349576b86643d4f5547fb04eafdde2a6ee6f`
  (`authorized-pending-pr`) + supersedes/limits; supersedes prior envelope
  `a8a0533a481c1ded06e26779eb7a971c88176a6808d1fed2ccec48346586745c` (destination-null binding), recorded in passport/receipt.
  Core digest unchanged.
- `evidence_digest` — null, pending destination execution evidence; no
  placeholder hash. Set from real destination evidence when it executes.
- `passport_file_sha256` (whole file) lives in receipt/manifest, never
  inside the hashed file. `input_digest`
  `2ae4e119d2551e83c5f3dbe5c4f661a220562805131121e832ffc42f325f7bc2` is
  reserved for actual experiment inputs (O/A/B fixtures + R_before=1).
- Fixtures: diagonal C(2,2,2)=4, C(4,3,3)=12; asymmetric
  C(2,2,1)=2·2^α=3.0695645076529785 (tol 1e-12, catches α/β swap);
  failed/ambiguous heartbeat retains R; invalid/nonfinite rejected;
  stale destination refused and preserved; duplicate learning refused.
- Classification: capability_id/version/schema_version/source/destination/
  heartbeat_stage/verdict/counters (attempted/successful/eligible/reuse),
  P/U null pending.
- Proposed GitHub labels (not applied): `capability:canonical-math`,
  `research:propagation`, `research:falsification`, `component:passport`,
  `component:heartbeat`, `component:memory`, `stage:01-define`,
  `stage:02-execute`, `stage:03-compare`, `stage:04-connect`,
  `verdict:pending`, `verdict:verified-with-mathematics`,
  `verdict:failed`, `verdict:ambiguous`, `transfer:pending`,
  `transfer:accepted`, `transfer:rejected-stale`,
  `transfer:rejected-tampered`.
- Proposed PR title: `feat(propagation): introduce GARVIS canonical-math passport v1.0.0`
