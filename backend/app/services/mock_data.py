"""Realistic mock Orbit graph data, used when no real Orbit endpoint is configured.

Lets the entire app be demoed offline. The shapes mirror what `query_graph` returns
from the real Orbit REST API so the onboarding builder code path is identical.
"""
from __future__ import annotations

from typing import Any

LAST_INDEX_CYCLE = "2026-06-17T02:14:00Z"

GRAPH_SCHEMA: dict[str, Any] = {
    "nodes": ["Project", "File", "Module", "MergeRequest", "Pipeline", "User"],
    "edges": ["CONTAINS", "DEPENDS_ON", "OWNS", "CODEOWNER_OF", "TARGETS", "OF"],
    "last_index_cycle": LAST_INDEX_CYCLE,
}

_BASE = "https://gitlab.example.com/my-org/payments"

_PROJECT = [{
    "p.name": "payments-service",
    "p.description": "Core payments and settlement service handling charges, refunds, and ledger.",
    "p.default_branch": "main",
    "p.languages": ["Python", "TypeScript", "Dockerfile"],
    "p.topics": ["payments", "fintech", "fastapi"],
}]

_KEY_FILES = [
    {"f.path": "app/main.py", "f.role": "Application entrypoint (FastAPI app factory)",
     "f.centrality": 0.92, "f.web_url": f"{_BASE}/-/blob/main/app/main.py"},
    {"f.path": "app/core/ledger.py", "f.role": "Double-entry ledger — critical money path",
     "f.centrality": 0.88, "f.web_url": f"{_BASE}/-/blob/main/app/core/ledger.py"},
    {"f.path": "app/api/charges.py", "f.role": "Charge + refund REST endpoints",
     "f.centrality": 0.81, "f.web_url": f"{_BASE}/-/blob/main/app/api/charges.py"},
    {"f.path": "app/config.py", "f.role": "Env-driven settings (secrets, provider keys)",
     "f.centrality": 0.74, "f.web_url": f"{_BASE}/-/blob/main/app/config.py"},
    {"f.path": ".gitlab-ci.yml", "f.role": "CI/CD pipeline definition",
     "f.centrality": 0.55, "f.web_url": f"{_BASE}/-/blob/main/.gitlab-ci.yml"},
    {"f.path": "docker-compose.yml", "f.role": "Local dev stack (db, queue, service)",
     "f.centrality": 0.52, "f.web_url": f"{_BASE}/-/blob/main/docker-compose.yml"},
]

_MODULES = [
    {"m.name": "api", "m.description": "HTTP layer: routes, request/response models",
     "depends_on": ["core", "auth"]},
    {"m.name": "core", "m.description": "Domain logic: ledger, settlement, money math",
     "depends_on": ["data", "providers"]},
    {"m.name": "auth", "m.description": "AuthN/Z, token validation, scopes",
     "depends_on": ["data"]},
    {"m.name": "providers", "m.description": "External PSP integrations (Stripe, Adyen)",
     "depends_on": ["data"]},
    {"m.name": "data", "m.description": "MongoDB models, repositories, migrations",
     "depends_on": []},
]

_OWNERSHIP = [
    {"area.name": "core", "u.name": "Priya Nair", "u.email": "priya@example.com"},
    {"area.name": "providers", "u.name": "Diego Santos", "u.email": "diego@example.com"},
    {"area.name": "api", "u.name": "Aisha Khan", "u.email": "aisha@example.com"},
    {"area.name": "auth", "u.name": "Tomáš Novák", "u.email": "tomas@example.com"},
]

_MRS = [
    {"mr.title": "Add idempotency keys to charge endpoint", "mr.web_url": f"{_BASE}/-/merge_requests/482",
     "mr.state": "merged", "mr.author": "Aisha Khan"},
    {"mr.title": "Refactor ledger posting to be transactional", "mr.web_url": f"{_BASE}/-/merge_requests/475",
     "mr.state": "merged", "mr.author": "Priya Nair"},
    {"mr.title": "Adyen provider: handle 3DS challenge", "mr.web_url": f"{_BASE}/-/merge_requests/469",
     "mr.state": "merged", "mr.author": "Diego Santos"},
]

_PIPELINES = [
    {"pl.status": "success", "pl.ref": "main", "pl.web_url": f"{_BASE}/-/pipelines/90211",
     "pl.config_path": ".gitlab-ci.yml"},
    {"pl.status": "success", "pl.ref": "main", "pl.web_url": f"{_BASE}/-/pipelines/90188",
     "pl.config_path": ".gitlab-ci.yml"},
]


def run_mock_query(query: str, params: dict[str, Any]) -> list[dict]:
    """Dispatch a mock query by matching on a distinctive token in the query text."""
    q = query.strip()
    if "p.default_branch" in q:
        return _PROJECT
    if "f.centrality" in q:
        return _KEY_FILES
    if "DEPENDS_ON" in q and "Module" in q:
        return _MODULES
    if "OWNS" in q or "CODEOWNER_OF" in q:
        return _OWNERSHIP
    if "MergeRequest" in q:
        return _MRS
    if "Pipeline" in q:
        return _PIPELINES
    return []
