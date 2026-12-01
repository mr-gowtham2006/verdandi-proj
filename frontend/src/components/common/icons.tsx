// Shared pixel icon set: inline SVG, stroke currentColor, 16px grid,
// square caps. No emoji anywhere (DESIGN.md §8).
import type { JSX, ReactNode } from "react";

export const ICON_NAMES = [
  "live",
  "anomalies",
  "detection",
  "reports",
  "metrics",
  "ml",
  "help",
  "scenario",
] as const;

export type IconName = (typeof ICON_NAMES)[number];

export interface IconProps {
  readonly name: IconName;
  readonly size?: number | undefined;
}

/** Per-icon chrome color (existing tokens only — user override of the
 *  "Okabe-Ito for state only" rule, DESIGN.md §8: rail identifiers). */
const ICON_COLORS: Record<IconName, string> = {
  live: "var(--state-run)",
  anomalies: "var(--fault-injected)",
  detection: "var(--state-starved)",
  reports: "var(--paper-50)",
  metrics: "var(--state-blocked)",
  ml: "var(--series-current)",
  help: "var(--text-light)",
  scenario: "var(--paper-300)",
};

export function Icon({ name, size = 16 }: IconProps): JSX.Element {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.5}
      strokeLinecap="square"
      aria-hidden="true"
      focusable="false"
      data-testid={`icon-${name}`}
      style={{ color: ICON_COLORS[name] }}
    >
      {PATHS[name]}
    </svg>
  );
}

const PATHS: Record<IconName, ReactNode> = {
  live: (
    <>
      <rect x="2" y="3" width="12" height="10" />
      <path d="M7 6.5v3l2.5-1.5Z" />
      <path d="M6 15h4" />
    </>
  ),
  anomalies: (
    <>
      <path d="M8 2l6 11H2Z" />
      <path d="M8 6.5V10" />
      <path d="M8 12.4v.2" />
    </>
  ),
  detection: (
    <>
      <circle cx="8" cy="8" r="4.5" />
      <path d="M8 1v2.5M8 12.5V15M1 8h2.5M12.5 8H15" />
      <path d="M8 7.5v1" />
    </>
  ),
  reports: (
    <>
      <path d="M4 1.5h4.5L12 5v9.5H4Z" />
      <path d="M8.5 1.5V5H12" />
      <path d="M6 8h4M6 10.5h4" />
    </>
  ),
  metrics: (
    <>
      <path d="M1.5 14.5h13" />
      <path d="M4 14V9.5M8 14V5.5M12 14V8" />
    </>
  ),
  ml: (
    <>
      <circle cx="3.5" cy="3.5" r="1.75" />
      <circle cx="12.5" cy="3.5" r="1.75" />
      <circle cx="8" cy="12.5" r="1.75" />
      <path d="M4.75 4.75 7 11M11.25 4.75 9 11M5.25 3.5h5.5" />
    </>
  ),
  help: (
    <>
      <path d="M5.8 5.8A2.6 2.6 0 1 1 9.2 8c-.8.3-1.7.9-1.7 1.8v.4" />
      <path d="M7.5 13.2v.3" />
    </>
  ),
  scenario: (
    <>
      <circle cx="8" cy="8" r="2.25" />
      <path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.4 3.4l1.4 1.4M11.2 11.2l1.4 1.4M12.6 3.4l-1.4 1.4M4.8 11.2l-1.4 1.4" />
    </>
  ),
};
