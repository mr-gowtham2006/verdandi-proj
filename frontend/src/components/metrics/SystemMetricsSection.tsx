import systemMetrics from "../../data/system-metrics.json";
import { CoverageCurve } from "./CoverageCurve";

interface MetricEntry {
  label: string;
  value: string | number;
  n: string | number;
  seed: string | number;
  source: string;
  status: string;
  delta?: string | number;
  bar?: string;
  cleanFire?: string | number;
  coverage?: string | number;
  kCovered?: string | number;
  lowCI95?: string | number;
  tau?: string | number;
  latencyMedian?: string;
  f1Pointwise?: string | number;
  wilsonCI95?: string;
  covered?: string;
  composedTruePooledCoverage?: string | number;
}

function find(label: string): MetricEntry {
  const m = (systemMetrics.metrics as MetricEntry[]).find((e) => e.label === label);
  if (!m) throw new Error(`system-metrics.json missing entry: ${label}`);
  return m;
}

const card: React.CSSProperties = {
  background: "var(--paper-100)",
  border: "2px solid var(--ink-900)",
  padding: 8,
  boxShadow: "var(--shadow-card)",
};

const micro: React.CSSProperties = {
  fontSize: 12,
  fontWeight: "bold",
  color: "var(--text-muted)",
  fontFamily: "var(--font-mono, 'VT323', monospace)",
  letterSpacing: "0.5px",
};

const readout: React.CSSProperties = {
  fontFamily: "var(--font-mono, 'VT323', monospace)",
  fontSize: 22,
  marginTop: 2,
  fontWeight: "bold",
};

export function SystemMetricsSection(): React.JSX.Element {
  const retrieval = find("frozen sentinel retrieval");
  const ranker = find("stage-2 LambdaRank votable-only top-1 (RERUN 2026-11-25 seed=0)");
  const meta = find("meta-gate scoped point (selective accuracy)");
  const swat = find("SWAT-2015 frozen detector head, segment hit");
  const rows = systemMetrics.metrics as MetricEntry[];

  return (
    <section
      className="sim-box"
      data-testid="system-metrics"
      aria-label="System ML metrics (bundled, offline)"
      style={{ background: "var(--paper-100)", border: "2px solid var(--ink-900)", padding: 10, boxShadow: "var(--shadow-card)" }}
    >
      <h3 style={{ margin: 0, fontSize: 15, fontWeight: "bold", textTransform: "uppercase", letterSpacing: "0.5px" }}>
        System ML Metrics (bundled offline snapshot)
      </h3>
      <p style={{ margin: "4px 0 8px 0", fontSize: 14, color: "var(--text-muted)" }}>
        Hand-recorded from committed sources only — never recomputed live. Wins first; every caveat one click away.
      </p>

      {/* headline KPIs */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))", gap: 8 }}>
        <div style={card}>
          <div style={micro}>SENTINEL RETRIEVAL</div>
          <div style={{ ...readout, color: "var(--state-run-ink)" }}>
            {String(retrieval.value)} <span style={{ fontSize: 14 }}>@ clean-fire {String(retrieval.cleanFire)}</span>
          </div>
          <div style={{ fontSize: 13, color: "var(--text-muted)" }}>
            {String(retrieval.delta)} · n={String(retrieval.n)} · {String(retrieval.status)}
          </div>
        </div>
        <div style={card}>
          <div style={micro}>META-GATE SCOPED POINT</div>
          <div style={{ ...readout, color: "var(--state-run-ink)" }}>
            {String(meta.coverage)} <span style={{ fontSize: 14 }}>@ acc {String(meta.value)}</span>
          </div>
          <div style={{ fontSize: 13, color: "var(--text-muted)" }}>
            n={String(meta.n)} k={String(meta.kCovered)} lowCI {String(meta.lowCI95)} · {String(meta.status)}
          </div>
        </div>
        <div style={card}>
          <div style={micro}>SWAT-2015 SEGMENT RECALL</div>
          <div style={{ ...readout, color: "var(--state-run-ink)" }}>
            {String(swat.value)} <span style={{ fontSize: 14 }}>segments hit</span>
          </div>
          <div style={{ fontSize: 13, color: "var(--text-muted)" }}>
            median latency {String(swat.latencyMedian)} · pointwise F1 {String(swat.f1Pointwise)} · clean-fire {String(swat.cleanFire)}
          </div>
        </div>
        <div style={card}>
          <div style={micro}>RANKER VS BAR</div>
          <div style={{ ...readout, color: "var(--state-down-ink)" }}>
            {String(ranker.value)} <span style={{ fontSize: 14 }}>vs bar 0.70</span>
          </div>
          <div style={{ fontSize: 13, color: "var(--text-muted)" }}>
            {String(ranker.delta)} · n={String(ranker.n)} seed={String(ranker.seed)} · {String(ranker.status)}
          </div>
        </div>
      </div>

      {/* shared risk-coverage curve */}
      <div style={{ marginTop: 12 }}>
        <CoverageCurve />
      </div>

      {/* lineage table */}
      <div style={{ marginTop: 12, overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }} data-testid="lineage-table">
          <caption style={{ textAlign: "left", fontWeight: "bold", paddingBottom: 6, textTransform: "uppercase", fontSize: 12, letterSpacing: "0.5px" }}>
            Lineage — metric × value × n × seed × source
          </caption>
          <thead>
            <tr style={{ background: "var(--paper-300)" }}>
              {["Metric", "Value", "n", "Seed", "Source"].map((h) => (
                <th key={h} style={{ border: "2px solid var(--ink-900)", padding: "4px 6px", textAlign: "left", fontSize: 12 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              // Struck / superseded / closed rows read as history: dimmed so
              // wins keep first-glance weight.
              const retired = /struck|superseded|closed/i.test(String(r.status));
              return (
                <tr key={String(r.label)} style={retired ? { opacity: 0.62 } : undefined}>
                  <td style={{ border: "1px solid var(--ink-900)", padding: "4px 6px" }}>
                    {String(r.label)} — {String(r.status)}
                  </td>
                  <td style={{ border: "1px solid var(--ink-900)", padding: "4px 6px" }}>{String(r.value)}</td>
                  <td style={{ border: "1px solid var(--ink-900)", padding: "4px 6px" }}>{String(r.n)}</td>
                  <td style={{ border: "1px solid var(--ink-900)", padding: "4px 6px" }}>{String(r.seed)}</td>
                  <td style={{ border: "1px solid var(--ink-900)", padding: "4px 6px" }}>{String(r.source)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* caveats, one click away */}
      <details style={{ marginTop: 12 }}>
        <summary style={{ cursor: "pointer", fontWeight: "bold", fontSize: 16 }}>
          Caveats: SUPERSEDED operating point + CLOSED gate (click to expand)
        </summary>
        <div style={{ fontSize: 16, marginTop: 8 }}>
          <p style={{ margin: "0 0 8px 0" }}>
            Selective 0.020@0.625 (n=8 covered of 400, Wilson CI 0.31-0.86) ran under the WITHDRAWN teacher tau=0.739.
            True pooled coverage composes to 0.016 = 0.800 retrieval × 0.020 gate. Do not serve any of 0.020 / 0.016 /
            0.625: the served Platt gate is CLOSED (tau=+inf, coverage 0.0, verdict RE-PICK-or-RE-SCOPE) pending
            re-scope via the meta-gate (scoped 0.111 @ acc 0.743).
          </p>
          <p style={{ margin: 0 }}>
            SWAT recall transfers up, operating point transfers down (F1 0.11 vs 0.725, clean-fire 1.00 vs 0.032):
            cyclostationary 1 Hz signals defeat the frozen q99/Tukey fence. SOTA comparison is on recall/latency only.
          </p>
        </div>
      </details>
    </section>
  );
}
