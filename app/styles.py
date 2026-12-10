"""Timmy's Touch v4.8.0 (Morning Fjord, Operate Mode) CSS styling for AppSentry."""

from __future__ import annotations

import streamlit as st

TIMMY_MORNING_FJORD_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..600;1,9..40,400&family=Newsreader:ital,opsz,wght@0,6..72,400..500;1,6..72,400&display=swap');

:root {
  color-scheme: light;

  /* Atmospheric Surfaces (Morning Fjord) */
  --bg-0: #edf3f2;
  --bg-1: #e3ecea;
  --bg-elevated: #f7fbfa;
  --bg-2: #d8e4e2;
  --bg-well: #d8e4e2;
  --bg-3: #cce0dc;
  --horizon-tint: oklch(0.82 0.05 215 / 0.32);

  /* Optical Frosted Perspex Tokens */
  --glass-fill: oklch(0.985 0.006 205 / 0.54);
  --glass-menu-fill: oklch(0.985 0.006 205 / 0.85);
  --glass-fill-hover: oklch(0.99 0.006 205 / 0.66);
  --glass-well: oklch(0.88 0.016 205 / 0.46);
  --glass-rim-bright: oklch(1 0 0 / 0.86);
  --glass-rim-soft: oklch(1 0 0 / 0.34);
  --glass-shade-bottom: oklch(0.25 0.02 215 / 0.08);
  --glass-blur-frost: 20px;
  --glass-saturate: 175%;

  /* Quiet Translucent Boundaries */
  --border-subtle: oklch(0.25 0.02 215 / 0.10);
  --border-frame: oklch(0.25 0.02 215 / 0.14);
  --border-control: #5d7478;
  --border-strong: #354a50;

  /* Ink */
  --fg-0: #14252c;
  --fg-1: #293d45;
  --fg-2: #465d66;

  /* Single Accent + Soft Native Signal */
  --accent: #185d78;
  --accent-hover: #124b62;
  --accent-ink: #f5faf9;
  --accent-soft: oklch(0.68 0.08 220 / 0.16);
  --accent-signal: #9e6b58;

  /* Semantic Status (6px dots, risk meter fill, and chart bars only) */
  --status-ok: #3d6953;
  --status-warn: #7a5526;
  --status-err: #9c353a;

  /* Quiet Palette-Native Alert Wells */
  --alert-info-bg: #e3ecea;
  --alert-info-border: oklch(0.25 0.02 215 / 0.13);
  --alert-info-fg: #14252c;
  --alert-err-bg: #eee3e4;
  --alert-err-border: oklch(0.38 0.08 20 / 0.24);
  --alert-err-fg: #4f1a1e;

  /* Same-Polarity Tonal Cushion */
  --plate-solid: #dfe9e8;
  --plate-ink: #14252c;

  /* Whisper-Light 3-Layer Ring Shadows */
  --shadow-card:
    0px 0px 0px 1px oklch(0.25 0.02 215 / 0.06),
    0px 1px 2px -1px oklch(0.25 0.02 215 / 0.06),
    0px 6px 14px -4px oklch(0.25 0.02 215 / 0.05);
  --shadow-card-hover:
    0px 0px 0px 1px oklch(0.25 0.02 215 / 0.10),
    0px 3px 8px -2px oklch(0.25 0.02 215 / 0.08),
    0px 10px 15px -5px oklch(0.25 0.02 215 / 0.07);
  --shadow-pill:
    0px 0px 0px 1px oklch(0.25 0.02 215 / 0.07),
    0px 1px 3px 0px oklch(0.25 0.02 215 / 0.06);
  --shadow-well: inset 0px 1px 2px oklch(0.25 0.02 215 / 0.06);
  --shadow-glass:
    0px 8px 14px -6px var(--glass-shade-bottom),
    inset 0px 1px 0px var(--glass-rim-bright),
    inset 0px -1px 0px var(--glass-shade-bottom);
  --shadow-dropdown:
    0px 0px 0px 1px oklch(0.25 0.02 215 / 0.10),
    0px 14px 30px -8px oklch(0.25 0.02 215 / 0.16),
    inset 0px 1px 0px var(--glass-rim-bright);

  /* Typography */
  --font-display: "Newsreader", Georgia, serif;
  --font-sans: "DM Sans", system-ui, -apple-system, sans-serif;
  --font-mono: ui-monospace, "SFMono-Regular", "Cascadia Code", Menlo, monospace;

  /* Concentric Radii */
  --radius-pill: 9999px;
  --radius-control: 12px;
  --radius-card: 16px;
  --radius-housing: 24px;

  /* Spatial Rhythm */
  --shell-pad-block: clamp(1rem, 2vw, 1.5rem);
  --shell-pad-inline: clamp(1rem, 3.5vw, 2.5rem);
  --card-pad: clamp(1.05rem, 1.8vw, 1.35rem);
  --group-gap: clamp(0.85rem, 1.6vw, 1.15rem);

  /* Spring Motion Curves */
  --ease-silk: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-exit: cubic-bezier(0.4, 0, 1, 1);
  --spring-pop: linear(0, 0.018, 0.069 3.2%, 0.256 7.4%, 0.562 12.6%, 0.849 17.8%, 1.042 23%, 1.127 27.6%, 1.139 31.2%, 1.098 36.8%, 1.034 43.5%, 0.993 50.2%, 0.984 55.8%, 0.993 64%, 1.002 74%, 1);
  --spring-glide: linear(0, 0.014, 0.054 3%, 0.208 7.2%, 0.485 12.6%, 0.774 18.2%, 0.984 23.8%, 1.078 28.8%, 1.095 32.6%, 1.066 38.4%, 1.02 45.4%, 0.994 52.6%, 0.991 58.8%, 0.998 68%, 1);
  --dur-press: 100ms;
  --dur-fast: 170ms;
  --dur-calm: 280ms;
  --dur-spring: 420ms;
  --dur-glide: 480ms;
}

/* ==========================================================================
   CANVAS & VIEWPORT SAFE-ZONE SHELL
   ========================================================================== */
html,
body,
.stApp,
[data-testid="stAppViewContainer"] {
  background-color: var(--bg-0) !important;
  color: var(--fg-0);
  font-family: var(--font-sans);
}

.stApp {
  background-image: radial-gradient(110% 55% at 50% 0%, var(--horizon-tint), transparent 72%);
  background-repeat: no-repeat;
}

header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stHeaderActionElements"] {
  display: none !important;
}

.block-container {
  max-width: 1180px !important;
  width: 100% !important;
  padding-top: var(--shell-pad-block) !important;
  padding-bottom: 2.5rem !important;
  padding-left: var(--shell-pad-inline) !important;
  padding-right: var(--shell-pad-inline) !important;
}

.stApp p,
.stApp li,
.stApp label,
.stApp span:not([data-testid="stIconMaterial"]),
.stApp div {
  font-family: var(--font-sans);
}

.stApp code,
.stApp pre {
  font-family: var(--font-mono);
}

.stApp h1,
.stApp h2 {
  font-family: var(--font-display);
  font-weight: 400;
  color: var(--fg-0);
  letter-spacing: -0.02em;
}

::selection {
  background: var(--accent);
  color: var(--accent-ink);
}

:focus-visible {
  outline: 2px solid var(--accent) !important;
  outline-offset: 2px !important;
}

/* ==========================================================================
   OPTICAL FROSTED PERSPEX (.timmy-frosted-glass)
   ========================================================================== */
.timmy-frosted-glass {
  position: relative;
  isolation: isolate;
  border: 1px solid transparent;
  background-color: var(--glass-fill);
  -webkit-backdrop-filter: blur(var(--glass-blur-frost)) saturate(var(--glass-saturate));
  backdrop-filter: blur(var(--glass-blur-frost)) saturate(var(--glass-saturate));
  box-shadow: var(--shadow-glass);
  transition: background-color var(--dur-calm) var(--ease-silk), box-shadow var(--dur-calm) var(--ease-silk), transform var(--dur-calm) var(--ease-silk);
}

.timmy-frosted-glass::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  padding: 1px;
  background: linear-gradient(
    135deg,
    var(--glass-rim-bright) 0%,
    transparent 38%,
    transparent 64%,
    var(--glass-rim-soft) 100%
  );
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  pointer-events: none;
  z-index: 1;
}

.timmy-frosted-glass::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  pointer-events: none;
  opacity: 0.032;
  mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23g)'/%3E%3C/svg%3E");
  z-index: 1;
}

@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .timmy-frosted-glass {
    background-color: var(--bg-elevated);
  }
}

/* ==========================================================================
   STREAMLIT 1.68 WIDGET OVERRIDES (ZERO FRAMEWORK BLEED)
   ========================================================================== */
[data-testid="stTabs"] [role="tablist"],
[data-testid="stTabs"] [data-baseweb="tab-list"] {
  display: inline-flex !important;
  flex-wrap: wrap !important;
  width: fit-content !important;
  max-width: 100% !important;
  gap: 4px !important;
  padding: 4px !important;
  background-color: var(--bg-well) !important;
  border-radius: var(--radius-pill) !important;
  box-shadow: var(--shadow-well) !important;
  border-bottom: none !important;
  margin-bottom: 1rem !important;
}

[data-testid="stTabs"] .react-aria-SelectionIndicator,
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {
  display: none !important;
}

[data-testid="stTabs"] [role="tab"],
[data-testid="stTabs"] [data-baseweb="tab"] {
  min-height: 44px !important;
  padding: 0 1.125rem !important;
  border-radius: var(--radius-pill) !important;
  color: var(--fg-2) !important;
  background-color: transparent !important;
  font-family: var(--font-sans) !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  border: 0 !important;
  border-bottom: 0 !important;
  white-space: nowrap !important;
  transition: color var(--dur-calm) var(--ease-silk), background-color var(--dur-calm) var(--ease-silk), box-shadow var(--dur-calm) var(--ease-silk), transform var(--dur-spring) var(--spring-pop) !important;
}

[data-testid="stTabs"] [role="tab"]::after,
[data-testid="stTabs"] [role="tab"]::before {
  display: none !important;
}

[data-testid="stTabs"] [role="tab"][aria-selected="true"],
[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {
  background-color: var(--bg-elevated) !important;
  color: var(--fg-0) !important;
  font-weight: 600 !important;
  box-shadow: var(--shadow-pill) !important;
}

[data-testid="stTabs"] [role="tab"] p,
[data-testid="stTabs"] [data-baseweb="tab"] p {
  margin: 0 !important;
  font-family: inherit !important;
  font-size: inherit !important;
  font-weight: inherit !important;
  color: inherit !important;
}

/* Equal-height columns & surgical card styling */
[data-testid="stHorizontalBlock"] {
  align-items: stretch !important;
  gap: var(--group-gap) !important;
}

[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
  display: flex !important;
  flex-direction: column !important;
  min-width: 0 !important;
}

@media (max-width: 768px) {
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
  }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    width: 100% !important;
    flex: 1 1 100% !important;
  }
}

@media (max-width: 600px) {
  [data-testid="stTabs"] [role="tablist"],
  [data-testid="stTabs"] [data-baseweb="tab-list"] {
    border-radius: var(--radius-card) !important;
    width: 100% !important;
  }
}

[data-testid="stColumn"] > [data-testid="stVerticalBlock"],
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] {
  height: 100% !important;
  flex: 1 1 auto !important;
}

.st-key-card_upload,
.st-key-card_indicators,
.st-key-card_explanation,
.st-key-card_detail_shap,
.st-key-card_detail_tech {
  background-color: var(--bg-elevated) !important;
  border: 1px solid transparent !important;
  border-radius: var(--radius-card) !important;
  box-shadow: var(--shadow-card) !important;
  padding: var(--card-pad) !important;
  height: 100% !important;
}

/* Pill Buttons */
button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="baseButton-primary"] {
  background-color: var(--accent) !important;
  color: var(--accent-ink) !important;
  border: 1px solid transparent !important;
  border-radius: var(--radius-pill) !important;
  font-family: var(--font-sans) !important;
  font-size: 0.875rem !important;
  font-weight: 600 !important;
  min-height: 44px !important;
  padding: 0 1.25rem !important;
  box-shadow: var(--shadow-pill) !important;
  transition: transform var(--dur-spring) var(--spring-pop), background-color var(--dur-calm) var(--ease-silk), box-shadow var(--dur-calm) var(--ease-silk) !important;
}

button[kind="primary"] p,
[data-testid="stBaseButton-primary"] p,
[data-testid="baseButton-primary"] p {
  color: var(--accent-ink) !important;
  font-weight: 600 !important;
}

button[kind="secondary"],
[data-testid="stBaseButton-secondary"],
[data-testid="baseButton-secondary"],
.stDownloadButton button[kind="secondary"],
[data-testid="stFileUploaderDropzone"] button {
  background-color: var(--bg-elevated) !important;
  color: var(--fg-0) !important;
  border: 1px solid var(--border-control) !important;
  border-radius: var(--radius-pill) !important;
  font-family: var(--font-sans) !important;
  font-size: 0.875rem !important;
  font-weight: 600 !important;
  min-height: 44px !important;
  padding: 0 1.2rem !important;
  transition: transform var(--dur-spring) var(--spring-pop), background-color var(--dur-calm) var(--ease-silk), box-shadow var(--dur-calm) var(--ease-silk) !important;
}

button[kind="primary"]:not(:disabled):active,
[data-testid="stBaseButton-primary"]:not(:disabled):active,
[data-testid="baseButton-primary"]:not(:disabled):active,
button[kind="secondary"]:not(:disabled):active,
[data-testid="stBaseButton-secondary"]:not(:disabled):active,
[data-testid="baseButton-secondary"]:not(:disabled):active,
.stDownloadButton button:not(:disabled):active {
  transform: translateY(1px) scaleX(1.02) scaleY(0.95) !important;
  transition-duration: var(--dur-press) !important;
}

@media (hover: hover) and (pointer: fine) {
  button[kind="primary"]:not(:disabled):hover,
  [data-testid="stBaseButton-primary"]:not(:disabled):hover,
  [data-testid="baseButton-primary"]:not(:disabled):hover {
    background-color: var(--accent-hover) !important;
  }
  button[kind="secondary"]:not(:disabled):hover,
  [data-testid="stBaseButton-secondary"]:not(:disabled):hover,
  [data-testid="baseButton-secondary"]:not(:disabled):hover,
  .stDownloadButton button[kind="secondary"]:not(:disabled):hover,
  [data-testid="stFileUploaderDropzone"] button:not(:disabled):hover {
    background-color: var(--bg-3) !important;
  }
}

/* Centered File Uploader Dropzone */
[data-testid="stFileUploaderDropzone"] {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
  gap: 0.55rem !important;
  background-color: var(--bg-well) !important;
  border: 1px solid var(--border-control) !important;
  border-radius: var(--radius-control) !important;
  padding: 1.35rem 1.25rem !important;
  box-shadow: var(--shadow-well) !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  text-align: center !important;
  margin-right: 0 !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] div,
[data-testid="stFileUploaderDropzoneInstructions"] span {
  color: var(--fg-0) !important;
  text-align: center !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] small {
  color: var(--fg-2) !important;
  text-align: center !important;
}

/* Selectbox & Frosted Popover Menu */
[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"],
[data-baseweb="select"] > div {
  min-height: 45px !important;
  background-color: var(--bg-well) !important;
  color: var(--fg-0) !important;
  border: 1px solid var(--border-control) !important;
  border-radius: var(--radius-control) !important;
  box-shadow: var(--shadow-well) !important;
  padding-inline-end: 0.75rem !important;
}

[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:focus-within {
  border-color: var(--border-strong) !important;
  box-shadow: 0 0 0 2px var(--accent-soft), var(--shadow-well) !important;
}

[data-testid="stSelectbox"] input,
[data-baseweb="select"] input {
  min-height: 44px !important;
  font-size: 1rem !important;
  color: var(--fg-0) !important;
}

[data-testid="stSelectbox"] button {
  min-height: 44px !important;
  min-width: 44px !important;
}

.react-aria-Popover,
[data-baseweb="popover"] > div,
div[data-baseweb="menu"],
ul[role="listbox"],
[role="listbox"] {
  background-color: var(--glass-menu-fill) !important;
  -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
  backdrop-filter: blur(24px) saturate(180%) !important;
  border-radius: var(--radius-card) !important;
  padding: 6px !important;
  border: 1px solid var(--border-frame) !important;
  box-shadow: var(--shadow-dropdown) !important;
  color: var(--fg-0) !important;
}

[role="option"],
li[role="option"] {
  border-radius: 10px !important;
  min-height: 40px !important;
  padding: 0.5rem 0.75rem !important;
  color: var(--fg-0) !important;
  font-family: var(--font-sans) !important;
  font-size: 0.875rem !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"],
li[role="option"]:hover,
li[role="option"][aria-selected="true"] {
  background-color: var(--accent-soft) !important;
  font-weight: 600 !important;
}

/* Toggle & Checkbox Touch Targets */
[data-testid="stCheckbox"] label {
  min-height: 44px !important;
  display: flex !important;
  align-items: center !important;
  color: var(--fg-1) !important;
}

/* Override Stock Streamlit Alerts */
[data-testid="stAlert"] {
  background-color: var(--alert-info-bg) !important;
  color: var(--alert-info-fg) !important;
  border: 1px solid var(--alert-info-border) !important;
  border-radius: var(--radius-control) !important;
  box-shadow: none !important;
}

[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
  background-color: var(--alert-err-bg) !important;
  color: var(--alert-err-fg) !important;
  border: 1px solid var(--alert-err-border) !important;
}

/* JSON Well */
[data-testid="stJson"] {
  background-color: var(--bg-well) !important;
  border-radius: var(--radius-control) !important;
  padding: 0.75rem 1rem !important;
}

/* ==========================================================================
   APPSENTRY COMPACT WIREFRAME PRIMITIVES
   ========================================================================== */
.appsentry-topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  border-radius: var(--radius-card);
  padding: 0.65rem 1.15rem;
  margin-bottom: 0.75rem;
}

.appsentry-brand {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.6rem;
  color: var(--accent);
}

.appsentry-brand svg {
  align-self: center;
  flex-shrink: 0;
}

.appsentry-brand-title {
  font-family: var(--font-display);
  font-size: 1.3rem;
  font-weight: 500;
  line-height: 1.1;
  color: var(--fg-0);
  margin: 0;
}

.appsentry-brand-tagline {
  font-family: var(--font-sans);
  font-size: 0.85rem;
  color: var(--fg-2);
  margin: 0;
}

.appsentry-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.5rem;
  padding-bottom: 0.6rem;
  margin-bottom: 0.8rem;
  border-bottom: 1px solid var(--border-subtle);
}

.appsentry-card-title {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 1.175rem;
  line-height: 1.25;
  letter-spacing: -0.015em;
  color: var(--fg-0);
  margin: 0;
}

.appsentry-card-meta {
  font-family: var(--font-sans);
  font-size: 0.8125rem;
  color: var(--fg-2);
  margin: 0;
}

.appsentry-upload-divider {
  border-top: 1px solid var(--border-subtle);
  margin: 0.65rem 0 0.45rem 0;
}

.timmy-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-items: stretch;
  gap: var(--group-gap);
  margin-bottom: var(--group-gap);
}

.timmy-kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  align-items: stretch;
  gap: var(--group-gap);
  margin-bottom: var(--group-gap);
}

.timmy-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: var(--card-pad);
  background-color: var(--bg-elevated);
  border: 1px solid transparent;
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-card);
  margin-bottom: var(--group-gap);
}

.timmy-grid-2 > .timmy-card,
.timmy-kpi-grid > .timmy-card {
  margin-bottom: 0;
}

.appsentry-card-kicker {
  font-family: var(--font-sans);
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--fg-2);
  margin: 0 0 0.5rem 0;
}

.appsentry-card-copy {
  font-family: var(--font-sans);
  font-size: 0.925rem;
  line-height: 1.62;
  color: var(--fg-1);
  max-width: 68ch;
  margin: 0;
}

.timmy-status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-subtle);
  background-color: var(--glass-well);
  color: var(--fg-0);
  font-family: var(--font-sans);
  font-size: 0.8125rem;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

.timmy-dot {
  width: 6px;
  height: 6px;
  border-radius: var(--radius-pill);
  flex-shrink: 0;
  background-color: var(--accent);
}

.dot-ok {
  background-color: var(--status-ok);
}

.dot-warn {
  background-color: var(--status-warn);
}

.dot-err {
  background-color: var(--status-err);
}

.dot-accent {
  background-color: var(--accent);
}

.appsentry-score-inline {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--fg-0);
}

.appsentry-kpi-value {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 1.65rem;
  font-weight: 600;
  line-height: 1.15;
  color: var(--fg-0);
  margin: 0 0 0.25rem 0;
}

.appsentry-kpi-sub {
  font-family: var(--font-sans);
  font-size: 0.8125rem;
  color: var(--fg-2);
  margin: 0;
}

.appsentry-meter-track {
  width: 100%;
  height: 8px;
  border-radius: var(--radius-pill);
  background-color: var(--bg-well);
  box-shadow: var(--shadow-well);
  overflow: hidden;
  margin: 0.75rem 0 0.4rem 0;
}

.appsentry-meter-fill {
  height: 100%;
  border-radius: var(--radius-pill);
  transition: width var(--dur-glide) var(--spring-glide);
}

.fill-ok {
  background-color: var(--status-ok);
}

.fill-warn {
  background-color: var(--status-warn);
}

.fill-err {
  background-color: var(--status-err);
}

.appsentry-meter-note {
  font-size: 0.8125rem;
  color: var(--fg-2);
  font-variant-numeric: tabular-nums;
  margin: 0;
}

/* Key-Value Ledger (<dl>) */
.timmy-ledger {
  margin: 0;
  padding: 0;
}

.timmy-ledger-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--border-subtle);
}

.timmy-ledger-row:last-child {
  border-bottom: 0;
  padding-bottom: 0;
}

.timmy-ledger-row dt {
  font-size: 0.875rem;
  color: var(--fg-2);
  flex-shrink: 0;
}

.timmy-ledger-row dd {
  margin: 0;
  font-variant-numeric: tabular-nums;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--fg-0);
  text-align: right;
  min-width: 0;
  overflow-wrap: anywhere;
}

.timmy-hash-inline {
  display: inline-block;
  max-width: 100%;
  overflow-x: auto;
  white-space: nowrap;
  background-color: var(--bg-well);
  border: 1px solid var(--border-subtle);
  padding: 2px 8px;
  border-radius: 6px;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--fg-1);
  vertical-align: middle;
}

/* Same-Polarity Guidance Callout */
.appsentry-guidance {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  margin-top: 0.85rem;
  margin-bottom: 1rem;
  padding: 0.8rem 1rem;
  border-radius: var(--radius-control);
  background-color: var(--plate-solid);
  border: 1px solid var(--border-subtle);
  color: var(--plate-ink);
  font-size: 0.875rem;
  font-weight: 500;
  line-height: 1.5;
}

.appsentry-guidance .timmy-dot {
  margin-top: 0.42rem;
}

/* Proportional Data Table */
.timmy-table-wrap {
  width: 100%;
  overflow-x: auto;
}

.timmy-table {
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 0.865rem;
}

.timmy-table th {
  text-align: left;
  padding: 0.55rem 0.65rem;
  border-bottom: 1px solid var(--border-subtle);
  color: var(--fg-2);
  font-size: 0.8125rem;
  font-weight: 600;
  white-space: nowrap;
}

.timmy-table td {
  padding: 0.55rem 0.65rem;
  border-bottom: 1px solid var(--border-subtle);
  color: var(--fg-0);
  vertical-align: top;
  line-height: 1.45;
}

.timmy-table tr:last-child td {
  border-bottom: 0;
}

.timmy-table tr.is-primary-row td {
  background-color: var(--accent-soft);
  font-weight: 600;
}

/* Quiet Inline Notice & Unboxed Footnote */
.appsentry-notice {
  padding: 0.65rem 1rem;
  border-radius: var(--radius-control);
  border: 1px solid var(--alert-info-border);
  background-color: var(--alert-info-bg);
  color: var(--alert-info-fg);
  font-size: 0.85rem;
  line-height: 1.5;
  margin-bottom: var(--group-gap);
}

.appsentry-footnote {
  border-top: 1px solid var(--border-subtle);
  padding-top: 0.85rem;
  margin-top: 1.15rem;
  color: var(--fg-2);
  font-size: 0.8125rem;
  line-height: 1.6;
  max-width: 78ch;
}

@media (max-width: 768px) {
  .timmy-grid-2 {
    grid-template-columns: minmax(0, 1fr);
  }
}

/* ==========================================================================
   ACCESSIBILITY GUARDS (REDUCED MOTION & REDUCED TRANSPARENCY)
   ========================================================================== */
@media (prefers-reduced-transparency: reduce) {
  .timmy-frosted-glass,
  .react-aria-Popover,
  [role="listbox"],
  [data-baseweb="popover"] > div,
  div[data-baseweb="menu"],
  ul[role="listbox"] {
    background-color: var(--bg-elevated) !important;
    -webkit-backdrop-filter: none !important;
    backdrop-filter: none !important;
    box-shadow: var(--shadow-card) !important;
  }
  .timmy-frosted-glass::after {
    display: none !important;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
</style>
"""


def inject_styles() -> None:
    """Inject Timmy's Touch v4.8.0 (Morning Fjord, Operate mode) styles into Streamlit."""
    st.markdown(TIMMY_MORNING_FJORD_CSS, unsafe_allow_html=True)
