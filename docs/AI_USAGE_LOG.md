# Generative AI Usage Log

Running log supporting the **BINUS Generative AI Use Declaration Form** (`AI Use Type: Partial`, **<= 50%** overall contribution). Every member logs AI-assisted sessions honestly with verification steps taken.

## Declaration Categories (BINUS Form)
1. Idea and content discussion
2. Text/Script generation
3. Image/Video/Graphics generation
4. Translation, grammar, and spelling check
5. Others

## Usage Log

| Date | Member | Assignment Part (BINUS Form Category) | AI Tool Used | Key Prompt / Purpose | Verification & Modification Done | Est. Session AI % |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-09 | Timothy Sebastian Darmawan | Idea and content discussion | Gemini (Antigravity) | Synthesize AoL Assessment Form + Group 2 Proposal into `PROJECT_PLAN.md` and plan Google Colab Ultra scaling + PKM-KC alignment | Reviewed rubric weights, verified EMBER2024 `thrember` 2,568-dim specs, and confirmed decisions manually | 35% |
| 2026-12-09 | Timothy Sebastian Darmawan | Text/Script generation; Translation, grammar, and spelling check | Gemini (Antigravity) | Rebuild `Group2_AppSentry_Proposal.docx` with SDG 9.v citations (OECD 2021, BSSN 2025), PKM-KC format, transparent tables, and Timmy's writing voice | Audited prose line-by-line, verified citations, checked PDF renders across all 5 pages | 40% |
| 2026-12-10 | Timothy Sebastian Darmawan | Text/Script generation | Gemini (Antigravity) | Scaffold Phase 0 ICM workspace (`AGENTS.md`, `stages/`, `_shared/`), `pyproject.toml`, `src/appsentry/config.py`, and `tests/test_config.py` | Verified with `links.py` (0 broken) and `pytest` pass | 40% |
| 2026-12-10 | Timothy Sebastian Darmawan | Text/Script generation | Gemini (Antigravity) | Author 4 Colab Ultra notebooks (`notebooks/`), full `src/appsentry/` pipeline, Bahasa Indonesia Streamlit MVP (`app/`), user manual, user study protocol, and `pytest` suite | Caught & fixed `signify==0.7.1` compatibility and exact `thrember` 2,568-dim slices (`imports=1282`, `exports=129`), verified all tests + Streamlit AppTest + `links.py` | 40% |
| 2026-12-10 | Timothy Sebastian Darmawan | Others | Gemini (Antigravity) | Execute `notebooks/01`–`04` on Google Colab Ultra via `colab` CLI (`500K` train / `100K` val / `150K` test), download models/plots/fixtures, and verify local integration | Patched `oscrypto` OpenSSL 3 install, verified `97.77%` temporal test accuracy (`0.9976` AUC), stopped Colab VM, verified `pytest` + `links.py` | 35% |
| 2026-12-10 | Group 2 (All) | Text/Script generation; Translation, grammar, and spelling check | Gemini (Antigravity) | Build Stage 06 evaluation/user-study scripts and Stage 07 PKM-KC Final Report `.docx`, 11-slide `.pptx`, AI Declaration & Contributorship `.docx`, and demo script | Grounded 100% in real `eval_summary.json` metrics, visually audited PDF/PNG renders, preserved `[MENUNGGU DATA NYATA]` slots, verified `pytest` + `links.py` | 35% |

| 2026-12-10 | Group 2 (All) | Image/Video/Graphics generation; Text/Script generation | Gemini (Antigravity) | Revamp `docs/Group2_AppSentry_Presentation.pptx` with Timmy's Touch v4.2.0 (`Morning Fjord`, `Newsreader` + `DM Sans`) and align `docs/Group2_AppSentry_Final_Report_PKMKC.docx` typography, cover, and table rules to `Group2_AppSentry_Proposal.docx` | Verified `timmy-preflight.mjs` (0 errors, 0 warnings), embedded font check via `pdffonts`, `pytest`, `links.py`, and visual audit of all 11 slides and all report pages | 35% |
| 2026-12-10 | Group 2 (All) | Text/Script generation; Image/Video/Graphics generation | Gemini (Antigravity) | Revamp Streamlit MVP (`app/styles.py`, `app/streamlit_app.py`, `.streamlit/config.toml`) and standalone HTML report (`src/appsentry/report_gen.py`) with Timmy's Touch v4.8.0 (`Morning Fjord`, Operate mode, `.timmy-frosted-glass`, `Newsreader` + `DM Sans`) | Verified `pytest`, `links.py`, `timmy-preflight.mjs` (0 errors, 0 warnings), Playwright `timmy-dom-audit.py` on HTML report and live Streamlit app, and desktop/mobile PNG inspection | 35% |
