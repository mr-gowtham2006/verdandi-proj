// Reports tab: frozen per-event full evidence cards (reading page).
// Props take packet+decision JSON; default demo renders the recorded
// seed777 (decided) + abstain fixtures. No live dependency, no fetch.
// Card builders + abstain banner reused from components/diagnosis; every
// card renders the same fixed slots: header -> claims -> paths ->
// confidence -> action. shortcut: multi-incident demo is the two recorded
// fixtures only; live incident lists arrive with a later wiring task.
import "./reports.css";
import type {
  DiagnosisCardData,
  DiagnosisClaim,
  DiagnosisDecision,
  DiagnosisPacket,
} from "../diagnosis/types";
import { AbstainBanner } from "../diagnosis/AbstainBanner";
import {
  buildCardView,
  buildDossierView,
  parseDiagnosisDecision,
  parseDiagnosisPacket,
} from "../diagnosis/parse";
import { renderCardMarkdown, type ReportIncidentMeta } from "./markdown";
import abstainFixture from "../../test/fixtures/diagnosis-abstain.json";
import decidedFixture from "../../test/fixtures/diagnosis-seed777.json";

export interface ReportsIncidentInput {
  readonly packet: unknown;
  readonly decision: unknown;
  readonly meta?: ReportIncidentMeta | undefined;
}

export interface ReportsPageProps {
  readonly incidents?: readonly ReportsIncidentInput[] | undefined;
  readonly onSelect?: ((id: string) => void) | undefined;
  readonly onStepTo?: ((step: number) => void) | undefined;
}

interface ParsedIncident {
  readonly id: string;
  readonly card: DiagnosisCardData;
  readonly packet: DiagnosisPacket;
  readonly decision: DiagnosisDecision;
  readonly meta: ReportIncidentMeta | undefined;
}

const DEFAULT_INCIDENTS: readonly ReportsIncidentInput[] = [
  {
    packet: (decidedFixture as { packet: unknown }).packet,
    decision: (decidedFixture as { decision: unknown }).decision,
  },
  {
    packet: (abstainFixture as { packet: unknown }).packet,
    decision: (abstainFixture as { decision: unknown }).decision,
  },
];

function parseIncident(input: ReportsIncidentInput): ParsedIncident | null {
  const packet = parseDiagnosisPacket(input.packet);
  const decision = parseDiagnosisDecision(input.decision);
  if (packet === null || decision === null) return null;
  return { id: packet.id, card: buildCardView(packet, decision), packet, decision, meta: input.meta };
}

/** Same chip->machine resolution as DiagnosisCard (trace row, else path head). */
function claimTargetMachine(packet: DiagnosisPacket, claim: DiagnosisClaim): string | null {
  const trace = packet.trace.find((t) => t.id === claim.evidence_id);
  if (trace !== undefined) return trace.machine;
  const first = packet.paths.find((p) => p.id === claim.evidence_id)?.nodes[0];
  return first ?? null;
}

function formatDisplay(value: unknown): string {
  if (typeof value === "number") {
    return Number.isFinite(value) ? String(Number(value.toFixed(3))) : "—";
  }
  return formatValue(value);
}

function formatValue(value: unknown): string {
  if (typeof value === "string") return value;
  if (typeof value === "number") return formatDisplay(value);
  if (Array.isArray(value)) return value.map((v) => formatDisplay(v)).join(" → ");
  if (value === null || value === undefined) return "—";
  return JSON.stringify(value) ?? "—";
}

function downloadMarkdown(filename: string, text: string): void {
  if (typeof document === "undefined") return;
  const blob = new Blob([text], { type: "text/markdown" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}

function VerdictChip({ verdict }: { readonly verdict: string }): React.JSX.Element {
  const abstain = verdict === "abstain";
  return (
    <span
      className={abstain ? "reports-chip reports-chip--abstain" : "reports-chip reports-chip--decided"}
      data-testid="reports-verdict"
    >
      {abstain ? "ABSTAIN" : verdict.toUpperCase()}
    </span>
  );
}

function DownloadIcon(): React.JSX.Element {
  return (
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
      <path
        d="M6 1v7M3 5.5 6 8.5 9 5.5M1.5 10.5h9"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="square"
      />
    </svg>
  );
}

function ReportCard({
  incident,
  incidentKey,
  onSelect,
  onStepTo,
}: {
  readonly incident: ParsedIncident;
  readonly incidentKey: string;
  readonly onSelect: ((id: string) => void) | undefined;
  readonly onStepTo: ((step: number) => void) | undefined;
}): React.JSX.Element {
  const { card, packet } = incident;
  const dossier = buildDossierView(packet, incident.decision);
  const abstained = card.verdict === "abstain";
  const anchorId = `report-${incidentKey}`;
  const md = renderCardMarkdown(card, packet, incident.meta);
  const confEntries = Object.entries(packet.confidence);

  return (
    <article className="reports-card" id={anchorId} data-testid={`reports-card-${incidentKey}`}>
      {/* slot 1: header */}
      <header className="reports-card__header">
        <span className="reports-card__tag">INCIDENT {incident.id}</span>
        <VerdictChip verdict={card.verdict} />
        <button
          type="button"
          className="reports-export"
          data-testid={`reports-export-${incidentKey}`}
          onClick={() => downloadMarkdown(`card-${incidentKey}.md`, md)}
        >
          <DownloadIcon /> export card.md
        </button>
      </header>

      {/* slot 2: claims (abstain renders the shared banner, never chips) */}
      <section className="reports-slot" aria-label="claims">
        <h3 className="reports-slot__title">Claims</h3>
        {abstained ? (
          <AbstainBanner
            packetId={packet.id}
            reason={incident.meta?.reason ?? packet.sensor_verdict}
            coverageSummary={
              incident.meta?.coverage !== undefined
                ? `covered=${String(incident.meta.coverage.covered ?? false)}`
                : null
            }
          />
        ) : (
          <>
            <p className="reports-line" data-testid={`reports-root-${incidentKey}`}>
              <strong>Root:</strong> <span className="reports-data">{card.root ?? "—"}</span>{" "}
              {card.root !== null && (
                <button
                  type="button"
                  className="reports-linkbtn"
                  onClick={() => onSelect?.(card.root as string)}
                >
                  inspect {card.root}
                </button>
              )}
            </p>
            <p className="reports-line">
              <strong>Onset:</strong> <span className="reports-data">{packet.onset ?? "—"}</span>{" "}
              {packet.onset !== null && (
                <button
                  type="button"
                  className="reports-linkbtn"
                  onClick={() => onStepTo?.(packet.onset as number)}
                >
                  step to onset
                </button>
              )}
            </p>
            <ol className="reports-claims">
              {card.claims.map((claim) => (
                <li key={`${claim.text}-${claim.evidence_id}`} className="reports-claim">
                  <span>{claim.text}</span>
                  <span className="reports-data">{formatValue(claim.value)}</span>
                  <button
                    type="button"
                    className="reports-evchip"
                    data-testid={`diagnosis-chip-${claim.evidence_id}`}
                    onClick={() => {
                      const target = claimTargetMachine(packet, claim);
                      if (target !== null) onSelect?.(target);
                    }}
                  >
                    {claim.evidence_id}
                  </button>
                </li>
              ))}
            </ol>
          </>
        )}
      </section>

      {/* slot 3: ranked paths */}
      <section className="reports-slot" aria-label="ranked paths">
        <h3 className="reports-slot__title">Ranked paths</h3>
        {dossier.paths.length === 0 ? (
          <p className="reports-line">no ranked paths</p>
        ) : (
          <ol className="reports-paths">
            {dossier.paths.map((path, i) => (
              <li key={path.id} className="reports-path" data-testid={`reports-path-${path.id}`}>
                <span className="reports-data">
                  #{i + 1} {path.nodes.join(" → ")}
                </span>
                <span className="reports-data">prob {formatDisplay(path.prob)}</span>
                <button
                  type="button"
                  className="reports-evchip"
                  aria-label={`select ${path.id}`}
                  onClick={() => {
                    const first = path.nodes[0];
                    if (first !== undefined) onSelect?.(first);
                  }}
                >
                  {path.id}
                </button>
              </li>
            ))}
          </ol>
        )}
      </section>

      {/* slot 4: confidence */}
      <section className="reports-slot" aria-label="confidence">
        <h3 className="reports-slot__title">Confidence</h3>
        {confEntries.length === 0 ? (
          <p className="reports-line">no confidence recorded (abstained)</p>
        ) : (
          <dl className="reports-conf">
            {confEntries.map(([k, v]) => (
              <div key={k} className="reports-conf__row">
                <dt>{k}</dt>
                <dd className="reports-data">{formatDisplay(v)}</dd>
              </div>
            ))}
          </dl>
        )}
      </section>

      {/* slot 5: action */}
      <footer className="reports-slot reports-action" aria-label="action">
        <h3 className="reports-slot__title">Action</h3>
        <p className="reports-line">{card.action}</p>
      </footer>
    </article>
  );
}

export default function ReportsPage({
  incidents,
  onSelect,
  onStepTo,
}: ReportsPageProps): React.JSX.Element {
  const inputs = incidents ?? DEFAULT_INCIDENTS;
  const parsed = inputs
    .map(parseIncident)
    .filter((p): p is ParsedIncident => p !== null);
  // Duplicate-aware keys: recorded fixtures can share a packet id
  // (seed777 decided + abstain are both det-777-190). First use keeps the
  // bare id; repeats take -2, -3… so anchors/testids/filenames stay unique.
  const seen = new Map<string, number>();
  const keyed = parsed.map((p) => {
    const n = (seen.get(p.id) ?? 0) + 1;
    seen.set(p.id, n);
    return { incident: p, key: n === 1 ? p.id : `${p.id}-${n}` };
  });

  return (
    <div className="reports-page" data-testid="reports-page">
      <nav className="reports-index" aria-label="Incident index" data-testid="reports-index">
        <h2 className="reports-index__title">Incidents ({parsed.length})</h2>
        <ul className="reports-index__list">
          {keyed.map(({ incident: p, key }) => (
            <li key={key}>
              <a
                className="reports-index__link"
                href={`#report-${key}`}
                data-testid={`reports-index-${key}`}
              >
                <span className="reports-data">{p.id}</span>
                <VerdictChip verdict={p.card.verdict} />
              </a>
            </li>
          ))}
        </ul>
      </nav>
      <div className="reports-stack">
        {keyed.map(({ incident: p, key }) => (
          <ReportCard key={key} incident={p} incidentKey={key} onSelect={onSelect} onStepTo={onStepTo} />
        ))}
      </div>
    </div>
  );
}
