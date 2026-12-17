import sqlite3
from concurrent.futures import ThreadPoolExecutor
from cognition import explore
from mathematical_memory import MathematicalMemory
from memory_experiments import publish_chunks, recover_chunks


def test_batch_provenance_and_rollback(tmp_path):
    m=MathematicalMemory(tmp_path/"memory.sqlite")
    c=explore(1.,2.,2.,1.)
    try:
        keys=m.remember_many([(c,"first"),(c,"second")])
        rows=m.db.execute("SELECT id,source,created FROM candidates ORDER BY id").fetchall()
        assert [(r[0],r[1]) for r in rows]==list(zip(keys,["first","second"]))
        assert all(r[2] for r in rows)
        m.db.execute("CREATE TRIGGER reject_test BEFORE INSERT ON candidates WHEN NEW.source='reject' BEGIN SELECT RAISE(ABORT,'synthetic failure'); END")
        import pytest
        with pytest.raises(sqlite3.IntegrityError):
            m.remember_many([(c,"valid"),(c,"reject")])
        assert m.db.execute("SELECT id,source,created FROM candidates ORDER BY id").fetchall()==rows
    finally:
        m.close()


def test_concurrent_chunk_recovery(tmp_path):
    store=tmp_path/"chunks.sqlite"
    original=(b"a"*8192,b"b"*4096,b"c")
    key=publish_chunks(store,original)
    variants=[(original[0],bytes([i])*4096,original[2]) for i in range(4)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        keys=list(pool.map(lambda images:publish_chunks(store,images),variants))
    assert len(set(keys))==4
    assert recover_chunks(store,key)==original
    assert all(recover_chunks(store,k)==v for k,v in zip(keys,variants))


def test_interrupted_chunk_publication(tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    store=tmp_path/"interrupt.sqlite"
    original=(b"a"*8192,b"b",b"c")
    key=publish_chunks(store,original)
    script = """
import os, sqlite3, sys
from memory_experiments import publish_chunks
connect=sqlite3.connect
class Interrupted(sqlite3.Connection):
    def execute(self, sql, parameters=()):
        result=super().execute(sql,parameters)
        if sql.startswith("INSERT INTO manifests"):
            os._exit(23)
        return result
def connection(*args,**kwargs):
    return connect(*args, factory=Interrupted, **kwargs)
sqlite3.connect=connection
publish_chunks(sys.argv[1],(b"new"*4096,b"x",b"y"))
"""
    result=subprocess.run([sys.executable,"-c",script,str(store)],
                          cwd=Path(__file__).resolve().parents[1])
    assert result.returncode==23
    assert recover_chunks(store,key)==original
    with sqlite3.connect(store) as db:
        assert db.execute("SELECT count(*) FROM manifests").fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM chunks").fetchone()[0]==3
