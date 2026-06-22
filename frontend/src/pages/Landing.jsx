import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client.js";
import { useTarget } from "../components/TargetContext.jsx";
import { useTheme } from "../context/ThemeContext.jsx";

export default function Landing() {
  const [value, setValue] = useState("");
  const [health, setHealth] = useState(null);
  const { setTarget } = useTarget();
  const { theme, toggle } = useTheme();
  const navigate = useNavigate();

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth({ status: "down" }));
  }, []);

  const start = (e) => {
    e.preventDefault();
    const t = value.trim();
    if (!t) return;
    setTarget(t);
    navigate("/dashboard");
  };

  return (
    <div className="landing">
      <button className="theme-toggle floating" onClick={toggle}>
        {theme === "dark" ? "☀" : "☾"}
      </button>

      <div className="hero">
        <span className="brand-mark big">◐</span>
        <h1>Codebase Onboarding Agent</h1>
        <p className="lede">
          Understand an unfamiliar GitLab repository in <strong>minutes</strong>.
          Grounded in GitLab <strong>Orbit</strong>'s Knowledge Graph — architecture,
          key files, ownership, setup, risks, and an ask-the-codebase chat.
        </p>

        <form className="landing-form" onSubmit={start}>
          <input
            autoFocus
            placeholder="Enter a GitLab group or project, e.g. my-org/payments"
            value={value}
            onChange={(e) => setValue(e.target.value)}
          />
          <button className="btn primary" type="submit">
            Generate onboarding →
          </button>
        </form>

        <div className="examples">
          Try:&nbsp;
          {["my-org/payments", "my-org/web-platform"].map((ex) => (
            <button key={ex} className="chip" onClick={() => setValue(ex)}>
              {ex}
            </button>
          ))}
        </div>

        {health && (
          <div className={`health-banner ${health.status}`}>
            <span className="dot" /> Backend: {health.status}
            {health.mock_mode && " · Orbit mock mode (no GitLab token needed)"}
            {health.last_index_cycle &&
              ` · last index ${new Date(health.last_index_cycle).toLocaleString()}`}
          </div>
        )}
      </div>

      <footer className="landing-footer">
        Built for the GitLab Transcend Hackathon · Orbit-grounded retrieval
      </footer>
    </div>
  );
}
