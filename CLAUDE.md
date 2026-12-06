# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project Context
This repository implements an anonymous, multilingual (English / Marathi / Hindi) college student mental health screening prototype and MCA research study at DES's Navinchandra Mehta Institute of Technology and Development (NMITD), University of Mumbai.

- **Dataset:** `data/Copy of Student Wellbeing Survey Responses - Form responses 1.csv` (`170` survey records -> `169` complete valid records after dropping incomplete Row `117`).
- **Target (`Risk_Level`):** Derived strictly from PHQ-4 (`Q19-Q22`: PHQ-2 + GAD-2).
- **Predictors (`X`):** `51` leak-free features engineered from `Q1-Q18` in `model/feature_engineering.py`.

## Key Architecture & Files
- `model/feature_engineering.py`: Canonical PHQ-4 target derivation and 51-feature encoder shared by training and inference.
- `model/train_pipeline.py`: Local ML pipeline (`Logistic Regression`, `SVM`, `Random Forest`, `XGBoost` with `SMOTE` inside `imblearn.pipeline.Pipeline` 5-fold Stratified CV, Chi-Square/Kruskal-Wallis hypothesis tests, SHAP plots, `.pkl` & `metrics_summary.json` export).
- `model/MCA_Research_analysis_model.ipynb`: Self-contained Google Colab version of the pipeline.
- `app/app.py`: Streamlit UI with English/Marathi/Hindi translations, automatic first-run local training fallback if `.pkl` files are absent, and deterministic crisis safety override (`evaluate_safety_override`) displaying Tele-MANAS (`14416`), Vandrevala Foundation, and iCall TISS.
- `docs/build_report_from_template.py`: Clones `docs/Research Report format updated.docx` via Python `zipfile` + `xml.etree.ElementTree` (zero external dependencies) to produce `docs/MCA_Research_Report_Final.docx` without altering official NMITD borders, logo assets, or typography.

## Verification & Rules
- Do **not** add `Q19-Q22` or clinical scores into `X` (`test_prototype.py` asserts zero leakage).
- Do **not** redesign `docs/MCA_Research_Report_Final.docx`; always edit and run `docs/build_report_from_template.py`.
- Verify changes with:
  - `docker compose run --rm wellbeing python -m unittest discover -s tests -v` (full isolated Docker test suite)
  - `python3 -m unittest tests/test_static_and_csv.py -v` (zero external dependencies)
  - `python3 -m unittest tests/test_prototype.py -v` (after `pip install -r requirements.txt`)
  - `python3 docs/build_report_from_template.py` (when updating report content)
