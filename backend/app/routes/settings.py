"""Admin/settings: GitLab token, group/project selection, indexing status.

Settings are persisted to MongoDB and applied to the runtime config so that the Orbit
client switches from mock to live without a restart.
"""
from datetime import datetime, timezone

from fastapi import APIRouter

from ..config import get_settings
from ..database import get_db
from ..schemas import SettingsIn, SettingsOut
from ..services.orbit_client import OrbitClient

router = APIRouter(prefix="/settings", tags=["settings"])

_SETTINGS_ID = "app_settings"


@router.get("", response_model=SettingsOut)
async def read_settings() -> SettingsOut:
    doc = await get_db().settings.find_one({"_id": _SETTINGS_ID}) or {}
    settings = get_settings()
    return SettingsOut(
        orbit_api_url=doc.get("orbit_api_url") or settings.orbit_api_url or None,
        default_target=doc.get("default_target"),
        token_configured=bool(doc.get("gitlab_token") or settings.gitlab_token),
        mock_mode=settings.orbit_mock_mode and not doc.get("gitlab_token"),
        indexing_status=doc.get("indexing_status", "unknown"),
        updated_at=doc.get("updated_at"),
    )


@router.put("", response_model=SettingsOut)
async def update_settings(payload: SettingsIn) -> SettingsOut:
    settings = get_settings()
    update: dict = {"updated_at": datetime.now(timezone.utc)}
    if payload.gitlab_token is not None:
        update["gitlab_token"] = payload.gitlab_token
        # Apply to runtime so OrbitClient picks it up immediately.
        settings.gitlab_token = payload.gitlab_token
    if payload.orbit_api_url is not None:
        update["orbit_api_url"] = payload.orbit_api_url
        settings.orbit_api_url = payload.orbit_api_url
    if payload.default_target is not None:
        update["default_target"] = payload.default_target

    # Re-check Orbit health to surface indexing status.
    orbit = await OrbitClient(settings).health()
    update["indexing_status"] = "indexed" if orbit.get("reachable") else "unreachable"

    await get_db().settings.update_one(
        {"_id": _SETTINGS_ID}, {"$set": update}, upsert=True
    )
    return await read_settings()
