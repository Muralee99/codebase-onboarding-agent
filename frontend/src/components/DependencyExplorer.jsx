import { useState } from "react";

// Expandable dependency explorer (list/tree). The graph view lives in RepoMap.
export default function DependencyExplorer({ modules = [] }) {
  const [open, setOpen] = useState(() => new Set());

  const toggle = (id) =>
    setOpen((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });

  if (modules.length === 0) {
    return <p className="muted">No module dependencies indexed for this target.</p>;
  }

  return (
    <ul className="dep-tree">
      {modules.map((m) => {
        const expanded = open.has(m.id);
        return (
          <li key={m.id}>
            <button className="dep-row" onClick={() => toggle(m.id)}>
              <span className={`caret ${expanded ? "open" : ""}`}>▸</span>
              <strong>{m.name}</strong>
              <span className="muted dep-count">
                {m.depends_on.length} deps
              </span>
            </button>
            {expanded && (
              <div className="dep-detail">
                <p className="muted">{m.description}</p>
                {m.depends_on.length > 0 ? (
                  <div className="dep-chips">
                    {m.depends_on.map((d) => (
                      <span key={d} className="chip small">
                        {d}
                      </span>
                    ))}
                  </div>
                ) : (
                  <span className="muted">No outgoing dependencies (leaf module).</span>
                )}
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}
