# Codebase Onboarding Agent

> Help a new developer understand an unfamiliar GitLab repository in **minutes**, using
> **GitLab Orbit** and its Knowledge Graph as the grounding source of context.

Built for the **GitLab Transcend Hackathon**.

The app turns Orbit's queryable SDLC graph (projects, code, merge requests, pipelines,
users, relationships) into an onboarding guide: a plain-English architecture overview,
key files, dependency relationships, setup instructions, a learning path, hidden risks,
and an **Orbit-grounded** ask-the-codebase chat.

---

## Stack

| Layer        | Choice                                   |
|--------------|------------------------------------------|
| Frontend     | React + Vite (SPA)                       |
| Backend      | Python / FastAPI                         |
| Database     | MongoDB (via `motor` async driver)       |
| Data source  | GitLab **Orbit REST API** (+ local cache)|
| LLM          | Anthropic Claude (optional, graceful fallback) |
| Graph UI     | React Flow                               |

### Works without credentials

The backend ships with a **mock Orbit client**. If `ORBIT_API_URL` / `GITLAB_TOKEN`
are not set, it serves realistic sample graph data so the whole app is demoable offline.
Add real Orbit credentials in **Settings** (or `.env`) to switch to live queries — no
code changes needed.

---

## Repository layout

```
codebase-onboarding-agent/
├── backend/                 # FastAPI app
│   ├── app/
│   │   ├── main.py          # app factory, CORS, router registration
│   │   ├── config.py        # env-driven settings
│   │   ├── database.py      # MongoDB (motor) connection + indexes
│   │   ├── schemas.py       # Pydantic request/response models
│   │   ├── routes/          # health, settings, onboarding, chat
│   │   ├── services/        # orbit client, llm, onboarding builder, cache
│   │   └── prompts/         # grounded prompt templates
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # React + Vite SPA
│   ├── src/
│   │   ├── pages/           # Landing, Dashboard, RepoMap, LearningPath, Chat, Settings
│   │   ├── components/      # cards, chat panel, dependency explorer, states
│   │   ├── api/client.js    # backend API wrapper
│   │   └── context/         # theme (dark mode)
│   ├── package.json
│   └── .env.example
└── docs/                    # user stories, acceptance criteria, demo flow
```

---

## Quick start

### 1. MongoDB
Run a local MongoDB (Docker is easiest):

```bash
docker run -d --name onboarding-mongo -p 27017:27017 mongo:7
```

Or use MongoDB Atlas and set the connection string in `backend/.env`.

### 2. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit if needed
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend (React)

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

App: http://localhost:5173

---

## Configuration (`backend/.env`)

| Variable           | Purpose                                            | Default |
|--------------------|----------------------------------------------------|---------|
| `MONGODB_URI`      | MongoDB connection string                          | `mongodb://localhost:27017` |
| `MONGODB_DB`       | Database name                                      | `onboarding_agent` |
| `ORBIT_API_URL`    | Orbit REST API base URL (blank = mock mode)        | _(blank)_ |
| `GITLAB_TOKEN`     | GitLab PAT with Orbit access                       | _(blank)_ |
| `ANTHROPIC_API_KEY`| Claude API key (blank = template-based summaries)  | _(blank)_ |
| `LLM_MODEL`        | Claude model id                                    | `claude-opus-4-8` |
| `CACHE_TTL_SECONDS`| Orbit query cache TTL                              | `900` |
| `CORS_ORIGINS`     | Allowed frontend origins (comma separated)         | `http://localhost:5173` |

---

## How grounding works

The LLM **never answers without Orbit context**. Every summary and chat answer is built
from the structured graph results returned by the Orbit client. Each answer carries
**citations** (file paths / MR links) drawn from the graph. If Orbit returns no relevant
context, the agent **refuses** rather than hallucinating.

See `docs/` for user stories, acceptance criteria, and the hackathon demo flow.
