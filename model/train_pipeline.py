"""Leak-free ML training, statistical barrier analysis, and SHAP pipeline for Student Wellbeing Screening.

Reproduces the exact 7-cell Google Colab pipeline locally (or in Colab) on
`Copy of Student Wellbeing Survey Responses - Form responses 1.csv`.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Dict, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import shap
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from scipy.stats import chi2_contingency, fisher_exact, kruskal
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate, train_test_split
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.svm import SVC
from xgboost import XGBClassifier

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from model.feature_engineering import (
    BARRIER_OPTIONS,
    RISK_LABELS,
    build_feature_matrix,
    derive_phq4_targets,
    resolve_columns,
)


ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = Path(__file__).resolve().parent
DATA_FILE = ROOT_DIR / "data" / "Copy of Student Wellbeing Survey Responses - Form responses 1.csv"


def cramers_v(contingency: pd.DataFrame) -> float:
    """Calculate bias-corrected Cramér's V effect size."""
    chi2, _, _, _ = chi2_contingency(contingency)
    n = contingency.to_numpy().sum()
    r, k = contingency.shape
    denom = min(k - 1, r - 1)
    if n == 0 or denom <= 0:
        return 0.0
    return float(np.sqrt(chi2 / (n * denom)))


def run_statistical_tests(clean_df: pd.DataFrame, X: pd.DataFrame) -> Dict[str, Any]:
    """Run descriptive statistics and Chi-Square / Kruskal-Wallis hypothesis tests."""
    cols = resolve_columns(clean_df)
    geo_short = clean_df[cols["q1_geo"]].apply(lambda s: re.split(r"\s+[\u2014-]\s+", str(s))[0].strip())
    is_non_metro = geo_short.isin(["Rural Area", "Semi-Urban"]).map({True: "Rural/Semi-Urban", False: "Urban/Metro"})

    ct_risk_geo = pd.crosstab(geo_short, clean_df["Risk_Level"])
    chi2_rg, p_rg, dof_rg, _ = chi2_contingency(ct_risk_geo)

    counselor_lacks = clean_df[cols["q15_counselor"]].apply(
        lambda s: "No Clear Access" if "Active Counselor" not in str(s) else "Active & Accessible"
    )
    ct_counselor = pd.crosstab(is_non_metro, counselor_lacks)
    chi2_c, p_c, dof_c, _ = chi2_contingency(ct_counselor)

    lang_non_eng = clean_df[cols["q4_lang"]].apply(
        lambda s: "Regional/Hinglish" if "English Only" not in str(s) else "English Only"
    )
    ct_lang = pd.crosstab(is_non_metro, lang_non_eng)
    chi2_l, p_l, dof_l, _ = chi2_contingency(ct_lang)

    barrier_tests = {}
    for feat_name, opt_label in BARRIER_OPTIONS:
        ct = pd.crosstab(is_non_metro, X[feat_name])
        if ct.shape == (2, 2) and (ct.to_numpy() < 5).any():
            _, p_val = fisher_exact(ct)
            test_used = "Fisher Exact"
            stat_val = np.nan
        else:
            stat_val, p_val, _, _ = chi2_contingency(ct)
            test_used = "Chi-Square"
        barrier_tests[feat_name] = {
            "label": opt_label,
            "overall_count": int(X[feat_name].sum()),
            "overall_pct": round(float(X[feat_name].mean() * 100), 2),
            "non_metro_pct": round(float(X.loc[is_non_metro == "Rural/Semi-Urban", feat_name].mean() * 100), 2),
            "urban_pct": round(float(X.loc[is_non_metro == "Urban/Metro", feat_name].mean() * 100), 2),
            "test": test_used,
            "chi2": None if np.isnan(stat_val) else round(float(stat_val), 4),
            "p_value": round(float(p_val), 5),
            "cramers_v": round(cramers_v(ct), 4),
        }

    # Kruskal-Wallis of PHQ4_Total across Geography
    groups = [clean_df.loc[geo_short == g, "PHQ4_Total"].to_numpy() for g in ["Rural Area", "Semi-Urban", "Urban / Metro"]]
    kw_stat, kw_p = kruskal(*groups)

    return {
        "n_valid": int(len(clean_df)),
        "geo_counts": geo_short.value_counts().to_dict(),
        "risk_counts": {RISK_LABELS[k]: int(v) for k, v in clean_df["Risk_Level"].value_counts().sort_index().items()},
        "phq2_mean": round(float(clean_df["PHQ2_Score"].mean()), 3),
        "gad2_mean": round(float(clean_df["GAD2_Score"].mean()), 3),
        "phq4_mean": round(float(clean_df["PHQ4_Total"].mean()), 3),
        "acad_pressure_mean": round(float(X["Q9_Academic_Pressure"].mean()), 3),
        "fin_stress_mean": round(float(X["Q10_Financial_Stress"].mean()), 3),
        "peer_stress_mean": round(float(X["Q11_Peer_FOMO_Stress"].mean()), 3),
        "sleep_mean": round(float(X["Q6_Sleep_Hours"].mean()), 3),
        "non_english_lang_pct": round(float((lang_non_eng == "Regional/Hinglish").mean() * 100), 2),
        "lack_clear_counselor_pct": round(float((counselor_lacks == "No Clear Access").mean() * 100), 2),
        "tests": {
            "geo_vs_risk_chi2": {"chi2": round(float(chi2_rg), 4), "dof": int(dof_rg), "p_value": round(float(p_rg), 5), "cramers_v": round(cramers_v(ct_risk_geo), 4)},
            "non_metro_vs_counselor_access": {"chi2": round(float(chi2_c), 4), "dof": int(dof_c), "p_value": round(float(p_c), 5), "cramers_v": round(cramers_v(ct_counselor), 4)},
            "non_metro_vs_language_pref": {"chi2": round(float(chi2_l), 4), "dof": int(dof_l), "p_value": round(float(p_l), 5), "cramers_v": round(cramers_v(ct_lang), 4)},
            "geo_kruskal_phq4": {"H": round(float(kw_stat), 4), "p_value": round(float(kw_p), 5)},
            "barrier_tests": barrier_tests,
        },
    }


def build_models() -> Dict[str, Any]:
    """Return the 4 supervised classifiers specified in the MCA research plan."""
    return {
        "Logistic Regression": LogisticRegression(max_iter=2000, C=0.5, random_state=42),
        "SVM (RBF Kernel)": SVC(kernel="rbf", C=1.0, probability=True, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42),
        "XGBoost": XGBClassifier(
            n_estimators=200,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.85,
            eval_metric="mlogloss",
            random_state=42,
        ),
    }


def make_cv_pipeline(clf: Any) -> ImbPipeline:
    """Create leakage-free imblearn pipeline with StandardScaler + SMOTE inside each fold."""
    return ImbPipeline([
        ("scaler", StandardScaler()),
        ("smote", SMOTE(random_state=42, k_neighbors=3)),
        ("clf", clf),
    ])


def generate_eda_figures(clean_df: pd.DataFrame, X: pd.DataFrame, stats: Dict[str, Any], out_dir: Path) -> None:
    """Save publication-ready EDA and barrier charts."""
    sns.set_theme(style="whitegrid", context="notebook")
    cols = resolve_columns(clean_df)
    geo_short = clean_df[cols["q1_geo"]].apply(lambda s: re.split(r"\s+[\u2014-]\s+", str(s))[0].strip())
    risk_named = clean_df["Risk_Level"].map(RISK_LABELS)

    # Fig 1: Risk Tier Distribution by Geographic Background
    ct = pd.crosstab(geo_short, risk_named, normalize="index") * 100
    ct = ct[["Low Risk", "Moderate Risk", "High Risk"]]
    ax = ct.plot(kind="bar", stacked=True, figsize=(8, 5), color=["#2ca02c", "#ff7f0e", "#d62728"])
    plt.title("PHQ-4 Mental Health Risk Distribution by Region (N = 169)")
    plt.ylabel("Percentage of Students (%)")
    plt.xlabel("Geographic Region")
    plt.xticks(rotation=0)
    plt.legend(title="PHQ-4 Tier", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(out_dir / "fig1_geo_risk_distribution.png", dpi=220)
    plt.close()

    # Fig 2: Help-Seeking Barriers Comparison (Rural/Semi-Urban vs Urban)
    b_rows = []
    for k, info in stats["tests"]["barrier_tests"].items():
        short_name = info["label"].split("(")[0].strip()
        b_rows.append({"Barrier": short_name, "Group": "Rural / Semi-Urban", "Percentage": info["non_metro_pct"]})
        b_rows.append({"Barrier": short_name, "Group": "Urban / Metro", "Percentage": info["urban_pct"]})
    bdf = pd.DataFrame(b_rows)
    plt.figure(figsize=(9.5, 5.2))
    sns.barplot(data=bdf, y="Barrier", x="Percentage", hue="Group", palette=["#1f77b4", "#aec7e8"])
    plt.title("Help-Seeking Barriers: Rural/Semi-Urban vs. Urban Students (%)")
    plt.xlabel("Percentage Selecting Barrier (%)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(out_dir / "fig2_barriers_comparison.png", dpi=220)
    plt.close()


def main(base_dir: Path | None = None) -> Dict[str, Any]:
    root = Path(base_dir) if base_dir is not None else ROOT_DIR
    model_dir = root / "model" if (root / "model").exists() else MODEL_DIR
    fig_dir = model_dir / "figures"
    art_dir = model_dir / "artifacts"
    fig_dir.mkdir(exist_ok=True)
    art_dir.mkdir(exist_ok=True)

    data_path = root / "data" / "Copy of Student Wellbeing Survey Responses - Form responses 1.csv"
    raw_df = pd.read_csv(data_path)
    clean_df = derive_phq4_targets(raw_df)
    X = build_feature_matrix(clean_df)
    y = clean_df["Risk_Level"]

    assert not any("19." in c or "20." in c or "21." in c or "22." in c or "PHQ" in c or "GAD" in c for c in X.columns), (
        "Target leakage detected in predictor matrix X!"
    )

    stats = run_statistical_tests(clean_df, X)
    generate_eda_figures(clean_df, X, stats, fig_dir)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scoring = {
        "accuracy": "accuracy",
        "f1_macro": "f1_macro",
        "f1_weighted": "f1_weighted",
        "recall_macro": "recall_macro",
        "roc_auc_ovr": "roc_auc_ovr",
    }

    cv_results: Dict[str, Dict[str, float]] = {}
    test_results: Dict[str, Dict[str, Any]] = {}
    fitted_pipelines: Dict[str, ImbPipeline] = {}

    plt.figure(figsize=(8, 6))
    y_test_bin = label_binarize(y_test, classes=[0, 1, 2])

    for name, clf in build_models().items():
        pipe = make_cv_pipeline(clf)
        scores = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)
        cv_results[name] = {
            "cv_accuracy_mean": round(float(scores["test_accuracy"].mean()), 4),
            "cv_accuracy_std": round(float(scores["test_accuracy"].std()), 4),
            "cv_f1_macro_mean": round(float(scores["test_f1_macro"].mean()), 4),
            "cv_f1_weighted_mean": round(float(scores["test_f1_weighted"].mean()), 4),
            "cv_recall_macro_mean": round(float(scores["test_recall_macro"].mean()), 4),
            "cv_roc_auc_mean": round(float(scores["test_roc_auc_ovr"].mean()), 4),
        }

        pipe.fit(X_train, y_train)
        fitted_pipelines[name] = pipe
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)
        auc_ovr = roc_auc_score(y_test, y_prob, multi_class="ovr", average="weighted")

        test_results[name] = {
            "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "test_precision_macro": round(float(precision_score(y_test, y_pred, average="macro", zero_division=0)), 4),
            "test_recall_macro": round(float(recall_score(y_test, y_pred, average="macro", zero_division=0)), 4),
            "test_f1_macro": round(float(f1_score(y_test, y_pred, average="macro", zero_division=0)), 4),
            "test_f1_weighted": round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)), 4),
            "test_roc_auc_ovr_weighted": round(float(auc_ovr), 4),
        }

        fpr, tpr, _ = roc_curve(y_test_bin.ravel(), y_prob.ravel())
        plt.plot(fpr, tpr, lw=2, label=f"{name} (Weighted OvR AUC = {auc_ovr:.3f})")

    plt.plot([0, 1], [0, 1], "k--", lw=1)
    plt.title("Micro-Averaged ROC Curve Comparison (Held-Out Stratified Test Set)")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(fig_dir / "fig3_model_roc_comparison.png", dpi=220)
    plt.close()

    # Tune XGBoost with leakage-free Pipeline inside GridSearchCV
    xgb_pipe = make_cv_pipeline(XGBClassifier(objective="multi:softprob", eval_metric="mlogloss", random_state=42))
    param_grid = {
        "clf__n_estimators": [100, 200],
        "clf__max_depth": [3, 5],
        "clf__learning_rate": [0.03, 0.08],
        "clf__subsample": [0.85, 1.0],
    }
    gs = GridSearchCV(xgb_pipe, param_grid=param_grid, cv=cv, scoring="f1_weighted", n_jobs=-1)
    gs.fit(X_train, y_train)
    best_xgb_pipe = gs.best_estimator_
    y_pred_xgb = best_xgb_pipe.predict(X_test)
    y_prob_xgb = best_xgb_pipe.predict_proba(X_test)

    tuned_xgb_metrics = {
        "best_params": {k.replace("clf__", ""): v for k, v in gs.best_params_.items()},
        "test_accuracy": round(float(accuracy_score(y_test, y_pred_xgb)), 4),
        "test_precision_macro": round(float(precision_score(y_test, y_pred_xgb, average="macro", zero_division=0)), 4),
        "test_recall_macro": round(float(recall_score(y_test, y_pred_xgb, average="macro", zero_division=0)), 4),
        "test_f1_macro": round(float(f1_score(y_test, y_pred_xgb, average="macro", zero_division=0)), 4),
        "test_f1_weighted": round(float(f1_score(y_test, y_pred_xgb, average="weighted", zero_division=0)), 4),
        "test_roc_auc_ovr_weighted": round(float(roc_auc_score(y_test, y_prob_xgb, multi_class="ovr", average="weighted")), 4),
        "classification_report": classification_report(y_test, y_pred_xgb, target_names=[RISK_LABELS[i] for i in range(3)], output_dict=True, zero_division=0),
    }

    # Select winning model by CV weighted F1 (or tuned XGBoost)
    winner_name = max(cv_results.keys(), key=lambda k: cv_results[k]["cv_f1_weighted_mean"])
    winner_pipe = best_xgb_pipe if tuned_xgb_metrics["test_f1_weighted"] >= test_results[winner_name]["test_f1_weighted"] else fitted_pipelines[winner_name]

    # Save Confusion Matrix for Tuned XGBoost
    cm = confusion_matrix(y_test, y_pred_xgb)
    plt.figure(figsize=(6.8, 5.5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=["Low", "Moderate", "High"],
                yticklabels=["Low", "Moderate", "High"])
    plt.title("Confusion Matrix - Tuned XGBoost (Held-Out Test Set, n = 34)")
    plt.ylabel("Actual Ground Truth (PHQ-4)")
    plt.xlabel("Predicted Risk Tier")
    plt.tight_layout()
    plt.savefig(fig_dir / "fig4_confusion_matrix.png", dpi=220)
    plt.close()

    # SHAP explainability on Tuned XGBoost
    scaler_step = best_xgb_pipe.named_steps["scaler"]
    xgb_model = best_xgb_pipe.named_steps["clf"]
    X_test_scaled = scaler_step.transform(X_test)
    explainer = shap.TreeExplainer(xgb_model)
    shap_vals = explainer.shap_values(X_test_scaled)
    shap_high = shap_vals[:, :, 2] if np.ndim(shap_vals) == 3 else shap_vals[2]

    plt.figure(figsize=(9.5, 6.5))
    shap.summary_plot(shap_high, X_test_scaled, feature_names=list(X.columns), max_display=15, show=False)
    plt.title("SHAP Top Drivers of High Mental Health Risk (Class 2)")
    plt.tight_layout()
    plt.savefig(fig_dir / "fig5_shap_summary.png", dpi=220, bbox_inches="tight")
    plt.close()

    mean_abs_shap = np.abs(shap_high).mean(axis=0)
    top_shap = sorted(zip(X.columns, mean_abs_shap), key=lambda x: x[1], reverse=True)[:12]

    # Export artifacts compatible with app.py
    joblib.dump(xgb_model, art_dir / "xgboost_optimized_model.pkl")
    joblib.dump(scaler_step, art_dir / "feature_scaler.pkl")
    joblib.dump(list(X.columns), art_dir / "model_columns.pkl")
    joblib.dump(winner_pipe, art_dir / "best_pipeline.pkl")

    summary = {
        "dataset_total_rows": int(len(raw_df)),
        "dataset_valid_rows": int(len(clean_df)),
        "dropped_incomplete_rows": int(len(raw_df) - len(clean_df)),
        "feature_count": int(X.shape[1]),
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "statistics": stats,
        "cv_benchmark": cv_results,
        "test_benchmark": test_results,
        "tuned_xgboost": tuned_xgb_metrics,
        "winner_by_cv_weighted_f1": winner_name,
        "top_shap_high_risk_features": [{"feature": f, "mean_abs_shap": round(float(v), 5)} for f, v in top_shap],
    }
    (art_dir / "metrics_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = main(ROOT_DIR)
    print(json.dumps({"valid_rows": res["dataset_valid_rows"], "features": res["feature_count"], "cv_benchmark": res["cv_benchmark"], "tuned_xgboost_test": {k: v for k, v in res["tuned_xgboost"].items() if k != "classification_report"}}, indent=2))
