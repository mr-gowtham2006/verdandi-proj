import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DiagnosisLoader, fetchDiagnosis } from "./DiagnosisLoader";
import decidedFixture from "../../test/fixtures/diagnosis-seed777.json";

const PACKET = (decidedFixture as { packet: unknown }).packet;
const DECISION = (decidedFixture as { decision: unknown }).decision;

describe("DiagnosisLoader fetch mode", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("null episode renders nothing (default-off preserved)", () => {
    expect(renderToStaticMarkup(<DiagnosisLoader episodeId={null} />)).toBe("");
  });

  it("fixture packet renders the decided card", () => {
    const html = renderToStaticMarkup(
      <DiagnosisLoader packetJson={PACKET} decisionJson={DECISION} />,
    );
    expect(html).toContain("diagnosis-card");
    expect(html).toContain("det-777-190");
  });

  it("fetchDiagnosis hits /episode/{id}/diagnosis and returns packet + decision", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ packet: PACKET, decision: DECISION }),
    });
    vi.stubGlobal("fetch", fetchMock);
    const body = await fetchDiagnosis("http://localhost:8000", "ep-1");
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(String(fetchMock.mock.calls[0]?.[0])).toBe(
      "http://localhost:8000/episode/ep-1/diagnosis",
    );
    expect(body?.packet).toEqual(PACKET);
    expect(body?.decision).toEqual(DECISION);
  });

  it("fetchDiagnosis returns null when the bridge is unreachable", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new Error("connection refused")),
    );
    await expect(fetchDiagnosis("http://localhost:8000", "ep-1")).resolves.toBeNull();
  });

  it("fetchDiagnosis returns null on non-200", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ ok: false, json: async () => null }),
    );
    await expect(fetchDiagnosis("http://localhost:8000", "ep-1")).resolves.toBeNull();
  });
});
