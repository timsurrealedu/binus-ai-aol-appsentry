"""Timmy's Touch v5.3.0 (Morning Fjord / Velvet Orbit, Operate Mode) style & runtime loader."""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

FONTS_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=DM+Sans:ital,opsz,wght@0,9..40,400..600;1,9..40,400&"
    "family=Newsreader:ital,opsz,wght@0,6..72,400..500;1,6..72,400&display=swap');"
)


@lru_cache(maxsize=1)
def _load_bundle() -> tuple[str, str]:
    tokens_css = (ASSETS_DIR / "timmy-tokens.css").read_text(encoding="utf-8")
    appsentry_css = (ASSETS_DIR / "appsentry.css").read_text(encoding="utf-8")
    compact_css = "\n".join(
        line for line in f"{tokens_css}\n{appsentry_css}".splitlines() if line.strip()
    )
    timmy_ui_js = (ASSETS_DIR / "timmy-ui.js").read_text(encoding="utf-8")
    timmy_ui_b64 = base64.b64encode(timmy_ui_js.encode("utf-8")).decode("ascii")
    return compact_css, timmy_ui_b64


def inject_styles() -> None:
    """Inject Timmy's Touch v5.3.0 CSS tokens, AppSentry overrides, and TimmyUI runtime."""
    compact_css, timmy_ui_b64 = _load_bundle()

    st.markdown(f"<style>\n{FONTS_IMPORT}\n{compact_css}\n</style>", unsafe_allow_html=True)

    # Keep window.TimmyUI reference in parent document via same-origin st.iframe
    iframe_html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body>
<script>
(() => {{
  const pw = window.parent;
  const pd = pw.document;
  const root = pd.documentElement;
  try {{
    const hasSessionTheme = Boolean(pw.sessionStorage.getItem("timmy-theme"));
    const hasWindowTheme = typeof pw.name === "string" && pw.name.startsWith("timmy-nav:") && pw.name.includes('"theme"');
    if (!hasSessionTheme && !hasWindowTheme && !root.getAttribute("data-theme")) {{
      root.setAttribute("data-theme", "morning-fjord");
    }}
  }} catch {{
    if (!root.getAttribute("data-theme")) {{
      root.setAttribute("data-theme", "morning-fjord");
    }}
  }}

  if (!pw.TimmyUI) {{
    const rawBytes = Uint8Array.from(atob("{timmy_ui_b64}"), (c) => c.charCodeAt(0));
    const code = new TextDecoder().decode(rawBytes);
    const s = pd.createElement("script");
    s.id = "timmy-ui-runtime";
    s.textContent = code;
    pd.head.appendChild(s);
  }}

  const bindRiskSimulator = () => {{
    const sim = pd.querySelector("[data-appsentry-sim]");
    if (!sim || sim.dataset.simBound === "true") return;
    const rangeEl = sim.querySelector('input[type="range"]');
    if (!rangeEl || !pw.TimmyUI?.bindSlider) return;
    sim.dataset.simBound = "true";

    const lowPct = Number(sim.dataset.lowPct || 45);
    const highPct = Number(sim.dataset.highPct || 50);
    const scoreEl = sim.querySelector("[data-sim-score]");
    const dotEl = sim.querySelector("[data-sim-dot]");
    const tierEl = sim.querySelector("[data-sim-tier]");
    const fillEl = sim.querySelector("[data-sim-fill]");
    const noteEl = sim.querySelector("[data-sim-note]");

    const updateSim = (rawVal) => {{
      const val = Math.max(0, Math.min(100, Number(rawVal) || 0));
      if (scoreEl) scoreEl.textContent = `${{Math.round(val)}}%`;
      if (fillEl) {{
        fillEl.style.width = `${{Math.max(4, val).toFixed(1)}}%`;
        fillEl.classList.remove("fill-ok", "fill-warn", "fill-err");
      }}
      if (dotEl) dotEl.classList.remove("dot-ok", "dot-warn", "dot-err");

      if (val < lowPct) {{
        dotEl?.classList.add("dot-ok");
        fillEl?.classList.add("fill-ok");
        if (tierEl) tierEl.textContent = "Risiko Rendah";
        if (noteEl) noteEl.textContent = "Pola statis menyerupai aplikasi aman. Tetap pastikan unduhan berasal dari situs resmi penerbit.";
      }} else if (val < highPct) {{
        dotEl?.classList.add("dot-warn");
        fillEl?.classList.add("fill-warn");
        if (tierEl) tierEl.textContent = "Risiko Sedang";
        if (noteEl) noteEl.textContent = "Indikator campuran (misalnya utilitas tanpa tanda tangan digital). Verifikasi penerbit sebelum pemasangan.";
      }} else {{
        dotEl?.classList.add("dot-err");
        fillEl?.classList.add("fill-err");
        if (tierEl) tierEl.textContent = "Risiko Tinggi";
        if (noteEl) noteEl.textContent = "Kemiripan kuat dengan sampel berbahaya. Jangan jalankan di komputer usaha tanpa pemeriksaan ahli.";
      }}
    }};

    pw.TimmyUI.bindSlider(rangeEl, {{
      formatBubble: (v) => `${{Math.round(v)}}%`,
      onFrame: (_p, val) => updateSim(val)
    }});
    rangeEl.addEventListener("input", (e) => e.stopPropagation());
    rangeEl.addEventListener("change", (e) => e.stopPropagation());
    updateSim(rangeEl.value);
  }};

  if (!pw.__appsentryV53Bound) {{
    pw.__appsentryV53Bound = true;
    pw.__appsentryTabDir = "forward";

    pd.addEventListener("pointerdown", (e) => {{
      const tabBtn = e.target?.closest?.('[data-testid="stTabs"] [role="tab"]');
      if (!tabBtn) return;
      const tablist = tabBtn.closest('[role="tablist"]');
      if (!tablist) return;
      const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
      const prevIdx = tabs.findIndex((t) => t.getAttribute("aria-selected") === "true");
      const nextIdx = tabs.indexOf(tabBtn);
      if (prevIdx >= 0 && nextIdx >= 0 && prevIdx !== nextIdx) {{
        pw.__appsentryTabDir = nextIdx < prevIdx ? "back" : "forward";
      }}
      tablist._timmyDock?.previewTo?.(tabBtn);
    }}, true);

    pd.addEventListener("click", (e) => {{
      const copyBtn = e.target?.closest?.("[data-copy-sha]");
      if (copyBtn) {{
        const sha = copyBtn.getAttribute("data-copy-sha") || "";
        if (!sha) return;
        const finishCopy = () => {{
          copyBtn.dataset.swapped = "true";
          const labelEl = copyBtn.querySelector("[data-copy-label]");
          if (labelEl) labelEl.textContent = "Tersalin";
          pw.TimmyUI?.toast("SHA-256 disalin ke papan klip");
          pw.setTimeout(() => {{
            delete copyBtn.dataset.swapped;
            if (labelEl) labelEl.textContent = "Salin";
          }}, 1600);
        }};
        if (pw.navigator.clipboard?.writeText) {{
          pw.navigator.clipboard.writeText(sha).then(finishCopy).catch(finishCopy);
        }} else {{
          finishCopy();
        }}
        return;
      }}

      const checkRow = e.target?.closest?.("[data-check-row]");
      if (checkRow) {{
        const nextOn = checkRow.getAttribute("aria-checked") !== "true";
        checkRow.setAttribute("aria-checked", nextOn ? "true" : "false");
        const swapEl = checkRow.querySelector(".timmy-icon-swap");
        if (swapEl) {{
          if (nextOn) swapEl.setAttribute("data-swapped", "true");
          else swapEl.removeAttribute("data-swapped");
        }}
        const list = checkRow.closest(".switch-list");
        if (list) {{
          const allRows = Array.from(list.querySelectorAll("[data-check-row]"));
          if (allRows.length > 0 && allRows.every((r) => r.getAttribute("aria-checked") === "true")) {{
            pw.TimmyUI?.toast("Semua langkah verifikasi siap");
          }}
        }}
      }}
    }});

    if ("MutationObserver" in pw && pd.body) {{
      const reduced = pw.matchMedia("(prefers-reduced-motion: reduce)");
      const tabObs = new pw.MutationObserver((mutations) => {{
        for (const m of mutations) {{
          for (const node of m.addedNodes) {{
            if (node.nodeType !== 1) continue;
            if (node.matches?.('[data-testid="stTabs"] [role="tabpanel"]')) {{
              if (!reduced.matches && typeof node.animate === "function") {{
                const inX = pw.__appsentryTabDir === "back" ? "-14px" : "14px";
                node.animate(
                  [
                    {{ opacity: 0, transform: `translate3d(${{inX}}, 0, 0)` }},
                    {{ opacity: 1, transform: "translate3d(0, 0, 0)" }}
                  ],
                  {{ duration: 310, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "both" }}
                );
              }}
              pw.TimmyUI?.upgradeSliders(pd);
              bindRiskSimulator();
            }}
            if (
              node.matches?.("[data-appsentry-sim], input[type='range']") ||
              node.querySelector?.("[data-appsentry-sim], input[type='range']")
            ) {{
              pw.TimmyUI?.upgradeSliders(pd);
              bindRiskSimulator();
            }}
          }}
        }}
      }});
      tabObs.observe(pd.body, {{ childList: true, subtree: true }});
    }}
  }}

  const syncNewOnly = () => {{
    if (!pw.TimmyUI) return;
    const dockSel = ".has-sliding-pill, .timmy-pill-dock, .timmy-segmented, [role='tablist'], [data-timmy-dock]";
    pd.querySelectorAll(dockSel).forEach((dock) => {{
      if (!dock._timmyDock) {{
        pw.TimmyUI.bindDock(dock);
      }} else if (dock._timmyDock.isUnpositioned?.()) {{
        dock._timmyDock.move(false);
      }}
    }});
    pw.TimmyUI.upgradeSliders(pd);
    pw.TimmyUI.upgradeDialogs(pd);
    pw.TimmyUI.upgradeSelects(pd);
    pw.TimmyUI.upgradeDetails(pd);
    const curTheme = root.getAttribute("data-theme") || "morning-fjord";
    pd.querySelectorAll("[data-set-theme]").forEach((btn) => {{
      btn.setAttribute("aria-pressed", btn.dataset.setTheme === curTheme ? "true" : "false");
    }});
    bindRiskSimulator();
  }};

  pw.requestAnimationFrame(syncNewOnly);
  pw.setTimeout(syncNewOnly, 150);
}})();
</script>
</body>
</html>"""
    st.iframe(iframe_html, height=1)
