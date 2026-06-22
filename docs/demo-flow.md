# Hackathon demo flow (≈ 4 minutes)

> Goal: show that a new developer goes from "never seen this repo" to "ready for a first PR"
> in minutes, with every answer grounded in GitLab Orbit's Knowledge Graph.

## Setup (before the demo)
1. Start MongoDB: `docker run -d -p 27017:27017 mongo:7`
2. Start backend: `uvicorn app.main:app --reload --port 8000` (mock mode — no token needed)
3. Start frontend: `npm run dev`
4. Open http://localhost:5173

> Optional "wow": add a real `GITLAB_TOKEN` + `ORBIT_API_URL` in Settings to switch to live
> Orbit on stage. The UI updates without a restart.

## Script

**0:00 — The problem (15s)**
"New engineers lose days figuring out architecture, ownership, and safe change zones.
GitLab Orbit indexes the whole SDLC into a queryable graph. We turn that graph into an
onboarding guide."

**0:15 — Landing (20s)**
Type `my-org/payments` → "Generate onboarding". Point out the health banner showing the
backend is connected and the last Orbit index cycle.

**0:35 — Dashboard (60s)**
- Architecture overview in plain English.
- Key files with roles + source links (these are Orbit citations).
- Setup & local run steps derived from CI/compose files.
- Ownership table — "who do I ask before touching `core`?"
- Non-obvious risks — highlight the high-severity ledger/money path.

**1:35 — Repo map (45s)**
Show the module graph (React Flow). Expand `core` in the dependency explorer to show it
depends on `data` and `providers`. "This is where I'd be careful."

**2:20 — Learning path (30s)**
Three lanes: first day / first week / first PR — a concrete ramp-up plan with file pointers.

**2:50 — Ask the codebase (50s)**
- Click suggested question "Where should I start reading the code?" → grounded answer with
  citations to `app/main.py`.
- Ask "Who owns the providers module?" → answer from Orbit ownership edges.
- Ask something unindexed → the agent **refuses** ("I don't have enough Orbit context")
  rather than hallucinating. Emphasize: grounded, trustworthy.

**3:40 — Settings (15s)**
Show mode = mock, then (optionally) paste a real token → mode flips to live, indexing
status = indexed. "Same app, now on your real GitLab org."

**3:55 — Close (5s)**
"Onboarding in minutes, grounded in Orbit. Fewer interruptions, better first PRs."

## Talking points for judges
- **Grounding**: the LLM never answers without Orbit context; refusals are a feature.
- **Citations**: every claim links back to a file/MR/pipeline.
- **Graceful degradation**: works offline (mock), with templates (no LLM key), and scales
  up to live Orbit + Claude with zero code changes.
- **Caching**: Orbit results cached in MongoDB with TTL for snappy sessions.
