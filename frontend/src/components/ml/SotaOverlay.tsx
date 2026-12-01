interface SotaPoint {
  label: string;
  value: number | null;
  note: string;
}

// Twin-battery retrieval 0.800 and SWAT segment recall 1.00 are recalls on
// different data; SWAT pointwise F1 0.113 and twin-battery F1 0.725 likewise.
// TEP / microservice lanes carry no citable band in committed sources, so
// they render as labeled NA lanes — never invented numbers.
const POINTS: SotaPoint[] = [
  { label: "twin retrieval", value: 0.8, note: "0.800 @ clean-fire 0.032, n=4200/600" },
  { label: "twin battery F1", value: 0.725, note: "32-fault totals, AC@1 0.8125" },
  { label: "SWAT segment recall", value: 1.0, note: "35/35, median latency 0 s" },
  { label: "SWAT pointwise F1", value: 0.113, note: "P=0.060 R=0.999, clean-fire 1.00" },
  { label: "TEP band", value: null, note: "no citable band in committed sources" },
  { label: "microservice band", value: null, note: "no citable band in committed sources" },
];

const W = 420;
const ROW_H = 48;
const PAD_L = 150;
const PAD_R = 10;
const H = POINTS.length * ROW_H + 40;

export function SotaOverlay(): React.JSX.Element {
  const x = (v: number): number => PAD_L + v * (W - PAD_L - PAD_R);
  return (
    <figure style={{ margin: 0, maxWidth: 760 }} data-testid="sota-overlay">
      <svg
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`Shared-axis overlay. ${POINTS.map((p) => `${p.label}: ${p.value === null ? "not plotted" : String(p.value)} (${p.note})`).join("; ")}.`}
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        {[0, 0.25, 0.5, 0.75, 1].map((t) => (
          <g key={t}>
            <line x1={x(t)} y1={8} x2={x(t)} y2={H - 28} stroke="var(--paper-500)" strokeWidth={1} />
            <text x={x(t)} y={H - 10} textAnchor="middle" fontSize={11} fill="var(--text-muted)" fontFamily="var(--font-data)">
              {t.toFixed(2)}
            </text>
          </g>
        ))}
        {POINTS.map((p, i) => {
          // Two-line rows: value beside the dot, note on its own line at
          // the axis origin — long notes can never run past the frame.
          const cy = 24 + i * ROW_H;
          return (
            <g key={p.label}>
              <text x={PAD_L - 8} y={cy + 4} textAnchor="end" fontSize={11} fill="var(--text-main)" fontFamily="var(--font-data)">
                {p.label}
              </text>
              {p.value === null ? (
                <text x={PAD_L + 4} y={cy + 4} fontSize={11} fill="var(--text-muted)" fontFamily="var(--font-data)">
                  n/a
                </text>
              ) : (
                <g>
                  <circle cx={x(p.value)} cy={cy} r={6} fill="var(--series-sensor)" stroke="var(--ink-900)" strokeWidth={2} />
                  <text x={Math.min(x(p.value) + 10, W - PAD_R - 40)} y={cy + 4} fontSize={11} fill="var(--text-main)" fontFamily="var(--font-data)">
                    {p.value.toFixed(3)}
                  </text>
                </g>
              )}
              <text x={PAD_L} y={cy + 20} fontSize={10} fill="var(--text-muted)" fontFamily="var(--font-data)">
                {p.note}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption style={{ fontSize: 13, color: "var(--text-muted)", marginTop: 4 }}>
        Different data, not a leaderboard: twin-battery and SWAT numbers measure different protocols and must never
        be ranked against each other or against unplotted external bands.
      </figcaption>
    </figure>
  );
}
