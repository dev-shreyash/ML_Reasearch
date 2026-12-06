# AGENTS.md - Repository Guide for Coding Agents

## Project Overview
**Anonymous Student Wellbeing Check-In & ML Screening Prototype** - *Early Mental Health Screening and Barrier Analysis for College Students in Rural and Semi-Urban Areas Using Machine Learning* (MCA Research Project, Group 12, DES's NMITD, University of Mumbai).

## Directory Layout
- `app/app.py`: Multilingual (English / Marathi / Hindi) Streamlit screening prototype.
- `model/`:
  - `feature_engineering.py`: Single source of truth for the `51` leak-free features (`Q1-Q18`) and PHQ-4 `Risk_Level` target derivation (`Q19-Q22`).
  - `train_pipeline.py`: Reproducible local training, Chi-Square/Kruskal-Wallis barrier tests, 5-fold Stratified CV (`SMOTE` inside `imblearn.pipeline.Pipeline`), SHAP analysis, and `.pkl`/`.json` export.
  - `MCA_Research_analysis_model.ipynb`: Self-contained 7-cell Google Colab notebook.
  - `artifacts/` & `figures/`: Exported metrics (`metrics_summary.json`), `.pkl` models, and PNG figures (`fig1..fig5.png`).
- `docs/`:
  - `Research Report format updated.docx`: Official NMITD template (do **not** alter its styling/margins/assets).
  - `build_report_from_template.py`: Pure-stdlib OOXML cloner generating `docs/MCA_Research_Report_Final.docx` from `model/artifacts/metrics_summary.json`, `model/figures/*.png`, and `data/*.csv`.
  - `PROJECT_PLAN_AND_ACTION_LOG.md`: Chronological project execution log.
- `data/`: Survey dataset (`170` rows total, `169` complete valid records after dropping incomplete Row `117`).
- `tests/`: Automated static/CSV-parity and prototype unit tests.

## Mandatory Engineering Guardrails
1. **Zero Target Leakage:** Never include `Q19-Q22` (PHQ-2 / GAD-2), `PHQ2_Score`, `GAD2_Score`, `PHQ4_Total`, `Timestamp`, `Consent`, or `Q23` in `X` or `model_columns.pkl`.
2. **Leakage-Free Cross-Validation:** Always apply `StandardScaler` and `SMOTE` inside `imblearn.pipeline.Pipeline` during CV; never oversample before splitting.
3. **Schema Single Source of Truth:** Keep `app/app.py` and `model/train_pipeline.py` aligned through `model/feature_engineering.py`. Any change to `Q1-Q18` encoding must be mirrored in `model/MCA_Research_analysis_model.ipynb`.
4. **Clinical Safety & Zero-PII:** Never store names, emails, roll numbers, or phone numbers. Preserve `evaluate_safety_override()` in `app/app.py` routing severe distress to **Tele-MANAS (`14416` / `1800-891-4416`)**, **Vandrevala Foundation (`+91 9999 666 555`)**, and **iCall TISS (`9152987821`)**.
5. **Report Integrity:** Never fabricate citations or metrics. Regenerate `docs/MCA_Research_Report_Final.docx` strictly via `python3 docs/build_report_from_template.py` so the NMITD template formatting stays intact.

## Common Commands
```bash
# Run zero-dependency static, PNG, and CSV-parity checks
python3 -m unittest tests/test_static_and_csv.py -v

# Run full prototype tests (requires dependencies in requirements.txt)
python3 -m unittest tests/test_prototype.py -v

# Train models and generate artifacts/figures locally
python3 model/train_pipeline.py

# Launch Streamlit prototype (Docker isolated, recommended)
docker compose up --build -d

# Run full test suite inside Docker
docker compose run --rm wellbeing python -m unittest discover -s tests -v

# Launch Streamlit prototype (local Python venv)
streamlit run app/app.py

# Rebuild NMITD DOCX report from template
python3 docs/build_report_from_template.py
```
