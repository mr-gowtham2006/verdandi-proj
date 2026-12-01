// Detection tab: incident queue (left) + diagnosis detail (right).
// Data: GET /episode/{episodeId}/diagnosis on streamed episode change; rows
// are synthesized client-side from packet trace + report (queue.ts). Detail
// reuses DiagnosisCard / DossierView / AbstainBanner, never duplicates them.
import { useEffect, useMemo, useState } from "react";
import type { KeyboardEvent as ReactKeyboardEvent } from "react";
import { useTwinStream } from "../../sim/TwinStreamProvider";
import { diagnosisBase } from "../controls/api";
import { AbstainBanner } from "../diagnosis/AbstainBanner";
import { DiagnosisCard } from "../diagnosis/DiagnosisCard";
import { DossierView } from "../diagnosis/DossierView";
import type {
  DiagnosisCardData,
  DiagnosisDossier,
  DiagnosisPacket,
} from "../diagnosis/types";
import "./detection.css";
import {
  describeAbstain,
  filterAttempts,
  formatConfidence,
  nextIndex,
  synthesizeSnapshot,
} from "./queue";
import type {
  AttemptFilter,
  DiagnosisSnapshot,
  PipelineStage,
  QueueAttempt,
} from "./queue";

export type DetectionPhase = "idle" | "loading" | "ready" | "unreachable";

export interface DetectionDetail {
  readonly attempt: QueueAttempt;
  readonly packet: DiagnosisPacket | null;
  readonly card: DiagnosisCardData | null;
  readonly dossier: DiagnosisDossier | null;
}

export interface DetectionViewProps {
  readonly phase: DetectionPhase;
  readonly episodeId: string | null;
  readonly attempts: readonly QueueAttempt[];
  readonly totalDecided: number;
  readonly totalAbstained: number;
  readonly filter: AttemptFilter;
  readonly onFilter: (f: AttemptFilter) => void;
  readonly stages: readonly PipelineStage[];
  readonly selectedId: string | null;
  readonly onSelect: (id: string) => void;
  readonly detail: DetectionDetail | null;
  readonly announce: string;
  readonly onRetry: () => void;
  readonly onProbe?: ((id: string) => void) | undefined;
  readonly onStepTo?: ((step: number) => void) | undefined;
}

function StatusGlyph({ verdict }: { readonly verdict: QueueAttempt["verdict"] }): React.JSX.Element {
  if (verdict === "decided") {
    return (
      <svg className="det-row__glyph" viewBox="0 0 16 16" aria-hidden="true">
        <rect x="1" y="1" width="14" height="14" fill="currentColor" opacity="0.25" />
        <rect x="1" y="1" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" />
        <path d="M4 8.5 7 11.5 12 4.5" fill="none" stroke="currentColor" strokeWidth="2" />
      </svg>
    );
  }
  return (
    <svg className="det-row__glyph" viewBox="0 0 16 16" aria-hidden="true">
      <rect x="1" y="1" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" strokeDasharray="3 2" />
      <path d="M8 4v5" stroke="currentColor" strokeWidth="2" />
      <rect x="7" y="11" width="2" height="2" fill="currentColor" />
    </svg>
  );
}

function StagePills({ stages }: { readonly stages: readonly PipelineStage[] }): React.JSX.Element {
  return (
    <ol className="det-row__stages" aria-label="pipeline stages">
      {stages.map((s) => (
        <li
          key={s.key}
          className={`det-pill is-${s.state}`}
          aria-current={s.state === "done" || s.state === "current" ? "step" : undefined}
        >
          {s.label}
        </li>
      ))}
    </ol>
  );
}

function handleQueueKeyDown(e: ReactKeyboardEvent<HTMLElement>, count: number): void {
  const target = e.target;
  if (!(target instanceof HTMLElement)) return;
  const rows = Array.from(
    e.currentTarget.querySelectorAll<HTMLElement>("[data-det-row]"),
  );
  const at = rows.indexOf(target);
  if (at < 0) return;
  let next = -1;
  if (e.key === "ArrowDown") next = nextIndex(at, 1, count);
  else if (e.key === "ArrowUp") next = nextIndex(at, -1, count);
  else if (e.key === "Home") next = 0;
  else if (e.key === "End") next = count - 1;
  else return;
  e.preventDefault();
  const row = rows[next];
  if (row !== undefined) {
    row.focus();
    row.click();
  }
}

const FILTERS: readonly { key: AttemptFilter; label: string }[] = [
  { key: "all", label: "All" },
  { key: "decided", label: "Decided" },
  { key: "abstained", label: "Abstained" },
];

export function DetectionView(props: DetectionViewProps): React.JSX.Element {
  const {
    phase,
    episodeId,
    attempts,
    totalDecided,
    totalAbstained,
    filter,
    onFilter,
    stages,
    selectedId,
    onSelect,
    detail,
    announce,
    onRetry,
    onProbe,
    onStepTo,
  } = props;
  const selected = detail?.attempt ?? null;
  const reason = selected !== null ? describeAbstain(selected.abstainReason) : null;

  return (
    <div className="det-page" data-testid="detection-page">
      <p className="det-announce" aria-live="polite" data-testid="det-announce">
        {announce}
      </p>
      <section className="det-pane" aria-label="incident queue">
        <div className="det-pane__head">
          <h2 className="det-pane__title">Incident queue</h2>
          <span className="det-pane__meta" data-testid="det-episode">
            ep {episodeId?.slice(0, 8) ?? "—"}
          </span>
        </div>
        <div className="det-filters" role="group" aria-label="attempt filter">
          {FILTERS.map((f) => (
            <button
              key={f.key}
              type="button"
              className={`det-filter${filter === f.key ? " is-active" : ""}`}
              aria-pressed={filter === f.key}
              data-testid={`det-filter-${f.key}`}
              onClick={() => onFilter(f.key)}
            >
              {f.label}
            </button>
          ))}
        </div>
        <div className="det-pane__body">
          {phase === "loading" || phase === "idle" ? (
            <div data-testid="det-loading" aria-label="loading attempts">
              <div className="det-skeleton-row" />
              <div className="det-skeleton-row" style={{ marginTop: 8 }} />
              <p className="det-state" style={{ marginTop: 8 }}>
                {phase === "idle" ? "waiting for episode…" : "fetching diagnosis…"}
              </p>
            </div>
          ) : phase === "unreachable" ? (
            <div className="det-state" data-testid="det-unreachable" role="alert">
              bridge unreachable
              <p>GET /episode/{episodeId ?? "—"}/diagnosis failed. Start the bridge and retry.</p>
              <button type="button" className="det-retry" data-testid="det-retry" onClick={onRetry}>
                retry
              </button>
            </div>
          ) : attempts.length === 0 ? (
            <div className="det-state" data-testid="det-empty">
              queue idle — no {filter} attempts
              <p>
                {totalDecided + totalAbstained > 0
                  ? "widen the filter to see every attempt"
                  : "no detection attempts for this episode yet"}
              </p>
              {totalDecided + totalAbstained > 0 ? (
                <button
                  type="button"
                  className="det-retry"
                  data-testid="det-clear-filter"
                  onClick={() => onFilter("all")}
                >
                  show all
                </button>
              ) : null}
            </div>
          ) : (
            <ol
              className="det-queue"
              data-testid="det-queue"
              aria-label={`${attempts.length} detection attempts`}
              onKeyDown={(e) => handleQueueKeyDown(e, attempts.length)}
            >
              {attempts.map((a) => {
                const isSelected = a.id === selectedId;
                return (
                  <li key={a.id}>
                    <button
                      type="button"
                      className={`det-row is-${a.verdict}${isSelected ? " is-selected" : ""}`}
                      data-det-row=""
                      data-testid={`det-row-${a.id}`}
                      aria-current={isSelected ? "true" : undefined}
                      onClick={() => onSelect(a.id)}
                    >
                      <StatusGlyph verdict={a.verdict} />
                      <span className="det-row__main">
                        <span className="det-row__machine">{a.machine ?? "abstain"}</span>
                        {a.family !== null ? (
                          <span className="det-badge is-family">{a.family}</span>
                        ) : null}
                        {a.verdict === "decided" && a.severity !== null ? (
                          <span className="det-badge is-sev">{a.severity}</span>
                        ) : null}
                        {a.verdict === "abstained" ? (
                          <span className="det-badge is-reason">
                            {describeAbstain(a.abstainReason).label}
                          </span>
                        ) : null}
                      </span>
                      <span className="det-row__conf">
                        {formatConfidence(a.confidence)}
                        <small>conf{a.tau !== null ? ` / tau ${formatConfidence(a.tau)}` : ""}</small>
                      </span>
                      <StagePills stages={stages} />
                    </button>
                  </li>
                );
              })}
            </ol>
          )}
        </div>
      </section>
      <section className="det-pane" aria-label="attempt detail">
        <div className="det-pane__head">
          <h2 className="det-pane__title">Attempt detail</h2>
          <span className="det-pane__meta">
            {selected !== null ? (
              <>
                {selected.verdict === "decided" ? (
                  <span className="det-live-dot" aria-hidden="true" />
                ) : null}{" "}
                {selected.machine ?? "abstain"}
              </>
            ) : (
              "—"
            )}
          </span>
        </div>
        <div className="det-pane__body" data-testid="det-detail">
          {phase !== "ready" || detail === null || selected === null ? (
            <div className="det-state" data-testid="det-detail-empty">
              no attempt selected
              <p>pick a queue row to inspect its card and dossier</p>
            </div>
          ) : selected.verdict === "abstained" || detail.card === null || detail.packet === null ? (
            <>
              {reason !== null ? (
                <div className="det-reason" data-testid="det-reason">
                  <span className="det-reason__code">{reason.label}</span>
                  <p className="det-reason__blurb">{reason.blurb}</p>
                </div>
              ) : null}
              <AbstainBanner
                packetId={detail.packet?.id ?? null}
                reason={reason !== null ? `${reason.code} — ${reason.blurb}` : undefined}
                coverageSummary={
                  selected.confidence !== null && selected.tau !== null
                    ? `conf ${formatConfidence(selected.confidence)} tau ${formatConfidence(selected.tau)}`
                    : selected.confidence !== null
                      ? `conf ${formatConfidence(selected.confidence)}`
                      : "no coverage estimate"
                }
              />
              {detail.dossier !== null && detail.packet !== null ? (
                <DossierView
                  dossier={detail.dossier}
                  packet={detail.packet}
                  onSelect={onProbe}
                  onStepTo={onStepTo}
                />
              ) : null}
            </>
          ) : (
            <>
              <DiagnosisCard
                card={detail.card}
                packet={detail.packet}
                onSelect={onProbe}
                onStepTo={onStepTo}
              />
              {detail.dossier !== null ? (
                <DossierView
                  dossier={detail.dossier}
                  packet={detail.packet}
                  onSelect={onProbe}
                  onStepTo={onStepTo}
                />
              ) : null}
            </>
          )}
        </div>
      </section>
    </div>
  );
}

async function fetchDiagnosis(episodeId: string, signal: AbortSignal): Promise<unknown> {
  const res = await fetch(
    `${diagnosisBase()}/episode/${encodeURIComponent(episodeId)}/diagnosis`,
    { signal },
  );
  if (!res.ok) throw new Error(`GET diagnosis → ${res.status}`);
  return (await res.json()) as unknown;
}

export default function DetectionPage(): React.JSX.Element {
  const { source, setSelectedId, jumpToStep } = useTwinStream();
  const episodeId = source.episodeId;
  const [phase, setPhase] = useState<DetectionPhase>("idle");
  const [snapshot, setSnapshot] = useState<DiagnosisSnapshot | null>(null);
  const [filter, setFilter] = useState<AttemptFilter>("all");
  const [selectedId, setSelectedIdLocal] = useState<string | null>(null);
  const [announce, setAnnounce] = useState("detection queue idle");
  const [nonce, setNonce] = useState(0);

  useEffect(() => {
    if (episodeId === null) {
      setPhase("idle");
      setSnapshot(null);
      setSelectedIdLocal(null);
      setAnnounce("detection queue idle — no episode streaming");
      return;
    }
    const ctrl = new AbortController();
    setPhase("loading");
    setAnnounce(`fetching diagnosis for episode ${episodeId.slice(0, 8)}`);
    fetchDiagnosis(episodeId, ctrl.signal)
      .then((body) => {
        const snap = synthesizeSnapshot(episodeId, body);
        if (snap === null) throw new Error("unparseable diagnosis payload");
        setSnapshot(snap);
        setSelectedIdLocal((prev) =>
          prev !== null && snap.attempts.some((a) => a.id === prev)
            ? prev
            : (snap.attempts[0]?.id ?? null),
        );
        const n = snap.attempts.length;
        setAnnounce(
          `${n} detection attempt${n === 1 ? "" : "s"} — ` +
            `${snap.attempts.filter((a) => a.verdict === "decided").length} decided, ` +
            `${snap.attempts.filter((a) => a.verdict === "abstained").length} abstained`,
        );
        setPhase("ready");
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setSnapshot(null);
        setPhase("unreachable");
        setAnnounce("diagnosis bridge unreachable");
      });
    return () => ctrl.abort();
  }, [episodeId, nonce]);

  const visible = useMemo(
    () => filterAttempts(snapshot?.attempts ?? [], filter),
    [snapshot, filter],
  );

  const detail: DetectionDetail | null = useMemo(() => {
    if (snapshot === null) return null;
    // Follow the visible filter: a selection hidden by the filter must not
    // linger in the detail pane (stale-detail-on-empty-filter).
    const attempt = visible.find((a) => a.id === selectedId) ?? visible[0];
    if (attempt === undefined) return null;
    return {
      attempt,
      packet: snapshot.packet,
      card: snapshot.card,
      dossier: snapshot.dossier,
    };
  }, [snapshot, selectedId, visible]);

  const retry = (): void => setNonce((n) => n + 1);

  return (
    <DetectionView
      phase={phase}
      episodeId={episodeId}
      attempts={visible}
      totalDecided={snapshot?.attempts.filter((a) => a.verdict === "decided").length ?? 0}
      totalAbstained={snapshot?.attempts.filter((a) => a.verdict === "abstained").length ?? 0}
      filter={filter}
      onFilter={setFilter}
      stages={snapshot?.stages ?? []}
      selectedId={selectedId}
      onSelect={setSelectedIdLocal}
      detail={detail}
      announce={announce}
      onRetry={retry}
      onProbe={setSelectedId}
      onStepTo={jumpToStep}
    />
  );
}
