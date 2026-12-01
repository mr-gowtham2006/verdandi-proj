import { Link } from "react-router-dom";

interface GuideDrawerProps {
  readonly open: boolean;
  readonly onClose: () => void;
}

const PAGES: ReadonlyArray<{ to: string; name: string; what: string }> = [
  { to: "/live", name: "Live View", what: "The plant as it is: states, telemetry, buffers. Ground truth only — never the system's opinion." },
  { to: "/anomalies", name: "Anomalies", what: "Launch a scenario, then inspect what actually happened this episode against the injected faults." },
  { to: "/detection", name: "Detection", what: "The system's opinion, live: every detection attempt walking fired → candidates → ranked → retraced → gated → card / abstain." },
  { to: "/reports", name: "Reports", what: "One full evidence card per event, exportable as markdown. Proof after the fact." },
  { to: "/metrics", name: "Metrics", what: "Plant ops on top; system performance (wins first, caveats one click away) below." },
  { to: "/ml", name: "ML Models", what: "The seven heads, what each consumes and emits, the SOTA comparison, and the struck ledger." },
];

const STATES: ReadonlyArray<{ name: string; cls: string; meaning: string }> = [
  { name: "RUN", cls: "is-run", meaning: "Producing. Emerald." },
  { name: "STARVED", cls: "is-starved", meaning: "Waiting for parts. Sky." },
  { name: "FULL (blocked)", cls: "is-blocked", meaning: "Output full. Amber." },
  { name: "DOWN / BROKEN", cls: "is-down", meaning: "Failed. Vermillion." },
];

/** How-it-works drawer: what each page is for, how to read states, what abstain means. */
export function GuideDrawer({ open, onClose }: GuideDrawerProps): React.JSX.Element | null {
  if (!open) return null;
  return (
    <aside
      className="vd-drawer"
      data-testid="guide-drawer"
      role="dialog"
      aria-modal="false"
      aria-label="How it works"
    >
      <div className="vd-drawer__header">
        <span className="px-h2">How it works</span>
        <button type="button" className="px-btn" data-testid="guide-close" onClick={onClose} aria-label="Close guide">
          ✕
        </button>
      </div>
      <p className="vd-drawer__lede">
        Two views of one plant. Left rail pages split ground truth from system opinion — compare them, don&apos;t mix them.
      </p>
      <h3 className="vd-drawer__h3">Pages</h3>
      <ul className="vd-drawer__list vd-drawer__list--plain">
        {PAGES.map((p) => (
          <li key={p.to} className="vd-drawer__card">
            <Link to={p.to} className="vd-drawer__title" onClick={onClose}>
              {p.name}
            </Link>
            <p className="vd-drawer__desc">{p.what}</p>
          </li>
        ))}
      </ul>
      <h3 className="vd-drawer__h3">Reading states</h3>
      <ul className="vd-drawer__list vd-drawer__list--plain">
        {STATES.map((s) => (
          <li key={s.name} className="vd-drawer__card vd-drawer__stat">
            <span className={`vd-state-indicator ${s.cls}`} aria-hidden="true" />
            <span>
              <strong>{s.name}</strong> — {s.meaning}
            </span>
          </li>
        ))}
      </ul>
      <h3 className="vd-drawer__h3">What “abstain” means</h3>
      <p className="vd-drawer__desc">
        The gate refuses to guess when confidence is below tau (currently closed: it abstains on
        everything until the meta-gate re-scope lands). An abstain card names its reason —
        silent-clean, low-recall, single-node, or low-confidence — instead of inventing a root.
      </p>
    </aside>
  );
}
