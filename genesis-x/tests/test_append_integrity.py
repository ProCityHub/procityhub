import sqlite3
from concurrent.futures import ThreadPoolExecutor
import pytest
import append_knowledge as new
import knowledge_memory as old
from knowledge_reflection import relationship_graph
from associative_knowledge import related_findings
from mathematical_reasoning import Conjecture

def test_diverse_lineage_and_immutability(tmp_path):
    a,b=tmp_path/"old",tmp_path/"new"
    records=[(Conjecture(f"poly{i}",(i,-1,i+1)),[-2,0,3],"seed" if i==0 else "reflection:parent:1") for i in range(64)]
    assert old.remember_findings(a,records)==new.remember_findings(b,records)
    assert relationship_graph(a)==new.relationship_graph(b)
    for c,_,_ in records:
        assert related_findings(a,c)==new.related_findings(b,c)
    with sqlite3.connect(b) as db:
        for sql in ("DELETE FROM occurrences","UPDATE occurrences SET source='changed'","DELETE FROM content","UPDATE content SET payload='changed'"):
            with pytest.raises(sqlite3.IntegrityError):
                db.execute(sql)
        assert db.execute("SELECT count(*) FROM occurrences").fetchone()[0]==64

def test_concurrent_readers_and_writers(tmp_path):
    path=tmp_path/"knowledge"
    c=Conjecture("seed",(0,1))
    new.remember_finding(path,c,[0,1],"seed")
    def write(i):
        return new.remember_finding(path,c,[0,1],f"writer:{i}")
    def read(i):
        rows=new.related_findings(path,c,100)
        ids=[r[0] for r in rows]
        assert ids==list(range(1,len(ids)+1))
        assert all(new.recall_finding(path,k)["source"]==r["source"] for k,r,_,_ in rows)
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs=[pool.submit(write if i%2 else read,i) for i in range(80)]
        for job in jobs: job.result()
    assert len(new.related_findings(path,c,100))==41
