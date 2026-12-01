import { useState } from "react";
import type { DemoPreset } from "../controls/presets";
import { BASELINE_PRESET, DEMO_PRESETS } from "../controls/presets";

export interface ScenarioLauncher {
  readonly onLaunch: (seed: number, preset: DemoPreset) => void;
  readonly launching: boolean;
}

interface ScenarioDrawerProps {
  readonly open: boolean;
  readonly onClose: () => void;
  readonly launcher: ScenarioLauncher;
}

/** Seed parsing with a safe fallback (unit-tested pure function). */
export function resolveSeed(seedText: string): number {
  const seed = Number.parseInt(seedText, 10);
  return Number.isInteger(seed) && seed >= 0 ? seed : 777;
}

/** Hook-free preset list: directly callable in tests (same pattern as
 * ErrorBoundary's render-then-walk specs). */
export function ScenarioList(props: {
  readonly seedText: string;
  readonly launching: boolean;
  readonly onLaunch: (seed: number, preset: DemoPreset) => void;
}): React.JSX.Element {
  const seed = resolveSeed(props.seedText);
  return (
    <>
      <div className="vd-drawer__row">
        <span className="vd-drawer__label" aria-hidden="true">
          SEED {seed}
        </span>
        <button
          type="button"
          className="px-btn"
          data-testid="scenario-launch-clean"
          disabled={props.launching}
          onClick={() => props.onLaunch(seed, BASELINE_PRESET)}
        >
          {props.launching ? "…" : "Launch clean"}
        </button>
      </div>
      <ol className="vd-drawer__list">
        {DEMO_PRESETS.map((p) => (
          <li key={p.id} className="vd-drawer__card" data-testid={`scenario-preset-${p.id}`}>
            <div className="vd-drawer__card-head">
              <span className="vd-drawer__title">{p.title}</span>
              <span className="vd-drawer__badge">{p.badge}</span>
            </div>
            <p className="vd-drawer__desc">{p.description}</p>
            <button
              type="button"
              className="px-btn"
              data-testid={`scenario-launch-${p.id}`}
              disabled={props.launching}
              onClick={() => props.onLaunch(seed, p)}
            >
              {props.launching ? "…" : "Load scenario"}
            </button>
          </li>
        ))}
      </ol>
    </>
  );
}

/** Hook-free dialog shell: directly callable in tests. */
export function ScenarioShell(props: {
  readonly title: string;
  readonly label: string;
  readonly onClose: () => void;
  readonly children: React.ReactNode;
}): React.JSX.Element {
  return (
    <aside
      className="vd-drawer"
      data-testid="scenario-drawer"
      role="dialog"
      aria-modal="false"
      aria-label={props.label}
    >
      <div className="vd-drawer__header">
        <span className="px-h2">{props.title}</span>
        <button type="button" className="px-btn" data-testid="scenario-close" onClick={props.onClose} aria-label={`Close ${props.label.toLowerCase()}`}>
          ✕
        </button>
      </div>
      {props.children}
    </aside>
  );
}

/** Scenario drawer: pick a demo scenario (or a clean seed) and launch it.
 * Pure view over props — the parent wires startNewEpisode. */
export function ScenarioDrawer({ open, onClose, launcher }: ScenarioDrawerProps): React.JSX.Element | null {
  const [seedText, setSeedText] = useState("777");
  if (!open) return null;
  return (
    <ScenarioShell title="Scenario" label="Scenario launcher" onClose={onClose}>
      <p className="vd-drawer__lede">
        Launch a scripted episode. Same four scenarios as the Anomalies page — faults inject at fixed ticks on seed 777 unless you change the seed.
      </p>
      <label className="vd-drawer__label">
        SEED
        <input
          className="vd-drawer__input"
          data-testid="scenario-seed"
          inputMode="numeric"
          value={seedText}
          onChange={(e) => setSeedText(e.target.value)}
        />
      </label>
      <ScenarioList seedText={seedText} launching={launcher.launching} onLaunch={launcher.onLaunch} />
    </ScenarioShell>
  );
}
