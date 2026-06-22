# User stories & acceptance criteria

## Epic: Onboard a new developer to an unfamiliar GitLab repository

### US-1 — Enter a target and get an onboarding summary
**As a** newly-assigned developer
**I want** to enter a GitLab group or project and get a plain-English summary
**so that** I understand the system without reading every file.

**Acceptance criteria**
- Given a valid target, when I submit it, then I see an architecture overview, key files,
  setup steps, and ownership within one screen.
- The summary is grounded in Orbit graph queries (no ungrounded content).
- Each key file links to its source in GitLab (citation).
- If Orbit is not enabled, I see a clear, actionable error (HTTP 409).
- If my role lacks access, I see a permissions error (HTTP 403).

### US-2 — Explore the repository map
**As a** developer
**I want** to see modules, their dependencies, and important files visually
**so that** I can identify safe change zones.

**Acceptance criteria**
- Modules render as a graph with directed DEPENDS_ON edges.
- I can expand any module to see its description and dependencies.
- Important files are listed with their role and a source link.

### US-3 — Follow a learning path
**As a** new hire
**I want** first-day, first-week, and first-PR tasks
**so that** I have a concrete ramp-up plan.

**Acceptance criteria**
- Three lanes (first day / first week / first PR) are shown.
- Each task references related files where available.

### US-4 — Ask the codebase
**As a** developer
**I want** to ask natural-language questions about the repo
**so that** I don't interrupt senior engineers.

**Acceptance criteria**
- Answers are grounded in Orbit query output and include citations.
- When the graph lacks context, the agent refuses instead of guessing.
- Suggested onboarding questions are offered.

### US-5 — Configure access & see indexing status
**As a** team lead
**I want** to set the GitLab token, Orbit URL, and default target
**so that** the app queries live Orbit.

**Acceptance criteria**
- Saving a token switches the app from mock to live mode without a restart.
- I can see Mongo/Orbit health, mode (mock/live), and last index cycle.

## Non-functional
- Orbit query results are cached (TTL) for session performance.
- Dark mode and light mode are supported.
- Loading, empty, and error states exist for every data view.
