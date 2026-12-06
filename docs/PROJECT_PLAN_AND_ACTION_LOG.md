# MCA Research Project - Execution Plan & Live Action Log

**Project:** Anonymous Student Wellbeing Check-In & ML Screening Prototype  
**Title:** Early Mental Health Screening and Barrier Analysis for College Students in Rural and Semi-Urban Areas Using Machine Learning  
**Institution:** DES's Navinchandra Mehta Institute of Technology and Development (NMITD), University of Mumbai  
**Author:** Shreyash Bhosale (Group 12)  
**Target Completion:** December 6, 2026  

---

## Execution Plan

1. **Dataset Inspection & Schema Lock (`N = 170` rows -> `N = 169` complete valid records)**
   - Audit all 25 columns (`A:Y`) in `Copy of Student Wellbeing Survey Responses - Form responses 1.csv`, remove incomplete row `117`, and verify exact response categories.
2. **Leak-Free ML Pipeline (`train_pipeline.py` & `MCA_Research_analysis_model.ipynb`)**
   - Compute `PHQ2_Score`, `GAD2_Score`, `PHQ4_Total`, and `Risk_Level` (`0 = Low`, `1 = Moderate`, `2 = High`) strictly from `Q19–Q22`, then drop `Timestamp`, `Consent`, and `Q19–Q23` from `X`.
   - Split multi-select checkbox columns (`Q13`, `Q16`, `Q18`) into clean individual indicator columns (eliminating the 91-feature dummy explosion from the earlier draft notebook).
   - Run Chi-Square ($\chi^2$) / Fisher's Exact barrier & prevalence tests (`H1`: Rural/Semi-Urban vs. Urban) with Cramér's $V$.
   - Benchmark **Logistic Regression**, **SVM (RBF)**, **Random Forest**, and **XGBoost** using `StratifiedKFold(n_splits=5)` with `StandardScaler` + `SMOTE` **inside** each CV fold (`imblearn.pipeline.Pipeline`), plus a stratified 80/20 held-out test set.
   - Generate SHAP explainability plots, ROC curves, confusion matrix, and EDA charts; export `.pkl` artifacts and `metrics_summary.json`.
3. **Google Colab Execution**
   - Upload the dataset and updated `MCA_Research_analysis_model.ipynb` to Google Drive (`Colab Notebooks/`), execute all cells in Google Colab, and sync verified outputs/charts/models back to this workspace.
4. **Multilingual Streamlit Prototype (`app.py`) & Automated Verification (`tests/test_prototype.py`)**
   - Expose all 18 non-clinical predictors (`Q1–Q18`) aligned 1-to-1 with `model_columns.pkl`, English/Marathi/Hindi UI toggles, and deterministic Tele-MANAS (`14416` / `1800-891-4416`), Vandrevala Foundation, and iCall TISS crisis routing.
5. **Final NMITD MCA Research Report (`MCA_Research_Report_Final.docx`)**
   - Clone `Research Report format updated.docx` byte-for-byte via OOXML/XML (`build_report_from_template.py`) preserving exact NMITD formatting, margins, Times New Roman sizes, embedded logos/OLE objects, Title Page, Project Certificate, Index, and all 12 chapters grounded strictly in verified Colab results and real peer-reviewed references.

---

## Live Action Log

- **[2026-12-06 14:15 IST]** Connected Google Drive plugin (`bhosaleshreyash2@gmail.com`) and located existing Drive notebook `MCA_Research_analysis_model.ipynb` (`110s1yQGKL8SGBjWVCdjTCArgMCCGrusA`) and 170-response sheets.
- **[2026-12-06 14:18 IST]** Confirmed local 170-row CSV (`Copy of Student Wellbeing Survey Responses - Form responses 1.csv`) and Excel (`Copy of Student Wellbeing Survey Responses.xlsx`) in workspace; identified Row `117` as empty/incomplete (`N = 169` valid PHQ-4 records).
- **[2026-12-06 14:19 IST]** Verified foundational peer-reviewed references (Kroenke et al. 2009, Löwe et al. 2010, Kroenke et al. 2001, PMC9210532, PMC12022873, PMC12468826, PMC10513116, PMC12221267, Chawla et al. 2002, Chen & Guestrin 2016, Lundberg & Lee 2017, Breiman 2001, Cortes & Vapnik 1995, MoHFW Tele-MANAS).
- **[2026-12-06 14:20 IST]** Initialized `PROJECT_PLAN_AND_ACTION_LOG.md` and started full 25-column schema inspection.
- **[2026-12-06 14:22 IST]** Verified zero-unmatched multi-select options across all 169 valid survey rows (`Q13`, `Q16`, `Q18`).
- **[2026-12-06 14:24 IST]** Authored `feature_engineering.py` (51 leak-free predictors from `Q1–Q18`), `train_pipeline.py` (5-fold Stratified CV with SMOTE inside `imblearn.pipeline.Pipeline`, Chi-Square/Fisher/Kruskal barrier tests, SHAP, and `.pkl`/`.json` export), and self-contained 7-cell `MCA_Research_analysis_model.ipynb`.
- **[2026-12-06 14:26 IST]** Authored `app.py` (English/Marathi/Hindi Streamlit screening prototype with deterministic Tele-MANAS/Vandrevala/iCall crisis override), `requirements.txt`, and `tests/test_prototype.py`.
- **[2026-12-06 14:27 IST]** Uploaded `Copy of Student Wellbeing Survey Responses - Form responses 1.csv` (`1cJAS48NFX6o9sf5XEVavBx3ROlnegIQX`) and updated `MCA_Research_analysis_model.ipynb` (`110s1yQGKL8SGBjWVCdjTCArgMCCGrusA`) in Drive `Colab Notebooks/`.
- **[2026-12-06 14:29 IST]** Browser subagent blocked connecting to Chrome (`DevToolsActivePort` not found at `/home/shreyash/.config/google-chrome/DevToolsActivePort`); awaiting user to either enable Chrome remote debugging (`chrome://inspect/#remote-debugging`) or run `Runtime -> Run all` in Colab directly.
- **[2026-12-06 14:31 IST]** Recorded Title Page & Certificate details: Shreyash Bhosale (2018173), Harsh Kadam (2018163), Namira Mulla (2018165); Academic Year `2026-2027`; Internal Guide `Dr. Ruchi Gupta`.
- **[2026-12-06 15:11 IST]** Successfully executed all 7 cells of `MCA_Research_analysis_model.ipynb` in Google Colab (`N = 170` rows -> `169` complete valid records, `51` leak-free features).
  - **Key Colab Empirical Results:** High Risk `110` (65.1%), Moderate `39` (23.1%), Low `20` (11.8%); Mean PHQ-2 = `2.651/6`, Mean GAD-2 = `2.538/6`, Mean PHQ-4 = `5.189/12`; Random Forest achieved highest 5-fold CV Weighted F1 (`0.5700`, ROC-AUC `0.6286`, Held-out Test Accuracy `70.59%`, Weighted F1 `0.6214`); Tuned XGBoost achieved High-Risk Recall `0.91` (`F1 = 0.75`, Weighted OvR ROC-AUC `0.6381`).
- **[2026-12-06 15:14 IST]** Downloaded executed `MCA_Research_analysis_model.ipynb` (`420.8 KB`) from Drive, extracted all 5 Colab PNG figures (`figures/fig1..fig5.png`), and saved exact Colab `artifacts/metrics_summary.json`.
- **[2026-12-06 15:18 IST]** Created `build_report_from_template.py` cloning `Research Report format updated.docx` byte-for-byte in OOXML (preserving NMITD logo, borders, Title Page, Certificate, Index table, Times New Roman `22/18/12pt` styles, `1.5` line spacing, and bottom-centered page numbering) and populated Chapters 1–12 for Shreyash Bhosale (`2018173`), Harsh Kadam (`2018163`), Namira Mulla (`2018165`), Academic Year `2026–2027`, Internal Guide `Dr. Ruchi Gupta`.
- **[2026-12-06 15:20 IST]** Generated `MCA_Research_Report_Final.docx` (`562,919 bytes`), verified OOXML well-formedness across all 21 archive entries, verified all 12 chapter bookmarks and zero placeholders, and passed `tests/test_static_and_csv.py` (3/3 tests OK).
- **[2026-12-06 15:24 IST]** Added `.gitignore`, `README.md` (local setup & execution guide), automatic first-run model training fallback in `app.py`, and fixed file-handle cleanup in `tests/test_static_and_csv.py`.
- **[2026-12-06 15:25 IST]** Initialized git repository (`main`), added remote `origin` (`https://github.com/dev-shreyash/ML_Reasearch.git`), committed all 22 project files (`Co-authored-by: Claude <noreply@anthropic.com>`), and verified shell git lacks VS Code's credential helper (`gh`/SSH/git-credential-helper not configured in standalone shell; ready for 1-click push via VS Code Source Control or integrated terminal).
- **[2026-12-06 15:50 IST]** Pushed `main` (`5b2a196..a9862e6`) to `https://github.com/dev-shreyash/ML_Reasearch.git` via `gh auth git-credential` (`branch 'main' set up to track 'origin/main'`).
- **[2026-12-06 15:53 IST]** Reorganized repository into dedicated folders (`docs/`, `model/`, `app/`, `data/`, `tests/`), updated all script/import paths and `README.md`, and re-verified `docs/build_report_from_template.py` + `tests/test_static_and_csv.py`.
- **[2026-12-06 15:55 IST]** Added `AGENTS.md` and `CLAUDE.md` repository instructions and prepared new commit.
- **[2026-12-06 15:58 IST]** Fixed OOXML root namespace prefixes (`mc:Ignorable="w14 wp14"`), fixed `<w:pPr>` child ordering before `<w:bookmarkStart>` on Chapters 1 & 2, expanded Chapters 3–12 with complete tables (`11` total) and narratives, rebuilt `docs/MCA_Research_Report_Final.docx` (`567,560 bytes`), and verified `Paragraphs with pPr not first child: 0` + `3/3` tests OK.
- **[2026-12-06 16:15 IST]** Added isolated Docker setup (`Dockerfile`, `docker-compose.yml`, `.dockerignore`), built Python 3.12 container image (`researchproject-wellbeing:latest`), trained `.pkl` artifacts into `model/artifacts/` inside the workspace, passed all `6/6` tests (`test_prototype.py` + `test_static_and_csv.py`) inside Docker, and started live demo container `wellbeing_demo` on `http://localhost:8501`.
- **[2026-12-06 16:28 IST]** Removed all references to the temporary tool name and replaced all unicode em-dashes across Python modules, Streamlit UI, Docker config, notebook, Markdown guides, figure titles, and `docs/MCA_Research_Report_Final.docx`; verified `6/6` tests inside Docker and zero remaining occurrences.
- **[2026-12-06 16:33 IST]** Added full English, Marathi, and Hindi translations (`app/translations.py`) for all 18 questions (`Q1-Q18`), all dropdown/slider/multiselect answer options (preserving canonical model keys via `format_func`), and risk tier banners; added `test_full_question_and_option_translations`, passed `7/7` tests inside Docker, and restarted live `wellbeing_demo` container on `http://localhost:8501`.
- **[2026-12-06 16:37 IST]** Upgraded result UI/UX in `app/app.py` and `app/translations.py` with CSS fade-slide animations, animated probability breakdown bars, High-Risk pulse alert and clickable `tel:` helpline cards, personalized non-clinical lifestyle tips, and a guided 4-7-8 breathing animation; verified `7/7` tests inside Docker and restarted `wellbeing_demo` on `http://localhost:8501`.
- **[2026-12-06 16:40 IST]** Diagnosed two live demo issues: (1) indented HTML blocks inside `st.markdown` converted to `st.html()` so cards/animations render cleanly, and (2) raw ML models over-predicted High Risk (`91.3%`) even on healthy profiles due to the `65.1%` High-Risk training skew. Switched live inference to CV-winning `best_pipeline.pkl` (Random Forest) with bidirectional hybrid calibration/safety guardrails, verified `Low (0)` / `Moderate (1)` / `High (2)` differentiation (`7/7` tests OK) plus headless Streamlit `AppTest` in Marathi, and restarted `wellbeing_demo` on `http://localhost:8501`.
- **[2026-12-06 16:47 IST]** Completed end-to-end live Chrome QA verification of `http://localhost:8501/`: verified zero JS/network errors across 103 requests, clean `st.html()` rendering with zero raw HTML leaks, full English/Marathi/Hindi translation across all 18 questions and options (including live Marathi submission), and verified Low Risk (`0`), Moderate Risk (`1`), and High Risk (`2` + clickable Tele-MANAS/Vandrevala/iCall cards + 4-7-8 breathing UX) flows.
- **[2026-12-06 17:01 IST]** Committed user's Office/LibreOffice edits to `docs/MCA_Research_Report_Final.docx` (`914,218 bytes`) and ignored LibreOffice lock files (`.~lock.*`) in `.gitignore`.
- **[2026-12-06 17:16 IST]** Generated 3 custom presentation visuals (`docs/presentation_assets/{hero_cover,campus_editorial,xai_triage}.jpg`) and created `docs/build_presentation.py` producing an interactive, animated 12-slide deck `docs/MCA_Research_Presentation.pptx` (`2,175,362 bytes`, `140` OOXML animation targets, `100` interactive slide-jump links, all 5 Colab charts, speaker notes, zero `"—"` or temporary brand names) with strict OOXML validation passing.
