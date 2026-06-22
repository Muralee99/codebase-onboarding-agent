export default function SummaryCard({ title, icon, children, accent }) {
  return (
    <section className={`card ${accent ? "card-accent" : ""}`}>
      <header className="card-head">
        {icon && <span className="card-icon">{icon}</span>}
        <h3>{title}</h3>
      </header>
      <div className="card-body">{children}</div>
    </section>
  );
}
