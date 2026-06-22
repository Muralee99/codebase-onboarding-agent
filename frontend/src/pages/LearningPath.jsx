import { useOnboarding } from "../api/useOnboarding.js";
import { useTarget } from "../components/TargetContext.jsx";
import { Empty, ErrorState, Loading } from "../components/States.jsx";

const COLUMNS = [
  { key: "first_day", label: "First day", icon: "🌅" },
  { key: "first_week", label: "First week", icon: "📅" },
  { key: "first_pr", label: "First PR", icon: "🚀" },
];

export default function LearningPath() {
  const { target } = useTarget();
  const { data, loading, error, refresh } = useOnboarding(target);

  if (!target) return <Empty title="No target selected" />;
  if (loading) return <Loading />;
  if (error) return <ErrorState error={error} onRetry={refresh} />;

  const lp = data?.learning_path || {};

  return (
    <div className="page">
      <header className="page-head">
        <h1>Learning path</h1>
        <p className="muted">A guided ramp-up for {target}, grounded in the graph.</p>
      </header>

      <div className="lanes">
        {COLUMNS.map((col) => (
          <div key={col.key} className="lane card">
            <header className="card-head">
              <span className="card-icon">{col.icon}</span>
              <h3>{col.label}</h3>
            </header>
            <div className="card-body">
              {(lp[col.key] || []).length === 0 ? (
                <p className="muted">No tasks generated.</p>
              ) : (
                <ol className="tasks">
                  {(lp[col.key] || []).map((t, i) => (
                    <li key={i}>
                      <strong>{t.title}</strong>
                      <p className="muted">{t.description}</p>
                      {t.related_files?.length > 0 && (
                        <div className="dep-chips">
                          {t.related_files.map((f) => (
                            <span key={f} className="chip small">{f}</span>
                          ))}
                        </div>
                      )}
                    </li>
                  ))}
                </ol>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
