import { useLocation, useNavigate } from "react-router-dom";
import { Icon, type IconName } from "../common/icons";
import "./shell.css";

interface NavItem {
  readonly id: string;
  readonly label: string;
  readonly icon: IconName;
  readonly path: string;
}

const NAV_ITEMS: readonly NavItem[] = [
  { id: "live", label: "Live View", icon: "live", path: "/live" },
  { id: "anomalies", label: "Anomalies", icon: "anomalies", path: "/anomalies" },
  { id: "detection", label: "Detection", icon: "detection", path: "/detection" },
  { id: "reports", label: "Reports", icon: "reports", path: "/reports" },
  { id: "metrics", label: "Metrics", icon: "metrics", path: "/metrics" },
  { id: "ml", label: "ML Models", icon: "ml", path: "/ml" },
];

export function LeftRail(): React.JSX.Element {
  const location = useLocation();
  const navigate = useNavigate();

  return (
    <nav
      aria-label="primary navigation"
      className="vd-left-rail"
      data-testid="left-rail"
    >
      <div className="vd-rail-logo">
        <span className="vd-rail-logo-glyph">V</span>
      </div>
      <ul className="vd-rail-list">
        {NAV_ITEMS.map((item) => {
          const isActive =
            location.pathname === item.path ||
            (item.path === "/live" && location.pathname === "/sim");

          return (
            <li key={item.id} className="vd-rail-item">
              <button
                type="button"
                className={`vd-rail-btn ${isActive ? "is-active" : ""}`}
                data-testid={`nav-${item.id}`}
                aria-current={isActive ? "page" : undefined}
                onClick={() => {
                  // Preserve search parameters across page transitions
                  navigate(`${item.path}${location.search}`);
                }}
                title={item.label}
              >
                {isActive && <span className="vd-rail-accent-bar" />}
                <span className="vd-rail-icon" aria-hidden="true">
                  <Icon name={item.icon} size={16} />
                </span>
                <span className="vd-rail-label">{item.label}</span>
              </button>
            </li>
          );
        })}
      </ul>
      <div className="vd-rail-footer">
        <span className="vd-rail-version">v2.0</span>
      </div>
    </nav>
  );
}
