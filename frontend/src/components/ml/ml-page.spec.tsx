import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { MLPage } from "./MLPage";

const CARDS = [
  "frozen sentinel",
  "stage-2 ranker",
  "calibration Platt",
  "meta-gate scoped",
  "trust gates per family",
  "tev",
  "phrasing verifier",
] as const;

describe("MLPage (mostly static ledger)", () => {
  const html = renderToStaticMarkup(<MLPage />);

  it("renders all seven model cards with status badges", () => {
    for (const name of CARDS) {
      expect(html).toContain(name);
    }
    expect(html).toContain("SHIP");
    expect(html).toContain("STRUCK");
    expect(html).toContain("CLOSED");
    expect(html).toContain("SCOPED");
    expect(html).toContain("PHRASING-ONLY");
  });

  it("labels struck items and links them to the struck ledger", () => {
    const struck = html.match(/STRUCK/g) ?? [];
    expect(struck.length).toBeGreaterThanOrEqual(3); // 2 cards + ledger entries
    expect(html).toContain('href="#struck-ledger"');
    expect(html).toContain('id="struck-ledger"');
  });

  it("renders pipeline strip, SOTA overlay with the not-a-leaderboard caveat, and consumes/emits lines", () => {
    expect(html).toContain("detect");
    expect(html).toContain("not a leaderboard");
    expect(html).toContain("consumes");
    expect(html).toContain("emits");
  });

  it("is static: no animation or motion hooks in the ML components", () => {
    expect(html).not.toContain("animation");
    expect(html).not.toContain("requestAnimationFrame");
  });
});
