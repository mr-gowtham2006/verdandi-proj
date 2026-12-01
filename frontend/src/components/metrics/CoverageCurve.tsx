import systemMetrics from "../../data/system-metrics.json";

export interface CurvePoint {
  coverage: number;
  risk: number;
}

export interface CurveMarker {
  key: string;
  coverage: number;
  risk: number;
  label: string;
  detail: string;
  struck?: boolean;
  /** Label below the point (default above) — separates crowded neighbors. */
  below?: boolean;
}

const W = 420;
const H = 260;
const PAD_L = 44;
const PAD_R = 8;
const PAD_T = 12;
const PAD_B = 30;
const RISK_MAX = 0.5;

const x = (cov: number): number => PAD_L + cov * (W - PAD_L - PAD_R);
const y = (risk: number): number => PAD_T + (1 - risk / RISK_MAX) * (H - PAD_T - PAD_B);

const MARKERS: CurveMarker[] = [
  {
    key: "pooled",
    coverage: 0.578,
    risk: 0.294,
    label: "ranker pooled 0.578@0.294",
    detail: "n=2100 tau=0.187",
  },
  {
    key: "votable",
    coverage: 0.893,
    risk: 0.284,
    label: "ranker votable 0.893@0.284",
    detail: "n=1337 tau=0.187",
    below: true,
  },
  {
    key: "meta",
    coverage: 0.111,
    risk: 0.257,
    label: "meta-gate 0.111@acc 0.743",
    detail: "n=665 k=74 lowCI 0.633",
  },
  {
    key: "selective",
    coverage: 0.02,
    risk: 0.375,
    label: "selective 0.020@0.625 SUPERSEDED",
    detail: "n=400 (8 covered) CI 0.31-0.86",
    struck: true,
  },
];

export function CoverageCurve(): React.JSX.Element {
  const curve = systemMetrics.curve as CurvePoint[];
  const budget = systemMetrics.budgetLine.risk as number;
  const poly = curve.map((p) => `${x(p.coverage).toFixed(1)},${y(p.risk).toFixed(1)}`).join(" ");

  return (
    <figure style={{ margin: 0, maxWidth: 760 }} data-testid="coverage-curve">
      <svg
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`Risk-coverage curve. Budget risk ${budget}. Operating points: ${MARKERS.map((m) => `${m.label} (${m.detail})`).join("; ")}.`}
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        {/* axes */}
        <line x1={PAD_L} y1={PAD_T} x2={PAD_L} y2={H - PAD_B} stroke="var(--ink-900)" strokeWidth={2} />
        <line x1={PAD_L} y1={H - PAD_B} x2={W - PAD_R} y2={H - PAD_B} stroke="var(--ink-900)" strokeWidth={2} />
        <text x={W - PAD_R} y={H - 8} textAnchor="end" fontSize={11} fill="var(--text-muted)" fontFamily="var(--font-data)">
          coverage
        </text>
        <text x={8} y={PAD_T + 8} fontSize={11} fill="var(--text-muted)" fontFamily="var(--font-data)">
          risk
        </text>
        {/* budget line at risk 0.30 */}
        <line
          x1={PAD_L}
          y1={y(budget)}
          x2={W - PAD_R}
          y2={y(budget)}
          stroke="var(--state-blocked)"
          strokeWidth={2}
          strokeDasharray="6 4"
        />
        <text x={W - PAD_R} y={y(budget) - 5} textAnchor="end" fontSize={14} fill="var(--state-blocked-ink)" fontFamily="var(--font-data)">
          budget 0.30
        </text>
        {/* measured risk-coverage polyline */}
        <polyline points={poly} fill="none" stroke="var(--series-sensor)" strokeWidth={3} strokeLinejoin="round" />
        {/* operating-point markers with text labels */}
        {MARKERS.map((m) => {
          // Labels are small units in a 420-wide viewBox: clamp them inside
          // the frame and stagger crowded rows (measured ~7u/char at 10px).
          // pooled sits above its point to clear selective's detail line;
          // votable drops further below to clear pooled's detail line.
          const cx = Math.min(Math.max(x(m.coverage), 120), 300);
          const cy = y(m.risk);
          const labelY = m.key === "pooled" ? cy - 32 : m.below === true ? cy + 36 : cy - 14;
          const detailY = m.key === "pooled" ? cy + 26 : m.below === true ? cy + 50 : cy + 20;
          return (
            <g key={m.label}>
              <circle
                cx={x(m.coverage)}
                cy={cy}
                r={6}
                fill={m.struck ? "var(--paper-100)" : "var(--state-run)"}
                stroke={m.struck ? "var(--state-down)" : "var(--ink-900)"}
                strokeWidth={2}
                strokeDasharray={m.struck ? "3 2" : undefined}
              />
              <text x={cx} y={labelY} textAnchor="middle" fontSize={10} fill="var(--text-main)" fontFamily="var(--font-data)">
                {m.label}
              </text>
              <text x={cx} y={detailY} textAnchor="middle" fontSize={9} fill="var(--text-muted)" fontFamily="var(--font-data)">
                {m.detail}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption style={{ fontSize: 14, color: "var(--text-muted)", marginTop: 4 }}>
        Measured risk-coverage (teacher windows, n=96000, T=2.58). Budget line at risk 0.30. Markers are text-labeled;
        nothing is color-only.
      </figcaption>
    </figure>
  );
}
