import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const HERE = dirname(fileURLToPath(import.meta.url));

describe("system-metrics.json (bundled, hand-written)", () => {
  const raw = readFileSync(resolve(HERE, "../../data/system-metrics.json"), "utf8");
  const doc = JSON.parse(raw) as {
    metrics: Array<Record<string, unknown>>;
    curve: Array<{ coverage: number; risk: number }>;
    budgetLine: { risk: number };
  };

  it("parses and every metric carries lineage", () => {
    expect(doc.metrics.length).toBeGreaterThan(0);
    for (const m of doc.metrics) {
      expect(String(m["label"]).length).toBeGreaterThan(0);
      expect(m["value"]).toBeDefined();
      expect(String(m["n"]).length).toBeGreaterThan(0);
      expect(String(m["source"]).length).toBeGreaterThan(0);
      expect(String(m["status"]).length).toBeGreaterThan(0);
    }
  });

  it("pins the headline operating numbers verbatim", () => {
    const byLabel = (l: string) => doc.metrics.find((m) => m["label"] === l);
    expect(byLabel("frozen sentinel retrieval")?.["value"]).toBe(0.8);
    expect(byLabel("stage-2 LambdaRank votable-only top-1 (RERUN 2026-11-25 seed=0)")?.["value"]).toBe(0.667);
    expect(byLabel("meta-gate scoped point (selective accuracy)")?.["value"]).toBe(0.743);
    expect(byLabel("meta-gate scoped point (selective accuracy)")?.["coverage"]).toBe(0.111);
    expect(byLabel("selective E2E gate-conditional (WITHDRAWN teacher tau=0.739)")?.["value"]).toBe(0.625);
    expect(byLabel("SWAT-2015 frozen detector head, segment hit")?.["value"]).toBe("35/35");
  });

  it("curve is monotone risk-coverage with budget at 0.30", () => {
    expect(doc.budgetLine.risk).toBe(0.3);
    for (let i = 1; i < doc.curve.length; i++) {
      const prev = doc.curve[i - 1];
      const cur = doc.curve[i];
      expect(prev).toBeDefined();
      expect(cur).toBeDefined();
      expect(cur!.coverage).toBeLessThan(prev!.coverage);
      expect(cur!.risk).toBeLessThan(prev!.risk);
    }
  });
});
