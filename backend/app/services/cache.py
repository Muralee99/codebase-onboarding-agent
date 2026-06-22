"""MongoDB-backed TTL cache for Orbit query results (session performance)."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from ..config import get_settings
from ..database import get_db


def _make_key(namespace: str, payload: dict[str, Any]) -> str:
    raw = namespace + "::" + json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


async def get_cached(namespace: str, payload: dict[str, Any]) -> Any | None:
    key = _make_key(namespace, payload)
    doc = await get_db().orbit_cache.find_one({"key": key})
    if not doc:
        return None
    # TTL index removes expired docs, but guard against clock skew anyway.
    if doc["expires_at"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        return None
    return doc["value"]


async def set_cached(namespace: str, payload: dict[str, Any], value: Any) -> None:
    settings = get_settings()
    key = _make_key(namespace, payload)
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=settings.cache_ttl_seconds)
    await get_db().orbit_cache.update_one(
        {"key": key},
        {"$set": {"key": key, "value": value, "expires_at": expires_at}},
        upsert=True,
    )
