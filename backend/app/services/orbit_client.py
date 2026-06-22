"""GitLab Orbit REST API client.

Orbit exposes the SDLC as a queryable knowledge graph. This client wraps the three
query surfaces GitLab documents for the REST API:

  - query_graph      -> run a graph query and return rows
  - get_graph_schema -> inspect available node/edge types
  - health           -> validate service health + last index cycle

If no real Orbit endpoint/token is configured (``settings.orbit_mock_mode``), the client
returns realistic **mock** graph data so the whole app is demoable offline. Swapping to
live Orbit requires only setting ORBIT_API_URL + GITLAB_TOKEN — no call-site changes.

NOTE: Orbit is analytical and reflects the *last index cycle*, not real-time state.
"""
from __future__ import annotations

from typing import Any

import httpx

from ..config import Settings, get_settings
from . import mock_data
from .cache import get_cached, set_cached


class OrbitError(Exception):
    """Raised for Orbit-specific failures (not enabled, forbidden, empty graph)."""

    def __init__(self, code: str, message: str):
        self.code = code  # orbit_not_enabled | forbidden | empty | unreachable
        super().__init__(message)


# --------------------------------------------------------------------------- #
# Sample Orbit graph query patterns (GraphQL-like DSL used by query_graph).
# These are the queries the onboarding builder runs against a target.
# --------------------------------------------------------------------------- #
QUERY_PROJECT_OVERVIEW = """
MATCH (p:Project {path: $target})
RETURN p.name, p.description, p.default_branch, p.languages, p.topics
"""

QUERY_KEY_FILES = """
MATCH (p:Project {path: $target})-[:CONTAINS]->(f:File)
WHERE f.centrality > 0.4 OR f.is_entrypoint = true OR f.is_config = true
RETURN f.path, f.role, f.centrality, f.web_url
ORDER BY f.centrality DESC LIMIT 20
"""

QUERY_MODULE_DEPENDENCIES = """
MATCH (m:Module)-[d:DEPENDS_ON]->(n:Module)
WHERE m.project = $target
RETURN m.name, m.description, collect(n.name) AS depends_on
"""

QUERY_OWNERSHIP = """
MATCH (u:User)-[:OWNS|CODEOWNER_OF]->(area:Module)
WHERE area.project = $target
RETURN area.name, u.name, u.email
"""

QUERY_RECENT_MRS = """
MATCH (mr:MergeRequest)-[:TARGETS]->(p:Project {path: $target})
RETURN mr.title, mr.web_url, mr.state, mr.author
ORDER BY mr.merged_at DESC LIMIT 15
"""

QUERY_PIPELINES = """
MATCH (pl:Pipeline)-[:OF]->(p:Project {path: $target})
RETURN pl.status, pl.ref, pl.web_url, pl.config_path
ORDER BY pl.created_at DESC LIMIT 10
"""


class OrbitClient:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    # ----------------------------- health ---------------------------------- #
    async def health(self) -> dict[str, Any]:
        if self.settings.orbit_mock_mode:
            return {"reachable": True, "last_index_cycle": mock_data.LAST_INDEX_CYCLE,
                    "mock": True}
        try:
            async with self._http() as client:
                resp = await client.get("/health")
                resp.raise_for_status()
                data = resp.json()
            return {"reachable": True,
                    "last_index_cycle": data.get("last_index_cycle"), "mock": False}
        except httpx.HTTPError as exc:
            return {"reachable": False, "last_index_cycle": None, "mock": False,
                    "error": str(exc)}

    async def get_schema(self) -> dict[str, Any]:
        if self.settings.orbit_mock_mode:
            return mock_data.GRAPH_SCHEMA
        async with self._http() as client:
            resp = await client.get("/schema")
            resp.raise_for_status()
            return resp.json()

    # --------------------------- graph queries ------------------------------ #
    async def query_graph(self, query: str, params: dict[str, Any]) -> list[dict]:
        """Run a graph query (cached). Returns a list of row dicts."""
        cache_payload = {"query": query, "params": params,
                         "mock": self.settings.orbit_mock_mode}
        cached = await get_cached("orbit_query", cache_payload)
        if cached is not None:
            return cached

        if self.settings.orbit_mock_mode:
            rows = mock_data.run_mock_query(query, params)
        else:
            rows = await self._query_remote(query, params)

        await set_cached("orbit_query", cache_payload, rows)
        return rows

    async def _query_remote(self, query: str, params: dict[str, Any]) -> list[dict]:
        try:
            async with self._http() as client:
                resp = await client.post("/query", json={"query": query, "variables": params})
        except httpx.HTTPError as exc:
            raise OrbitError("unreachable", f"Orbit API unreachable: {exc}") from exc

        if resp.status_code in (401, 403):
            raise OrbitError("forbidden",
                             "Insufficient permissions for Orbit on this group/project.")
        if resp.status_code == 404:
            raise OrbitError("orbit_not_enabled",
                             "Orbit is not enabled on this top-level group/project.")
        resp.raise_for_status()
        rows = resp.json().get("data", {}).get("rows", [])
        return rows

    # ---------------------- high-level convenience -------------------------- #
    async def fetch_context_bundle(self, target: str) -> dict[str, Any]:
        """Run all onboarding queries for a target and return a structured bundle.

        Raises OrbitError('empty') if the graph has nothing for the target.
        """
        params = {"target": target}
        bundle = {
            "project": await self.query_graph(QUERY_PROJECT_OVERVIEW, params),
            "key_files": await self.query_graph(QUERY_KEY_FILES, params),
            "modules": await self.query_graph(QUERY_MODULE_DEPENDENCIES, params),
            "ownership": await self.query_graph(QUERY_OWNERSHIP, params),
            "merge_requests": await self.query_graph(QUERY_RECENT_MRS, params),
            "pipelines": await self.query_graph(QUERY_PIPELINES, params),
        }
        if not any(bundle.values()):
            raise OrbitError("empty", f"Orbit returned no graph data for '{target}'.")
        return bundle

    # ------------------------------ internals ------------------------------- #
    def _http(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.settings.orbit_api_url,
            headers={"Authorization": f"Bearer {self.settings.gitlab_token}",
                     "Content-Type": "application/json"},
            timeout=30.0,
        )
