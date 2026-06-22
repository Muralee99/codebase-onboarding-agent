import { useNavigate } from "react-router-dom";
import { useOnboarding } from "../api/useOnboarding.js";
import { useTarget } from "../components/TargetContext.jsx";
import SummaryCard from "../components/SummaryCard.jsx";
import { Empty, ErrorState, Loading } from "../components/States.jsx";

export default function Dashboard() {
  const { target } = useTarget();
  const navigate = useNavigate();
  const { data, loading, error, refresh } = useOnboarding(target);

  if (!target)
    return (
      <Empty
        title="No target selected"
        hint="Go to the landing page and enter a GitLab group or project."
      />
    );
  if (loading) return <Loading label={`Building onboarding for ${target}…`} />;
  if (error) return <ErrorState error={error} onRetry={refresh} />;
  if (!data) return <Empty />;

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <h1>{target}</h1>
          <p className="muted">
            {data.generated_by === "llm" ? "LLM-generated" : "Template-generated"} ·
            grounded in Orbit{data.from_cache ? " · cached" : ""}
          </p>
        </div>
        <div className="head-actions">
          <button className="btn ghost" onClick={refresh}>
            ↻ Refresh
          </button>
          <button className="btn" onClick={() => navigate("/chat")}>
            Ask the codebase →
          </button>
        </div>
      </header>

      <div className="grid">
        <SummaryCard title="Architecture overview" icon="🏛" accent>
          <p>{data.architecture_overview}</p>
        </SummaryCard>

        <SummaryCard title="Key files" icon="📄">
          <ul className="key-files">
            {data.key_files.map((f) => (
              <li key={f.path}>
                <a href={f.url || "#"} target="_blank" rel="noreferrer">
                  {f.path}
                </a>
                <span className="muted"> — {f.role}</span>
                <small className="why">{f.why_it_matters}</small>
              </li>
            ))}
          </ul>
        </SummaryCard>

        <SummaryCard title="Setup & local run" icon="⚡">
          <ol className="setup">
            {data.setup_steps.map((s) => (
              <li key={s.order}>
                <strong>{s.title}</strong>
                {s.command && <code>{s.command}</code>}
                {s.detail && <p className="muted">{s.detail}</p>}
              </li>
            ))}
          </ol>
        </SummaryCard>

        <SummaryCard title="Ownership" icon="👥">
          <table className="owners">
            <tbody>
              {data.ownership.map((o) => (
                <tr key={o.area}>
                  <td><strong>{o.area}</strong></td>
                  <td>{o.owner}</td>
                  <td className="muted">{o.contact}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </SummaryCard>

        <SummaryCard title="Non-obvious risks" icon="⚠">
          {data.risks.length === 0 ? (
            <p className="muted">No risks flagged in the indexed graph.</p>
          ) : (
            <ul className="risks">
              {data.risks.map((r, i) => (
                <li key={i} className={`risk sev-${r.severity}`}>
                  <span className="sev-badge">{r.severity}</span>
                  <div>
                    <strong>{r.title}</strong>
                    <p className="muted">{r.detail}</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </SummaryCard>

        <SummaryCard title="Sources / citations" icon="🔗">
          <div className="cite-list">
            {data.citations.slice(0, 12).map((c, i) => (
              <a key={i} href={c.url || "#"} target="_blank" rel="noreferrer" className={`cite cite-${c.type}`}>
                {c.label}
              </a>
            ))}
          </div>
        </SummaryCard>
      </div>
    </div>
  );
}
