# AppSentry — `/brag` Launch Demo Video Plan

## 1. Planning Rubric (9 Questions)

1. **What is it?** AppSentry is an offline static malware risk scanner for Windows PE files (`.exe`/`.dll`) that explains why a file is risky in plain Bahasa Indonesia before a user clicks install.
2. **Who is it for?** Non-technical Indonesian SME (*UMKM*) owners and staff who install accounting, POS, PDF, and tax utilities without a dedicated IT security team (SDG 9, Problem v).
3. **What sets it apart?** 100% offline processing (zero cloud uploads), deterministic TreeSHAP-to-Indonesian explanation (no LLM API, zero hallucination), isolated 25-second subprocess scanning, and a calibrated middle tier (*Risiko Sedang*).
4. **Most impressive claim?** Trained from scratch on 500,000 EMBER2024 samples and tested on 150,000 future-week binaries (`0%` SHA-256 overlap): **97,77% accuracy**, **0,9976 ROC-AUC**, **12,07 MB** LightGBM model, and **0,039 ms** inference time.
5. **Visual hook?** Clean Morning Fjord editorial contrast opening with *"Installer `.exe` asing. Tanpa tim IT. Tanpa unggah ke cloud."* + real **BSSN 2025** scale pill (`330,5 Juta Anomali Siber RI`).
6. **Real UI to show?** Four live `2×` retina Playwright captures of the actual AppSentry Streamlit app (`ui_hero.png`, `ui_high_risk.png`, `ui_treeshap.png`, `ui_low_risk.png`) with animated cursor click and smooth scroll.
7. **Tone?** `polished` (calm, sharp, trustworthy cybersecurity product demo matching Morning Fjord aesthetic).
8. **Format & length?** `1920×1080` landscape, `30 fps`, **`24.50s`** (`735 frames`).
9. **One-line share caption?** *"AppSentry scans Windows installers 100% offline with LightGBM (97.77% temporal accuracy, 12.07 MB) and explains the risk in plain Bahasa Indonesia before you click install."*

## 2. Visual Identity (Reused From AppSentry Morning Fjord Tokens)

- **Surfaces:** `--bg-0: #edf3f2`, `--bg-1: #e3ecea`, `--bg-elevated: #f7fbfa`, `--plate-solid: #dfe9e8`
- **Ink:** `--fg-0: #14252c`, `--fg-1: #293d45`, `--fg-2: #465d66`
- **Accent & Semantic:** `--accent: #185d78`, `--accent-signal: #9e6b58`, `--status-ok: #3d6953`, `--status-err: #9c353a`
- **Typography (local installed):** `DM Sans` (headlines, UI, numbers), `DejaVu Serif` (editorial contrast subtitle), `JetBrainsMono Nerd Font` (code/hashes/pills)
- **Safe Margins (16:9):** `120 px` top/bottom, `60 px` left/right; key headlines `>= 60 px`.

## 3. Music & Beat Grid

- **Track:** `happy-beats-business-moves-vol-11-by-ende-dot-app.mp3` — *Sascha Ende, ende.app (CC BY 4.0)*
- **Tempo:** `114.84 BPM` (`0.522 s/beat`)
- **Scene Cut Beat Alignment (strong cues from preset):**
  - `0.00s` — Start / Hook
  - `1.60s` — Strong beat (Hook stat pill lock-in)
  - `3.70s` — Strong beat (Cut -> Scene 2 Reveal + `sfx_reveal.ogg`)
  - `5.80s` — Strong beat (Cursor clicks **Coba contoh aman** + `sfx_click.ogg`)
  - `6.34s` — Strong beat (Cut -> Scene 3 High-Risk Scan + `sfx_reveal.ogg`)
  - `8.96s` — Strong beat (High-risk action steps highlight)
  - `10.54s` — Strong beat (Cut -> Scene 4 TreeSHAP + `sfx_slide.ogg`)
  - `12.65s` — Strong beat (Proof pills stagger in + `sfx_slide.ogg`)
  - `15.28s` — Strong beat (Cut -> Scene 5 Low-Risk & Proof Metrics + `sfx_reveal.ogg`)
  - `17.91s` — Strong beat (4 metric tiles lock + `sfx_click.ogg`)
  - `20.02s` — Strong beat (Cut -> Scene 6 Outro + `sfx_bell.ogg`)
  - `22.65s` — Strong beat (Gentle fade-out start to `24.50s`)

## 4. Storyboard (6 Scenes, `24.50s` = `735 frames @ 30 fps`)

| Scene | Time | Frames | Visual / Action | SFX |
| :--- | :--- | :--- | :--- | :--- |
| **1. Hook** | `0.00–3.70s` | `0–110` | Morning Fjord canvas; headline *"Installer `.exe` asing. Tanpa tim IT. Tanpa unggah ke cloud."* + BSSN 2025 pill (`330,5 Juta Anomali Siber RI`) | Music fades in `0.3s` |
| **2. Reveal & Click** | `3.70–6.34s` | `111–189` | **AppSentry** wordmark + offline badge + floating browser (`ui_hero.png`); SVG cursor glides and clicks at `5.80s` with ripple | `sfx_reveal` (`3.70s`), `sfx_click` (`5.80s`) |
| **3. High-Risk Verdict** | `6.34–10.54s` | `190–315` | Real `ui_high_risk.png` with gentle zoom + editorial callout **`RISIKO TINGGI`** & plain-Indonesian guidance note | `sfx_reveal` (`6.34s`) |
| **4. TreeSHAP Proof** | `10.54–15.28s` | `316–457` | Real `ui_treeshap.png` slow vertical pan + 3 pebble proof pills (`LightGBM 500K · 12,07 MB`, `0,039 ms Inferensi`, `TreeSHAP · 0 LLM`) | `sfx_slide` (`10.54s`, `12.65s`) |
| **5. Low-Risk & Stats** | `15.28–20.02s` | `458–599` | Real `ui_low_risk.png` (`RISIKO RENDAH` + PDF/HTML export) + 4 audited metric tiles (`97,77%`, `0,9976`, `88,9%`, `28/28`) | `sfx_reveal` (`15.28s`), `sfx_click` (`17.91s`) |
| **6. Outro** | `20.02–24.50s` | `600–734` | **AppSentry** lockup + tagline + `BINUS University · COMP6065001 AI · Kelompok 2 LA07` + GitHub URL + CC BY 4.0 credit | `sfx_bell` (`20.02s`), fade out `22.65–24.50s` |

## 5. Audio Mix & QA Spec

- Music (`music.mp3`) + 4 low/medium HF-risk Kenney SFX (`sfx_reveal`, `sfx_click`, `sfx_slide`, `sfx_bell`).
- Normalized via `ffmpeg-skill/scripts/loudness.py` to **`-14.0 LUFS` (±1)**, true peak **`<= -1.0 dBTP`**.
- Verified with `ffmpeg-skill/scripts/probe.py`, `look.py` (3×2 contact sheet), `check.py --platform youtube`, and `earshot measure`.
- Strongest settled frame exported to `brag-output/brag.jpg` and baked as Frame 0 of `brag-output/brag.mp4` (exact `735`-frame length preserved).
