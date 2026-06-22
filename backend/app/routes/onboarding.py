"""Onboarding summary endpoint."""
from fastapi import APIRouter, HTTPException

from ..schemas import OnboardingRequest, OnboardingSummary
from ..services.onboarding_service import OnboardingService
from ..services.orbit_client import OrbitError

router = APIRouter(prefix="/onboarding", tags=["onboarding"])

_ORBIT_ERROR_STATUS = {
    "orbit_not_enabled": 409,
    "forbidden": 403,
    "empty": 404,
    "unreachable": 502,
}


@router.post("", response_model=OnboardingSummary)
async def create_onboarding(req: OnboardingRequest) -> OnboardingSummary:
    if not req.target.strip():
        raise HTTPException(status_code=422, detail="A group or project target is required.")
    try:
        return await OnboardingService().get_summary(req.target.strip(), refresh=req.refresh)
    except OrbitError as exc:
        raise HTTPException(
            status_code=_ORBIT_ERROR_STATUS.get(exc.code, 500),
            detail={"code": exc.code, "message": str(exc)},
        )
