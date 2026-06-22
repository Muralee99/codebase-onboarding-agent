// Reusable loading / empty / error states.

export function Loading({ label = "Querying the Orbit graph…" }) {
  return (
    <div className="state">
      <div className="spinner" />
      <p>{label}</p>
    </div>
  );
}

export function Empty({ title = "Nothing here yet", hint }) {
  return (
    <div className="state">
      <div className="state-icon">◎</div>
      <h3>{title}</h3>
      {hint && <p className="muted">{hint}</p>}
    </div>
  );
}

const ERROR_HINTS = {
  orbit_not_enabled:
    "Orbit must be enabled on the top-level group/project. Check Settings.",
  forbidden:
    "Your GitLab role lacks Orbit access for this group/project. Check Settings.",
  empty:
    "Orbit returned no graph data — it may not have indexed this target yet.",
  unreachable: "The Orbit API could not be reached. Verify the URL and token.",
};

export function ErrorState({ error, onRetry }) {
  const code = error?.code;
  return (
    <div className="state error">
      <div className="state-icon">⚠</div>
      <h3>Something went wrong</h3>
      <p>{error?.message || "Unexpected error."}</p>
      {code && ERROR_HINTS[code] && <p className="muted">{ERROR_HINTS[code]}</p>}
      {onRetry && (
        <button className="btn" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}
