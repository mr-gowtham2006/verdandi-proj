export type ModelStatus = "SHIP" | "STRUCK" | "CLOSED" | "SCOPED" | "PHRASING-ONLY";

const STATUS_COLOR: Record<ModelStatus, string> = {
  SHIP: "var(--state-run-bg)",
  STRUCK: "var(--state-down-bg)",
  CLOSED: "var(--paper-300)",
  SCOPED: "var(--state-blocked-bg)",
  "PHRASING-ONLY": "var(--state-starved-bg)",
};

const STATUS_INK: Record<ModelStatus, string> = {
  SHIP: "var(--state-run-ink)",
  STRUCK: "var(--state-down-ink)",
  CLOSED: "var(--text-muted)",
  SCOPED: "var(--state-blocked-ink)",
  "PHRASING-ONLY": "var(--state-starved-ink)",
};

export interface ModelCardProps {
  name: string;
  status: ModelStatus;
  numbers: string;
  consumes: string;
  emits: string;
  verdict: string;
  struckAnchor?: boolean;
}

export function ModelCard({ name, status, numbers, consumes, emits, verdict, struckAnchor }: ModelCardProps): React.JSX.Element {
  return (
    <article
      data-testid={`model-card-${status}`}
      data-model={name}
      aria-label={`${name}: status ${status}`}
      style={{
        background: "var(--paper-100)",
        border: "2px solid var(--ink-900)",
        boxShadow: "var(--shadow-card)",
        padding: 12,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 8, flexWrap: "wrap" }}>
        <h4 style={{ margin: 0, fontSize: 17, fontWeight: "bold" }}>{name}</h4>
        <span
          style={{
            background: STATUS_COLOR[status],
            color: STATUS_INK[status],
            border: "2px solid var(--ink-900)",
            padding: "2px 8px",
            fontSize: 15,
            fontWeight: "bold",
          }}
        >
          {status}
        </span>
      </div>
      <p style={{ fontSize: 17, margin: "8px 0 4px 0" }}>{numbers}</p>
      <p style={{ fontSize: 15, margin: "0 0 4px 0", color: "var(--text-muted)" }}>
        consumes {consumes} → emits {emits}
      </p>
      <p style={{ fontSize: 16, margin: "0 0 4px 0" }}>{verdict}</p>
      {struckAnchor === true && (
        <a href="#struck-ledger" style={{ fontSize: 15, color: "var(--fault-natural-ink)" }}>
          struck ledger ↓
        </a>
      )}
    </article>
  );
}
