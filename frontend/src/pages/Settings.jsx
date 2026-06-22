import { useEffect, useState } from "react";
import { api } from "../api/client.js";
import { useTarget } from "../components/TargetContext.jsx";
import { Loading } from "../components/States.jsx";

export default function Settings() {
  const { target, setTarget } = useTarget();
  const [settings, setSettings] = useState(null);
  const [health, setHealth] = useState(null);
  const [form, setForm] = useState({ gitlab_token: "", orbit_api_url: "", default_target: "" });
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState("");

  const refresh = () => {
    Promise.all([api.getSettings(), api.health()]).then(([s, h]) => {
      setSettings(s);
      setHealth(h);
      setForm((f) => ({
        ...f,
        orbit_api_url: s.orbit_api_url || "",
        default_target: s.default_target || target || "",
      }));
    });
  };

  useEffect(refresh, []);

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg("");
    try {
      const payload = { ...form };
      if (!payload.gitlab_token) delete payload.gitlab_token; // don't overwrite with blank
      await api.updateSettings(payload);
      if (form.default_target) setTarget(form.default_target);
      setSavedMsg("Saved. Orbit client updated.");
      refresh();
    } catch (e) {
      setSavedMsg(`Error: ${e.message}`);
    } finally {
      setSaving(false);
    }
  };

  if (!settings || !health) return <Loading label="Loading settings…" />;

  return (
    <div className="page">
      <header className="page-head">
        <h1>Settings</h1>
        <p className="muted">GitLab token, Orbit endpoint, target, and indexing status.</p>
      </header>

      <div className="grid two">
        <section className="card">
          <header className="card-head"><span className="card-icon">⚙</span><h3>Connection</h3></header>
          <form className="card-body form" onSubmit={save}>
            <label>
              GitLab Orbit API URL
              <input
                placeholder="https://gitlab.example.com/api/v4/orbit (blank = mock)"
                value={form.orbit_api_url}
                onChange={(e) => setForm({ ...form, orbit_api_url: e.target.value })}
              />
            </label>
            <label>
              GitLab token (PAT with Orbit access)
              <input
                type="password"
                placeholder={settings.token_configured ? "•••••• (configured)" : "glpat-…"}
                value={form.gitlab_token}
                onChange={(e) => setForm({ ...form, gitlab_token: e.target.value })}
              />
            </label>
            <label>
              Default group / project
              <input
                placeholder="my-org/payments"
                value={form.default_target}
                onChange={(e) => setForm({ ...form, default_target: e.target.value })}
              />
            </label>
            <button className="btn primary" disabled={saving}>
              {saving ? "Saving…" : "Save settings"}
            </button>
            {savedMsg && <p className="muted">{savedMsg}</p>}
          </form>
        </section>

        <section className="card">
          <header className="card-head"><span className="card-icon">◉</span><h3>Status</h3></header>
          <div className="card-body status-list">
            <Row label="Backend" value={health.status} ok={health.status === "ok"} />
            <Row label="MongoDB" value={health.mongo_connected ? "connected" : "down"} ok={health.mongo_connected} />
            <Row label="Orbit reachable" value={health.orbit_reachable ? "yes" : "no"} ok={health.orbit_reachable} />
            <Row label="Mode" value={health.mock_mode ? "mock" : "live"} ok={!health.mock_mode} warn={health.mock_mode} />
            <Row label="Indexing" value={settings.indexing_status} ok={settings.indexing_status === "indexed"} />
            <Row label="Last index cycle" value={health.last_index_cycle ? new Date(health.last_index_cycle).toLocaleString() : "—"} />
            {health.mock_mode && (
              <p className="muted note">
                Running in mock mode — realistic sample graph data is served so you can
                demo without a GitLab token. Add a token above to switch to live Orbit.
              </p>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}

function Row({ label, value, ok, warn }) {
  const cls = ok ? "ok" : warn ? "warn" : value === "—" ? "" : "bad";
  return (
    <div className="status-row">
      <span>{label}</span>
      <span className={`status-val ${cls}`}>{value}</span>
    </div>
  );
}
