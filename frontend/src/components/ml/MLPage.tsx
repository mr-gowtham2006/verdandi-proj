import { ModelCard } from "./ModelCard";
import { PipelineStrip } from "./PipelineStrip";
import { SotaOverlay } from "./SotaOverlay";

// NOTE: route wiring intentionally omitted — App.tsx / LeftRail.tsx are owned
// by the shell lane. Mount with: <Route path="/ml" element={<MLPage />} />.
export function MLPage(): React.JSX.Element {
  return (
    <div
      className="font-pixel"
      data-testid="ml-page"
      style={{
        padding: 16,
        maxInlineSize: "110ch",
        marginInline: "auto",
        width: "100%",
        display: "flex",
        flexDirection: "column",
        gap: 16,
        boxSizing: "border-box",
        fontFamily: "var(--font-mono, 'VT323', monospace)",
      }}
    >
      <header style={{ borderBottom: "2px solid var(--ink-900)", paddingBottom: 8 }}>
        <h2 className="px-h2" style={{ margin: 0, textTransform: "uppercase" }}>
          ML Models & Decision Gates
        </h2>
        <p style={{ margin: "4px 0 0 0", color: "var(--text-muted)", fontSize: 14 }}>
          Static model ledger. Status color ranks; every number also prints as text.
        </p>
      </header>

      <section
        className="sim-box"
        aria-label="Pipeline"
        style={{ background: "var(--paper-100)", border: "2px solid var(--ink-900)", padding: 16, boxShadow: "var(--shadow-card)" }}
      >
        <PipelineStrip />
      </section>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: 12 }}>
        <ModelCard
          name="frozen sentinel"
          status="SHIP"
          numbers="retrieval 0.800 @ clean-fire 0.032, n=4200/600"
          consumes="w128 windows @ stride 8"
          emits="2-of-3 onset firings @ thr 0.6"
          verdict="Retrieval bar met (+0.26 over v7); threshold sweep flat."
        />
        <ModelCard
          name="stage-2 ranker"
          status="STRUCK"
          numbers="votable top-1 0.667 vs bar 0.70 (gap 0.033), n=2712 seed=0"
          consumes="window-posterior aggregates (stage2-oof.npz)"
          emits="ranked candidate list (order only, never re-ranked by gate)"
          verdict="Ranker == teacher; V1/V2 variants struck, bar stays missed."
          struckAnchor
        />
        <ModelCard
          name="station-accounting ranker"
          status="SCOPED"
          numbers="pooled 0.5607 at 50% attribution / 0.6952 at perfect (baseline 0.4595); second config 0.4645 -> 0.6631; loss 0.472/0.770, quality 0.417/0.952; n=4200 seed=0"
          consumes="per-family LambdaRank + lost/reject/defect_by_machine accounting"
          emits="ranked root candidate per family"
          verdict="Weak families solved by observability: loss 0.138 -> 0.472 realistic, quality 0.140 -> 0.417. Degrades to baseline below ~25% attribution; station identity (not magnitude) carries it. The effect replicates on a second configuration."
        />
        <ModelCard
          name="delay specialist"
          status="SCOPED"
          numbers="delay top-1 0.875 offline (180 bins) / 0.87 served (7 ch, 60 bins); deployed ranker 0.323; n=600 seed=0"
          consumes="180-tick window: obs, tput, tputlag, dwell, current, downrun, state"
          emits="opt-in delay root; default ranker unchanged"
          verdict="Delay is a modelling gap, not observability: a per-family window model recovers 0.87; a simple change-point baseline reaches only 0.045."
        />
        <ModelCard
          name="teacher-share margin gate"
          status="SCOPED"
          numbers="coverage 0.611 @ risk 0.298 (held-out calibrated, 2100 fit / 2100 eval); 0.511 @ 0.223"
          consumes="top1 - top2 of teacher per-machine shares"
          emits="serve / abstain on the ranked root"
          verdict="Meets the risk<=0.30 budget, unlike the possibility-margin gate. Coverage target is a product decision."
        />
        <ModelCard
          name="calibration Platt"
          status="CLOSED"
          numbers="tau=+inf, coverage 0.0, n=665 verify (best served slice acc 0.232)"
          consumes="served rank_nodes margins"
          emits="abstain (low-confidence-calibrated) for every multi-node incident"
          verdict="No threshold meets risk<=0.3 — gate ships CLOSED, fail-closed."
        />
        <ModelCard
          name="meta-gate scoped"
          status="SCOPED"
          numbers="coverage 0.111 @ acc 0.743, lowCI 0.633, n=665 k=74"
          consumes="serve-time observables (anchor_down, n_down, nev, n_starved)"
          emits="opt-in conf replacing margin conf/tau"
          verdict="Rediscovers the only shippable regime (74/74 breakdown); monitor coverage."
        />
        <ModelCard
          name="trust gates per family"
          status="SCOPED"
          numbers="per-family thresholds stay the binary-head family mechanism; whole-slice 0.577 killed as gate"
          consumes="family + margin"
          emits="family-scoped allow / abstain"
          verdict="Family mechanism for the binary head, not a served correctness gate."
        />
        <ModelCard
          name="tev"
          status="PHRASING-ONLY"
          numbers="machine top-1 0.113 (6/53) vs teacher 0.671; family 0.132; null rate 0.000"
          consumes="rich per-candidate criteria (onset tick/kind/state + evidence_for bits)"
          emits="phrasing only — never piped into ranker"
          verdict="STRUCK as decider (default-choice bias B7S 49/53); kept for phrasing only."
          struckAnchor
        />
        <ModelCard
          name="phrasing verifier"
          status="SHIP"
          numbers="template slot recall gate in place; corpus P/R vacuous at abstain 1.000 (60/60) by design without a decider client"
          consumes="template card + cited trace triples"
          emits="verified card or abstain"
          verdict="Template+verifier primary (ADR-0013/T3); NLI critic adopted into M2 verifier."
        />
      </div>

      <section
        className="sim-box"
        aria-label="SOTA overlay"
        style={{ background: "var(--paper-100)", border: "2px solid var(--ink-900)", padding: 16, boxShadow: "var(--shadow-card)" }}
      >
        <SotaOverlay />
      </section>

      <section
        id="struck-ledger"
        className="sim-box"
        aria-label="Struck ledger"
        style={{ background: "var(--paper-100)", border: "2px solid var(--ink-900)", padding: 16, boxShadow: "var(--shadow-card)" }}
      >
        <h3 style={{ margin: "0 0 8px 0", fontSize: 18, fontWeight: "bold", textTransform: "uppercase" }}>
          Struck ledger
        </h3>
        <ul style={{ margin: 0, paddingLeft: 20, fontSize: 16, opacity: 0.72 }}>
          <li>stage-2 ranker STRUCK at 0.667 vs bar 0.70 — V1 calibrated Δ0.000, V2 truncation Δ−0.002/−0.003; max 2 variants, no silent revivals.</li>
          <li>tev STRUCK as decider at 0.113 vs 0.671 teacher — default-choice bias (B7S 49/53, loss 51/53); phrasing-only disposition.</li>
          <li>Platt-on-margin (0.124@0.302), per-family thresholds as gate (0.577), trust-prefilter as gate (cov 0.044), conformal sets (recall 0.23–0.34) — all killed on the way to the meta-gate.</li>
          <li>Selective 0.020@0.625 SUPERSEDED — withdrawn teacher tau=0.739 lineage only; Platt gate stays CLOSED.</li>
          <li>Onset-derived causal features and raw-signal lagged features BOTH struck: six arms across three feature families, all within ±0.002 of baseline. The ranker was not feature-starved.</li>
          <li>Machine one-hot identity STRUCK as a lever: dropping all 26 columns moves pooled top-1 by +0.0016 (noise) and improves breakdown 0.865→0.887. No prior memorisation.</li>
          <li>Possibility-margin gate stands CLOSED (no admissible threshold), but that verdict is about the margin, not the problem: the teacher-share margin opens 0.611 coverage at the same risk budget.</li>
        </ul>
      </section>
    </div>
  );
}
