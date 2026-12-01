import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import ReportsPage from "./ReportsPage";
import { renderCardMarkdown } from "./markdown";
import {
  buildCardView,
  parseDiagnosisDecision,
  parseDiagnosisPacket,
} from "../diagnosis/parse";
import decidedFixture from "../../test/fixtures/diagnosis-seed777.json";
import abstainFixture from "../../test/fixtures/diagnosis-abstain.json";

const HERE = dirname(fileURLToPath(import.meta.url));
const css = readFileSync(resolve(HERE, "reports.css"), "utf8");

const DECIDED_PACKET = (decidedFixture as { packet: unknown }).packet;
const DECIDED_DECISION = (decidedFixture as { decision: unknown }).decision;
const ABSTAIN_PACKET = (abstainFixture as { packet: unknown }).packet;
const ABSTAIN_DECISION = (abstainFixture as { decision: unknown }).decision;

function mustParse(packetJson: unknown, decisionJson: unknown) {
  const packet = parseDiagnosisPacket(packetJson);
  const decision = parseDiagnosisDecision(decisionJson);
  expect(packet).not.toBeNull();
  expect(decision).not.toBeNull();
  if (packet === null || decision === null) throw new Error("fixture must parse");
  return { packet, decision, card: buildCardView(packet, decision) };
}

describe("reports page (frozen evidence cards)", () => {
  it("decided card renders every claim with its evidence id", () => {
    const { card } = mustParse(DECIDED_PACKET, DECIDED_DECISION);
    expect(card.claims.length).toBeGreaterThan(0);
    const html = renderToStaticMarkup(createElement(ReportsPage, {}));
    for (const claim of card.claims) {
      expect(html).toContain(`data-testid="diagnosis-chip-${claim.evidence_id}"`);
      expect(html).toContain(claim.text);
    }
    expect(html).toContain("reports-card-det-777-190");
  });

  it("abstain card shows the abstain reason and no chips", () => {
    const { card } = mustParse(ABSTAIN_PACKET, ABSTAIN_DECISION);
    expect(card.verdict).toBe("abstain");
    const html = renderToStaticMarkup(
      createElement(ReportsPage, {
        incidents: [{ packet: ABSTAIN_PACKET, decision: ABSTAIN_DECISION }],
      }),
    );
    expect(html).toContain('data-testid="diagnosis-abstain-reason"');
    expect(html).not.toContain("diagnosis-chip-");
  });

  it("markdown export pins the decided card.md shape", () => {
    const { card, packet } = mustParse(DECIDED_PACKET, DECIDED_DECISION);
    expect(renderCardMarkdown(card, packet)).toBe(
      [
        "# Incident det-777-190",
        "",
        "- root: **A0**",
        "- severity: SEV3 (family breakdown)",
        "- confidence: 0.940342449817933 (machine_prob 0.940342449817933)",
        "- scope: `decided` via template",
        "- packet: `det-777-190`",
        "",
        "## Claims (each cites packet evidence)",
        "",
        "- origin: A0 `ev-A0`",
        "- onset: 185 `ev-A0`",
        "- causal path: A0->B9 `path-0`",
        "",
        "- action: inspect root machine",
        "",
      ].join("\n"),
    );
  });

  it("markdown export pins the abstain card.md shape", () => {
    const { card, packet } = mustParse(ABSTAIN_PACKET, ABSTAIN_DECISION);
    expect(renderCardMarkdown(card, packet)).toBe(
      [
        "# Incident det-777-190",
        "",
        "**ABSTAIN** -- collect more evidence",
        "",
        "- reason: `abstain`",
        "- scope: `abstain_low_conf`",
        "- coverage: covered=false conf=— tau=—",
        "- packet: `det-777-190`",
        "",
      ].join("\n"),
    );
  });

  it("incident index jumps to every card", () => {
    const html = renderToStaticMarkup(createElement(ReportsPage, {}));
    const hrefs = [...html.matchAll(/href="#(report-[^"]+)"/g)].map((m) => m[1]);
    const ids = [...html.matchAll(/<article[^>]*\sid="([^"]+)"/g)].map((m) => m[1]);
    expect(ids.length).toBeGreaterThan(0);
    expect(hrefs).toEqual(ids);
  });

  it("reports css uses tokens only and respects reduced motion", () => {
    const own = css.slice(css.indexOf("@import") + 1);
    expect(own).not.toMatch(/#[0-9a-fA-F]{3,8}\b/);
    expect(css).toContain("@media (prefers-reduced-motion: reduce)");
  });
});
