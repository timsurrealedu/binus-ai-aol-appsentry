# AppSentry

Offline static malware risk detection for Windows PE (`.exe` / `.dll`) files with explainable Bahasa Indonesia security reports, built for BINUS University Artificial Intelligence AoL (Group 2, Class LA07).

## Workspace Navigation (ICM)

- **Entry & Routing:** [AGENTS.md](AGENTS.md)
- **7-Stage Pipeline:** [CONTEXT.md](CONTEXT.md)
- **Full Execution Plan:** [PROJECT_PLAN.md](PROJECT_PLAN.md)
- **Gate 0 Lecturer Checklist:** [docs/GATE0_CHECKLIST.md](docs/GATE0_CHECKLIST.md)

## Quickstart (Python 3.12 + `uv`)

```bash
uv venv --python 3.12
uv pip install -e ".[dev]"
uv pip install "git+https://github.com/FutureComputing4AI/EMBER2024.git"
```

Run the offline Streamlit dashboard (Linux/macOS or Windows):

```bash
.venv/bin/streamlit run app/streamlit_app.py       # Linux / macOS
.venv\Scripts\streamlit run app/streamlit_app.py   # Windows
```

Run tests and workspace link checks:

```bash
.venv/bin/python -m pytest -v
python3 -I _tools/links.py
```

## Stage 06 & 07 Deliverables

- **PKM-KC Final Report:** [docs/Group2_AppSentry_Final_Report_PKMKC.docx](docs/Group2_AppSentry_Final_Report_PKMKC.docx)
- **Presentation (13 Slides):** [docs/Group2_AppSentry_Presentation.pptx](docs/Group2_AppSentry_Presentation.pptx)
- **Live Demo Script:** [docs/DEMO_SCRIPT_60_90S.md](docs/DEMO_SCRIPT_60_90S.md)
- **AI Declaration & Contributorship:** [docs/Group2_Generative_AI_Declaration.docx](docs/Group2_Generative_AI_Declaration.docx) | [docs/Group2_Form_of_Contributorship.docx](docs/Group2_Form_of_Contributorship.docx)
- **Stage 06 Field Toolkits:** `_tools/run_benign_pe_test.py`, `_tools/export_study_samples.py`, `_tools/analyze_user_study.py`

## Team & Git Branch Workflow

- `main`: verified milestone releases
- `dev`: integration branch
- Feature branches off `dev`:
  - `feat/data-ml` — **Nathan Jeremy Alexander Kurniawan** (EMBER2024, preprocessing, Colab training, technical eval)
  - `feat/pipeline-sec` — **Timothy Sebastian Darmawan** (architecture, isolated PE pipeline, integration, presentation)
  - `feat/ui-reports` — **Cornelius Nathanael Bedu** (Streamlit UI, PDF/HTML reports, docs, user study)
