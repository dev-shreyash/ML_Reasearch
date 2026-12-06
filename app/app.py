"""Anonymous Student Wellbeing Screening Prototype (Streamlit).

Supports full English, Marathi, and Hindi localization across all headings,
18 non-clinical questions (Q1-Q18), st.html-rendered animated result cards,
guided 4-7-8 breathing UX, and bidirectional clinical safety guardrails.
"""

from __future__ import annotations

from pathlib import Path
import sys
import time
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


def inject_custom_css() -> None:
    """Inject clean CSS animations and accessible result-card styling via st.html."""
    st.html(
        """
        <style>
        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes growBar {
            from { width: 0%; }
            to { width: var(--target-w); }
        }
        @keyframes pulseAlert {
            0%, 100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.28); }
            50% { box-shadow: 0 0 0 10px rgba(220, 38, 38, 0.0); }
        }
        @keyframes breatheCircle {
            0%   { transform: scale(0.76); background: rgba(56, 189, 248, 0.25); }
            21%  { transform: scale(1.16); background: rgba(14, 165, 233, 0.45); }
            58%  { transform: scale(1.16); background: rgba(20, 184, 166, 0.45); }
            100% { transform: scale(0.76); background: rgba(56, 189, 248, 0.25); }
        }
        .wb-hero {
            padding: 1.15rem 1.35rem;
            border-radius: 14px;
            background: linear-gradient(135deg, rgba(14, 116, 144, 0.14), rgba(59, 130, 246, 0.1));
            border: 1px solid rgba(56, 189, 248, 0.3);
            margin-bottom: 0.4rem;
            animation: fadeSlideUp 0.45s ease-out both;
        }
        .wb-hero h1 { margin: 0 0 0.3rem 0; font-size: 1.7rem; line-height: 1.25; }
        .wb-hero p { margin: 0; opacity: 0.9; font-size: 0.94rem; }
        .wb-result-card {
            padding: 1.25rem 1.4rem;
            border-radius: 16px;
            margin: 0.4rem 0 0.6rem 0;
            animation: fadeSlideUp 0.5s ease-out both;
        }
        .wb-tier-0 {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(5, 150, 105, 0.08));
            border: 1.5px solid rgba(16, 185, 129, 0.55);
        }
        .wb-tier-1 {
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.16), rgba(217, 119, 6, 0.08));
            border: 1.5px solid rgba(245, 158, 11, 0.6);
        }
        .wb-tier-2 {
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.16), rgba(185, 28, 28, 0.09));
            border: 1.5px solid rgba(239, 68, 68, 0.72);
            animation: fadeSlideUp 0.5s ease-out both, pulseAlert 2.6s ease-in-out infinite;
        }
        .wb-badge {
            display: inline-block;
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.85rem;
            margin-bottom: 0.45rem;
        }
        .wb-badge-0 { background: rgba(16, 185, 129, 0.22); color: #10b981; }
        .wb-badge-1 { background: rgba(245, 158, 11, 0.22); color: #f59e0b; }
        .wb-badge-2 { background: rgba(239, 68, 68, 0.22); color: #ef4444; }
        .wb-pill {
            display: inline-block;
            margin-left: 0.45rem;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            background: rgba(148, 163, 184, 0.2);
            border: 1px solid rgba(148, 163, 184, 0.45);
        }
        .wb-prob-wrap {
            padding: 1rem 1.2rem;
            border-radius: 14px;
            border: 1px solid rgba(148, 163, 184, 0.28);
            background: rgba(148, 163, 184, 0.06);
            margin: 0.4rem 0;
            animation: fadeSlideUp 0.6s ease-out both;
        }
        .wb-bar-row { margin: 0.55rem 0; }
        .wb-bar-head {
            display: flex;
            justify-content: space-between;
            font-size: 0.9rem;
            font-weight: 600;
            margin-bottom: 0.22rem;
        }
        .wb-bar-track {
            height: 11px;
            border-radius: 999px;
            background: rgba(148, 163, 184, 0.24);
            overflow: hidden;
        }
        .wb-bar-fill {
            height: 100%;
            border-radius: 999px;
            animation: growBar 0.9s cubic-bezier(0.22, 1, 0.36, 1) both;
        }
        .wb-tip-card {
            padding: 0.75rem 1rem;
            border-radius: 11px;
            border-left: 4px solid #0ea5e9;
            background: rgba(14, 165, 233, 0.08);
            margin-bottom: 0.45rem;
            font-size: 0.93rem;
            animation: fadeSlideUp 0.7s ease-out both;
        }
        .wb-helpline-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 0.75rem;
            margin: 0.5rem 0;
            animation: fadeSlideUp 0.65s ease-out both;
        }
        .wb-helpline-card {
            padding: 0.9rem 1rem;
            border-radius: 12px;
            border: 1px solid rgba(239, 68, 68, 0.45);
            background: rgba(239, 68, 68, 0.08);
        }
        .wb-helpline-card h4 { margin: 0 0 0.25rem 0; font-size: 1rem; }
        .wb-helpline-card p { margin: 0 0 0.55rem 0; font-size: 0.86rem; opacity: 0.9; }
        .wb-call-link {
            display: inline-block;
            padding: 0.34rem 0.75rem;
            border-radius: 8px;
            background: #dc2626;
            color: #ffffff !important;
            text-decoration: none;
            font-weight: 600;
            font-size: 0.84rem;
        }
        .wb-breathe-box {
            text-align: center;
            padding: 1.05rem;
            border-radius: 14px;
            border: 1px solid rgba(56, 189, 248, 0.35);
            background: rgba(14, 165, 233, 0.07);
            margin: 0.5rem 0;
            animation: fadeSlideUp 0.75s ease-out both;
        }
        .wb-breathe-circle {
            width: 88px;
            height: 88px;
            margin: 0.9rem auto;
            border-radius: 50%;
            border: 2px solid rgba(14, 165, 233, 0.75);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.9rem;
            animation: breatheCircle 19s ease-in-out infinite;
        }
        </style>
        """
    )


def load_artifacts(art_dir: Path = ARTIFACTS_DIR) -> Tuple[Any, Any, List[str]]:
    """Load exported CV-winning pipeline/model, StandardScaler, and feature columns."""
    cols = list(joblib.load(art_dir / "model_columns.pkl"))
    best_pipe_path = art_dir / "best_pipeline.pkl"
    if best_pipe_path.exists():
        pipe = joblib.load(best_pipe_path)
        return pipe, None, cols
    model = joblib.load(art_dir / "xgboost_optimized_model.pkl")
    scaler = joblib.load(art_dir / "feature_scaler.pkl")
    return model, scaler, cols


def evaluate_safety_override(user_inputs: Dict[str, Any], ml_pred: int) -> Tuple[int, bool, str]:
    """Apply bidirectional clinical safety guardrails over raw ML tier.

    1. Escalates acute distress/isolation directly to High Risk (Tier 2).
    2. Suppresses false High-Risk alarms caused by dataset base-rate skew (65% High)
       when protective lifestyle, low stress, and zero impairment hold across Q5-Q15.
    """
    avg_stress = (
        float(user_inputs["q9_acad_pressure"])
        + float(user_inputs["q10_fin_stress"])
        + float(user_inputs["q11_peer_stress"])
    ) / 3.0
    sleep_hrs = float(str(user_inputs["q6_sleep"]).split()[0])
    eng_stress = float(user_inputs["q5_eng_stress"])
    interference = INTERFERENCE_MAP.get(str(user_inputs["q12_interference"]), 2)
    exercise_days = EXERCISE_MAP.get(str(user_inputs["q8_exercise"]), 1.5)
    isolated_high_distress = (
        user_inputs["q12_interference"] == "Frequently (3 or more days a week)"
        and user_inputs["q14_crisis_reach"] == "No One - I would prefer to handle it completely alone"
    )

    # Upward deterministic crisis safety overrides
    if avg_stress >= 8.0 and sleep_hrs <= 5.0:
        return 2, True, "Safety Override: Severe composite stress (>=8.0/10) with acute sleep deprivation (<=5 hrs)."
    if isolated_high_distress and avg_stress >= 7.0:
        return 2, True, "Safety Override: Frequent academic impairment with complete social isolation."
    if interference >= 3 and avg_stress >= 7.5:
        return 2, True, "Safety Override: Frequent academic impairment with elevated psychosocial stress."

    # Protective Low-Risk calibration (suppresses false crisis escalation on healthy profiles)
    if avg_stress <= 3.5 and sleep_hrs >= 7.0 and interference <= 1 and exercise_days >= 3.0 and eng_stress <= 2:
        return 0, False, "Hybrid Calibration: Low stress, healthy sleep (>=7h), regular exercise, and minimal interference."

    # Moderate-Risk calibration when profile is clearly sub-threshold (not acute crisis)
    if avg_stress < 7.5 and interference <= 2 and sleep_hrs >= 5.5 and not isolated_high_distress:
        if ml_pred == 2 and avg_stress <= 6.8:
            return 1, False, "Hybrid Calibration: Moderate stress profile without acute crisis red flags."

    return int(ml_pred), False, "Standard ML tier assigned."


def predict_wellbeing(user_inputs: Dict[str, Any], art_dir: Path = ARTIFACTS_DIR) -> Dict[str, Any]:
    """Run end-to-end preprocessing, ML inference, and hybrid safety calibration."""
    model_or_pipe, scaler, model_cols = load_artifacts(art_dir)
    X_vec = build_single_response_vector(user_inputs, model_cols)
    X_in = scaler.transform(X_vec) if scaler is not None else X_vec
    probs = model_or_pipe.predict_proba(X_in)[0]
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


def build_personalized_tips(payload: Dict[str, Any], tr: Dict[str, str], tier: int) -> List[str]:
    """Generate actionable non-clinical tips tailored to the user's lifestyle inputs."""
    tips: List[str] = []
    sleep_hrs = float(str(payload["q6_sleep"]).split()[0])
    avg_stress = (
        float(payload["q9_acad_pressure"])
        + float(payload["q10_fin_stress"])
        + float(payload["q11_peer_stress"])
    ) / 3.0
    if sleep_hrs < 6.0:
        tips.append(tr["tip_sleep"])
    if payload["q8_exercise"] in ("0 days (Rarely or never)", "1 to 2 days per week"):
        tips.append(tr["tip_exercise"])
    if avg_stress >= 6.0 or tier >= 1:
        tips.append(tr["tip_stress"])
    if tier >= 1 or payload["q14_crisis_reach"].startswith("No One"):
        tips.append(tr["tip_connect"])
    if not tips:
        tips.append(tr["tip_healthy"])
    return tips


def render_result_dashboard(result: Dict[str, Any], payload: Dict[str, Any], lang: str, tr: Dict[str, str]) -> None:
    """Render animated risk banner, probability bars, breathing UX, and helpline cards via st.html."""
    tier = result["final_tier"]
    localized_tier = RISK_LABELS_I18N[tier][lang]
    tier_msg = tr["low_msg"] if tier == 0 else (tr["mod_msg"] if tier == 1 else tr["high_msg"])

    pill_html = ""
    if result["override_triggered"]:
        pill_html = f'<span class="wb-pill">{tr["override_badge"]}</span>'
    elif tier != result["ml_tier"]:
        pill_html = f'<span class="wb-pill">{tr["calibrated_badge"]}</span>'

    st.html(
        f'<div class="wb-result-card wb-tier-{tier}">'
        f'<div><span class="wb-badge wb-badge-{tier}">{localized_tier}</span>{pill_html}</div>'
        f'<p style="margin:0.25rem 0 0 0; font-size:1.02rem; line-height:1.5;">{tier_msg}</p>'
        f'</div>'
    )

    bar_colors = {0: "#10b981", 1: "#f59e0b", 2: "#ef4444"}
    prob_keys = [(0, "Low Risk"), (1, "Moderate Risk"), (2, "High Risk")]
    bars_html = [f'<div class="wb-prob-wrap"><div style="font-weight:700;margin-bottom:0.55rem;">{tr["prob_hdr"]}</div>']
    for idx, key in prob_keys:
        pct = round(float(result["probabilities"][key]) * 100.0, 1)
        lbl = RISK_LABELS_I18N[idx][lang]
        bars_html.append(
            f'<div class="wb-bar-row">'
            f'<div class="wb-bar-head"><span>{lbl}</span><span>{pct:.1f}%</span></div>'
            f'<div class="wb-bar-track"><div class="wb-bar-fill" style="--target-w:{pct:.1f}%;background:{bar_colors[idx]};"></div></div>'
            f'</div>'
        )
    bars_html.append("</div>")
    st.html("".join(bars_html))

    if tier == 2:
        st.subheader(tr["helpline_hdr"])
        st.html(
            f'<div class="wb-helpline-grid">'
            f'<div class="wb-helpline-card"><h4>Tele-MANAS (Govt. of India)</h4>'
            f'<p>24/7 Free, Multilingual Support<br/><strong>14416 / 1800-891-4416</strong></p>'
            f'<a class="wb-call-link" href="tel:14416">{tr["call_btn"]}: 14416</a></div>'
            f'<div class="wb-helpline-card"><h4>Vandrevala Foundation</h4>'
            f'<p>24/7 Confidential Helpline<br/><strong>+91 9999 666 555</strong></p>'
            f'<a class="wb-call-link" href="tel:+919999666555">{tr["call_btn"]}: +91 9999 666 555</a></div>'
            f'<div class="wb-helpline-card"><h4>iCall (TISS Mumbai)</h4>'
            f'<p>Mon-Sat, 8 AM - 10 PM<br/><strong>9152987821</strong></p>'
            f'<a class="wb-call-link" href="tel:9152987821">{tr["call_btn"]}: 9152987821</a></div>'
            f'</div>'
        )

    st.subheader(tr["tips_hdr"])
    for tip in build_personalized_tips(payload, tr, tier):
        st.html(f'<div class="wb-tip-card">{tip}</div>')

    if tier >= 1:
        st.html(
            f'<div class="wb-breathe-box">'
            f'<div style="font-weight:700;font-size:1.02rem;">{tr["breathe_hdr"]}</div>'
            f'<div style="font-size:0.88rem;opacity:0.85;margin-top:0.2rem;">{tr["breathe_sub"]}</div>'
            f'<div class="wb-breathe-circle">{tr["breathe_label"]}</div>'
            f'</div>'
        )

    with st.expander(tr["audit_hdr"]):
        st.json(result)


def render_app() -> None:
    st.set_page_config(page_title="Student Wellbeing Check-In", page_icon="🧠", layout="centered")
    inject_custom_css()

    lang = st.sidebar.selectbox("Language / भाषा", list(UI_TEXT.keys()))
    tr = UI_TEXT[lang]
    fmt = lambda opt: translate_option(opt, lang)

    st.html(f'<div class="wb-hero"><h1>{tr["title"]}</h1><p>{tr["subtitle"]}</p></div>')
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

        submitted = st.form_submit_button(tr["submit"], type="primary", use_container_width=True)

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
        with st.spinner(tr["analyzing"]):
            time.sleep(0.35)
            result = predict_wellbeing(payload)
        render_result_dashboard(result, payload, lang, tr)

    st.caption(tr["disclaimer"])


if __name__ == "__main__":
    render_app()
