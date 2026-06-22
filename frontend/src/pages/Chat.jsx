import ChatPanel from "../components/ChatPanel.jsx";
import { useTarget } from "../components/TargetContext.jsx";
import { Empty } from "../components/States.jsx";

export default function Chat() {
  const { target } = useTarget();

  if (!target)
    return (
      <Empty
        title="No target selected"
        hint="Pick a GitLab group or project from the landing page first."
      />
    );

  return (
    <div className="page chat-page">
      <header className="page-head">
        <h1>Ask the codebase</h1>
        <p className="muted">
          Orbit-grounded Q&A · the agent refuses when graph context is missing.
        </p>
      </header>
      <div className="card chat-card">
        <ChatPanel target={target} />
      </div>
    </div>
  );
}
