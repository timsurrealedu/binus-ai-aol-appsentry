# 03_models-calibration - train RF and LightGBM and calibrate thresholds

One job: train Random Forest and LightGBM from scratch on Colab Ultra, tune and calibrate 3 risk bands on Validation, verify native TreeSHAP, and export the compact model bundle.

## Inputs
- Working (this run): `../02_baselines/output/baseline_metrics.json`
- Reference (every run): `../../_shared/technical-contract.md`
- Reference (every run): `../../_shared/rubric-and-policy.md`

Do NOT load: untouched Weeks 53-64 test set for tuning or threshold selection.

## Process
1. In `notebooks/03_main_models_tuning_calibration.ipynb`, train Random Forest and LightGBM from scratch (Stage A 50K sanity -> Stage B 300K-500K+ or full Win32+Win64).
2. Tune LightGBM hyperparameters on Weeks 45-52 Validation and calibrate 3 risk-band thresholds (`tau_low`, `tau_high`).
3. Verify native `pred_contrib=True` 12-group TreeSHAP aggregation and export `< 30 MB` model artifacts to `models/`.

## Outputs
- `calibration_report.md` -> `output/`
- `models/lightgbm_appsentry.txt` and `models/model_metadata.json`

## Check
LightGBM exceeds 85% accuracy on temporal Validation, exported bundle is under 30 MB, and native TreeSHAP returns 2,568+1 contribs; record result in `output/check.md` starting with `pass`.
