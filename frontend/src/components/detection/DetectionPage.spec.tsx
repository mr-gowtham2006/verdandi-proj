// Detection tab specs: queue synthesis (recorded fixtures only), stage
// stepper advance, abstain reason mapping, view states, keyboard walk,
// reduced-motion CSS. No DOM env: renderToStaticMarkup + pure functions.
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import decidedFixture from "../../test/fixtures/diagnosis-seed777.json";
import abstainFixture from "../../test/fixtures/diagnosis-abstain.json";
import { DetectionView } from "./DetectionPage";
import type { DetectionViewProps } from "./DetectionPage";
import {
  describeAbstain,
  filterAttempts,
  formatConfidence,
  nextIndex,
  pipelineStages,
  synthesizeSnapshot,
} from "./queue";

const HERE = dirname(fileURLToPath(import.meta.url));

const DECIDED_BODY = {
  trigger: 190,
  report: {
    root: "A0",
    abstain: null,
    paths: [
      [["A0", "B9"], 0.789],
      [["B9"], 0.211],
    ],
    confidence: { top1: 0.940342449817933, tau: 0.739 },
  },
  packet: (decidedFixture as { packet: unknown }).packet,
  decision: (decidedFixture as { decision: unknown }).decision,
};

const ABSTAIN_BODY = {
  trigger: null,
  report: { root: null, abstain: "silent-clean", paths: [], confidence: {} },
  packet: (abstainFixture as { packet: unknown }).packet,
  decision: (abstainFixture as { decision: unknown }).decision,
};

function viewProps(over: Partial<DetectionViewProps> = {}): DetectionViewProps {
  const snap = synthesizeSnapshot("ep-test", DECIDED_BODY);
  if (snap === null) throw new Error("decided body must synthesize");
  return {
    phase: "ready",
    episodeId: "ep-test",
    attempts: snap.attempts,
    totalDecided: 2,
    totalAbstained: 0,
    filter: "all",
    onFilter: vi.fn(),
    stages: snap.stages,
    selectedId: snap.attempts[0]?.id ?? null,
    onSelect: vi.fn(),
    detail:
      snap.packet !== null && snap.card !== null && snap.attempts[0] !== undefined
        ? { attempt: snap.attempts[0], packet: snap.packet, card: snap.card, dossier: snap.dossier }
        : null,
    announce: "2 detection attempts",
    onRetry: vi.fn(),
    ...over,
  };
}

describe("detection queue synthesis", () => {
  it("renders one row per trace candidate for a decided episode", () => {
    const snap = synthesizeSnapshot("ep-1", DECIDED_BODY);
    expect(snap).not.toBeNull();
    if (snap === null) throw new Error("must synthesize");
    expect(snap.abstained).toBe(false);
    expect(snap.attempts.map((a) => a.machine)).toEqual(["A0", "B9"]);
    expect(snap.attempts.every((a) => a.verdict === "decided")).toBe(true);
    // Root row carries top-1; the other row carries its ranked path prob.
    expect(snap.attempts[0]?.confidence).toBeCloseTo(0.94, 2);
    expect(snap.attempts[1]?.confidence).toBeCloseTo(0.789, 3);
    expect(snap.card?.verdict).toBe("decided");
    expect(snap.dossier?.nodes).toHaveLength(2);
  });

  it("keeps abstains as rows instead of dropping them", () => {
    const snap = synthesizeSnapshot("ep-2", ABSTAIN_BODY);
    expect(snap).not.toBeNull();
    if (snap === null) throw new Error("must synthesize");
    expect(snap.abstained).toBe(true);
    expect(snap.attempts).toHaveLength(1);
    expect(snap.attempts[0]?.verdict).toBe("abstained");
    expect(snap.attempts[0]?.abstainReason).toBe("silent-clean");
  });

  it("fails closed on malformed payloads (page shows unreachable, never blank)", () => {
    expect(synthesizeSnapshot("ep-x", null)).toBeNull();
    expect(synthesizeSnapshot("ep-x", { trigger: "soon" })).toBeNull();
    expect(synthesizeSnapshot("ep-x", { trigger: 5, packet: { id: 7 } })).toBeNull();
  });

  it("yields an abstain row when the packet itself is null (gate-unavailable)", () => {
    const snap = synthesizeSnapshot("ep-g", {
      trigger: 150,
      report: { root: null, abstain: "gate-unavailable", paths: [], confidence: {} },
      packet: null,
      decision: { verdict: "abstain" },
    });
    expect(snap).not.toBeNull();
    if (snap === null) throw new Error("must synthesize");
    expect(snap.attempts).toHaveLength(1);
    expect(snap.attempts[0]?.abstainReason).toBe("gate-unavailable");
    expect(snap.card).toBeNull();
  });
});

describe("stage stepper", () => {
  it("advances fired..gated..card for a decided packet", () => {
    const snap = synthesizeSnapshot("ep-1", DECIDED_BODY);
    if (snap === null) throw new Error("must synthesize");
    const byKey = Object.fromEntries(snap.stages.map((s) => [s.key, s]));
    expect(byKey["fired"]?.state).toBe("done");
    expect(byKey["candidates"]?.state).toBe("done");
    expect(byKey["ranked"]?.state).toBe("done");
    expect(byKey["retraced"]?.state).toBe("done");
    expect(byKey["gated"]?.state).toBe("done");
    expect(byKey["terminal"]?.state).toBe("done");
    expect(byKey["terminal"]?.terminalKind).toBe("card");
  });

  it("parks at the abstain branch with gated skipped", () => {
    const snap = synthesizeSnapshot("ep-2", ABSTAIN_BODY);
    if (snap === null) throw new Error("must synthesize");
    const byKey = Object.fromEntries(snap.stages.map((s) => [s.key, s]));
    expect(byKey["fired"]?.state).toBe("pending");
    expect(byKey["gated"]?.state).toBe("skipped");
    expect(byKey["terminal"]?.terminalKind).toBe("abstain");
    expect(byKey["terminal"]?.state).toBe("current");
  });

  it("marks a failed gate as current (attention), not done", () => {
    const stages = pipelineStages({
      trigger: 100,
      nTrace: 2,
      nPaths: 1,
      top1: 0.2,
      tau: 0.739,
      abstained: true,
      terminalKind: "abstain",
    });
    expect(stages.find((s) => s.key === "gated")?.state).toBe("current");
  });
});

describe("abstain reason mapping", () => {
  it.each([
    ["silent-clean", "SILENT CLEAN"],
    ["low-recall", "LOW RECALL"],
    ["low-confidence-calibrated", "LOW CONFIDENCE"],
    ["single-node", "SINGLE NODE"],
    ["decoupled-delay", "DECOUPLED DELAY"],
    ["gate-unavailable", "GATE UNAVAILABLE"],
  ])("maps served code %s", (code, label) => {
    const got = describeAbstain(code);
    expect(got.code).toBe(code);
    expect(got.label).toBe(label);
    expect(got.blurb.length).toBeGreaterThan(0);
  });

  it("echoes unknown codes verbatim instead of a generic banner", () => {
    const got = describeAbstain("weird-future-code");
    expect(got.code).toBe("weird-future-code");
    expect(got.label).toContain("WEIRD");
  });
});

describe("filter + keyboard walk", () => {
  it("filters decided / abstained / all", () => {
    const snap = synthesizeSnapshot("ep-1", DECIDED_BODY);
    const abst = synthesizeSnapshot("ep-2", ABSTAIN_BODY);
    if (snap === null || abst === null) throw new Error("must synthesize");
    const mixed = [...snap.attempts, ...abst.attempts];
    expect(filterAttempts(mixed, "all")).toHaveLength(3);
    expect(filterAttempts(mixed, "decided")).toHaveLength(2);
    expect(filterAttempts(mixed, "abstained")).toHaveLength(1);
  });

  it("walks rows and clamps at the ends", () => {
    expect(nextIndex(0, 1, 3)).toBe(1);
    expect(nextIndex(2, 1, 3)).toBe(2);
    expect(nextIndex(0, -1, 3)).toBe(0);
    expect(nextIndex(9, -1, 3)).toBe(1);
    expect(nextIndex(0, 1, 0)).toBe(0);
  });

  it("formats confidence readouts, never blank", () => {
    expect(formatConfidence(0.940342)).toBe("0.940");
    expect(formatConfidence(null)).toBe("—");
  });
});

describe("DetectionView states", () => {
  it("renders decided rows with stage pills and a live region", () => {
    const html = renderToStaticMarkup(createElement(DetectionView, viewProps()));
    expect(html).toContain('data-testid="det-queue"');
    expect(html).toContain('data-testid="det-row-ev-A0"');
    expect(html).toContain('data-testid="det-row-ev-B9"');
    expect(html).toContain('aria-live="polite"');
    expect(html).toContain("2 detection attempts");
    expect(html).toContain("diagnosis-card");
    expect(html).toContain("diagnosis-dossier");
    for (const pill of ["fired", "candidates", "ranked", "retraced", "gated", "card"]) {
      expect(html).toContain(pill);
    }
  });

  it("renders the mapped abstain reason badge, not a generic banner", () => {
    const snap = synthesizeSnapshot("ep-2", ABSTAIN_BODY);
    if (snap === null || snap.attempts[0] === undefined) throw new Error("must synthesize");
    const html = renderToStaticMarkup(
      createElement(
        DetectionView,
        viewProps({
          attempts: snap.attempts,
          totalDecided: 0,
          totalAbstained: 1,
          stages: snap.stages,
          selectedId: snap.attempts[0].id,
          detail: { attempt: snap.attempts[0], packet: snap.packet, card: null, dossier: snap.dossier },
        }),
      ),
    );
    expect(html).toContain('data-testid="det-reason"');
    expect(html).toContain("SILENT CLEAN");
    expect(html).toContain("no onset at or after step 100");
    expect(html).toContain("diagnosis-abstain");
  });

  it("loading, empty, and bridge-unreachable states are explicit", () => {
    const loading = renderToStaticMarkup(
      createElement(DetectionView, viewProps({ phase: "loading", attempts: [], detail: null })),
    );
    expect(loading).toContain('data-testid="det-loading"');
    expect(loading).not.toContain("det-queue");

    const empty = renderToStaticMarkup(
      createElement(
        DetectionView,
        viewProps({ attempts: [], totalDecided: 2, totalAbstained: 0, filter: "abstained", detail: null, selectedId: null }),
      ),
    );
    expect(empty).toContain('data-testid="det-empty"');
    expect(empty).toContain("no abstained attempts");

    const down = renderToStaticMarkup(
      createElement(DetectionView, viewProps({ phase: "unreachable", attempts: [], detail: null, selectedId: null })),
    );
    expect(down).toContain('data-testid="det-unreachable"');
    expect(down).toContain('data-testid="det-retry"');
  });
});

describe("detection reduced motion", () => {
  it("pins rows and pills static under prefers-reduced-motion", () => {
    const css = readFileSync(resolve(HERE, "detection.css"), "utf8");
    expect(css).toContain("@media (prefers-reduced-motion: reduce)");
    const tail = css.slice(css.indexOf("@media (prefers-reduced-motion: reduce)"));
    expect(tail).toContain("animation: none");
    expect(tail).not.toMatch(/#[0-9a-fA-F]{3,8}/);
  });

  it("uses tokens only, no raw hex anywhere in the tab CSS", () => {
    const css = readFileSync(resolve(HERE, "detection.css"), "utf8");
    expect(css).not.toMatch(/#[0-9a-fA-F]{3,8}/);
  });
});
