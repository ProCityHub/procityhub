import sqlite3
from concurrent.futures import ThreadPoolExecutor
import pytest
import append_knowledge as new
import knowledge_memory as old
from associative_knowledge import related_findings
from mathematical_reasoning import Conjecture

def test_parity_atomicity_concurrency(tmp_path):
    a,b=tmp_path/"old",tmp_path/"new"
    c=Conjecture("test",(0,-1,1))
    records=[(c,[0,1],str(i)) for i in range(25)]+[(c,[2],"counterexample")]
    keys=old.remember_findings(a,records)
    assert new.remember_findings(b,records)==keys
    for key in keys:
        x,y=old.recall_finding(a,key),new.recall_finding(b,key)
        x.pop("created"); y.pop("created")
        assert x==y
    assert related_findings(a,c)==new.related_findings(b,c)
    with sqlite3.connect(b) as db:
        db.execute("CREATE TRIGGER reject BEFORE INSERT ON occurrences WHEN NEW.source='reject' BEGIN SELECT RAISE(ABORT,'test'); END")
    with pytest.raises(sqlite3.IntegrityError):
        new.remember_findings(b,[(c,[3],"valid"),(c,[4],"reject")])
    with sqlite3.connect(b) as db:
        assert db.execute("SELECT count(*) FROM occurrences").fetchone()[0]==26
        assert db.execute("SELECT count(*) FROM content").fetchone()[0]==2
    with ThreadPoolExecutor(max_workers=4) as pool:
        ids=list(pool.map(lambda i:new.remember_finding(b,c,[0,1],f"worker:{i}"),range(20)))
    assert len(set(ids))==20
    assert all(new.recall_finding(b,k)["source"]==f"worker:{i}" for i,k in enumerate(ids))
