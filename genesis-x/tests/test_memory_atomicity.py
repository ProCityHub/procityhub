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
