// Reports markdown export: frozen card.md shape (mirrors
// scripts/report_incident.py render_card_md in two-arg form: card + packet,
// optional incident envelope for scope/reason/coverage/via overrides).
import type { DiagnosisCardData, DiagnosisPacket } from "../diagnosis/types";

/** Optional incident envelope; every field falls back to packet/card data. */
export interface ReportIncidentMeta {
  readonly incident_id?: string | undefined;
  readonly scope?: string | undefined;
  readonly reason?: string | null | undefined;
  readonly via?: string | undefined;
  readonly coverage?:
    | {
        readonly covered?: boolean | undefined;
        readonly conf?: number | null | undefined;
        readonly tau?: number | null | undefined;
      }
    | undefined;
}

function fmtValue(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (Array.isArray(value)) return value.map((v) => String(v)).join("->");
  if (typeof value === "object") return JSON.stringify(value) ?? "—";
  return String(value);
}

function fmtNum(value: number | null | undefined): string {
  return typeof value === "number" ? String(value) : "—";
}

/** Deterministic operator card markdown (frozen card.md shape). */
export function renderCardMarkdown(
  card: DiagnosisCardData,
  packet: DiagnosisPacket,
  meta?: ReportIncidentMeta | undefined,
): string {
  const id = meta?.incident_id ?? card.packet_id ?? packet.id;
  const lines = [`# Incident ${id}`, ""];
  if (card.verdict === "abstain") {
    const reason = meta?.reason ?? packet.sensor_verdict ?? "abstain";
    const scope = meta?.scope ?? "abstain_low_conf";
    const covered = meta?.coverage?.covered ?? false;
    const conf = meta?.coverage?.conf ?? packet.confidence["top1"] ?? null;
    const tau = meta?.coverage?.tau ?? packet.confidence["tau"] ?? null;
    lines.push(
      "**ABSTAIN** -- collect more evidence",
      "",
      `- reason: \`${reason}\``,
      `- scope: \`${scope}\``,
      `- coverage: covered=${String(covered)} conf=${fmtNum(conf)} tau=${fmtNum(tau)}`,
      `- packet: \`${packet.id}\``,
    );
    for (const p of packet.paths.slice(0, 3)) {
      lines.push(`- path candidate ${p.nodes.join("->")} prob ${String(p.prob)}`);
    }
    lines.push("");
    return lines.join("\n");
  }
  const scope = meta?.scope ?? "decided";
  const via = meta?.via ?? "template";
  lines.push(
    `- root: **${card.root ?? "—"}**`,
    `- severity: ${card.severity ?? "—"} (family ${card.fault_family ?? "—"})`,
    `- confidence: ${fmtNum(card.confidence)} (machine_prob ${fmtNum(card.machine_prob)})`,
    `- scope: \`${scope}\` via ${via}`,
    `- packet: \`${packet.id}\``,
    "",
    "## Claims (each cites packet evidence)",
    "",
  );
  for (const claim of card.claims) {
    lines.push(`- ${claim.text}: ${fmtValue(claim.value)} \`${claim.evidence_id}\``);
  }
  lines.push("", `- action: ${card.action}`, "");
  return lines.join("\n");
}
