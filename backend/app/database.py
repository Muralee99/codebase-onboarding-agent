"""MongoDB connection management using the async motor driver.

Collections used:
  - settings      : single document holding GitLab/Orbit config + indexing status
  - onboarding    : cached onboarding summaries keyed by target (group/project)
  - chat_messages : chat history per session, grounded answers + citations
  - orbit_cache   : raw Orbit query results with TTL for session performance
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from .config import get_settings

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect_to_mongo() -> None:
    global _client, _db
    settings = get_settings()
    _client = AsyncIOMotorClient(settings.mongodb_uri)
    _db = _client[settings.mongodb_db]
    await _create_indexes(_db)


async def close_mongo_connection() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


def get_db() -> AsyncIOMotorDatabase:
    if _db is None:
        raise RuntimeError("MongoDB not initialized. Call connect_to_mongo() first.")
    return _db


async def _create_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.onboarding.create_index("target", unique=True)
    await db.chat_messages.create_index([("session_id", 1), ("created_at", 1)])
    # TTL index: orbit_cache documents expire automatically.
    await db.orbit_cache.create_index("expires_at", expireAfterSeconds=0)
    await db.orbit_cache.create_index("key", unique=True)
