# 02_baselines - benchmark rule heuristic and Logistic Regression

One job: build the shared evaluation harness and benchmark both baselines on the temporal validation split.

## Inputs
- Working (this run): `../01_data-audit/output/split_manifest.json`
- Reference (every run): `../../_shared/technical-contract.md`

Do NOT load: UI code, user study docs, or final test set predictions.

## Process
1. Implement the shared evaluation harness computing Confusion Matrix, Accuracy, Precision, Recall (Malicious), FNR, FPR, Macro-F1, ROC-AUC, PR-AUC, inference latency, and model size.
2. Implement Baseline 0 (Rule-Based PE Heuristic: section entropy, Authenticode status, PE parser warnings, suspicious imports).
3. Implement Baseline 1 (Logistic Regression with StandardScaler) in `notebooks/02_baselines_rule_logreg.ipynb` and evaluate on Weeks 45-52 Validation.

## Outputs
- `baseline_metrics.json` -> `output/`
- `notebooks/02_baselines_rule_logreg.ipynb`

## Check
Both baselines produce complete metrics on the identical 2,568-dim temporal validation split; record result in `output/check.md` starting with `pass`.
