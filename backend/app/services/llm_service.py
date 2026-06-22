"""LLM orchestration.

Uses Anthropic Claude when ANTHROPIC_API_KEY is set; otherwise falls back to a
deterministic, template-based generator so the app always works in a hackathon/offline
setting. Either way, generation is grounded strictly in the supplied Orbit context.
"""
from __future__ import annotations

import json
from typing import Any

from ..config import get_settings
from ..prompts import templates


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None
        if self.settings.anthropic_api_key:
            try:
                import anthropic

                self._client = anthropic.AsyncAnthropic(api_key=self.settings.anthropic_api_key)
            except Exception:  # pragma: no cover - missing dep / bad key
                self._client = None

    @property
    def using_llm(self) -> bool:
        return self._client is not None

    # ------------------------------------------------------------------ #
    async def generate_summary_fields(self, target: str, context: dict[str, Any]) -> dict:
        """Return architecture_overview, setup_notes, risks, learning_path."""
        if not self._client:
            return _template_summary(target, context)
        prompt = templates.SUMMARY_USER_TEMPLATE.format(
            target=target, context_json=json.dumps(context, indent=2)
        )
        text = await self._complete(prompt)
        try:
            return json.loads(_strip_fences(text))
        except json.JSONDecodeError:
            # LLM returned non-JSON — fall back rather than break onboarding.
            return _template_summary(target, context)

    async def answer_question(
        self, target: str, question: str, context: dict[str, Any]
    ) -> str:
        if not self._client:
            return _template_answer(question, context)
        prompt = templates.CHAT_USER_TEMPLATE.format(
            target=target, question=question, context_json=json.dumps(context, indent=2)
        )
        return await self._complete(prompt)

    # ------------------------------------------------------------------ #
    async def _complete(self, user_prompt: str) -> str:
        msg = await self._client.messages.create(
            model=self.settings.llm_model,
            max_tokens=1500,
            system=templates.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return "".join(block.text for block in msg.content if block.type == "text")


def _strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else t
        if t.endswith("```"):
            t = t[: -3]
        if t.startswith("json"):
            t = t[4:]
    return t.strip()


# --------------------------------------------------------------------------- #
# Deterministic fallbacks (no external calls). Still 100% Orbit-grounded.
# --------------------------------------------------------------------------- #
def _template_summary(target: str, context: dict[str, Any]) -> dict:
    project = (context.get("project") or [{}])[0]
    name = project.get("p.name", target)
    desc = project.get("p.description", "")
    modules = context.get("modules", [])
    mod_names = ", ".join(m.get("m.name", "") for m in modules) or "n/a"

    overview = (
        f"{name} is {desc.lower() or 'a GitLab project'} ".strip()
        + f"It is organized into modules: {mod_names}. "
        + "The HTTP/API layer delegates to core domain logic, which depends on data and "
        + "external provider integrations."
    )

    key_paths = [f.get("f.path") for f in context.get("key_files", [])]
    has_compose = any("compose" in (p or "") for p in key_paths)
    has_ci = any("gitlab-ci" in (p or "") for p in key_paths)
    setup = "Clone the repository and create a virtualenv. "
    if has_compose:
        setup += "Start dependencies with `docker compose up`. "
    setup += "Install requirements, copy `.env.example` to `.env`, then run the service. "
    if has_ci:
        setup += "CI is defined in `.gitlab-ci.yml`."

    risks = []
    for f in context.get("key_files", []):
        role = (f.get("f.role") or "").lower()
        if "ledger" in role or "money" in role or "critical" in role:
            risks.append({"title": f"Critical path: {f.get('f.path')}", "severity": "high",
                          "detail": f.get("f.role")})
        elif "config" in role or "secret" in role or "settings" in role:
            risks.append({"title": f"Sensitive config: {f.get('f.path')}", "severity": "medium",
                          "detail": "Holds environment/secret configuration; changes have wide blast radius."})

    learning = {
        "first_day": [
            {"title": "Read the entrypoint", "description": "Understand how the app boots and wires modules.",
             "related_files": [p for p in key_paths if "main" in (p or "")][:1]},
            {"title": "Run it locally", "description": "Bring up the dev stack and hit a health endpoint.",
             "related_files": [p for p in key_paths if "compose" in (p or "")][:1]},
        ],
        "first_week": [
            {"title": "Trace a request end to end", "description": "Follow an API call from route into core logic.",
             "related_files": [p for p in key_paths if "api" in (p or "") or "core" in (p or "")][:2]},
            {"title": "Meet the owners", "description": "Identify who owns each module before changing it.",
             "related_files": []},
        ],
        "first_pr": [
            {"title": "Pick a low-risk module", "description": "Avoid critical money/auth paths for a first change.",
             "related_files": []},
            {"title": "Follow CI conventions", "description": "Match the pipeline's lint/test stages.",
             "related_files": [p for p in key_paths if "gitlab-ci" in (p or "")][:1]},
        ],
    }
    return {"architecture_overview": overview, "setup_notes": setup,
            "risks": risks, "learning_path": learning}


def _template_answer(question: str, context: dict[str, Any]) -> str:
    q = question.lower()
    key_files = context.get("key_files", [])
    owners = context.get("ownership", [])
    modules = context.get("modules", [])

    if any(w in q for w in ("owner", "who owns", "responsible", "contact")):
        if not owners:
            return "I don't have enough Orbit context to answer that — ownership edges were not found for this target."
        lines = [f"- {o.get('area.name')}: {o.get('u.name')} ({o.get('u.email')})" for o in owners]
        return "Based on Orbit ownership edges:\n" + "\n".join(lines)

    if any(w in q for w in ("start", "entry", "begin", "first file", "where do i")):
        if not key_files:
            return "I don't have enough Orbit context to answer that — no key files were indexed."
        top = key_files[0]
        return (f"Start with `{top.get('f.path')}` — {top.get('f.role')}. "
                f"It has the highest centrality in the graph, so most paths flow through it.")

    if any(w in q for w in ("depend", "module", "architecture", "structure")):
        if not modules:
            return "I don't have enough Orbit context to answer that — no module dependency edges were found."
        lines = [f"- {m.get('m.name')} → depends on {', '.join(m.get('depends_on') or []) or 'nothing'}" for m in modules]
        return "Module dependencies from Orbit:\n" + "\n".join(lines)

    if any(w in q for w in ("risk", "danger", "careful", "critical")):
        risky = [f for f in key_files if any(k in (f.get("f.role") or "").lower()
                                             for k in ("ledger", "money", "critical", "config", "secret"))]
        if not risky:
            return "No high-risk files were flagged in the indexed graph for this target."
        lines = [f"- `{f.get('f.path')}`: {f.get('f.role')}" for f in risky]
        return "Handle these with care (from Orbit):\n" + "\n".join(lines)

    # Generic: surface the most central files rather than guessing.
    if key_files:
        lines = [f"- `{f.get('f.path')}`: {f.get('f.role')}" for f in key_files[:4]]
        return ("Here is the most relevant Orbit context for your question:\n"
                + "\n".join(lines)
                + "\n\nAsk about owners, dependencies, setup, or risks for a more specific answer.")
    return "I don't have enough Orbit context to answer that. Try indexing the target or refining the question."
