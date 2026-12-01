# Verdandi Frontend Design System

Extraction of the existing pixel-SCADA UI (tokens.css, theme.css, shipped
components) plus the new primitives this project adds. Every color, font,
spacing, and motion value in new UI traces to a token below.

## 1. Atmosphere & Identity

A calm ISA-101 control room: quiet when nominal, salient when abnormal.
The signature is pixel-material honesty — hard 2px ink edges, offset block
shadows, zero blur — with VT323 data readouts and a fault outline that
pulses exactly when something is wrong and never otherwise. Nothing glows
for decoration; light means state.

## 2. Color

Tokens live in `styles/tokens.css` (single source; roles below). No raw hex
outside that file.

| Role | Token | Value | Usage |
|---|---|---|---|
| Ink / outline | `--ink-950/900` | `#141B26 / #1B2430` | Rail, top bar, borders, primary text on paper |
| Chrome quiet | `--ink-700/500` | `#2E3A4B / #566275` | Inactive tabs, subtle borders |
| Paper bg | `--paper-200` | `#F1E6CA` | Page background, workspace canvas |
| Paper card | `--paper-100/50` | `#FBF4E2 / #FFFBF0` | Cards, faceplates, raised surfaces |
| Paper sunken | `--paper-300` | `#E2D2AC` | Tracks, sunken wells, inactive inputs |
| RUN | `--state-run(-ink/-bg)` | `#009E73` | Nominal production (emerald) |
| STARVED | `--state-starved(-ink/-bg)` | `#56B4E9` | Infeed empty (sky) |
| BLOCKED | `--state-blocked(-ink/-bg)` | `#E69F00` | Output full (amber) |
| DOWN | `--state-down(-ink/-bg)` | `#D55E00` | Failure (vermillion) |
| Injected fault | `--fault-injected` | `#D55E00` 3px outline | Seeded fault marker |
| Natural fault | `--fault-natural` | `#0072B2` dashed outline | Unseeded breakdown |
| Series obs | `--series-sensor` | `#0072B2` | Process observation line |
| Series current | `--series-current` | `#CC79A7` | Motor current line |
| Focus | `--focus-ring` | `#0072B2` 2px offset | Keyboard focus, always visible |

Rules: Okabe-Ito colors encode machine/state meaning ONLY, never
decoration. Exception (user-directed): rail nav icons carry fixed
per-tab token colors as identifiers. Every colored value also prints
as text (numbers never color-only). Contrast targets AAA (tokens ship
contrast annotations).

## 3. Typography

| Level | Stack | Size | Usage |
|---|---|---|---|
| Display | `--font-display` ("Press Start 2P") | 20–28px | Page titles only, sparingly |
| UI | `--font-ui` ("Pixelify Sans") | 14–16px | Body, buttons, nav |
| Data/mono | `--font-data` ("VT323") | 14–20px | Readouts, tables, claims, code |

Rules: max two stacks per screen (UI + data; display for titles only).
VT323 renders small — data text never below 14px. Uppercase micro-labels
(`.px-h2` pattern, letter-spacing) are the systematic "technical label".

## 4. Spacing & Layout

Base unit `--unit: 4px`. Scale: 4 / 8 / 12 / 16 / 24 / 32. Shell pages are
full-bleed (`sim-shell` grid); reading pages (reports detail, ML cards)
cap at `max-inline-size: 72ch`. Breakpoints: rail collapses under 1024px;
single column at 375px with no horizontal scroll of primary content.

Scroll ownership (named per page): shell = fixed sidenav, main scrolls.
Detection = list-detail: queue pane and detail pane each own their scroll
(`min-block-size: 0` on both). Live = fixed canvas, rail scrolls.
Metrics/ML = document scroll.

## 5. Components

Existing (codified as-is): `KpiStrip` tile, `TopologyView` canvas,
`MachinePanel` faceplate, `StripChart` (two series + state band),
`EventFeed` row (glyph + text, never glyph-only), `BufferBars`,
`ControlsBar`, `NarrationBar`, `DiagnosisCard` (verdict/root/onset/cited
claims/action), `DossierView` (`<details>` disclosure), `AbstainBanner`.

New primitives (this project):

### IncidentQueueRow
- Structure: status glyph + machine + family badge + stage pills + conf readout.
- Variants: firing / decided / abstained (reason-coded) / selected.
- States: default, hover (lift 2px), selected (inset bevel + left bar), live-updating (pulse dot), empty (queue idle text).
- A11y: real `<button>`/row semantics, arrow-key navigation, aria-live polite announces new rows.
- Motion: enter slide+fade 200ms; stage pill flip on advance. Scroll owner: queue pane.
### StageStepper
- Structure: horizontal step nodes fired→candidates→ranked→retraced→gated→card/abstain with connectors; current node pulses.
- States: done / current / pending / skipped-gated; abstain branch renders the reason badge, never a dead end.
- A11y: `ol` + `aria-current="step"`. Motion: connector fill via transform scaleX; node pulse via opacity.
### EvidenceCard
- Structure: claim text + value + evidence-id chip (click → machine/step) + cited trace mini-list; full card per incident on Reports.
- States: default, chip-hover, selected-chip. Motion: none except chip press. Extends `causal-card` classes.
### CoverageCurve (SVG, no chart lib)
- Structure: risk-coverage polyline + budget line at 0.30 + operating-point marker with n/CI label.
- States: static; hover marker shows exact numbers as text. Text always present beside the curve.
### ModelCard
- Structure: head name, status badge (SHIP/STRUCK/CLOSED/scoped), operating numbers, consumes→emits line, verdict one-liner, struck ledger link where applicable.
### VerdictBadge
- Variants: decided-RUN/down/etc, abstain + reason code, struck. Always text, color is redundant coding only.

## 6. Motion & Interaction

CSS only — no motion library (bundle decision: pixel steps() and short
fades cover every needed mechanism; recorded here, not revisitable
without a proposal). GPU properties only (`transform`, `opacity`).

| Token | Value | Usage |
|---|---|---|
| `--motion-enter` | 200ms ease-out | Queue rows, cards, banners |
| `--motion-pulse` | 1200ms steps(2) infinite | Live dots, fault outlines, current stage |
| `--motion-flow` | 2400ms linear infinite | Topology edge flow (background-position) |
| `--motion-count` | 600ms rAF | Metric count-ups |
| `--motion-press` | 100ms ease-out | Buttons, chips |

Mechanism lineage (beui.dev): `animated-badge` → pulse dot;
`notification-stack` → queue row enter; `bouncy-accordion` → `<details>`
reveal (opacity fade only, no height animation); `number` → count-up.
Rules: motion maps to state change or it ships static.
`prefers-reduced-motion: reduce` kills flow/pulse/count, keeps opacity
fades and every state still readable statically.

## 7. Depth & Surface

Strategy: borders + hard offset shadow (existing). `--border-2px/4px`
ink edges; `--shadow-card: 4px 0 0 ink-950`; sunken wells use
`--shadow-inset`. No blur anywhere. Raised = offset shadow; selected =
inset bevel + amber left bar.

## 8. Accessibility Constraints & Accepted Debt

WCAG AAA target (tokens annotated). Focus ring always visible. Queue,
stepper, cards keyboard-reachable. Reduced motion honored (§6). No emojis
as icons — SVG (inline, currentColor) everywhere.

| Item | Location | Why accepted | Owner / Exit |
|---|---|---|---|
| DiagnosisLoader null default | `/live` rail | No packet endpoint yet | This project: `/episode/:id/diagnosis` (DONE — fetches, null-safe fallback retained) |
| LeftRail emoji icons | shell | Predates system | This project: SVG `Icon` set (DONE) |
| System numbers in two places | `data/system-metrics.json` + `ml/MLPage.tsx` | Single source not yet generated at build | Keep in sync by hand; both carry lineage headers |
| No VBAT/perf audit yet | all pages | Build first | Post-build Lighthouse pass |
