// Diagnosis artifact loader: fetch-once-per-episode + parse gate.
// No store subscriptions, no polling. Default-off: null episode or
// unreachable bridge renders nothing. Malformed payloads abstain honestly.
// Direct packetJson/decisionJson props remain for fixtures and demos.
import { useEffect, useMemo, useState } from "react";
import type { DiagnosisCardData, DiagnosisDossier } from "./types";
import {
  buildCardView,
  buildDossierView,
  parseDiagnosisDecision,
  parseDiagnosisPacket,
} from "./parse";
import { AbstainBanner } from "./AbstainBanner";
import { DiagnosisCard } from "./DiagnosisCard";
import { DossierView } from "./DossierView";
import { diagnosisBase } from "../controls/api";

export interface DiagnosisLoaderProps {
  readonly episodeId?: string | null | undefined;
  readonly packetJson?: unknown;
  readonly decisionJson?: unknown;
  readonly selectedId?: string | undefined;
  readonly onSelect?: ((id: string) => void) | undefined;
  readonly onStepTo?: ((step: number) => void) | undefined;
}

interface FetchedDiagnosis {
  readonly packet: unknown;
  readonly decision: unknown;
}

/** GET /episode/{id}/diagnosis. Null on unreachable bridge, non-200,
 *  or empty body — never throws. */
export async function fetchDiagnosis(
  base: string,
  episodeId: string,
): Promise<FetchedDiagnosis | null> {
  try {
    const res = await fetch(
      `${base}/episode/${encodeURIComponent(episodeId)}/diagnosis`,
    );
    if (!res.ok) return null;
    const body: unknown = await res.json().catch(() => null);
    if (body === null || body === undefined) return null;
    if (typeof body === "object" && "packet" in body) {
      const rec = body as Record<string, unknown>;
      return { packet: rec["packet"] ?? null, decision: rec["decision"] ?? null };
    }
    return { packet: body, decision: null };
  } catch {
    return null;
  }
}

export function DiagnosisLoader({
  episodeId,
  packetJson,
  decisionJson,
  selectedId,
  onSelect,
  onStepTo,
}: DiagnosisLoaderProps): React.JSX.Element | null {
  const fetchMode = episodeId !== undefined;
  const [fetched, setFetched] = useState<FetchedDiagnosis | null>(null);

  // Once per episode: re-fetch only when the episode id changes.
  useEffect(() => {
    if (episodeId === undefined || episodeId === null) {
      setFetched(null);
      return;
    }
    let live = true;
    setFetched(null);
    void fetchDiagnosis(diagnosisBase(), episodeId).then((body) => {
      if (live) setFetched(body);
    });
    return () => {
      live = false;
    };
  }, [episodeId]);

  // Default-off: no artifact wired yet renders nothing (no abstain noise,
  // no tick-path work). Malformed or abstained artifacts abstain honestly.
  if (fetchMode && fetched === null) return null;
  if (!fetchMode && (packetJson === null || packetJson === undefined)) return null;

  return (
    <DiagnosisBody
      packetJson={fetchMode ? (fetched?.packet ?? null) : packetJson}
      decisionJson={fetchMode ? (fetched?.decision ?? null) : decisionJson}
      selectedId={selectedId}
      onSelect={onSelect}
      onStepTo={onStepTo}
    />
  );
}

function DiagnosisBody({
  packetJson,
  decisionJson,
  selectedId,
  onSelect,
  onStepTo,
}: {
  readonly packetJson: unknown;
  readonly decisionJson: unknown;
  readonly selectedId: string | undefined;
  readonly onSelect: ((id: string) => void) | undefined;
  readonly onStepTo: ((step: number) => void) | undefined;
}): React.JSX.Element | null {
  const parsed = useMemo(() => {
    const packet = parseDiagnosisPacket(packetJson);
    if (packet === null) return null;
    const decision = parseDiagnosisDecision(decisionJson) ?? { verdict: packet.verdict };
    const card: DiagnosisCardData = buildCardView(packet, decision);
    const dossier: DiagnosisDossier = buildDossierView(packet, decision);
    return { packet, decision, card, dossier };
  }, [packetJson, decisionJson]);
  if (packetJson === null || packetJson === undefined) return null;
  if (parsed === null) {
    return <AbstainBanner packetId={null} reason="unparseable packet" />;
  }
  const abstained =
    parsed.decision.verdict === "abstain" || parsed.packet.verdict === "abstain";
  if (abstained || parsed.card.verdict === "abstain") {
    const top1 = parsed.packet.confidence["top1"];
    const tau = parsed.packet.confidence["tau"];
    const coverage =
      top1 !== undefined && tau !== undefined
        ? `conf ${top1} tau ${tau}`
        : top1 !== undefined
          ? `conf ${top1}`
          : "no coverage estimate";
    // Parsed reason, never a hardcoded string: which side abstained plus
    // the packet's own sensor verdict (empty-trace reads naturally here —
    // the abstain fixture carries trace [] — but a non-empty abstained
    // packet reports its own verdict instead of a wrong "empty" claim).
    const who = parsed.decision.verdict === "abstain" ? "decision" : "packet";
    return (
      <AbstainBanner
        packetId={parsed.packet.id}
        reason={`${who} abstain · sensor ${parsed.packet.sensor_verdict}`}
        coverageSummary={coverage}
      />
    );
  }
  return (
    <>
      <DiagnosisCard
        card={parsed.card}
        packet={parsed.packet}
        onSelect={onSelect}
        onStepTo={onStepTo}
        selectedId={selectedId}
      />
      <DossierView
        dossier={parsed.dossier}
        packet={parsed.packet}
        onSelect={onSelect}
        onStepTo={onStepTo}
      />
    </>
  );
}
