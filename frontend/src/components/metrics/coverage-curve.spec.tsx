import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { CoverageCurve } from "./CoverageCurve";

describe("CoverageCurve (shared risk-coverage SVG)", () => {
  const html = renderToStaticMarkup(<CoverageCurve />);

  it("renders the risk-coverage polyline and the budget line at 0.30", () => {
    expect(html).toContain("<polyline");
    expect(html).toContain("budget 0.30");
  });

  it("renders operating-point markers with n/CI text labels (never color-only)", () => {
    expect(html).toContain("ranker pooled 0.578@0.294");
    expect(html).toContain("n=2100 tau=0.187");
    expect(html).toContain("meta-gate 0.111@acc 0.743");
    expect(html).toContain("n=665 k=74 lowCI 0.633");
    expect(html).toContain("selective 0.020@0.625 SUPERSEDED");
    expect(html).toContain("n=400 (8 covered) CI 0.31-0.86");
  });

  it("exposes a text equivalent for assistive tech", () => {
    expect(html).toContain("aria-label");
    expect(html).toContain("role=\"img\"");
  });
});
