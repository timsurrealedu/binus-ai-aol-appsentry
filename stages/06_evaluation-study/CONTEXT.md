# 06_evaluation-study - run untouched test eval and 10-15 user study

One job: execute the one-time untouched temporal test evaluation, benign UMKM utility test, ablation/error analysis, and 10-15 adult participant user study.

## Inputs
- Working (this run): `../05_mvp-ui/output/ui_smoke_check.md`
- Reference (every run): `../../_shared/rubric-and-policy.md`
- Reference (every run): `../../_shared/technical-contract.md`

Do NOT load: draft proposals.

## Process
1. Run `notebooks/04_final_eval_ablation_error_analysis.ipynb` once on untouched Weeks 53-64 Test Set across all 4 models; save frozen metrics to `models/eval_summary.json`.
2. Run ablation, FP/FN error analysis, 20-30 clean SME/office Windows benign utility tests, and optional EMBER2024 Challenge Set check.
3. Execute consented 10-15 adult participant user study (UMKM/non-technical focus) on 3 safe sample scan outputs and archive real anonymized results.

## Outputs
- `final_eval_and_user_study.md` -> `output/`
- `models/eval_summary.json`

## Check
Temporal test accuracy is >= 85% and 10-15 real participant responses are archived; record result in `output/check.md` starting with `pass`.
