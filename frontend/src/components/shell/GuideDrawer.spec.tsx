import { describe, expect, it, vi } from "vitest";
import type { ReactElement, ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { GuideDrawer } from "./GuideDrawer";
import { DEMO_PRESETS } from "../controls/presets";

describe("presets module (shared Anomalies + Scenario drawer)", () => {
  it("keeps the four scenario ids stable", () => {
    expect(DEMO_PRESETS.map((p) => p.id)).toEqual([
      "baseline",
      "sensor-drift-bias",
      "quality-rework",
      "multi-fault-storm",
    ]);
  });
});

describe("GuideDrawer", () => {
  it("renders nothing when closed", () => {
    const html = renderToStaticMarkup(<MemoryRouter><GuideDrawer open={false} onClose={() => undefined} /></MemoryRouter>);
    expect(html).toBe("");
  });

  it("covers pages, states, and abstain meaning", () => {
    const html = renderToStaticMarkup(<MemoryRouter><GuideDrawer open onClose={() => undefined} /></MemoryRouter>);
    for (const name of ["Live View", "Anomalies", "Detection", "Reports", "Metrics", "ML Models"]) {
      expect(html).toContain(name);
    }
    for (const state of ["RUN", "STARVED", "FULL", "DOWN"]) {
      expect(html).toContain(state);
    }
    expect(html).toContain("abstain");
  });

  it("close button calls onClose", () => {
    const onClose = vi.fn();
    const tree = GuideDrawer({ open: true, onClose });
    const stack: ReactNode[] = [tree];
    let handler: (() => void) | undefined;
    while (stack.length > 0) {
      const cur = stack.pop();
      if (cur !== null && typeof cur === "object" && "type" in cur && "props" in cur) {
        const e2 = cur as ReactElement<{ onClick?: () => void; "data-testid"?: string; children?: ReactNode }>;
        if (e2.props["data-testid"] === "guide-close" && typeof e2.props.onClick === "function") handler = e2.props.onClick;
        const kids = e2.props.children;
        if (Array.isArray(kids)) stack.push(...kids);
        else if (kids !== undefined && kids !== null) stack.push(kids);
      }
    }
    expect(handler).toBeDefined();
    handler!();
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
