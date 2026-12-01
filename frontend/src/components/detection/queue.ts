// Detection queue synthesis: bridge diagnosis response -> queue attempts +
// pipeline stage states. Pure, never throws: malformed bodies yield null and
// the page renders the bridge-unreachable state instead of blank.
import {
  buildCardView,
  buildDossierView,
  parseDiagnosisDecision,
  parseDiagnosisPacket,
} from "../diagnosis/parse";
import type {
  DiagnosisCardData,
  DiagnosisDecision,
  DiagnosisDossier,
  DiagnosisPacket,
} from "../diagnosis/types";

export type AttemptVerdict = "decided" | "abstained";

export interface QueueAttempt {
  readonly id: string;
  readonly machine: string | null;
  readonly family: string | null;
  readonly severity: string | null;
  readonly verdict: AttemptVerdict;
  /** Served abstain code (report.abstain), null for decided rows. */
  readonly abstainReason: string | null;
  /** Per-row confidence readout: best path prob through the machine. */
  readonly confidence: number | null;
  readonly tau: number | null;
}

export type StageKey =
  | "fired"
  | "candidates"
  | "ranked"
  | "retraced"
  | "gated"
  | "terminal";

export type StageState = "done" | "current" | "pending" | "skipped";

export interface PipelineStage {
  readonly key: StageKey;
  readonly label: string;
  readonly state: StageState;
  /** Terminal node kind: decided card vs abstain branch. */
  readonly terminalKind: "card" | "abstain" | null;
}

export interface DiagnosisSnapshot {
  readonly episodeId: string;
  readonly trigger: number | null;
  readonly packet: DiagnosisPacket | null;
  readonly decision: DiagnosisDecision;
  readonly attempts: readonly QueueAttempt[];
  readonly stages: readonly PipelineStage[];
  readonly abstained: boolean;
  readonly abstainReason: string | null;
  readonly card: DiagnosisCardData | null;
  readonly dossier: DiagnosisDossier | null;
}

export type AttemptFilter = "all" | "decided" | "abstained";

function isRecord(u: unknown): u is Record<string, unknown> {
  return typeof u === "object" && u !== null && !Array.isArray(u);
}

function optString(u: unknown): string | null {
  return typeof u === "string" ? u : null;
}

function optNumber(u: unknown): number | null {
  return typeof u === "number" && Number.isFinite(u) ? u : null;
}

/** Served abstain codes -> operator copy. Unknown codes echo verbatim. */
const ABSTAIN_COPY: Readonly<Record<string, { label: string; blurb: string }>> = {
  "silent-clean": {
    label: "SILENT CLEAN",
    blurb: "no onset at or after step 100 — nothing to diagnose",
  },
  "low-recall": {
    label: "LOW RECALL",
    blurb: "evidence below the recall floor — too little signal",
  },
  "low-confidence-calibrated": {
    label: "LOW CONFIDENCE",
    blurb: "calibrated top-1 below the tau gate",
  },
  "low-confidence": {
    label: "LOW CONFIDENCE",
    blurb: "top score below the gate",
  },
  "single-node": {
    label: "SINGLE NODE",
    blurb: "one linked node only — no path to report",
  },
  "decoupled-delay": {
    label: "DECOUPLED DELAY",
    blurb: "onset decoupled from downstream delay",
  },
  "gate-unavailable": {
    label: "GATE UNAVAILABLE",
    blurb: "calibrator artifact missing — fail-closed abstain",
  },
};

export function describeAbstain(code: string | null): {
  readonly code: string;
  readonly label: string;
  readonly blurb: string;
} {
  if (code === null) {
    return { code: "abstain", label: "ABSTAIN", blurb: "collect more evidence" };
  }
  const known = ABSTAIN_COPY[code];
  if (known !== undefined) return { code, label: known.label, blurb: known.blurb };
  return {
    code,
    label: code.toUpperCase().replace(/-/g, " "),
    blurb: "unrecognized abstain code — collect more evidence",
  };
}

/** Best (first, highest-prob) path through a machine; paths arrive ranked. */
function bestPathProb(
  paths: readonly { nodes: readonly string[]; prob: number }[],
  machine: string,
): number | null {
  for (const p of paths) {
    if (p.nodes.includes(machine)) return p.prob;
  }
  return null;
}

function stageFor(
  key: StageKey,
  label: string,
  state: StageState,
  terminalKind: "card" | "abstain" | null = null,
): PipelineStage {
  return { key, label, state, terminalKind };
}

/** Pipeline pills from packet trace + report (DESIGN.md StageStepper). */
export function pipelineStages(args: {
  readonly trigger: number | null;
  readonly nTrace: number;
  readonly nPaths: number;
  readonly top1: number | null;
  readonly tau: number | null;
  readonly abstained: boolean;
  readonly terminalKind: "card" | "abstain";
}): readonly PipelineStage[] {
  const { trigger, nTrace, nPaths, top1, tau, abstained, terminalKind } = args;
  const gated: StageState =
    top1 !== null && tau !== null
      ? top1 >= tau
        ? "done"
        : "current"
      : abstained
        ? "skipped"
        : "pending";
  return [
    stageFor("fired", "fired", trigger !== null ? "done" : "pending"),
    stageFor("candidates", "candidates", nTrace > 0 ? "done" : abstained ? "skipped" : "pending"),
    stageFor("ranked", "ranked", nPaths > 0 ? "done" : abstained ? "skipped" : "pending"),
    stageFor("retraced", "retraced", nPaths > 0 ? "done" : abstained ? "skipped" : "pending"),
    stageFor("gated", "gated", gated),
    stageFor(
      "terminal",
      terminalKind,
      terminalKind === "card" ? "done" : "current",
      terminalKind,
    ),
  ];
}

/**
 * Bridge GET /episode/{id}/diagnosis body ->
 * {trigger, report{root,abstain,paths,confidence}, packet, decision, ...}.
 * Null on malformed (never throws). Packet may itself be null
 * (fail-closed gate-unavailable): still yields a single abstain attempt.
 */
export function synthesizeSnapshot(
  episodeId: string,
  body: unknown,
): DiagnosisSnapshot | null {
  try {
    if (!isRecord(body)) return null;
    const triggerRaw = body["trigger"];
    const trigger =
      triggerRaw === null || triggerRaw === undefined ? null : optNumber(triggerRaw);
    if (triggerRaw !== null && triggerRaw !== undefined && trigger === null) return null;
    const report = isRecord(body["report"]) ? body["report"] : {};
    const reportAbstain = optString(report["abstain"]);
    if (report["abstain"] !== null && report["abstain"] !== undefined && reportAbstain === null) {
      return null;
    }
    const reportRoot = optString(report["root"]);

    const packetRaw = body["packet"];
    const packet =
      packetRaw === null || packetRaw === undefined
        ? null
        : parseDiagnosisPacket(packetRaw);
    if (packetRaw !== null && packetRaw !== undefined && packet === null) return null;

    const decision = parseDiagnosisDecision(body["decision"]) ?? {};
    const abstained =
      reportAbstain !== null ||
      decision.verdict === "abstain" ||
      packet === null ||
      packet.verdict === "abstain";
    const reason = reportAbstain ?? (abstained ? "abstain" : null);

    const top1 = packet !== null ? (packet.confidence["top1"] ?? null) : null;
    const tau = packet !== null ? (packet.confidence["tau"] ?? null) : null;
    const family =
      packet?.fault_family ?? decision.fault_family ?? null;
    const severity = decision.severity ?? null;

    let attempts: QueueAttempt[];
    if (packet === null) {
      attempts = [
        {
          id: "abstain",
          machine: decision.machine ?? reportRoot,
          family,
          severity,
          verdict: "abstained",
          abstainReason: reason,
          confidence: null,
          tau: null,
        },
      ];
    } else if (abstained) {
      attempts = [
        {
          id: `${packet.id}:abstain`,
          machine: packet.root ?? decision.machine ?? reportRoot,
          family,
          severity,
          verdict: "abstained",
          abstainReason: reason,
          confidence: top1,
          tau,
        },
      ];
    } else if (packet.trace.length > 0) {
      const rootMachine = packet.root ?? decision.machine ?? reportRoot;
      attempts = packet.trace.map((node) => ({
        id: node.id,
        machine: node.machine,
        family,
        severity,
        verdict: "decided" as const,
        abstainReason: null,
        // Root row carries the verdict confidence (top-1); the other
        // candidate rows carry their best ranked-path probability.
        confidence:
          node.machine === rootMachine
            ? top1
            : (bestPathProb(packet.paths, node.machine) ?? top1),
        tau,
      }));
    } else {
      attempts = [
        {
          id: packet.id,
          machine: packet.root ?? decision.machine ?? reportRoot,
          family,
          severity,
          verdict: "decided" as const,
          abstainReason: null,
          confidence: top1,
          tau,
        },
      ];
    }

    const terminalKind = abstained ? ("abstain" as const) : ("card" as const);
    const stages = pipelineStages({
      trigger,
      nTrace: packet?.trace.length ?? 0,
      nPaths: packet?.paths.length ?? 0,
      top1,
      tau,
      abstained,
      terminalKind,
    });

    if (packet === null) {
      return {
        episodeId,
        trigger,
        packet,
        decision,
        attempts,
        stages,
        abstained,
        abstainReason: reason,
        card: null,
        dossier: null,
      };
    }
    return {
      episodeId,
      trigger,
      packet,
      decision,
      attempts,
      stages,
      abstained,
      abstainReason: reason,
      card: buildCardView(packet, decision),
      dossier: buildDossierView(packet, decision),
    };
  } catch {
    return null;
  }
}

export function filterAttempts(
  attempts: readonly QueueAttempt[],
  filter: AttemptFilter,
): readonly QueueAttempt[] {
  if (filter === "all") return attempts;
  return attempts.filter((a) =>
    filter === "decided" ? a.verdict === "decided" : a.verdict === "abstained",
  );
}

/** Arrow-key focus walk over the visible queue rows. Clamps at the ends. */
export function nextIndex(
  current: number,
  dir: 1 | -1,
  count: number,
): number {
  if (count <= 0) return 0;
  const clamped = Math.min(count - 1, Math.max(0, current));
  return Math.min(count - 1, Math.max(0, clamped + dir));
}

/** VT323 readout: 3 decimals, never blank. */
export function formatConfidence(v: number | null): string {
  if (v === null || !Number.isFinite(v)) return "—";
  return v.toFixed(3);
}
