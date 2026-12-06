# Early Mental Health Screening & Barrier Analysis (MCA Research Project)

**Title:** *Early Mental Health Screening and Barrier Analysis for College Students in Rural and Semi-Urban Areas Using Machine Learning*  
**Institution:** DES's Navinchandra Mehta Institute of Technology and Development (NMITD), University of Mumbai  
**Team (Group 12):** Shreyash Bhosale (`2018173`), Harsh Kadam (`2018163`), Namira Mulla (`2018165`)  
**Internal Guide:** Dr. Ruchi Gupta | **Academic Year:** 2026-2027  

---

## Overview

This project delivers a privacy-preserving (zero-PII), multilingual student wellbeing screening prototype and empirical ML study focused on Indian college students across Rural/Taluka, Semi-Urban (Tier-2/3), and Urban/Metro regions.

Key design guarantees:
1. **Strict Zero Target Leakage:** Ground-truth `Risk_Level` (`0 = Low`, `1 = Moderate`, `2 = High`) is derived solely from the validated **PHQ-4** items (`Q19-Q22`: PHQ-2 + GAD-2). All PHQ-4 items, timestamps, consent, and free-text fields (`Q23`) are dropped from predictors `X` (`51` engineered features from `Q1-Q18`).
2. **Leakage-Free Imbalance Handling:** `StandardScaler` + `SMOTE` are applied strictly **inside each training fold** via `imblearn.pipeline.Pipeline` during 5-fold Stratified Cross-Validation.
3. **Explainable AI + Deterministic Crisis Safety Override:** TreeExplainer **SHAP** values surface non-clinical drivers, while `app/app.py` pairs ML risk probabilities with deterministic crisis routing to India's 24/7 **Tele-MANAS (`14416` / `1800-891-4416`)**, **Vandrevala Foundation (`+91 9999 666 555`)**, and **iCall TISS (`9152987821`)**.

---

## Repository Structure

```text
.
├── app/
│   └── app.py                                   # Multilingual (EN/MR/HI) Streamlit prototype
├── data/
│   ├── Copy of Student Wellbeing Survey Responses - Form responses 1.csv
│   └── Copy of Student Wellbeing Survey Responses.xlsx
├── docs/
│   ├── Research Report format updated.docx      # Official NMITD MCA report format template
│   ├── MCA_Research_Project.docx                # Initial synopsis/draft document
│   ├── MCA_Research_Report_Final.docx           # Completed 12-chapter MCA research report
│   ├── MCA_Research_Presentation.pptx           # Interactive, animated 12-slide presentation deck
│   ├── build_report_from_template.py            # OOXML report generator cloning official template
│   ├── build_presentation.py                    # Pure-Python OOXML animated presentation builder
│   ├── presentation_assets/                     # Custom editorial and abstract slide visuals
│   └── PROJECT_PLAN_AND_ACTION_LOG.md           # Execution plan and action log
├── model/
│   ├── __init__.py
│   ├── feature_engineering.py                   # Shared 51-feature encoder & PHQ-4 labeling
│   ├── train_pipeline.py                        # Local reproducible ML training, stats & SHAP
│   ├── MCA_Research_analysis_model.ipynb        # Executed 7-cell Google Colab notebook
│   ├── artifacts/
│   │   ├── best_pipeline.pkl
│   │   ├── feature_scaler.pkl
│   │   ├── metrics_summary.json
│   │   ├── model_columns.pkl
│   │   └── xgboost_optimized_model.pkl
│   └── figures/
│       ├── fig1_geo_risk_distribution.png
│       ├── fig2_barriers_comparison.png
│       ├── fig3_model_roc_comparison.png
│       ├── fig4_confusion_matrix.png
│       └── fig5_shap_summary.png
├── tests/
│   ├── test_prototype.py                        # Schema alignment, zero-leakage & override tests
│   └── test_static_and_csv.py                   # Zero-dependency syntax, PNG & CSV parity tests
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── README.md
└── requirements.txt
```

---

## Empirical Snapshot (`N = 170` Collected, `N = 169` Complete Valid Records)

* **Geography (`Q1`):** Urban/Metro `76` (`44.97%`), Rural `51` (`30.18%`), Semi-Urban `42` (`24.85%`) (`55.03%` non-metro).
* **Language Preference (`Q4`):** `81.07%` prefer Hinglish (`44.38%`) or Regional Marathi/Hindi (`36.69%`) over English-only (`18.93%`).
* **Campus Counselor Access (`Q15`):** `60.95%` lack clear, friction-free access to an active campus counselor.
* **PHQ-4 Distribution (`Q19-Q22`):** High Risk `110` (`65.09%`), Moderate Risk `39` (`23.08%`), Low Risk `20` (`11.83%`).
* **5-Fold Stratified CV & Held-Out Test (`n = 34`):**
  * **Random Forest:** Highest CV Weighted F1 (`0.5700`, CV ROC-AUC `0.6286`) and Held-Out Accuracy (`70.59%`, Weighted F1 `0.6214`).
  * **Tuned XGBoost:** Highest Held-Out Weighted OvR ROC-AUC (`0.6381`) and **`90.91%` High-Risk Recall** (`F1 = 0.7547`).

---

## Running Locally

### Option A: Isolated Docker Live Demo (Recommended - Zero Host Installs)
```bash
git clone https://github.com/dev-shreyash/ML_Reasearch.git
cd ML_Reasearch

# Build image, train artifacts into ./model/artifacts/, and start Streamlit on :8501
docker compose up --build -d

# Run full test suite (including ML prototype & Tele-MANAS override tests) inside container
docker compose run --rm wellbeing python -m unittest discover -s tests -v
```
Open **`http://localhost:8501`** in your browser. Stop anytime with `docker compose down`.

### Option B: Local Python Virtual Environment
#### 1. Prerequisites
- Python `3.10+` (`pip` / `venv` or `uv`)

#### 2. Clone & Install Dependencies
```bash
git clone https://github.com/dev-shreyash/ML_Reasearch.git
cd ML_Reasearch

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### 3. Train the ML Pipeline Locally
Generates `model/artifacts/*.pkl`, `model/artifacts/metrics_summary.json`, and all 5 plots in `model/figures/`:
```bash
python3 model/train_pipeline.py
```

#### 4. Launch the Multilingual Streamlit Prototype
*(If `.pkl` files are not yet in `model/artifacts/`, `app/app.py` automatically runs `model/train_pipeline.py` on first launch.)*
```bash
streamlit run app/app.py
```
Then open the local URL shown in your terminal (typically `http://localhost:8501`).

#### 5. Run Tests
```bash
# Zero-dependency syntax, figure & CSV parity tests
python3 -m unittest tests/test_static_and_csv.py -v

# Prototype schema, zero-leakage & deterministic Tele-MANAS safety override tests
python3 -m unittest tests/test_prototype.py -v
```

#### 6. Rebuild the NMITD Research Report (`.docx`)
Uses Python's standard library (`zipfile` + `xml.etree.ElementTree`) with zero extra packages required:
```bash
python3 docs/build_report_from_template.py
```
This regenerates `docs/MCA_Research_Report_Final.docx` preserving all borders, embedded NMITD logo assets, Title Page, Certificate, Index `PAGEREF` fields, and typography from `docs/Research Report format updated.docx`.

---

## Disclaimer
This project is an academic early-screening prototype and **not** a clinical diagnostic tool. If you or someone you know is in acute distress in India, call **Tele-MANAS (`14416` / `1800-891-4416`)** (24/7, free, multilingual).
