"""Pydantic request/response models — the application-ready shapes the frontend consumes."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# Settings
# --------------------------------------------------------------------------- #
class SettingsIn(BaseModel):
    gitlab_token: str | None = None
    orbit_api_url: str | None = None
    default_target: str | None = Field(
        None, description="Default group or project path, e.g. 'my-org/payments'"
    )


class SettingsOut(BaseModel):
    orbit_api_url: str | None = None
    default_target: str | None = None
    token_configured: bool = False
    mock_mode: bool = True
    indexing_status: str = "unknown"
    updated_at: datetime | None = None


# --------------------------------------------------------------------------- #
# Orbit health
# --------------------------------------------------------------------------- #
class HealthOut(BaseModel):
    status: Literal["ok", "degraded", "down"]
    mock_mode: bool
    mongo_connected: bool
    orbit_reachable: bool
    last_index_cycle: str | None = None
    message: str | None = None


# --------------------------------------------------------------------------- #
# Onboarding summary
# --------------------------------------------------------------------------- #
class Citation(BaseModel):
    label: str
    type: Literal["file", "merge_request", "pipeline", "user", "project"]
    url: str | None = None


class KeyFile(BaseModel):
    path: str
    role: str
    why_it_matters: str
    url: str | None = None


class Module(BaseModel):
    id: str
    name: str
    description: str
    depends_on: list[str] = []


class OwnershipEntry(BaseModel):
    area: str
    owner: str
    contact: str | None = None


class SetupStep(BaseModel):
    order: int
    title: str
    command: str | None = None
    detail: str | None = None


class LearningTask(BaseModel):
    title: str
    description: str
    related_files: list[str] = []


class LearningPath(BaseModel):
    first_day: list[LearningTask] = []
    first_week: list[LearningTask] = []
    first_pr: list[LearningTask] = []


class RiskItem(BaseModel):
    title: str
    severity: Literal["low", "medium", "high"]
    detail: str
    related: list[str] = []


class OnboardingSummary(BaseModel):
    target: str
    architecture_overview: str
    key_files: list[KeyFile] = []
    modules: list[Module] = []
    ownership: list[OwnershipEntry] = []
    setup_steps: list[SetupStep] = []
    learning_path: LearningPath = LearningPath()
    risks: list[RiskItem] = []
    citations: list[Citation] = []
    grounded: bool = True
    generated_by: str = "template"  # "llm" | "template"
    generated_at: datetime | None = None
    from_cache: bool = False


class OnboardingRequest(BaseModel):
    target: str = Field(..., description="GitLab group or project path / id")
    refresh: bool = False


# --------------------------------------------------------------------------- #
# Chat
# --------------------------------------------------------------------------- #
class ChatRequest(BaseModel):
    target: str
    question: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    grounded: bool
    refused: bool = False
    citations: list[Citation] = []
    suggested_questions: list[str] = []
