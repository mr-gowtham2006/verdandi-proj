import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import { useTwinStream } from "../../sim/TwinStreamProvider";
import { Icon } from "../common/icons";
import { SPEEDS, T_TOTAL } from "../controls/types";
import { ScenarioDrawer } from "./ScenarioDrawer";
import { GuideDrawer } from "./GuideDrawer";
import type { DemoPreset } from "../controls/presets";
import "./shell.css";

export function TopBar(): React.JSX.Element {
  const location = useLocation();
  const {
    source,
    episodeId,
    scenarioOpen,
    setScenarioOpen,
    guideOpen,
    setGuideOpen,
    hasVisitedGuide,
    markGuideVisited,
    startNewEpisode,
    jumpToStep,
    stepPrevEvent,
    stepNextEvent,
    faults,
  } = useTwinStream();

  const [copied, setCopied] = useState(false);

  // Derive current page title from pathname
  const pageTitle =
    location.pathname === "/anomalies"
      ? "Anomaly Detection"
      : location.pathname === "/detection"
        ? "Detection"
        : location.pathname === "/reports"
          ? "Reports"
          : location.pathname === "/metrics"
            ? "Plant Metrics"
            : location.pathname === "/ml"
              ? "ML Models"
              : "Live View";

  const cursor = Math.max(0, source.cursor);
  const playing = source.playing;
  const speed = source.speed;
  const bufferedMax = source.rowCount > 0 ? source.rowCount - 1 : 0;
  const scrubMax = Math.min(T_TOTAL - 1, bufferedMax);
  const scrubValue = Math.min(cursor, scrubMax);
  const canScrub = source.rowCount > 0 && source.rowJson(0) !== undefined;

  const handleCopyEpisode = () => {
    if (!episodeId) return;
    navigator.clipboard?.writeText(episodeId);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleOpenGuide = () => {
    markGuideVisited();
    setGuideOpen(!guideOpen);
  };

  const handleLaunchPreset = (seed: number, preset: DemoPreset) => {
    void startNewEpisode(seed, [...preset.faults], true).then(() => {
      setScenarioOpen(false);
    });
  };

  // Esc closes whichever drawer is open.
  useEffect(() => {
    if (!scenarioOpen && !guideOpen) return undefined;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setScenarioOpen(false);
        setGuideOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [scenarioOpen, guideOpen, setScenarioOpen, setGuideOpen]);

  const shortEpisode = episodeId ? `${episodeId.slice(0, 8)}…` : "connecting…";

  // Calculate fault windows for timeline markers
  const faultRanges = faults.map((f) => ({
    id: f.id,
    startPercent: Math.min(100, Math.max(0, (f.t0 / T_TOTAL) * 100)),
    widthPercent: Math.min(100, Math.max(1, (f.dur / T_TOTAL) * 100)),
  }));

  return (
    <header
      className="vd-top-bar"
      data-testid="top-bar"
      aria-label="top transport bar"
    >
      <div className="vd-top-brand">
        <span className="vd-top-logo">VERDANDI</span>
        <span className="vd-top-divider">/</span>
        <h1 className="vd-top-page-title">{pageTitle}</h1>
      </div>

      <div className="vd-top-status">
        <div
          className={`vd-status-chip ${source.connected ? "is-live" : "is-offline"}`}
          data-testid="status-chip"
          title={`Simulation status: ${source.connected ? "Connected" : "Disconnected"}`}
        >
          <span className="vd-status-dot" aria-hidden="true" />
          <span className="vd-status-text">
            {source.connected ? "LIVE" : "DISCONNECTED"}
          </span>
          <span className="vd-status-step">
            step {cursor}/{T_TOTAL}
          </span>
        </div>

        <button
          type="button"
          className="vd-episode-chip"
          data-testid="episode-chip"
          onClick={handleCopyEpisode}
          title="Click to copy full Episode ID"
        >
          <span className="vd-ep-label">EP</span>
          <span className="vd-ep-value">{copied ? "COPIED!" : shortEpisode}</span>
        </button>
      </div>

      {/* Primary SCADA Transport Console */}
      <div
        className="vd-transport-bar"
        data-testid="transport-bar"
        role="region"
        aria-label="simulation transport controls"
      >
        <div className="vd-transport-buttons">
          <button
            type="button"
            className="vd-ctrl-btn"
            data-testid="topbar-step-prev-event"
            onClick={stepPrevEvent}
            disabled={!canScrub}
            title="Jump to previous event"
            aria-label="Jump to previous event"
          >
            |◄
          </button>
          <button
            type="button"
            className="vd-ctrl-btn"
            data-testid="topbar-step-back"
            onClick={() => {
              source.setPlaying(false);
              jumpToStep(Math.max(0, cursor - 1));
            }}
            disabled={!canScrub}
            title="Step backward one tick (-1)"
            aria-label="Step backward"
          >
            ◄
          </button>
          <button
            type="button"
            className={`vd-ctrl-btn vd-play-pause-btn ${playing ? "is-playing" : "is-paused"}`}
            data-testid="topbar-play-pause"
            onClick={() => {
              if (!playing && cursor >= T_TOTAL - 1) {
                jumpToStep(0);
                source.setPlaying(true);
              } else {
                source.setPlaying(!playing);
              }
            }}
            title={playing ? "Pause simulation" : "Play simulation"}
            aria-label={playing ? "Pause" : "Play"}
          >
            {playing ? "❚❚" : "►"}
          </button>
          <button
            type="button"
            className="vd-ctrl-btn"
            data-testid="topbar-step-fwd"
            onClick={() => {
              source.setPlaying(false);
              jumpToStep(Math.min(scrubMax, cursor + 1));
            }}
            disabled={!canScrub}
            title="Step forward one tick (+1)"
            aria-label="Step forward"
          >
            ►
          </button>
          <button
            type="button"
            className="vd-ctrl-btn"
            data-testid="topbar-step-next-event"
            onClick={stepNextEvent}
            disabled={!canScrub}
            title="Jump to next event"
            aria-label="Jump to next event"
          >
            ►|
          </button>
        </div>

        {/* Scrubber slider with fault window indicators */}
        <div className="vd-scrubber-container">
          <div className="vd-scrubber-track-wrap">
            <input
              type="range"
              min={0}
              max={scrubMax}
              value={scrubValue}
              onChange={(e) => {
                source.setPlaying(false);
                jumpToStep(Number(e.target.value));
              }}
              disabled={!canScrub}
              className="vd-scrubber-slider"
              data-testid="topbar-scrubber"
              aria-label="simulation step scrubber"
            />
            {faultRanges.map((fr) => (
              <span
                key={fr.id}
                className="vd-scrubber-fault-tick"
                style={{
                  left: `${fr.startPercent}%`,
                  width: `${fr.widthPercent}%`,
                }}
                title={`Fault window: ${fr.id}`}
              />
            ))}
          </div>
        </div>

        {/* Speed Segmented Control */}
        <div
          className="vd-speed-control"
          role="radiogroup"
          aria-label="simulation speed"
          data-testid="speed-control"
        >
          {SPEEDS.map((s) => (
            <button
              key={s}
              type="button"
              className={`vd-speed-btn ${speed === s ? "is-active" : ""}`}
              onClick={() => source.setSpeed(s)}
              aria-checked={speed === s}
              role="radio"
              data-testid={`speed-${s}x`}
              title={`${s}x speed (${s * 4} steps/sec)`}
            >
              {s}x
            </button>
          ))}
        </div>
      </div>

      <div className="vd-top-actions">
        <button
          type="button"
          className={`vd-action-btn ${scenarioOpen ? "is-active" : ""}`}
          data-testid="btn-scenario"
          onClick={() => setScenarioOpen(!scenarioOpen)}
          aria-expanded={scenarioOpen}
        >
          <Icon name="scenario" size={16} />
          <span>Scenario</span>
        </button>

        <button
          type="button"
          className={`vd-action-btn vd-guide-btn ${guideOpen ? "is-active" : ""}`}
          data-testid="btn-guide"
          onClick={handleOpenGuide}
          aria-expanded={guideOpen}
        >
          <Icon name="help" size={16} />
          <span>How it works</span>
          {!hasVisitedGuide && (
            <span
              className="vd-btn-pulse-dot"
              aria-label="new guide notice"
            />
          )}
        </button>
      </div>
      <ScenarioDrawer
        open={scenarioOpen}
        onClose={() => setScenarioOpen(false)}
        launcher={{
          onLaunch: (seed, preset) => handleLaunchPreset(seed, preset),
          launching: false,
        }}
      />
      <GuideDrawer open={guideOpen} onClose={() => setGuideOpen(false)} />
      {(scenarioOpen || guideOpen) && (
        <button
          type="button"
          aria-label="Close panel"
          data-testid="drawer-backdrop"
          className="vd-drawer-backdrop"
          onClick={() => {
            setScenarioOpen(false);
            setGuideOpen(false);
          }}
        />
      )}
    </header>
  );
}
