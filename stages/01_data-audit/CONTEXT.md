# 01_data-audit - audit EMBER2024 temporal split

One job: download EMBER2024 Win32 and Win64 on Google Colab Ultra, enforce a leak-free temporal 3-way split, and verify thrember 2,568-dim feature parity.

## Inputs
- Reference (every run): `../../_shared/technical-contract.md`
- Reference (every run): `../../_shared/rubric-and-policy.md`
- Reference (every run): `../../docs/GATE0_CHECKLIST.md`

Do NOT load: UI mockups, report templates, or other stages.

## Process
1. Confirm Gate 0 prerequisites are signed off before heavy dataset runs.
2. Author `notebooks/01_data_audit_temporal_split.ipynb` and run on Colab Ultra High-RAM CPU runtime (`thrember.download_dataset` for Win32 and Win64 only; never download pre-trained models).
3. Audit label balance, missing/invalid rows, and deduplicate by SHA-256 across Weeks 1-44 (Train), Weeks 45-52 (Val), and Weeks 53-64 (Test).
4. Vectorize Stage A (50K/10K/20K) and Stage B (300K-500K+ or full Win32+Win64) to Google Drive, and run the `thrember.PEFeatureExtractor` parity test.

## Outputs
- `split_manifest.json` -> `output/`
- `notebooks/01_data_audit_temporal_split.ipynb`

## Check
Notebook parity assertion passes with 0% SHA-256 overlap across splits; record result in `output/check.md` starting with `pass`.
