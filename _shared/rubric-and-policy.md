# AoL Rubric, SDG 9.v Grounding & AI Policy

## Rubric Weights (Target: Excellent 85-100)
- **50% (LO 5 / LObj 6.2 / SO 6):** Correctly designed AI software MVP achieving **>= 85% accuracy** on untouched temporal test data + source code + Instruction Manual.
- **30% (LO 5 / LObj 6.2 / SO 6):** Structured, clear **PKM-KC (*Karsa Cipta*)** report with dedicated Results & Evaluation chapter and **>= 5 trusted citations** (target >= 10, including Joyce et al. 2025 + OECD 2021 + BSSN 2025).
- **10% (LO 6 / LObj 3.2 / SO 3):** Professional communication via **live presentation + 60-90s embedded backup demo clip** (video-only fallback if lecturer requires).
- **10% (LO 6 / LObj 5.2 / SO 5):** Effective teamwork proven by mutually agreed **Form of Contributorship** and multi-member Git history.

## SDG #9 Problem (v) — SME Technology Adoption Barriers
- Frame AppSentry around Indonesian UMKM adopting free/third-party Windows tools (POS/kasir, invoicing, accounting, PDF utilities) without dedicated IT staff or paid EDR.
- Ground evaluation in real SME/office Windows benign utilities (20-30 clean apps) and non-technical / UMKM-profile adult user study participants (10-15 consented adults).

## Generative AI Policy (`AI Use Type: Partial`)
- **Hard cap:** **<= 50%** of the overall project work process.
- **Prohibited:** Using GenAI to replace problem analysis, AI formulation, design decisions, evaluation, or critical thinking; fabricating data, results, or citations; submitting unverified outputs.
- **Logging:** Every AI-assisted session must be logged in [AI_USAGE_LOG.md](../docs/AI_USAGE_LOG.md) for the signed BINUS Generative AI Use Declaration Form.
- **Product & Training Integrity:** Zero external LLM/AI APIs inside AppSentry. Never call `thrember.download_models()`; train 100% of models from scratch. Never store or run live malware in the repo or demos.
