"""Health + Orbit connectivity checks."""
from fastapi import APIRouter

from ..config import get_settings
from ..database import get_db
from ..schemas import HealthOut
from ..services.orbit_client import OrbitClient

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthOut)
async def health() -> HealthOut:
    settings = get_settings()

    mongo_ok = True
    try:
        await get_db().command("ping")
    except Exception:
        mongo_ok = False

    orbit = await OrbitClient().health()
    orbit_ok = orbit.get("reachable", False)

    if mongo_ok and orbit_ok:
        status = "ok"
    elif mongo_ok or orbit_ok:
        status = "degraded"
    else:
        status = "down"

    return HealthOut(
        status=status,
        mock_mode=settings.orbit_mock_mode,
        mongo_connected=mongo_ok,
        orbit_reachable=orbit_ok,
        last_index_cycle=orbit.get("last_index_cycle"),
        message="Running in Orbit MOCK mode — set ORBIT_API_URL + GITLAB_TOKEN for live data."
        if settings.orbit_mock_mode else None,
    )


@router.get("/orbit/schema")
async def orbit_schema() -> dict:
    """Expose the Orbit graph schema (node/edge types)."""
    return await OrbitClient().get_schema()
