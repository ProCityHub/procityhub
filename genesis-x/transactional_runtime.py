"""Snapshot-based local research transactions — Adrien D. Thomas / ProCityHub."""
from pathlib import Path
from tempfile import TemporaryDirectory
from runtime_snapshot import recover_snapshot, publish_snapshot
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats


def run_transaction(store, base_id, parent_id, count, verified_rsi, cycles, *, storage="full"):
    """Stage from an immutable committed snapshot and publish only on success.

    Concurrent callers may create independent branches from the same snapshot.
    No existing snapshot or source database is overwritten.
    """
    if storage == "full":
        recover, publish = recover_snapshot, publish_snapshot
    elif storage == "chunks":
        from memory_experiments import recover_chunks, publish_chunks
        recover = recover_chunks
        def publish(destination, *paths):
            return publish_chunks(destination, tuple(p.read_bytes() for p in paths))
    else:
        raise ValueError("Unknown snapshot storage")
    images = recover(store, base_id)
    with TemporaryDirectory() as directory:
        paths = tuple(Path(directory) / name for name in
                      ("candidate.sqlite", "knowledge.sqlite", "heartbeat.sqlite"))
        for path, image in zip(paths, images):
            path.write_bytes(image)
        memory = MathematicalMemory(paths[0])
        try:
            keys = repeat_heartbeats(memory, parent_id, paths[1], paths[2],
                                    count, verified_rsi, cycles)
        finally:
            memory.close()
        snapshot_id = publish(store, *paths)
        return {"base_id": base_id, "snapshot_id": snapshot_id,
                "heartbeat_ids": keys}
