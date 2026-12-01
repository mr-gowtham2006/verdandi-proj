import type { FaultDraft } from "./types";

export interface DemoPreset {
  readonly id: string;
  readonly title: string;
  readonly badge: string;
  readonly description: string;
  readonly seed: number;
  readonly faults: readonly FaultDraft[];
}

/** The four demo scenarios (shared by the Anomalies page and the Scenario drawer). */
export const BASELINE_PRESET: DemoPreset = {
  id: "baseline",
  title: "1. Baseline (Natural Wear Only)",
  badge: "NOMINAL",
  description: "Seed 777 nominal run: zero synthetic faults, natural Poisson MTTF mechanical wear only.",
  seed: 777,
  faults: [],
};

export const DEMO_PRESETS: readonly DemoPreset[] = [
  BASELINE_PRESET,
  {
    id: "sensor-drift-bias",
    title: "2. Sensor Drift & Bias Storm",
    badge: "SENSOR FAULTS",
    description: "Injected calibration drift on A2 (t=130) and DC offset bias on B1 (t=165).",
    seed: 777,
    faults: [
      { id: "f-drift-a2", faultClass: "drift", origin: "A2", t0: 130, dur: 25, extra: {} },
      { id: "f-bias-b1", faultClass: "bias", origin: "B1", t0: 165, dur: 20, extra: {} },
    ],
  },
  {
    id: "quality-rework",
    title: "3. Quality Defect & Rework Loop",
    badge: "QUALITY REJECTS",
    description: "Assembly tolerance failure on ASM2 (t=140), triggering defect diversion to RWK0 Rework Bay.",
    seed: 777,
    faults: [
      { id: "f-quality-asm2", faultClass: "quality", origin: "ASM2", t0: 140, dur: 25, extra: {} },
    ],
  },
  {
    id: "multi-fault-storm",
    title: "4. Multi-Anomaly Industrial Storm",
    badge: "5 FAULT CLASSES",
    description: "Composite scenario: Sensor Drift (A2), Sensor Bias (B1), Cycle Delay (C2), Quality (ASM2), Stoppage (C6).",
    seed: 777,
    faults: [
      { id: "f-drift-a2", faultClass: "drift", origin: "A2", t0: 130, dur: 25, extra: {} },
      { id: "f-bias-b1", faultClass: "bias", origin: "B1", t0: 165, dur: 20, extra: {} },
      { id: "f-delay-c2", faultClass: "delay", origin: "C2", t0: 195, dur: 22, extra: {} },
      { id: "f-quality-asm2", faultClass: "quality", origin: "ASM2", t0: 225, dur: 25, extra: {} },
      { id: "f-down-c6", faultClass: "breakdown", origin: "C6", t0: 260, dur: 20, extra: {} },
    ],
  },
];
