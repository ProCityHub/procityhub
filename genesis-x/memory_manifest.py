"""Snapshot integrity manifests — Adrien D. Thomas / ProCityHub."""
from hashlib import sha256
from runtime_snapshot import recover_snapshot


def manifest(store, key):
    images = recover_snapshot(store, key)
    return {"snapshot_id": key, "images": {
        name: {"sha256": sha256(data).hexdigest(), "bytes": len(data)}
        for name, data in zip(("candidate", "knowledge", "heartbeat"), images)}}


def verify_manifest(store, expected):
    return manifest(store, expected["snapshot_id"]) == expected
