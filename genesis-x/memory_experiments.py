"""Isolated memory experiments — Adrien D. Thomas / ProCityHub."""
import sqlite3
import json
from hashlib import sha256
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
from associative_knowledge import normalize


def publish_chunks(store, images):
    """Append-only page-sized content deduplication in one transaction."""
    with closing(sqlite3.connect(store)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS chunks (hash TEXT PRIMARY KEY, data BLOB NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS manifests (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
        manifest = []
        for image in images:
            hashes = []
            for offset in range(0,len(image),4096):
                chunk = image[offset:offset+4096]
                digest = sha256(chunk).hexdigest()
                db.execute("INSERT OR IGNORE INTO chunks VALUES (?,?)",(digest,chunk))
                hashes.append(digest)
            manifest.append(hashes)
        return db.execute("INSERT INTO manifests(payload) VALUES (?)",(json.dumps(manifest),)).lastrowid


def recover_chunks(store,key):
    with closing(sqlite3.connect(store)) as db:
        row=db.execute("SELECT payload FROM manifests WHERE id=?",(key,)).fetchone()
        if row is None:
            raise KeyError(key)
        images=[]
        for hashes in json.loads(row[0]):
            chunks=[]
            for digest in hashes:
                data=db.execute("SELECT data FROM chunks WHERE hash=?",(digest,)).fetchone()[0]
                if sha256(data).hexdigest()!=digest:
                    raise ValueError("Chunk integrity mismatch")
                chunks.append(data)
            images.append(b"".join(chunks))
        return tuple(images)


def batch_candidates(memory, candidates, source):
    """Atomic batch insert into an isolated candidate database."""
    if not isinstance(source,str) or not source.strip():
        raise ValueError("Source required")
    payloads=[json.dumps(asdict(c),allow_nan=False,sort_keys=True) for c in candidates]
    with memory.db:
        return tuple(memory.db.execute("INSERT INTO candidates(created,source,payload) VALUES (?,?,?)",
            (datetime.now(timezone.utc).isoformat(),source,p)).lastrowid for p in payloads)


def indexed_related(path, conjecture, limit=20):
    """Build a temporary index from a consistent read snapshot; no source writes."""
    if type(limit) is not int or not 1<=limit<=100:
        raise ValueError("Invalid limit")
    target=normalize(conjecture.coefficients)
    powers={i for i,c in enumerate(target) if c}
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TEMP TABLE idx (id INTEGER, power INTEGER)")
        db.execute("CREATE INDEX temp.idx_power ON idx(power)")
        records={}
        for key,payload in db.execute("SELECT id,payload FROM findings"):
            record=json.loads(payload)
            other=normalize(record["coefficients"])
            records[key]=(record,other)
            db.executemany("INSERT INTO idx VALUES (?,?)",[(key,i) for i,c in enumerate(other) if c])
        counts={}
        for power in powers:
            for (key,) in db.execute("SELECT id FROM idx WHERE power=?",(power,)):
                counts[key]=counts.get(key,0)+1
        matches=[(key,record,counts.get(key,0),other==target)
                 for key,(record,other) in records.items() if key in counts or other==target]
        matches.sort(key=lambda row:(-int(row[3]),-row[2],row[0]))
        return tuple(matches[:limit])
