# AppSentry — AoL Project Execution Plan

**Project Title:** AppSentry: Local Static Malware Risk Detection for Windows PE (`.exe`/`.dll`) with Explainable Indonesian Security Reports  
**Course:** Artificial Intelligence (`COMP6065001` in Assessment Form body / `COMP6056001` in Assessment Form filename — *confirm official code on BINUSMAYA*)  
**Academic Year / Semester:** 2026–2027 / Semester 3 (Odd Semester)  
**Faculty / Class:** School of Computer Science — Class **LA07**  
**Lecturer:** Satriadi Putra Santika (D7271)  
**Assessment Type:** AoL — Final Presentation (`AI Use Type: Partial`)  

---

## 1. Project Overview & Team Governance

### 1.1 Group 2 Members & Initial Roles
| Member | Student ID | Primary Responsibilities |
| :--- | :--- | :--- |
| **Timothy Sebastian Darmawan** | `2902578396` | Technical coordination, system architecture, integration, presentation |
| **Nathan Jeremy Alexander Kurniawan** | `2902558021` | Dataset acquisition, preprocessing, model training, technical evaluation |
| **Cornelius Nathanael Bedu** | `2902594033` | UI/UX (Streamlit), dashboard, Indonesian reporting, documentation, user evaluation |

> **Governance Note:** All 3 members jointly review code, experiments, and the final report. Confirm the official **Group Coordinator (*Ketua Kelompok*)** and finalize exact percentage/task splits in the **Form of Contributorship** before final submission.

### 1.2 AoL Topic Alignment & Problem Statement
- **Selected Topic:** **SDG #9 — Industry, Innovation and Infrastructure → Problem (v): Barriers to technology adoption in small and medium enterprises (UMKM)**.
- **Problem:** Indonesian UMKM and non-technical Windows users frequently adopt free or third-party Windows tools (POS/kasir, invoicing, accounting, PDF utilities, device drivers) without dedicated IT staff or paid enterprise EDR. Existing antivirus alerts use opaque English jargon, while uploading internal business installers to public cloud scanners (e.g., VirusTotal) raises privacy concerns.
- **Solution:** **AppSentry** is an offline-first local Streamlit MVP that statically inspects `.exe`/`.dll` files without executing them, predicts malware risk using a Group 2-trained Machine Learning model (EMBER2024 `Win32`/`Win64`), and generates an explainable **Bahasa Indonesia** risk report grounded in exact TreeSHAP feature contributions and PE metadata.
- **SDG #9.v Grounding:** Anchor the Background and Evaluation in Indonesian UMKM reality by citing 1–2 trusted Indonesian cybersecurity/SME digitalization reports (e.g., BSSN *Lanskap Keamanan Siber Indonesia* or KemenkopUKM reports), writing plain-language pre-install recommendations for business owners, and testing real SME/office Windows utilities.
- **Research Questions (from Proposal):**
  1. How effectively can ML models distinguish malicious vs. benign Windows PE files using static features?
  2. Does Gradient Boosting (LightGBM) outperform rule-based and Logistic Regression baselines on a **temporal** test split?
  3. Do Bahasa Indonesia explainable reports help non-technical users interpret scan results better than raw technical indicators?

### 1.3 Generative AI Policy (`AI Use Type: Partial`)
Inspection of the AoL Assessment Form confirms `AI Use Type: Partial` (all other options are struck through):
- **Maximum Permitted AI Contribution:** **≤ 50%** of the overall project work process.
- **Allowed:** Brainstorming, structuring/outlining, exploring AI techniques, code debugging/improvement, visualization improvement, MVP development support.
- **Strictly Prohibited:** Using GenAI to replace problem analysis, AI problem formulation, AI solution design, implementation/evaluation decisions, or critical thinking; submitting unverified AI outputs; fabricating data, experimental results, or citations; exceeding 50% contribution.
- **Product Boundary:** AppSentry itself uses **zero external LLM/AI APIs** (no Claude API, DeepSeek API, OpenAI API, etc.) — all inference and Indonesian report generation run 100% locally.

---

## 2. Scoring Rubric & Deliverables Alignment Matrix

Target band: **Excellent (85–100)** across every criterion.

| # | Outcomes | Assessment Criterion | Weight | Excellent (85–100) Requirement | AppSentry Concrete Proof Points |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **1** | LO 6 / LObj 3.2 / SO 3 | Ability to communicate proposed AI techniques to solve a problem in a professional context | **10%** | Clearly communicate the problem and AI solution in a professional context | Executive presentation linking UMKM digital adoption (SDG 9.v) → static PE ML pipeline → live safe demo → honest limitations & AI ethics (LO 6) |
| **2** | LO 6 / LObj 5.2 / SO 5 | Ability to work together on the group project | **10%** | Collaborate effectively as a team to solve the problem | Mutually agreed **Form of Contributorship** backed by multi-member Git commits/PRs, shared code reviews, and documented task ownership |
| **3** | LO 5 / LObj 6.2 / SO 6 | Ability to design a software application to deliver an AI-based solution | **50%** | Correctly designed software application with **≥ 85% accuracy** | Working local Streamlit MVP + isolated PE parser (`thrember`) + LightGBM model trained from scratch achieving **≥ 85% accuracy** (target **92–96%+**) on untouched EMBER2024 temporal test split + full metrics + Instruction Manual |
| **4** | LO 5 / LObj 6.2 / SO 6 | Ability to create a report | **30%** | Structured and easy-to-understand report | **PKM-KC (*Karsa Cipta*)** report with dedicated Results & Evaluation chapter (covering 3 research questions, temporal benchmarks, ablation, 10–15 user study), **≥ 5 trusted citations** (target ≥ 10 incl. Joyce et al. 2025 + BSSN/KemenkopUKM), aiming for the **1–2 Best Project Reports per class** nomination |

### 2.1 Mandatory Submission Checklist
1. **Source Code & Instruction Manual:** Complete repository (`src/`, `app/`, `notebooks/`, `tests/`, `models/`, `README.md`, `docs/USER_MANUAL.md`).
2. **Form of Contributorship:** Detailed breakdown of each member's contributions, agreed and signed by all 3 members.
3. **Final Project Report:** **PKM-KC (*Karsa Cipta*)** format with dedicated Results & Evaluation chapter and ≥ 5 trusted citations (target ≥ 10 citations including Joyce et al., ACM KDD 2025 and 1–2 Indonesian BSSN/KemenkopUKM reports).
4. **Presentation:** **Live presentation + 60–90s pre-recorded backup demo clip** embedded in slides (live scan of 1 clean benign `.exe` + Safe Demo Mode) in the final week of lecture. Switch to full video (with equal 3-member speaking split) only if lecturer requires video for class time limits.
5. **Generative AI Use Declaration Form:** Signed BINUS declaration form disclosing tools, key prompts, and verified ≤ 50% AI share, backed by `docs/AI_USAGE_LOG.md`.

### 2.2 Gate 0 — Pre-Execution Lecturer Confirmations
Confirm these 4 items with **Pak Satriadi Putra Santika (D7271)** before finalizing report templates and training scripts:
1. **SDG Alignment:** Confirm that AppSentry's mapping to **SDG #9 Problem (v) — Barriers to technology adoption in SMEs (UMKM)** is approved.
2. **Library Policy:** Confirm permission to use `scikit-learn`, `lightgbm`, `thrember`/`pefile`, `signify`, and native TreeSHAP (`pred_contrib=True`) — emphasizing that **100% of models are trained from scratch by Group 2** (no pre-trained malware classifiers downloaded).
3. **Report & Presentation Format:** Confirm Group 2's chosen **PKM-KC (*Karsa Cipta*)** report format (with Results & Evaluation chapter) and **live presentation + embedded backup demo clip** mode.
4. **Course Code:** Confirm whether forms and cover pages should state `COMP6065001` (inside assessment table) or `COMP6056001` (assessment filename).

---

## 3. System Architecture & Google Colab Ultra Compute Strategy

### 3.1 End-to-End Architecture

```mermaid
flowchart LR
    subgraph Colab["Google Colab Ultra (Training & Evaluation)"]
        D["EMBER2024 Win32/Win64 Dataset"] --> A["Temporal 3-Way Split & Audit"]
        A --> V["thrember Vectorizer (2,568 dims)"]
        V --> M["Train From Scratch: Rule / LogReg / RF / LightGBM"]
        M --> T["Validation Threshold Calibration & Test Eval"]
        T --> E["Export Compact Bundle (.txt/.joblib + metrics.json)"]
    end

    E -->|"Download artifact (<30 MB)"| Local

    subgraph Local["Local AppSentry MVP (Offline Streamlit)"]
        U["User Uploads .exe / .dll"] --> VAL["Validator (Size, MZ/PE, SHA-256)"]
        VAL --> ISO["Isolated Subprocess Worker (thrember + pefile, 25s timeout, no net)"]
        ISO --> INF["LightGBM Inference + Native TreeSHAP (pred_contrib=True)"]
        INF --> NLG["12-Group Aggregation + Rule-Based Indonesian NLG"]
        NLG --> UI["Streamlit Dashboard + PDF/HTML Report + Opt-In SQLite"]
        ISO -->|"finally: delete temp file"| DEL["Zero File Retention"]
    end
```

### 3.2 Google Colab Ultra Compute Strategy
The initial proposal conservatively scoped 20,000–50,000 rows assuming standard laptop RAM limits. **Google Colab Ultra** removes that bottleneck and gives us a decisive quality advantage:

- **Primary Runtime:** **High-RAM CPU runtime** (50–170 GB RAM) is optimal for `thrember` feature vectorization, `scikit-learn`, and multi-core `LightGBM` histogram training (faster and numerically cleaner than GPU for 2,568-dim tabular data). GPU runtimes (L4/A100) can optionally be used for sanity-checking additional models if needed, though LightGBM CPU will be fast enough.
- **Two-Stage Scaling Ladder:**
  1. **Stage A — Rapid Sanity Prototype (10–15 min):** 50,000 train / 10,000 temporal validation / 20,000 temporal test rows. Validates zero `sha256` leakage, exact feature parity, metric pipeline, and baseline behavior end-to-end.
  2. **Stage B — Production Scale (Colab Ultra Advantage):** Scale up to **300,000–500,000+ samples** — or the **full EMBER2024 Win32 + Win64 dataset** (~1.56M Win32 + ~520K Win64 train across Weeks 1–52; ~360K Win32 + ~120K Win64 test across Weeks 53–64). Training on 10x–40x more temporal data directly drives temporal test accuracy well past the **85% rubric threshold** (expected **93–97%+**) while still producing a compact **10–30 MB** LightGBM model that runs in **< 100 ms** on any student laptop.
  3. **Bonus Robustness Stress-Test:** Evaluate our trained model on EMBER2024's official **Challenge Set** (6,315 evasive malicious files that initially evaded AVs) to enrich the Discussion & Limitations section.
- **Google Drive Persistence Layout:**
  ```text
  /content/drive/MyDrive/AppSentry_AoL/
  ├── raw_shards/      # Downloaded EMBER2024 Win32/Win64 metadata/jsonl/parquet
  ├── vectorized/      # Memory-mapped .dat / .npy feature matrices + labels
  ├── manifests/       # split_manifest.json, sha256_hashes.parquet, audit_stats.json
  ├── models/          # Trained LightGBM, RF, LogReg, Scaler artifacts
  ├── metrics/         # eval_summary.json, confusion_matrices, threshold_curves
  └── plots/           # High-res ROC, PR, SHAP group importance, ablation charts
  ```
- **Academic Integrity Guardrail:** **NEVER** call `thrember.download_models()`. Only call `thrember.download_dataset(..., file_types=["Win32", "Win64"])` (or load `joyce8/EMBER2024` dataset shards) and train every model from scratch in our own reproducible notebooks.

### 3.3 Feature Extraction & Parity Strategy (`thrember` — EMBER Feature Version 3)
- `FutureComputing4AI/EMBER2024` provides **`thrember`**, which modernizes EMBER by replacing legacy `LIEF 0.9.0` (Python 3.6) with **`pefile` + `signify`** (Python ≥ 3.10).
- For Windows PE files (`Win32`, `Win64`, `.NET`), `thrember.PEFeatureExtractor()` produces a **2,568-dimensional `float32` vector** across **12 feature categories**:
  1. General File Info (`general`)
  2. Byte Histogram (`histogram`)
  3. Byte-Entropy Histogram (`byteentropy`)
  4. Printable String Statistics (`strings`)
  5. PE Header / COFF & Optional (`header`)
  6. Section Characteristics & Entropy (`section`)
  7. Imports (`imports`)
  8. Exports (`exports`)
  9. Data Directories (`datadirectories`)
  10. Rich Header (`richheader`)
  11. DOS Header (`dosheader`)
  12. Authenticode Signature (`authenticode`) & PE Parser Warnings (`pefilewarnings`)
- **Zero-Skew Parity Guarantee:** Using `thrember.PEFeatureExtractor` for both dataset vectorization and live Streamlit file uploads guarantees identical feature ordering, hashing, and preprocessing.
- **Mandatory Parity Unit Test:** Assert `PEFeatureExtractor().process_raw_features(raw_json)` matches vectorized dataset rows bit-for-bit, and assert `feature_vector(bytez)` on clean Windows binaries returns shape `(2568,)`, `dtype=float32`, with zero `NaN`/`Inf`.
- **Fallback Plan:** Only if `EMBER2024`/`thrember` encounters an unresolvable upstream blocker, fall back to `EMBER2018` and explicitly document the dataset-age limitation.

### 3.4 Local Explainability & Indonesian Report Generation
- **Exact Native TreeSHAP:** Use LightGBM's built-in C++ TreeSHAP via `booster.predict(X, pred_contrib=True)`. It returns exact per-feature SHAP values `(N, 2569)` (2,568 features + base bias) in milliseconds without loading heavy external explainer objects.
- **12-Group Aggregation:** Because SHAP values are strictly additive, sum the 2,568 feature attributions into `thrember`'s human-interpretable categories (e.g., *Impor API*, *Struktur & Entropi Section*, *Tanda Tangan Digital Authenticode*, *Header PE*, *Peringatan Parsing PE*, *Statistik String & Byte*).
- **Grounded Indonesian NLG:** Combine the top contributing SHAP groups with concrete factual evidence from `extractor.raw_features(bytez)` (e.g., exact section entropy > 7.2, presence of commonly abused APIs, unsigned Authenticode status, non-standard section names) into deterministic **Bahasa Indonesia** templates + an explicit non-guarantee disclaimer.
- **Cross-Platform Export:** Generate HTML reports with **`Jinja2`** and PDF reports with **`fpdf2`** (pure Python, avoiding `weasyprint`'s native GTK/Cairo install issues on Windows and Linux).

---

## 4. Proposed Repository Structure

```text
aol/
├── PROJECT_PLAN.md                 # This execution plan
├── README.md                       # Setup, quickstart & overview
├── pyproject.toml / requirements.txt
├── notebooks/                      # Executed on Google Colab Ultra
│   ├── 01_data_audit_temporal_split.ipynb
│   ├── 02_baselines_rule_logreg.ipynb
│   ├── 03_main_models_tuning_calibration.ipynb
│   └── 04_final_eval_ablation_error_analysis.ipynb
├── src/
│   └── appsentry/
│       ├── __init__.py
│       ├── config.py               # Paths, thresholds, limits (50 MB, 25s timeout)
│       ├── validator.py            # Extension, size, MZ/PE header magic, SHA-256
│       ├── extractor_worker.py     # Isolated subprocess running thrember (no net, rlimit)
│       ├── inference.py            # Model loader, risk-band mapping, latency timer
│       ├── explainer.py            # pred_contrib=True grouping + Indonesian NLG templates
│       ├── report_gen.py           # Jinja2 HTML + fpdf2 PDF generator
│       └── history_db.py           # Opt-in local SQLite storage (hash/summary only)
├── app/
│   ├── streamlit_app.py            # Main UI (4-tab navigation + Safe Demo Mode)
│   └── components/                 # Reusable cards, charts, Indonesian copy
├── models/                         # Compact exported artifacts from Colab Ultra
│   ├── lightgbm_appsentry.txt
│   ├── baseline_logreg.joblib
│   ├── model_metadata.json         # Thresholds, feature_dim=2568, version, metrics
│   └── eval_summary.json           # Precomputed metrics & curves for Evaluasi tab
├── sample_fixtures/                # SAFE ONLY: clean OSS PEs + anonymized JSON vectors
│   ├── demo_low_risk.json
│   ├── demo_medium_risk.json
│   └── demo_high_risk.json         # Pre-extracted EMBER2024 test vector (never live malware)
├── tests/
│   ├── test_validator.py
│   ├── test_extractor_isolation.py # Parity, timeout, corrupt PE, cleanup tests
│   ├── test_inference_explainer.py
│   └── test_report_gen.py
└── docs/
    ├── USER_MANUAL.md              # Panduan Penggunaan (Indonesian/English)
    ├── AI_USAGE_LOG.md             # Running log for <=50% BINUS declaration
    ├── USER_STUDY_PROTOCOL.md      # 10-15 participant consent & evaluation sheet
    └── CONTRIBUTORSHIP.md          # Detailed member contributions draft
```

---

## 5. Eight-Phase Execution Roadmap (Mapped to Proposal Weeks 1–8)

> **Pacing Note:** The proposal maps to Weeks 1–8 (Oct 13 – Dec 7). Each phase below is modular and self-contained so it can be executed weekly or compressed into 2–3 day sprints if needed.

### Phase 0 (Proposal Week 1): Governance, Environment & Gate 0
- **Lead:** Timothy | **Support:** Nathan, Cornelius
- **Tasks:**
  1. Complete **Gate 0** lecturer confirmations (SDG #9.v, ML libraries, report format, course code).
  2. Initialize Git repository with `main`, `dev`, and per-member feature branches (`feat/data-ml`, `feat/ui-reports`, `feat/pipeline-sec`).
  3. Pin Python 3.11 dependencies (`thrember`, `pefile`, `signify`, `lightgbm`, `scikit-learn`, `pandas`, `numpy`, `streamlit`, `fpdf2`, `jinja2`, `pytest`).
  4. Initialize `docs/AI_USAGE_LOG.md` so every team member logs AI usage in real time.
- **Definition of Done:** Lecturer confirmations documented; repo initialized; all 3 members have pushed at least 1 setup commit; `pytest` runs cleanly.

### Phase 1 (Proposal Week 2): Data Acquisition, Temporal Audit & Parity Proof (Colab Ultra)
- **Lead:** Nathan | **Support:** Timothy
- **Tasks:**
  1. On **Google Colab Ultra (High-RAM CPU)**, download EMBER2024 `Win32` and `Win64` datasets via `thrember.download_dataset`.
  2. Audit dataset schema, missing/invalid values, label balance (`0` benign / `1` malicious), and `Win32` vs `Win64` counts.
  3. Enforce **strict temporal 3-way split** using EMBER2024 timestamps (`first_seen` week):
     - **Train:** Weeks 1–44
     - **Validation:** Weeks 45–52 (used exclusively for tuning & threshold calibration)
     - **Test:** Weeks 53–64 (official untouched EMBER2024 test period)
  4. Deduplicate by `sha256` and assert **0% hash overlap** across Train/Val/Test.
  5. Vectorize Stage A (50K/10K/20K) and Stage B (300K–500K+ or full Win32+Win64) to Google Drive; save `split_manifest.json`.
  6. Run feature parity check between `thrember.PEFeatureExtractor()` and vectorized dataset rows.
- **Definition of Done:** `01_data_audit_temporal_split.ipynb` completes cleanly; zero hash leakage verified; `split_manifest.json` saved; parity test passes.

### Phase 2 (Proposal Week 3): Evaluation Harness & Baselines (Colab Ultra)
- **Lead:** Nathan | **Support:** Timothy
- **Tasks:**
  1. Build reusable evaluation function reporting: **Confusion Matrix, Accuracy, Precision, Recall (Malicious), FNR, FPR, Macro-F1, ROC-AUC, PR-AUC, inference time (ms/file), and model size (MB)**.
  2. Implement **Baseline 0 (Rule-Based Heuristic):** Transparent rules using max section entropy (e.g., > 7.2), Authenticode signature absence/invalidity, PE parser warnings, and suspicious import counts.
  3. Implement **Baseline 1 (`LogisticRegression`):** Trained with `StandardScaler` (or `SGDClassifier(loss='log_loss')` if scaling to >500K rows) on the exact same temporal split.
  4. Log baseline results on Validation (and save scripts for final Test evaluation).
- **Definition of Done:** `02_baselines_rule_logreg.ipynb` produces reproducible baseline metrics; both baselines run on the exact same feature schema and splits.

### Phase 3 (Proposal Week 4): Main Models, Tuning & Calibration (Colab Ultra)
- **Lead:** Nathan | **Support:** Timothy
- **Tasks:**
  1. Train **Random Forest** (`n_jobs=-1`) as secondary tree ensemble comparison.
  2. Train **LightGBM** as primary model; tune hyperparameters on the **temporal Validation set** (`num_leaves`, `learning_rate`, `min_child_samples`, `feature_fraction`, `bagging_fraction`, `reg_alpha`, `reg_lambda`, `is_unbalance` / `scale_pos_weight` if needed) with early stopping.
  3. Calibrate decision thresholds on the **Validation set** into 3 actionable bands (*Risiko Rendah*, *Risiko Sedang*, *Risiko Tinggi*), prioritizing high malicious Recall (low FNR) while keeping FPR practical for UMKM users.
  4. Verify LightGBM native TreeSHAP (`pred_contrib=True`) speed and 12-group aggregation logic.
  5. Export compact model bundle (`models/lightgbm_appsentry.txt`, `models/model_metadata.json`).
- **Definition of Done:** LightGBM exceeds 85% accuracy on temporal Validation (targeting 92–96%+); exported model artifact < 50 MB; native TreeSHAP verified.

### Phase 4 (Proposal Week 5): Safe Local Ingestion & Isolated Extraction Pipeline
- **Lead:** Timothy | **Support:** Nathan
- **Tasks:**
  1. Implement `validator.py`: enforce `.exe`/`.dll` extension, max file size (e.g., 50 MB), `MZ` magic bytes + `e_lfanew` `PE\x00\x00` signature check, and SHA-256 computation.
  2. Implement `extractor_worker.py`: execute `thrember.PEFeatureExtractor` inside an isolated **subprocess** with a **25-second timeout**, minimal environment variables, read-only file access, and memory limits (`resource.setrlimit` on Linux; safe worker cap on Windows).
  3. Ensure uploaded temporary files are deleted in a `try...finally` block immediately after extraction.
  4. Handle corrupt, truncated, non-PE, or timed-out files gracefully with status **`"Tidak dapat dianalisis"`** (never crashing the UI).
  5. Write `pytest` unit tests covering valid PEs, corrupt PEs, renamed `.txt` files, oversized files, timeout handling, and temp-file cleanup.
- **Definition of Done:** All pipeline `pytest` tests pass; zero retained temp files after scan; invalid files cleanly return `"Tidak dapat dianalisis"`.

### Phase 5 (Proposal Week 6): Streamlit MVP Dashboard & Indonesian Reporting
- **Lead:** Cornelius | **Support:** Timothy
- **Tasks:**
  1. Build `app/streamlit_app.py` matching the proposal wireframe (`File Information` + `Risk Analysis Result` + `Key Indicators and Evidence` + `Explanation`) and Proposal Section 7's 4 tabs:
     - **Pindai (Scan):** Drag-and-drop `.exe`/`.dll` uploader + **Safe Demo Mode** (3 pre-extracted EMBER2024 test vectors: Low/Medium/High risk — zero live malware on disk).
     - **Riwayat (History):** Opt-in local SQLite log (stores hash, filename, timestamp, risk score — only when user consents).
     - **Evaluasi Model (Model Evaluation):** Interactive comparison table & plots (Rule vs. LogReg vs. RF vs. LightGBM), confusion matrix, ROC/PR curves.
     - **Tentang & Etika (About & Ethics):** Methodology, static analysis limitations, privacy guarantee, non-guarantee disclaimer.
  2. Wire `explainer.py` to display top SHAP feature groups + concrete PE evidence in plain **Bahasa Indonesia** tailored for non-technical UMKM/business owners (actionable pre-install guidance rather than SOC-analyst jargon, plus optional `Lihat Analisis Detail` expander).
  3. Wire `report_gen.py` to export downloadable **PDF** (`fpdf2`) and **HTML** (`Jinja2`) security reports.
- **Definition of Done:** Full end-to-end local Streamlit scan works on clean Windows `.exe`/`.dll` files and all 3 Safe Demo fixtures; PDF and HTML exports open cleanly.

### Phase 6 (Proposal Week 7): Final Evaluation, Error Analysis & User Study
- **Lead:** Nathan (Technical Eval) & Cornelius (User Study) | **Support:** Timothy
- **Tasks:**
  1. **One-Time Untouched Temporal Test Evaluation (`04_final_eval_ablation_error_analysis.ipynb`):** Run all 4 models once on the held-out Weeks 53–64 test set; freeze final numbers in `models/eval_summary.json`.
  2. **Ablation & Error Analysis:**
     - Compare Stage A (50K) vs. Stage B (Colab Ultra scale) performance.
     - Run feature-group ablation (e.g., impact of removing Authenticode / section / import features).
     - Inspect False Positives (e.g., UPX-packed benign tools, unsigned utilities) and False Negatives (packed/evasive malware), plus optional **EMBER2024 Challenge Set** test.
     - Test 20–30 clean modern SME/office Windows utilities (e.g., 7-Zip, LibreOffice, Notepad++, PDF/POS installers, Python, VS Code components) to measure real-world benign FPR.
  3. **User Study (10–15 Consented Adult Participants):**
     - Recruit 10–15 non-technical / UMKM-profile adult participants with written/digital consent.
     - Present 3 safe sample scan results (Low, Medium, High risk) comparing AppSentry's Bahasa Indonesia report vs. raw technical indicators.
     - Record: (a) risk interpretation accuracy (%), (b) comprehension/task completion time (seconds), (c) usability & clarity rating (1–5 Likert scale), and (d) qualitative feedback.
     - Archive raw anonymized survey responses for the report.
- **Definition of Done:** Final test accuracy confirmed **≥ 85%**; ablation & error analysis charts generated; 10–15 real participant responses analyzed.

### Phase 7 (Proposal Week 8): Final Report, Forms & Presentation
- **Lead:** Timothy, Cornelius, Nathan (Joint)
- **Tasks:**
  1. Write **Final Project Report** in **PKM-KC (*Karsa Cipta*)** format (including a dedicated Results & Evaluation chapter), fixing proposal polish items:
     - Fix sequential section numbering (the proposal jumped from Title to Section `2`).
     - Replace the BINUS Character Building Development Center logo (`image1.jpg`) with the official **School of Computer Science / BINUS University** logo.
     - Include **≥ 10 trusted citations** (the 9 proposal references + **Joyce et al., ACM KDD 2025** for EMBER2024 + 1–2 Indonesian BSSN/KemenkopUKM reports for SDG #9.v UMKM grounding).
  2. Finalize `README.md` and `docs/USER_MANUAL.md` (installation, usage, Safe Demo instructions, limitations).
  3. Finalize & sign **Form of Contributorship** and **Generative AI Use Declaration Form** (≤ 50% verified against `docs/AI_USAGE_LOG.md`).
  4. Build presentation deck, record a **60–90s backup demo clip** embedded in the slides, and conduct a full **live presentation + live safe demo** rehearsal (covering Q&A on temporal split, TreeSHAP, and LO 6 ethics).
- **Definition of Done:** All 5 submission deliverables reviewed by all 3 members, verified against the AoL rubric, and ready for upload/presentation.

---

## 6. Model Evaluation & Risk-Band Calibration Specification

### 6.1 Model Comparison Matrix
| Model | Role | Scaling Needed? | Explainability | Target Purpose |
| :--- | :--- | :---: | :--- | :--- |
| **Rule-Based Heuristic** | Baseline 0 | No | Explicit rules | Tests whether simple PE heuristics (entropy + unsigned + imports) suffice |
| **Logistic Regression** | Baseline 1 | Yes (`StandardScaler`) | Linear coefficients | Linear ML baseline on identical 2,568-dim features |
| **Random Forest** | Secondary Ensemble | No | Permutation / Gini | Non-linear bagging comparison against boosting |
| **LightGBM** | **Primary Model** | No | Native TreeSHAP (`pred_contrib=True`) | Highest accuracy, fast inference (<100 ms), compact artifact |

### 6.2 Three-Tier Risk Calibration (Validated on Weeks 45–52 Only)
Instead of presenting an overconfident binary "Safe / Malware" verdict, AppSentry calibrates LightGBM probabilities `p(malicious)` on the temporal Validation set into 3 user-friendly tiers:
- **Risiko Rendah (*Low Risk*):** `p < τ_low` — Low static anomaly score; remind user that static analysis is not a 100% safety guarantee.
- **Risiko Sedang (*Medium Risk*):** `τ_low ≤ p < τ_high` — Mixed or ambiguous indicators (e.g., unsigned installer or elevated section entropy); advise verifying publisher authenticity before running.
- **Risiko Tinggi (*High Risk*):** `p ≥ τ_high` — Strong static similarity to malicious samples; advise **not** executing the file without expert/sandbox verification.

---

## 7. Security, Privacy, Ethics (LO 6) & Generative AI Governance

### 7.1 Security & Privacy Controls Verification
| Control | Implementation | Verification Method |
| :--- | :--- | :--- |
| **No Code Execution** | Static byte & PE header parsing only (`pefile`, `signify`) | Code audit + `pytest` ensuring no `subprocess` executes target binary |
| **Input Validation** | `.exe`/`.dll` check, max 50 MB, `MZ` + `PE\x00\x00` header check | `test_validator.py` with spoofed/corrupt/oversized files |
| **Process Isolation & Timeout** | Dedicated worker subprocess, 25s timeout, stripped env | `test_extractor_isolation.py` simulating hung/malformed parser |
| **Zero Cloud / External AI** | All inference & Indonesian NLG local; no external API keys | Static scan for outbound HTTP clients in `src/appsentry/` |
| **Zero File Retention** | Uploaded file deleted in `try...finally` immediately after extraction | `pytest` asserting temp directory is empty post-scan |
| **Opt-In History** | SQLite stores hash/summary only when user explicitly opts in | UI toggle test + DB schema inspection |

### 7.2 Ethical Analysis Points (for LO 6 Report & Presentation)
1. **Asymmetric Harm (FN vs. FP):** A False Negative exposes an UMKM user to ransomware/infostealers; a False Positive causes friction or distrust toward legitimate local/unsigned SME software. Thresholds and Indonesian explanations must balance both transparently.
2. **Static Analysis Limitations:** Packing, obfuscation, and temporal concept drift can evade static features; AppSentry never claims 100% certainty.
3. **Demo Safety:** Live demos and user studies never execute or distribute live malware; high-risk demos use pre-extracted anonymized EMBER2024 test feature vectors.

### 7.3 `docs/AI_USAGE_LOG.md` Template (≤ 50% Compliance)
Maintain this table continuously so the final **Generative AI Use Declaration Form** is accurate and auditable:

```markdown
| Date | Member | Assignment Part (BINUS Form Category) | AI Tool Used | Key Prompt / Purpose | Verification & Modification Done | Est. Session AI % |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| YYYY-MM-DD | Name | Idea & content / Text / Graphics / Grammar / Code | e.g., Gemini / Copilot | Brief summary of prompt | Reviewed, tested, edited by ... | e.g., 25% |
```

---

## 8. Risk Register & Mitigation Matrix

| # | Risk | Likelihood | Impact | Early Warning Trigger | Mitigation & Fallback |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **1** | **Feature extractor mismatch** between training data & live uploads | Medium | Critical | Parity unit test fails or live predictions are random | Use `thrember.PEFeatureExtractor()` for *both* dataset verification & live extraction; fallback to `EMBER2018` only if blocked |
| **2** | **Colab Ultra disconnect / disk exhaustion** during full EMBER2024 download | Medium | High | Colab disk > 80% or session timeout during vectorization | Stream/download `Win32` & `Win64` only, process in shards, checkpoint immediately to Google Drive |
| **3** | **Temporal test accuracy approaches 85% floor** | Low–Med | Critical | Stage A 50K accuracy < 88% | Leverage Colab Ultra to scale to 500K–2.08M rows, tune LightGBM regularization, calibrate thresholds on Validation set |
| **4** | **High False Positives on unsigned benign UMKM/OSS tools** | Medium | High | > 10% FPR on clean local Windows test set | Inspect SHAP drivers (e.g., over-reliance on missing Authenticode), adjust `τ_high` on Validation PR curve, add clear Medium-risk nuance |
| **5** | **`.NET` or packed PE parsing edge cases** | Medium | Medium | `pefile` raises exception or hangs on valid `.exe` | Catch parser exceptions cleanly in `extractor_worker.py` and return `"Tidak dapat dianalisis"` |
| **6** | **PDF library breaks on Windows/Linux** (`weasyprint` native libs) | High (if used) | Medium | Import error on teammate's laptop | Standardize on pure-Python **`fpdf2`** + **`Jinja2`** HTML |
| **7** | **User study delay** (< 10 participants) | Medium | Medium | < 5 responses by start of Week 7 | Prepare 3-sample Google Form / interactive walkthrough early; recruit across BINUS peers & family/UMKM contacts |
| **8** | **Generative AI usage > 50% or undocumented** | Low–Med | Critical | Missing entries in `AI_USAGE_LOG.md` | Enforce weekly log check; ensure core problem framing, model training decisions, evaluation, and report writing are human-authored |
