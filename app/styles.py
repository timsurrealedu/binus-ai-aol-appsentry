"""Timmy's Touch (Gruvbox Phosphor, Operate Mode) CSS styling for AppSentry."""

from __future__ import annotations

import streamlit as st

TIMMY_GRUVBOX_CSS = """
<style>
:root {
  --bg-0: #171512;
  --bg-1: #201d19;
  --bg-well: #282419;
  --bg-hover: #332e24;
  --border-frame: #8c7d65;
  --border-hairline: #463f33;
  --fg-0: #ebdbb2;
  --fg-1: #d5c4a1;
  --fg-2: #b2a288;
  --accent: #fabd2f;
  --accent-ink: #171512;
  --signal: #e86a2c;
  --teal: #78b0a0;
  --ok: #b8bb26;
  --err: #ff6b57;
}

.stApp {
  background-color: var(--bg-0);
  color: var(--fg-0);
}

.block-container {
  max-width: 1120px;
  padding-top: 1.5rem;
  padding-bottom: 2.5rem;
}

.appsentry-masthead {
  border: 2px solid var(--border-frame);
  border-top: 4px solid var(--signal);
  background-color: var(--bg-1);
  padding: 14px 18px;
  margin-bottom: 14px;
  border-radius: 2px;
}

.appsentry-masthead-kicker {
  font-family: monospace;
  font-size: 12px;
  letter-spacing: 0.08em;
  color: var(--accent);
  margin-bottom: 4px;
}

.appsentry-masthead-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--fg-0);
  margin: 0 0 4px 0;
}

.appsentry-masthead-sub {
  font-size: 14px;
  color: var(--fg-2);
  margin: 0;
}

.appsentry-bay {
  border: 1px solid var(--border-hairline);
  background-color: var(--bg-1);
  padding: 14px 16px;
  border-radius: 2px;
  margin-bottom: 12px;
}

.appsentry-well {
  border: 1px solid var(--border-frame);
  background-color: var(--bg-well);
  padding: 14px 16px;
  border-radius: 2px;
  margin-bottom: 12px;
}

.appsentry-bay-label {
  font-family: monospace;
  font-size: 12px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--fg-2);
  border-bottom: 1px solid var(--border-hairline);
  padding-bottom: 6px;
  margin-bottom: 10px;
}

.appsentry-mono {
  font-family: monospace;
  font-variant-numeric: tabular-nums;
}

.appsentry-tier-low {
  color: var(--ok);
  font-weight: 700;
  font-size: 20px;
}

.appsentry-tier-med {
  color: var(--accent);
  font-weight: 700;
  font-size: 20px;
}

.appsentry-tier-high {
  color: var(--err);
  font-weight: 700;
  font-size: 20px;
}

.appsentry-disclaimer {
  border: 1px solid var(--border-hairline);
  background-color: var(--bg-well);
  color: var(--fg-1);
  padding: 10px 14px;
  font-size: 13px;
  border-radius: 2px;
  margin-top: 10px;
}

.stButton > button, .stDownloadButton > button {
  border-radius: 2px !important;
  border: 1px solid var(--border-frame) !important;
  font-weight: 600 !important;
}

.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {
  outline: 2px solid var(--accent) !important;
  outline-offset: 2px !important;
}

div[data-testid="stTabs"] button {
  border-radius: 2px 2px 0 0 !important;
}
</style>
"""


def inject_styles() -> None:
    """Inject Gruvbox Phosphor Operate-mode styling into the Streamlit page."""
    st.markdown(TIMMY_GRUVBOX_CSS, unsafe_allow_html=True)
