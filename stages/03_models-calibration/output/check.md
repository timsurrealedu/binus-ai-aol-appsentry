pass
- Verified by: `colab exec -s appsentry -f notebooks/03_main_models_tuning_calibration.ipynb`
- Date: 2026-12-10
- Evidence: LightGBM 500K Val accuracy `0.9776` (ROC-AUC `0.9976`, `12.07 MB` `< 30 MB`), Random Forest `0.9559`, Stage A 50K `0.9610`; calibrated bands `tau_low=0.45`, `tau_high=0.50`; native TreeSHAP additivity verified (`(32, 2569)`).
