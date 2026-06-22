# Codebase Onboarding Agent — Claude Context

## What this is
A hackathon project for the **GitLab Transcend Hackathon**. It helps new developers understand unfamiliar GitLab repositories using GitLab Orbit's Knowledge Graph. The app generates architecture overviews, key files, dependency maps, learning paths, hidden risks, and an Orbit-grounded ask-the-codebase chat.

## Stack
| Layer    | Tech |
|----------|------|
| Backend  | Python 3.11+ / FastAPI (`backend/`) |
| Frontend | React + Vite SPA (`frontend/`) |
| Database | MongoDB via `motor` async driver |
| LLM      | Anthropic Claude (`claude-opus-4-8`) — optional, graceful fallback |
| Data source | GitLab Orbit REST API — optional, ships with mock data |

## Running the app

### Backend
```powershell
cd backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### Frontend
```powershell
cd frontend
npm run dev
```
App: http://localhost:5173

### MongoDB (Docker)
```bash
docker run -d --name onboarding-mongo -p 27017:27017 mongo:7
```

## Key files
| File | Purpose |
|------|---------|
| `backend/app/main.py` | App factory, CORS, router registration |
| `backend/app/config.py` | Env-driven settings (pydantic-settings) |
| `backend/app/database.py` | MongoDB motor connection + indexes |
| `backend/app/schemas.py` | Pydantic request/response models |
| `backend/app/routes/` | health, settings, onboarding, chat |
| `backend/app/services/orbit_client.py` | Orbit REST API client + mock mode |
| `backend/app/services/llm_service.py` | Claude LLM calls + template fallback |
| `backend/app/services/onboarding_service.py` | Assembles OnboardingSummary from Orbit + LLM |
| `backend/app/services/mock_data.py` | Sample Orbit graph data (offline demo) |
| `backend/app/prompts/templates.py` | System prompt + user prompt templates |
| `frontend/src/pages/` | Landing, Dashboard, RepoMap, LearningPath, Chat, Settings |
| `frontend/src/api/client.js` | Backend API wrapper |

## Current .env state
All credentials are blank — the app runs in **mock mode** (no Orbit URL, no GitLab token, no Anthropic API key). Template-based LLM fallback is active. MongoDB at `localhost:27017`.

## Mock mode behaviour
- `ORBIT_API_URL` blank → `OrbitClient` serves data from `mock_data.py`
- `ANTHROPIC_API_KEY` blank → `LLMService` uses deterministic template functions
- Everything is still fully demoable offline

## Architecture notes
- `OnboardingService.get_summary()` checks MongoDB cache first, fetches Orbit + LLM if miss
- Every chat answer and summary is strictly grounded in Orbit context — no hallucination fallback
- Orbit queries use a Cypher-like DSL (`MATCH (p:Project {path: $target})...`)
- Frontend has 6 pages routing via React Router; dark mode via ThemeContext
