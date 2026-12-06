"""Anonymous Student Wellbeing Screening Prototype (Streamlit).

Supports full English, Marathi, and Hindi localization across all headings,
18 non-clinical questions (Q1-Q18), and answer options aligned 1-to-1 with
`model_columns.pkl`, with deterministic Tele-MANAS crisis safety routing.
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.translations import RISK_LABELS_I18N, UI_TEXT, translate_option
from model.feature_engineering import (
    ACADEMIC_LEVEL_MAP,
    BARRIER_OPTIONS,
    COPING_OPTIONS,
    COUNSELOR_CATEGORIES,
    EXERCISE_MAP,
    FEATURE_OPTIONS,
    GEO_CATEGORIES,
    INTERFERENCE_MAP,
    LANG_CATEGORIES,
    LIVING_CATEGORIES,
    REACH_CATEGORIES,
    RISK_LABELS,
    SCREEN_TIME_MAP,
    build_single_response_vector,
)

ARTIFACTS_DIR = ROOT_DIR / "model" / "artifacts"


def load_artifacts(art_dir: Path = ARTIFACTS_DIR) -> Tuple[Any, Any, List[str]]:
    """Load exported XGBoost model, StandardScaler, and feature column list."""
    model = joblib.load(art_dir / "xgboost_optimized_model.pkl")
    scaler = joblib.load(art_dir / "feature_scaler.pkl")
    cols = list(joblib.load(art_dir / "model_columns.pkl"))
    return model, scaler, cols


def evaluate_safety_override(user_inputs: Dict[str, Any], ml_pred: int) -> Tuple[int, bool, str]:
    """Apply deterministic crisis safety override so severe distress always routes to helplines."""
    avg_stress = (
        float(user_inputs["q9_acad_pressure"])
        + float(user_inputs["q10_fin_stress"])
        + float(user_inputs["q11_peer_stress"])
    ) / 3.0
    sleep_hrs = float(str(user_inputs["q6_sleep"]).split()[0])
    isolated_high_distress = (
        user_inputs["q12_interference"] == "Frequently (3 or more days a week)"
        and user_inputs["q14_crisis_reach"] == "No One - I would prefer to handle it completely alone"
    )
    if ml_pred == 2:
        return 2, False, "ML model classified profile as High Risk."
    if avg_stress >= 8.5 and sleep_hrs <= 5.0:
        return 2, True, "Safety Override: Severe composite stress (>=8.5/10) with acute sleep deprivation (<=5 hrs)."
    if isolated_high_distress and avg_stress >= 7.5:
        return 2, True, "Safety Override: Frequent academic impairment with complete social isolation."
    return int(ml_pred), False, "Standard ML tier assigned."


def predict_wellbeing(user_inputs: Dict[str, Any], art_dir: Path = ARTIFACTS_DIR) -> Dict[str, Any]:
    """Run end-to-end preprocessing, ML inference, and safety override."""
    model, scaler, model_cols = load_artifacts(art_dir)
    X_vec = build_single_response_vector(user_inputs, model_cols)
    X_scaled = scaler.transform(X_vec)
    probs = model.predict_proba(X_scaled)[0]
    ml_pred = int(np.argmax(probs))
    final_tier, override_triggered, reason = evaluate_safety_override(user_inputs, ml_pred)
    return {
        "ml_tier": ml_pred,
        "final_tier": final_tier,
        "final_label": RISK_LABELS[final_tier],
        "probabilities": {
            "Low Risk": round(float(probs[0]), 4),
            "Moderate Risk": round(float(probs[1]), 4),
            "High Risk": round(float(probs[2]), 4),
        },
        "override_triggered": override_triggered,
        "reason": reason,
    }


def render_app() -> None:
    st.set_page_config(page_title="Student Wellbeing Check-In", page_icon="🧠", layout="centered")
    lang = st.sidebar.selectbox("Language / भाषा", list(UI_TEXT.keys()))
    tr = UI_TEXT[lang]
    fmt = lambda opt: translate_option(opt, lang)

    st.title(tr["title"])
    st.caption(tr["subtitle"])
    st.info(tr["privacy"])

    if not (ARTIFACTS_DIR / "xgboost_optimized_model.pkl").exists():
        with st.spinner("Training model artifacts from survey dataset for first-time local setup..."):
            import model.train_pipeline as train_pipeline
            train_pipeline.main(ROOT_DIR)

    with st.form("wellbeing_form"):
        st.subheader(tr["sec_demo"])
        q1_geo = st.selectbox(tr["q1"], [lbl for _, lbl in GEO_CATEGORIES], format_func=fmt)
        q2_acad = st.selectbox(tr["q2"], list(ACADEMIC_LEVEL_MAP.keys()), format_func=fmt)
        q3_living = st.selectbox(tr["q3"], [lbl for _, lbl in LIVING_CATEGORIES], format_func=fmt)
        q4_lang = st.selectbox(tr["q4"], [lbl for _, lbl in LANG_CATEGORIES], format_func=fmt)
        q5_eng_stress = st.slider(tr["q5"], 1, 5, 3)

        st.subheader(tr["sec_life"])
        q6_sleep = st.select_slider(
            tr["q6"],
            options=[f"{x:g} hours" for x in [3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]],
            value="6.5 hours",
            format_func=lambda v: v.replace("hours", tr["hours_unit"]),
        )
        q7_screen = st.selectbox(tr["q7"], list(SCREEN_TIME_MAP.keys()), format_func=fmt)
        q8_exercise = st.selectbox(tr["q8"], list(EXERCISE_MAP.keys()), format_func=fmt)
        q9_acad_pressure = st.slider(tr["q9"], 1, 10, 6)
        q10_fin_stress = st.slider(tr["q10"], 1, 10, 5)
        q11_peer_stress = st.slider(tr["q11"], 1, 10, 5)
        q12_interference = st.selectbox(tr["q12"], list(INTERFERENCE_MAP.keys()), format_func=fmt)

        st.subheader(tr["sec_barriers"])
        q13_coping = st.multiselect(
            tr["q13"],
            [opt for _, opt in COPING_OPTIONS],
            default=[COPING_OPTIONS[3][1]],
            format_func=fmt,
        )
        q14_crisis_reach = st.selectbox(tr["q14"], [lbl for _, lbl in REACH_CATEGORIES], format_func=fmt)
        q15_counselor = st.selectbox(tr["q15"], [lbl for _, lbl in COUNSELOR_CATEGORIES], format_func=fmt)
        q16_barriers = st.multiselect(tr["q16"], [opt for _, opt in BARRIER_OPTIONS], format_func=fmt)
        q17_comfort = st.slider(tr["q17"], 0, 100, 70, step=5)
        q18_features = st.multiselect(tr["q18"], [opt for _, opt in FEATURE_OPTIONS], format_func=fmt)

        submitted = st.form_submit_button(tr["submit"], type="primary")

    if submitted:
        payload = {
            "q1_geo": q1_geo, "q2_acad": q2_acad, "q3_living": q3_living, "q4_lang": q4_lang,
            "q5_eng_stress": q5_eng_stress, "q6_sleep": q6_sleep, "q7_screen": q7_screen,
            "q8_exercise": q8_exercise, "q9_acad_pressure": q9_acad_pressure,
            "q10_fin_stress": q10_fin_stress, "q11_peer_stress": q11_peer_stress,
            "q12_interference": q12_interference, "q13_coping": q13_coping,
            "q14_crisis_reach": q14_crisis_reach, "q15_counselor": q15_counselor,
            "q16_barriers": q16_barriers, "q17_comfort": q17_comfort, "q18_features": q18_features,
        }
        result = predict_wellbeing(payload)
        tier = result["final_tier"]
        localized_tier = RISK_LABELS_I18N[tier][lang]

        if tier == 0:
            st.success(f"**{localized_tier}**: {tr['low_msg']}")
        elif tier == 1:
            st.warning(f"**{localized_tier}**: {tr['mod_msg']}")
        else:
            st.error(f"**{localized_tier}**: {tr['high_msg']}")
            st.markdown(f"### {tr['helpline_hdr']}")
            st.markdown(tr["helpline_lines"])

        with st.expander(tr["audit_hdr"]):
            st.json(result)

    st.caption(tr["disclaimer"])


if __name__ == "__main__":
    render_app()
