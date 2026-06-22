import { useMemo } from "react";
import ReactFlow, { Background, Controls, MarkerType } from "reactflow";
import "reactflow/dist/style.css";
import { useOnboarding } from "../api/useOnboarding.js";
import { useTarget } from "../components/TargetContext.jsx";
import DependencyExplorer from "../components/DependencyExplorer.jsx";
import { Empty, ErrorState, Loading } from "../components/States.jsx";

// Lay modules out on a circle and draw DEPENDS_ON edges.
function buildGraph(modules) {
  const radius = 200;
  const cx = 260;
  const cy = 200;
  const nodes = modules.map((m, i) => {
    const angle = (i / modules.length) * Math.PI * 2;
    return {
      id: m.id,
      position: { x: cx + radius * Math.cos(angle), y: cy + radius * Math.sin(angle) },
      data: { label: m.name },
      style: {
        background: "var(--node-bg)",
        color: "var(--text)",
        border: "1px solid var(--accent)",
        borderRadius: 10,
        padding: 8,
        fontSize: 13,
        fontWeight: 600,
      },
    };
  });
  const edges = modules.flatMap((m) =>
    (m.depends_on || []).map((d) => ({
      id: `${m.id}-${d}`,
      source: m.id,
      target: d,
      animated: true,
      markerEnd: { type: MarkerType.ArrowClosed },
      style: { stroke: "var(--accent)" },
    }))
  );
  return { nodes, edges };
}

export default function RepoMap() {
  const { target } = useTarget();
  const { data, loading, error, refresh } = useOnboarding(target);

  const graph = useMemo(
    () => buildGraph(data?.modules || []),
    [data]
  );

  if (!target) return <Empty title="No target selected" />;
  if (loading) return <Loading />;
  if (error) return <ErrorState error={error} onRetry={refresh} />;

  return (
    <div className="page">
      <header className="page-head">
        <h1>Repository map</h1>
        <p className="muted">Modules, dependencies, and important files for {target}</p>
      </header>

      <div className="map-grid">
        <div className="flow-wrap card">
          {graph.nodes.length > 0 ? (
            <ReactFlow
              nodes={graph.nodes}
              edges={graph.edges}
              fitView
              proOptions={{ hideAttribution: true }}
            >
              <Background />
              <Controls />
            </ReactFlow>
          ) : (
            <Empty title="No modules to map" />
          )}
        </div>

        <div className="card">
          <header className="card-head">
            <span className="card-icon">◈</span>
            <h3>Dependency explorer</h3>
          </header>
          <div className="card-body">
            <DependencyExplorer modules={data?.modules || []} />
          </div>
        </div>
      </div>

      <div className="card">
        <header className="card-head">
          <span className="card-icon">📄</span>
          <h3>Important files</h3>
        </header>
        <div className="card-body">
          <ul className="key-files">
            {(data?.key_files || []).map((f) => (
              <li key={f.path}>
                <a href={f.url || "#"} target="_blank" rel="noreferrer">{f.path}</a>
                <span className="muted"> — {f.role}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
