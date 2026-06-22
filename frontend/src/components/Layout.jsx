import { NavLink, useNavigate } from "react-router-dom";
import { useTheme } from "../context/ThemeContext.jsx";
import { useTarget } from "./TargetContext.jsx";

const NAV = [
  { to: "/dashboard", label: "Dashboard", icon: "▤" },
  { to: "/map", label: "Repo Map", icon: "◈" },
  { to: "/learning", label: "Learning Path", icon: "✦" },
  { to: "/chat", label: "Ask Codebase", icon: "❝" },
  { to: "/settings", label: "Settings", icon: "⚙" },
];

export default function Layout({ children }) {
  const { theme, toggle } = useTheme();
  const { target } = useTarget();
  const navigate = useNavigate();

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand" onClick={() => navigate("/")}>
          <span className="brand-mark">◐</span>
          <div>
            <strong>Onboarding Agent</strong>
            <small>Orbit-grounded</small>
          </div>
        </div>

        {target && <div className="target-pill" title="Active target">{target}</div>}

        <nav>
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} className="nav-link">
              <span className="nav-icon">{n.icon}</span>
              {n.label}
            </NavLink>
          ))}
        </nav>

        <button className="theme-toggle" onClick={toggle}>
          {theme === "dark" ? "☀ Light" : "☾ Dark"}
        </button>
      </aside>

      <main className="content">{children}</main>
    </div>
  );
}
