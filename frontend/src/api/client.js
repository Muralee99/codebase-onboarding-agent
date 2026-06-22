// Thin wrapper around the FastAPI backend.
const BASE = import.meta.env.VITE_API_BASE || "/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let detail;
    try {
      detail = (await res.json()).detail;
    } catch {
      detail = res.statusText;
    }
    const err = new Error(
      typeof detail === "string" ? detail : detail?.message || "Request failed"
    );
    err.status = res.status;
    err.code = detail?.code;
    throw err;
  }
  return res.json();
}

export const api = {
  health: () => request("/health"),
  getSettings: () => request("/settings"),
  updateSettings: (body) =>
    request("/settings", { method: "PUT", body: JSON.stringify(body) }),
  onboarding: (target, refresh = false) =>
    request("/onboarding", {
      method: "POST",
      body: JSON.stringify({ target, refresh }),
    }),
  chatSuggestions: () => request("/chat/suggestions"),
  chat: (target, question, sessionId) =>
    request("/chat", {
      method: "POST",
      body: JSON.stringify({ target, question, session_id: sessionId }),
    }),
};
