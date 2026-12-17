import sqlite3
import pytest
from mathematical_reasoning import Conjecture
from knowledge_memory import remember_findings, recall_finding


def test_knowledge_batch_provenance_and_rollback(tmp_path):
    path=tmp_path/"knowledge.sqlite"
    c=Conjecture("quadratic",(0,-1,1))
    keys=remember_findings(path,[(c,[0,1],"first"),(c,[2],"second")])
    before=[recall_finding(path,k) for k in keys]
    assert [r["source"] for r in before]==["first","second"]
    assert [r["kind"] for r in before]==["unresolved","counterexample"]
    assert all(r["created"] for r in before)
    with sqlite3.connect(path) as db:
        db.execute("CREATE TRIGGER reject_test BEFORE INSERT ON findings WHEN NEW.payload LIKE '%reject-source%' BEGIN SELECT RAISE(ABORT,'synthetic failure'); END")
    with pytest.raises(sqlite3.IntegrityError):
        remember_findings(path,[(c,[3],"valid"),(c,[4],"reject-source")])
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT count(*) FROM findings").fetchone()[0]==2
    assert [recall_finding(path,k) for k in keys]==before
