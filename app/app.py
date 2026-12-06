"""ManasSetu — Anonymous Student Wellbeing Screening Prototype (Streamlit).

Supports English, Marathi, and Hindi UI modes, exposes all 18 non-clinical
predictors (Q1-Q18) aligned 1-to-1 with `model_columns.pkl`, and enforces a
deterministic crisis safety override routing high-risk students to Tele-MANAS,
Vandrevala Foundation, and iCall (TISS).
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

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "English": {
        "title": "ManasSetu — Anonymous Student Wellbeing Check-In",
        "subtitle": "100% Anonymous • Zero PII Stored • Early Screening & Support Routing",
        "privacy": "Privacy Guarantee: This screening tool does not collect names, emails, roll numbers, or phone numbers.",
        "sec_demo": "Section A: Academic & Living Context",
        "sec_life": "Section B: Lifestyle & Stress Indicators",
        "sec_barriers": "Section C: Coping & Help-Seeking Barriers",
        "submit": "Run Anonymous Wellbeing Check",
        "low_msg": "Low Distress Risk: Continue healthy sleep, physical activity, and peer connection habits.",
        "mod_msg": "Moderate Distress Risk: Early stress signals detected. Consider micro-relaxation exercises and talking with a trusted peer or campus counselor.",
        "high_msg": "High Distress Risk: Elevated vulnerability detected. Please reach out for free, confidential support immediately.",
        "helpline_hdr": "24/7 Confidential Support Helplines (India)",
        "disclaimer": "Disclaimer: ManasSetu is an early non-clinical screening prototype, not a medical diagnosis.",
    },
    "मराठी (Marathi)": {
        "title": "मनससेतू — निनावी विद्यार्थी मानसिक स्वास्थ्य तपासणी",
        "subtitle": "१००% निनावी • कोणतीही वैयक्तिक माहिती साठवली जात नाही",
        "privacy": "गोपनीयता हमी: हे साधन तुमचे नाव, ईमेल, रोल नंबर किंवा फोन नंबर गोळा करत नाही.",
        "sec_demo": "विभाग अ: शैक्षणिक आणि राहणीमान संदर्भ",
        "sec_life": "विभाग ब: जीवनशैली आणि तणाव निर्देशक",
        "sec_barriers": "विभाग क: तणाव निवारण आणि मदतीतील अडथळे",
        "submit": "निनावी तपासणी पूर्ण करा",
        "low_msg": "कमी जोखीम: तुमची झोप, व्यायाम आणि मित्रांशी संवाद या चांगल्या सवयी सुरू ठेवा.",
        "mod_msg": "मध्यम जोखीम: सुरुवातीचा तणाव जाणवत आहे. श्वसनाचे व्यायाम करा आणि विश्वासू मित्र किंवा समुपदेशकांशी बोला.",
        "high_msg": "उच्च जोखीम: तातडीने मोफत व गोपनीय समुपदेशन घेणे आवश्यक आहे. खालील हेल्पलाइनशी संपर्क साधा.",
        "helpline_hdr": "२४x७ मोफत व गोपनीय मदत हेल्पलाइन (भारत)",
        "disclaimer": "टीप: मनससेतू हे प्राथमिक तपासणी साधन आहे, वैद्यकीय निदान नाही.",
    },
    "हिंदी (Hindi)": {
        "title": "मनससेतु — गुमनाम छात्र मानसिक स्वास्थ्य जांच",
        "subtitle": "100% गुमनाम • कोई व्यक्तिगत डेटा संग्रहीत नहीं",
        "privacy": "गोपनीयता गारंटी: यह टूल आपका नाम, ईमेल, रोल नंबर या फोन नंबर एकत्र नहीं करता है।",
        "sec_demo": "खंड A: शैक्षणिक और आवास संदर्भ",
        "sec_life": "खंड B: जीवनशैली और तनाव संकेतक",
        "sec_barriers": "खंड C: मुकाबला करने के तरीके और बाधाएं",
        "submit": "गुमनाम जांच शुरू करें",
        "low_msg": "कम जोखिम: अपनी स्वस्थ नींद, व्यायाम और मित्रों से संवाद की आदतें जारी रखें।",
        "mod_msg": "मध्यम जोखिम: शुरुआती तनाव के संकेत हैं। विश्राम अभ्यास अपनाएं और किसी विश्वसनीय मित्र या काउंसलर से बात करें।",
        "high_msg": "उच्च जोखिम: कृपया तुरंत निःशुल्क और गोपनीय सहायता लें। नीचे दिए गए हेल्पलाइन नंबरों पर संपर्क करें।",
        "helpline_hdr": "24/7 निःशुल्क और गोपनीय हेल्पलाइन (भारत)",
        "disclaimer": "अस्वीकरण: मनससेतु एक प्रारंभिक स्क्रीनिंग प्रोटोटाइप है, चिकित्सकीय निदान नहीं।",
    },
}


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
        and user_inputs["q14_crisis_reach"] == "No One — I would prefer to handle it completely alone"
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
    st.set_page_config(page_title="ManasSetu Wellbeing Check-In", page_icon="🧠", layout="centered")
    lang = st.sidebar.selectbox("Language / भाषा", list(TRANSLATIONS.keys()))
    tr = TRANSLATIONS[lang]

    st.title(tr["title"])
    st.caption(tr["subtitle"])
    st.info(tr["privacy"])

    if not (ARTIFACTS_DIR / "xgboost_optimized_model.pkl").exists():
        with st.spinner("Training model artifacts from survey dataset for first-time local setup..."):
            import model.train_pipeline as train_pipeline
            train_pipeline.main(ROOT_DIR)

    with st.form("wellbeing_form"):
        st.subheader(tr["sec_demo"])
        q1_geo = st.selectbox("1. College / Home Location", [lbl for _, lbl in GEO_CATEGORIES])
        q2_acad = st.selectbox("2. Current Academic Level", list(ACADEMIC_LEVEL_MAP.keys()))
        q3_living = st.selectbox("3. Living Arrangement", [lbl for _, lbl in LIVING_CATEGORIES])
        q4_lang = st.selectbox("4. Most Natural Language for Expressing Stress", [lbl for _, lbl in LANG_CATEGORIES])
        q5_eng_stress = st.slider("5. Stress from Studying/Presenting in English (1–5)", 1, 5, 3)

        st.subheader(tr["sec_life"])
        q6_sleep = st.select_slider(
            "6. Average Daily Sleep (past 2 weeks)",
            options=[f"{x:g} hours" for x in [3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]],
            value="6.5 hours",
        )
        q7_screen = st.selectbox("7. Daily Recreational Screen Time", list(SCREEN_TIME_MAP.keys()))
        q8_exercise = st.selectbox("8. Physical Exercise / Walk (Days per Week)", list(EXERCISE_MAP.keys()))
        q9_acad_pressure = st.slider("9. Academic, Exam & Placement Pressure (1–10)", 1, 10, 6)
        q10_fin_stress = st.slider("10. Financial or Family Expectation Stress (1–10)", 1, 10, 5)
        q11_peer_stress = st.slider("11. Peer Comparison / Social Media FOMO Stress (1–10)", 1, 10, 5)
        q12_interference = st.selectbox("12. Stress Interfering with Studies/Classes (Past Month)", list(INTERFERENCE_MAP.keys()))

        st.subheader(tr["sec_barriers"])
        q13_coping = st.multiselect("13. Usual Coping Strategies", [opt for _, opt in COPING_OPTIONS], default=[COPING_OPTIONS[3][1]])
        q14_crisis_reach = st.selectbox("14. First Point of Contact in a Crisis", [lbl for _, lbl in REACH_CATEGORIES])
        q15_counselor = st.selectbox("15. Campus Counselor Accessibility", [lbl for _, lbl in COUNSELOR_CATEGORIES])
        q16_barriers = st.multiselect("16. Biggest Barriers to Seeking Professional Help", [opt for _, opt in BARRIER_OPTIONS])
        q17_comfort = st.slider("17. Comfort Using Anonymous Regional Tool (%)", 0, 100, 70, step=5)
        q18_features = st.multiselect("18. Most Useful Platform Features", [opt for _, opt in FEATURE_OPTIONS])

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

        if tier == 0:
            st.success(f"**{result['final_label']}** — {tr['low_msg']}")
        elif tier == 1:
            st.warning(f"**{result['final_label']}** — {tr['mod_msg']}")
        else:
            st.error(f"**{result['final_label']}** — {tr['high_msg']}")
            st.markdown(f"### {tr['helpline_hdr']}")
            st.markdown(
                "- **Tele-MANAS (Govt. of India, 24/7 Multilingual):** Call `14416` or `1800-891-4416`\n"
                "- **Vandrevala Foundation (24/7):** `+91 9999 666 555`\n"
                "- **iCall (TISS Mumbai, Mon–Sat 8 AM–10 PM):** `9152987821`"
            )

        with st.expander("Screening Probabilities & Safety Audit"):
            st.json(result)

    st.caption(tr["disclaimer"])


if __name__ == "__main__":
    render_app()
