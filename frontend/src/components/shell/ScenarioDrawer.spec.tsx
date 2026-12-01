import { describe, expect, it, vi } from "vitest";
import type { ReactElement, ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { DEMO_PRESETS } from "../controls/presets";
import { resolveSeed, ScenarioDrawer, ScenarioList, ScenarioShell } from "./ScenarioDrawer";

function findButtons(node: ReactNode, testIdPrefix: string): Array<() => void> {
  const out: Array<() => void> = [];
  const stack: ReactNode[] = [node];
  while (stack.length > 0) {
    const cur = stack.pop();
    if (cur !== null && typeof cur === "object" && "type" in cur && "props" in cur) {
      const el = cur as ReactElement<{ children?: ReactNode; onClick?: () => void; "data-testid"?: string }>;
      const tid = String(el.props["data-testid"] ?? "");
      if (typeof el.type === "string" && tid.startsWith(testIdPrefix) && typeof el.props.onClick === "function") {
        out.push(el.props.onClick);
      }
      const kids = el.props.children;
      if (Array.isArray(kids)) stack.push(...kids);
      else if (kids !== undefined && kids !== null) stack.push(kids);
    }
  }
  return out;
}

describe("resolveSeed", () => {
  it("parses non-negative integers, falls back to 777", () => {
    expect(resolveSeed("777")).toBe(777);
    expect(resolveSeed("42")).toBe(42);
    expect(resolveSeed("abc")).toBe(777);
    expect(resolveSeed("-3")).toBe(777);
    expect(resolveSeed("")).toBe(777);
  });
});

describe("ScenarioDrawer", () => {
  it("renders nothing when closed", () => {
    const html = renderToStaticMarkup(
      <ScenarioDrawer open={false} onClose={() => undefined} launcher={{ onLaunch: () => undefined, launching: false }} />,
    );
    expect(html).toBe("");
  });

  it("lists all four presets", () => {
    const html = renderToStaticMarkup(
      <ScenarioDrawer open onClose={() => undefined} launcher={{ onLaunch: () => undefined, launching: false }} />,
    );
    for (const p of DEMO_PRESETS) {
      expect(html).toContain(`scenario-preset-${p.id}`);
      expect(html).toContain(`scenario-launch-${p.id}`);
    }
  });

  it("preset launch button calls onLaunch with seed + preset", () => {
    const onLaunch = vi.fn();
    const tree = ScenarioList({ seedText: "777", launching: false, onLaunch });
    const [first] = findButtons(tree, "scenario-launch-");
    expect(first).toBeDefined();
    first!();
    expect(onLaunch).toHaveBeenCalledTimes(1);
    const [seed, preset] = onLaunch.mock.calls[0] as [number, { id: string }];
    expect(seed).toBe(777);
    expect(typeof preset.id).toBe("string");
  });

  it("clean launch passes the baseline preset", () => {
    const onLaunch = vi.fn();
    const tree = ScenarioList({ seedText: "99", launching: false, onLaunch });
    const [clean] = findButtons(tree, "scenario-launch-clean");
    expect(clean).toBeDefined();
    clean!();
    expect(onLaunch).toHaveBeenCalledWith(99, expect.objectContaining({ id: "baseline" }));
  });

  it("close button calls onClose", () => {
    const onClose = vi.fn();
    const tree = ScenarioShell({ title: "Scenario", label: "Scenario launcher", onClose, children: null });
    const [close] = findButtons(tree, "scenario-close");
    expect(close).toBeDefined();
    close!();
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
