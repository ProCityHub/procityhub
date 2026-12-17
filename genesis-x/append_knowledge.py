"""Experimental append-only knowledge backend — Adrien D. Thomas."""
import json, sqlite3
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from knowledge_memory import finding_payload
from associative_knowledge import normalize

def remember_findings(path, records):
    rows=[]
    for conjecture,inputs,source in records:
        payload=finding_payload(conjecture,inputs,source)
        payload.pop("source")
        raw=json.dumps(payload,sort_keys=True,separators=(",",":"))
        rows.append((sha256(raw.encode()).hexdigest(),raw,source,datetime.now(timezone.utc).isoformat()))
    with closing(sqlite3.connect(path,timeout=30)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("CREATE TABLE IF NOT EXISTS content(hash TEXT PRIMARY KEY,payload TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS occurrences(id INTEGER PRIMARY KEY,created TEXT NOT NULL,source TEXT NOT NULL,hash TEXT NOT NULL REFERENCES content(hash))")
        db.execute("CREATE INDEX IF NOT EXISTS occurrence_hash ON occurrences(hash,id)")
        for table in ("content","occurrences"):
            for operation in ("UPDATE","DELETE"):
                db.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_{operation} BEFORE {operation} ON {table} BEGIN SELECT RAISE(ABORT, 'append-only record'); END")
        keys=[]
        for digest,raw,source,created in rows:
            db.execute("INSERT OR IGNORE INTO content VALUES (?,?)",(digest,raw))
            if db.execute("SELECT payload FROM content WHERE hash=?",(digest,)).fetchone()[0]!=raw:
                raise ValueError("Content mismatch")
            keys.append(db.execute("INSERT INTO occurrences(created,source,hash) VALUES (?,?,?)",(created,source,digest)).lastrowid)
        return tuple(keys)

def remember_finding(path,conjecture,inputs,source):
    return remember_findings(path,[(conjecture,inputs,source)])[0]

def recall_finding(path,key):
    with closing(sqlite3.connect(path)) as db:
        row=db.execute("SELECT o.created,o.source,c.payload FROM occurrences o JOIN content c ON o.hash=c.hash WHERE o.id=?",(key,)).fetchone()
        if row is None: raise KeyError(key)
        return dict(json.loads(row[2]),id=key,created=row[0],source=row[1])

def related_findings(path,conjecture,limit=20):
    if type(limit) is not int or not 1<=limit<=100: raise ValueError("Invalid limit")
    target=normalize(conjecture.coefficients)
    powers={i for i,c in enumerate(target) if c}
    matches=[]
    with closing(sqlite3.connect(path)) as db:
        db.execute("BEGIN")
        for digest,raw in db.execute("SELECT hash,payload FROM content"):
            record=json.loads(raw)
            other=normalize(record["coefficients"])
            overlap=len(powers & {i for i,c in enumerate(other) if c})
            exact=other==target
            if overlap or exact:
                for key,source in db.execute("SELECT id,source FROM occurrences WHERE hash=? ORDER BY id LIMIT ?",(digest,limit)):
                    matches.append((key,dict(record,source=source),overlap,exact))
    return tuple(sorted(matches,key=lambda r:(-int(r[3]),-r[2],r[0]))[:limit])


def relationship_graph(path):
    """Read lineage from one consistent snapshot of occurrence provenance."""
    with closing(sqlite3.connect(path)) as db:
        rows=tuple(db.execute("SELECT id,source FROM occurrences ORDER BY id"))
    keys={key for key,_ in rows}
    edges=[]
    for key,source in rows:
        parts=source.split(":")
        if len(parts)==3 and parts[0] in ("reflection","comparison") and parts[1]=="parent" and parts[2].isdigit() and int(parts[2]) in keys:
            edges.append((int(parts[2]),key,parts[0]))
    return tuple(edges)
