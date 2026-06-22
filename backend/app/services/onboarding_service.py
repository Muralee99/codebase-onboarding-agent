"""Transforms raw Orbit graph results + LLM output into a structured OnboardingSummary."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..database import get_db
from ..schemas import (
    Citation,
    KeyFile,
    LearningPath,
    LearningTask,
    Module,
    OnboardingSummary,
    OwnershipEntry,
    RiskItem,
    SetupStep,
)
from .llm_service import LLMService
from .orbit_client import OrbitClient


class OnboardingService:
    def __init__(self) -> None:
        self.orbit = OrbitClient()
        self.llm = LLMService()

    async def get_summary(self, target: str, refresh: bool = False) -> OnboardingSummary:
        if not refresh:
            cached = await self._load_persisted(target)
            if cached:
                cached.from_cache = True
                return cached

        context = await self.orbit.fetch_context_bundle(target)  # may raise OrbitError
        llm_fields = await self.llm.generate_summary_fields(target, context)
        summary = self._assemble(target, context, llm_fields)
        await self._persist(summary)
        return summary

    # ------------------------------------------------------------------ #
    def _assemble(self, target: str, ctx: dict[str, Any], llm: dict) -> OnboardingSummary:
        key_files = [
            KeyFile(
                path=f.get("f.path", ""),
                role=f.get("f.role", ""),
                why_it_matters=_why(f),
                url=f.get("f.web_url"),
            )
            for f in ctx.get("key_files", [])
        ]

        modules = [
            Module(
                id=m.get("m.name", ""),
                name=m.get("m.name", ""),
                description=m.get("m.description", ""),
                depends_on=m.get("depends_on", []) or [],
            )
            for m in ctx.get("modules", [])
        ]

        ownership = [
            OwnershipEntry(area=o.get("area.name", ""), owner=o.get("u.name", ""),
                           contact=o.get("u.email"))
            for o in ctx.get("ownership", [])
        ]

        setup_steps = _setup_steps(llm.get("setup_notes", ""), key_files)
        learning_path = _learning_path(llm.get("learning_path", {}))
        risks = [
            RiskItem(title=r.get("title", ""), severity=r.get("severity", "medium"),
                     detail=r.get("detail", ""), related=r.get("related", []) or [])
            for r in llm.get("risks", [])
        ]
        citations = _citations(ctx)

        return OnboardingSummary(
            target=target,
            architecture_overview=llm.get("architecture_overview", ""),
            key_files=key_files,
            modules=modules,
            ownership=ownership,
            setup_steps=setup_steps,
            learning_path=learning_path,
            risks=risks,
            citations=citations,
            grounded=True,
            generated_by="llm" if self.llm.using_llm else "template",
            generated_at=datetime.now(timezone.utc),
            from_cache=False,
        )

    # ------------------------------ persistence ------------------------ #
    async def _persist(self, summary: OnboardingSummary) -> None:
        doc = summary.model_dump()
        await get_db().onboarding.update_one(
            {"target": summary.target}, {"$set": doc}, upsert=True
        )

    async def _load_persisted(self, target: str) -> OnboardingSummary | None:
        doc = await get_db().onboarding.find_one({"target": target})
        if not doc:
            return None
        doc.pop("_id", None)
        return OnboardingSummary(**doc)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _why(f: dict) -> str:
    centrality = f.get("f.centrality")
    if isinstance(centrality, (int, float)) and centrality >= 0.8:
        return "High graph centrality — most code paths flow through this file."
    role = (f.get("f.role") or "").lower()
    if "config" in role or "ci" in role or "compose" in role:
        return "Configuration/infra file — wide blast radius when changed."
    return "Frequently referenced by other modules in the Orbit graph."


def _setup_steps(setup_notes: str, key_files: list[KeyFile]) -> list[SetupStep]:
    paths = [k.path for k in key_files]
    steps: list[SetupStep] = [
        SetupStep(order=1, title="Clone the repository",
                  command="git clone <repo-url> && cd <repo>"),
    ]
    if any("compose" in p for p in paths):
        steps.append(SetupStep(order=len(steps) + 1, title="Start dev dependencies",
                               command="docker compose up -d",
                               detail="Brings up databases/queues defined in docker-compose.yml."))
    steps.append(SetupStep(order=len(steps) + 1, title="Install & configure",
                           command="pip install -r requirements.txt && cp .env.example .env",
                           detail=setup_notes or None))
    steps.append(SetupStep(order=len(steps) + 1, title="Run the service",
                           command="uvicorn app.main:app --reload"))
    if any("gitlab-ci" in p for p in paths):
        steps.append(SetupStep(order=len(steps) + 1, title="Match CI before pushing",
                               detail="Run the lint/test stages defined in .gitlab-ci.yml locally."))
    return steps


def _learning_path(lp: dict) -> LearningPath:
    def tasks(items: list[dict]) -> list[LearningTask]:
        return [
            LearningTask(title=i.get("title", ""), description=i.get("description", ""),
                         related_files=i.get("related_files", []) or [])
            for i in (items or [])
        ]

    return LearningPath(
        first_day=tasks(lp.get("first_day", [])),
        first_week=tasks(lp.get("first_week", [])),
        first_pr=tasks(lp.get("first_pr", [])),
    )


def _citations(ctx: dict[str, Any]) -> list[Citation]:
    cites: list[Citation] = []
    for f in ctx.get("key_files", []):
        cites.append(Citation(label=f.get("f.path", ""), type="file", url=f.get("f.web_url")))
    for mr in ctx.get("merge_requests", []):
        cites.append(Citation(label=mr.get("mr.title", ""), type="merge_request",
                              url=mr.get("mr.web_url")))
    for pl in ctx.get("pipelines", []):
        cites.append(Citation(label=f"pipeline {pl.get('pl.ref','')} ({pl.get('pl.status','')})",
                              type="pipeline", url=pl.get("pl.web_url")))
    return cites
