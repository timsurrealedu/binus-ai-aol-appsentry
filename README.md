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

Run tests and workspace link checks:

```bash
uv run --python 3.12 python -m pytest -v
python3 -I _tools/links.py
```

## Team & Git Branch Workflow

- `main`: verified milestone releases
- `dev`: integration branch
- Feature branches off `dev`:
  - `feat/data-ml` — **Nathan Jeremy Alexander Kurniawan** (EMBER2024, preprocessing, Colab Ultra training, technical eval)
  - `feat/pipeline-sec` — **Timothy Sebastian Darmawan** (architecture, isolated PE pipeline, integration, presentation)
  - `feat/ui-reports` — **Cornelius Nathanael Bedu** (Streamlit UI, PDF/HTML reports, docs, user study)
