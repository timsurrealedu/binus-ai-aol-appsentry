# AppSentry — BINUS AoL Group 2 Workspace

Offline static malware risk detection for Windows PE files with explainable Indonesian security reports (SDG 9, Problem v: SME technology adoption barriers).

## Where things live

| Folder / File | What it holds |
| :--- | :--- |
| [CONTEXT.md](CONTEXT.md) | 7-stage ICM pipeline overview and disk-based status rule |
| `stages/` | Sequenced execution stages (`01_data-audit` through `07_deliverables`) |
| `_shared/` | Factory rules: AoL rubric, AI policy, technical contract, Indonesian UX voice |
| `_templates/` | Blank starters for `check.md` verdicts and AI usage log entries |
| `_tools/` | Workspace scripts (`links.py` checks every link and stage input path) |
| `src/appsentry/` | Core Python package (config, validator, isolated extractor, inference, TreeSHAP, reports) |
| `app/` | Streamlit MVP dashboard (Bahasa Indonesia UI + Safe Demo Mode) |
| `notebooks/` | Google Colab Ultra training, tuning, and evaluation notebooks |
| `models/` | Compact exported model artifacts and `eval_summary.json` |
| `sample_fixtures/` | Safe pre-extracted EMBER2024 JSON vectors and clean benign PEs only |
| `tests/` | Automated `pytest` suite |
| `docs/` | Gate 0 confirmations, AI usage log, contributorship, user manual, user study |

## Route by what just happened

| If | Go to | Then stop at |
| :--- | :--- | :--- |
| checking lecturer prerequisites | [GATE0_CHECKLIST.md](docs/GATE0_CHECKLIST.md) | all 4 items confirmed |
| starting Stage 01 (Colab Ultra data audit) | [01_data-audit](stages/01_data-audit/CONTEXT.md) | `check.md` = `pass` |
| previous stage passed its `check.md` | next numbered stage in [CONTEXT.md](CONTEXT.md) | that stage's check |
| asked for project status | scan `stages/*/output/` and `check.md` files | report what exists on disk |
| using Generative AI on any task | [AI_USAGE_LOG.md](docs/AI_USAGE_LOG.md) | log entry added (total <= 50%) |
| needing full project rationale & risk register | [PROJECT_PLAN.md](PROJECT_PLAN.md) | relevant section |

## The one rule

Nothing moves to the next stage until the last one's check passes.
