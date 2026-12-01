const NODES = ["detect", "rank", "gate", "card"] as const;

export function PipelineStrip(): React.JSX.Element {
  const w = 420;
  const cy = 40;
  const half = 36;
  const cx0 = 20 + half;
  const step = (w - 40 - half * 2) / (NODES.length - 1);
  return (
    <figure style={{ margin: 0 }} data-testid="pipeline-strip">
      <svg viewBox={`0 0 ${w} 84`} role="img" aria-label="Pipeline: detect feeds rank, rank feeds gate, gate feeds card. Gate closed abstains to card." style={{ width: "100%", height: "auto", display: "block" }}>
        {NODES.map((n, i) => {
          const cx = cx0 + i * step;
          return (
            <g key={n}>
              {i < NODES.length - 1 && (
                <line
                  x1={cx + half}
                  y1={cy}
                  x2={cx + step - half}
                  y2={cy}
                  stroke="var(--ink-900)"
                  strokeWidth={2}
                  markerEnd="url(#pipe-arrow)"
                />
              )}
              <rect
                x={cx - half}
                y={cy - 20}
                width={half * 2}
                height={40}
                fill={n === "gate" ? "var(--state-blocked-bg)" : "var(--paper-100)"}
                stroke="var(--ink-900)"
                strokeWidth={2}
              />
              <text x={cx} y={cy + 5} textAnchor="middle" fontSize={13} fill="var(--text-main)" fontFamily="var(--font-data)">
                {n}
              </text>
            </g>
          );
        })}
        <defs>
          <marker id="pipe-arrow" markerWidth={8} markerHeight={8} refX={6} refY={3} orient="auto">
            <path d="M0,0 L6,3 L0,6" fill="none" stroke="var(--ink-900)" strokeWidth={1.5} />
          </marker>
        </defs>
      </svg>
      <figcaption style={{ fontSize: 14, color: "var(--text-muted)" }}>
        Static pipeline: sentinel retrieves, ranker orders, gate abstains-or-serves, card narrates. Gate CLOSED
        routes every multi-node incident to the low-confidence-calibrated abstain card.
      </figcaption>
    </figure>
  );
}
