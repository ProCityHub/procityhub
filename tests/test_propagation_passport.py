#!/usr/bin/env python3
"""Acceptance test for garvis.canonical-math@1.0.0 passport.

Tags: garvis, canonical-math, phi-alpha-beta, heartbeat, propagation,
capability-passport, cycle-002, falsification-open,
verified-with-mathematics, destination-procityhub, transfer-pending,
ProCityHub, Genesis X.

Stdlib only. Works under pytest or standalone:
    python3 tests/test_propagation_passport.py

Canonical mathematics attributed to Adrien D. Thomas:
  φ=(1+√5)/2, α=1/φ, β=1/φ², α+β=1
  C_t=O_t·A_t^α·B_t^β for defined finite positive inputs
  R_(t+1)=R_t^β·C_t^α only after a verified heartbeat free of
  unresolved contradictions; otherwise R_(t+1)=R_t
  Heartbeat: RAW_PRE → PREDICT → ACT → RAW_POST → DIFF → VERIFY → LEARN
  Body: 01 DEFINE → 02 EXECUTE → 03 COMPARE → 04 CONNECT
"""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASSPORT_PATH = ROOT / "propagation" / "passports" / "garvis.canonical-math@1.0.0.json"
RECEIPT_PATH = ROOT / "propagation" / "receipts" / "cycle-002.json"
EXPECTED_TAGS = {
    "garvis", "canonical-math", "phi-alpha-beta", "heartbeat", "propagation",
    "capability-passport", "cycle-002", "falsification-open",
    "verified-with-mathematics", "destination-procityhub", "transfer-pending",
    "ProCityHub",
    "Genesis X",
}
EXPECTED_CORE_DIGEST = "b1f09996507b22518abb42d677313d6277d128b05148738c068e14d0f52b23bd"
EXPECTED_SOURCE_SHA = "5d4cac6669a90f55d0b61fc2996c064daae8e630"
EXPECTED_DESTINATION_REPO = "ProCityHub/procityhub"
EXPECTED_DESTINATION_REVISION = "b171349576b86643d4f5547fb04eafdde2a6ee6f"
EXPECTED_ENVELOPE_DIGEST = "9ccce41b40f8a418a6f853d3c9899fbc1220660300ef7636711a87c878dc09f7"
SUPERSEDED_ENVELOPE_DIGEST = "a8a0533a481c1ded06e26779eb7a971c88176a6808d1fed2ccec48346586745c"


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(x):
    return hashlib.sha256(canon(x).encode()).hexdigest()


def load_passport():
    return json.loads(PASSPORT_PATH.read_text(encoding="utf-8"))


def test_passport_core_digest():
    passport = load_passport()
    # Digest scope is passport_core only (cycle-001 definition). Envelope
    # fields (source SHA, limits, exact-definition strings) are outside it,
    # so the whole-file SHA-256 intentionally differs from the core digest.
    assert passport["core_digest"] == EXPECTED_CORE_DIGEST
    assert digest(passport["passport_core"]) == EXPECTED_CORE_DIGEST
    assert passport["transfer_envelope"]["source_sha"] == EXPECTED_SOURCE_SHA
    assert passport["transfer_envelope"]["source_repo"] == "ProCityHub/GARVIS"
    env = passport["transfer_envelope"]
    # Tagging/schema additions live in the envelope, outside digest scope,
    # so the cycle-001 core digest is preserved exactly.
    assert EXPECTED_TAGS <= set(env["tags"])
    assert env["definition_version"] == "garvis.canonical-math@1.0.0"
    assert env["parent_passport_digest"] is None
    assert env["destination_repo"] == EXPECTED_DESTINATION_REPO
    assert env["destination_revision"] == EXPECTED_DESTINATION_REVISION
    assert env["destination_status"] == "authorized-pending-pr"
    assert env["supersedes"] == SUPERSEDED_ENVELOPE_DIGEST
    assert "pending-destination" not in env["tags"]
    assert env["R_before"] == 1
    assert env["acceptance"]["R_next_expected"] == 2.3555565666607183
    assert env["acceptance"]["destination_demonstration"]["C_expected"] == 12
    assert "research:falsification" in env["issue_pr_label_proposals"]["labels"]
    assert "capability:canonical-math" in env["github_labels_proposed"]
    assert env["pr_title_proposed"] == "feat(propagation): introduce GARVIS canonical-math passport v1.0.0"
    # Directive 006 three identities
    assert passport["envelope_digest"] == digest(env["envelope_identity"])
    assert env["envelope_identity"]["core_digest"] == EXPECTED_CORE_DIGEST
    assert passport["envelope_digest"] == EXPECTED_ENVELOPE_DIGEST
    assert env["envelope_identity"]["destination_repo"] == EXPECTED_DESTINATION_REPO
    assert env["envelope_identity"]["destination_revision"] == EXPECTED_DESTINATION_REVISION
    assert env["envelope_identity"]["destination_status"] == "authorized-pending-pr"
    assert env["envelope_identity"]["supersedes"] == SUPERSEDED_ENVELOPE_DIGEST
    assert passport["evidence_digest"] is None and "pending" in passport["evidence_digest_note"]
    assert env["capability_id"] == "garvis.canonical-math" and env["version"] == "1.0.0"
    assert env["heartbeat_stage"] == "01_DEFINE" and env["verdict"] == "pending"
    assert env["counters"] == {"attempted":0,"successful":0,"eligible":0,"reuse":0}


def test_receipt_schema_authorized_pending_pr():
    receipt = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    assert EXPECTED_TAGS <= set(receipt["tags"])
    assert receipt["execution_status"] == "pending"
    assert receipt["verdict"] == "pending"
    assert receipt["definition_version"] == "garvis.canonical-math@1.0.0"
    assert receipt["parent_passport_digest"] is None
    assert receipt["destination_repo"] == EXPECTED_DESTINATION_REPO
    assert receipt["destination_revision"] == EXPECTED_DESTINATION_REVISION
    assert receipt["destination_status"] == "authorized-pending-pr"
    assert receipt["identity"]["destination_repo"] == EXPECTED_DESTINATION_REPO
    assert receipt["identity"]["code_revision"] == EXPECTED_DESTINATION_REVISION
    assert receipt["supersede_record"]["superseded_envelope_digest"] == SUPERSEDED_ENVELOPE_DIGEST
    assert receipt["supersede_record"]["new_envelope_digest"] == EXPECTED_ENVELOPE_DIGEST
    assert receipt["R_before"] == 1
    assert receipt["metrics"]["P"] is None and receipt["metrics"]["U"] is None
    assert receipt["duplicate_checks_D"] == 0
    # Directive 006: file hash renamed, input_digest is experiment inputs only
    import hashlib as _h
    assert receipt["passport"]["passport_file_sha256"] == _h.sha256(PASSPORT_PATH.read_bytes()).hexdigest()
    assert receipt["input_digest"] == digest(receipt["experiment_inputs"])
    assert receipt["input_digest"] != receipt["passport"]["passport_file_sha256"]
    assert receipt["evidence_digest"] is None
    assert receipt["passport"]["envelope_digest"] == load_passport()["envelope_digest"]
    assert receipt["counters"]["attempted"] == 0


def test_canonical_math_and_demonstration():
    core = load_passport()["passport_core"]
    phi = (1 + math.sqrt(5)) / 2
    alpha = 1 / phi
    beta = 1 / phi**2

    assert core["definitions"]["phi"] == phi
    assert core["definitions"]["alpha"] == alpha
    assert core["definitions"]["beta"] == beta
    assert alpha + beta == 1.0

    def C(O, A, B):
        if not all(isinstance(v,(int,float)) and math.isfinite(v) and v > 0 for v in (O, A, B)):
            raise ValueError("defined finite positive inputs only")
        return O * (A**alpha) * (B**beta)

    def R_next(R, c, heartbeat_verdict):
        if not (math.isfinite(R) and R > 0 and math.isfinite(c) and c > 0):
            raise ValueError("defined finite positive inputs only")
        return (R**beta) * (c**alpha) if heartbeat_verdict == "verified" else R

    assert math.isclose(C(2, 2, 2), 4.0, rel_tol=0.0, abs_tol=1e-12)
    r_next = R_next(1, C(2, 2, 2), "verified")
    assert r_next == 2.3555565666607183
    assert round(r_next, 11) == 2.35555656666
    # Conditional R: unverified/contradictory heartbeat leaves R unchanged.
    assert R_next(1, C(2, 2, 2), "failed") == 1
    assert R_next(1, C(2, 2, 2), "ambiguous") == 1
    # Asymmetric fixture breaks diagonal symmetry (catches alpha/beta swap)
    assert math.isclose(C(2, 2, 1), 3.0695645076529785, rel_tol=0.0, abs_tol=1e-12)
    assert math.isclose(C(2, 2, 1), 2 * 2**alpha, rel_tol=0.0, abs_tol=1e-12)
    # Invalid / nonfinite rejected
    for bad in [(0,2,2),(-1,2,2),(2,float("inf"),2),(2,2,float("nan"))]:
        try:
            C(*bad); raise AssertionError(f"accepted {bad}")
        except ValueError:
            pass
    # Stale destination refused and preserved; duplicate learning prevented
    passport = load_passport(); env = passport["transfer_envelope"]
    records = []
    def attempt_transfer(dest_repo, dest_rev, expected_rev):
        if dest_rev != expected_rev:
            records.append({"verdict":"rejected-stale","destination_repo":dest_repo,"destination_revision":dest_rev,"expected_revision":expected_rev})
            return False
        return True
    assert attempt_transfer("ProCityHub/procityhub", "stale000", "current111") is False
    assert records and records[0]["verdict"] == "rejected-stale"
    receipt = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    learning_key = digest({"core_digest":passport["core_digest"],"envelope_digest":passport["envelope_digest"],"input_digest":receipt["input_digest"]})
    learned = set(); R = 1
    for _ in range(2):
        if learning_key not in learned:
            learned.add(learning_key); R = R_next(R, C(2,2,2), "verified")
    assert R == 2.3555565666607183 and len(learned) == 1  # not updated twice

    # Destination demonstration: propagated discovery A=B=k => C=O*k,
    # applied to new inputs O=4, A=B=3, direct formula must agree.
    assert math.isclose(C(4, 3, 3), 12.0, rel_tol=0.0, abs_tol=1e-12)
    assert 4 * 3 == 12

    assert core["heartbeat"] == [
        "RAW_PRE", "PREDICT", "ACT", "RAW_POST", "DIFF", "VERIFY", "LEARN",
    ]
    assert core["body"] == ["01_DEFINE", "02_EXECUTE", "03_COMPARE", "04_CONNECT"]


if __name__ == "__main__":
    test_passport_core_digest()
    test_receipt_schema_authorized_pending_pr()
    test_canonical_math_and_demonstration()
    print("passport acceptance: PASS")
    print("core_digest", EXPECTED_CORE_DIGEST)
    print("tags", ",".join(sorted(EXPECTED_TAGS)))
    print("alpha+beta=1, C(2,2,2)=4, C(2,2,1)=3.0695645076529785, R_before=1, R_next=2.3555565666607183, C(4,3,3)=12, envelope/input digests ok, evidence null pending")
