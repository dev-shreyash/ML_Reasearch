"""Shared feature engineering and PHQ-4 labeling module for Student Wellbeing Screening.

Ensures 1-to-1 schema alignment between training (`train_pipeline.py`,
`MCA_Research_analysis_model.ipynb`) and inference (`app.py`) with zero target
leakage from PHQ-4 outcome items (Q19-Q22).
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd


COLUMN_PATTERNS = {
    "timestamp": "Timestamp",
    "consent": "Participation Acknowledgment",
    "q1_geo": "1. Where is your college",
    "q2_acad": "2. What is your current academic",
    "q3_living": "3. What is your current living",
    "q4_lang": "4. Which language feels most natural",
    "q5_eng_stress": "5. How often do you feel stressed due to studying or presenting in English",
    "q6_sleep": "6. Average daily sleep",
    "q7_screen": "7. Average daily recreational screen time",
    "q8_exercise": "8. How many days per week do you engage in physical exercise",
    "q9_acad_pressure": "9. Academic, exam & placement pressure",
    "q10_fin_stress": "10. Financial or family expectation stress",
    "q11_peer_stress": "11. Stress from peer comparison",
    "q12_interference": "12. Over the past month, how often has emotional stress interfered",
    "q13_coping": "13. When you feel overwhelmed or stressed, how do you usually cope",
    "q14_crisis_reach": "14. If you were facing a serious personal or emotional crisis",
    "q15_counselor": "15. Does your college have an accessible mental health counselor",
    "q16_barriers": "16. What are the biggest barriers preventing students",
    "q17_comfort": "17. Comfort using a 100% anonymous",
    "q18_features": "18. Which features would make a student wellbeing platform",
    "q19_phq1": "19. Little interest or pleasure",
    "q20_phq2": "20. Feeling down, depressed",
    "q21_gad1": "21. Feeling nervous, anxious",
    "q22_gad2": "22. Not being able to stop or control worrying",
    "q23_open": "23. (Optional)",
}

ACADEMIC_LEVEL_MAP: Dict[str, int] = {
    "First Year Undergraduate (UG)": 1,
    "Second Year Undergraduate (UG)": 2,
    "Third / Final Year Undergraduate (UG)": 3,
    "Postgraduate - First Year (MCA / MBA / MSc / MA)": 4,
    "Postgraduate - Final Year / Research": 5,
}

SCREEN_TIME_MAP: Dict[str, int] = {
    "Less than 1 hour per day": 1,
    "1 to 3 hours per day": 2,
    "3 to 5 hours per day": 3,
    "More than 5 hours per day": 4,
}

EXERCISE_MAP: Dict[str, float] = {
    "0 days (Rarely or never)": 0.0,
    "1 to 2 days per week": 1.5,
    "3 to 4 days per week": 3.5,
    "5 or more days per week": 5.5,
}

INTERFERENCE_MAP: Dict[str, int] = {
    "Never": 0,
    "Rarely (Once or twice a month)": 1,
    "Sometimes (1 to 2 days a week)": 2,
    "Frequently (3 or more days a week)": 3,
}

GEO_CATEGORIES: List[Tuple[str, str]] = [
    ("Geo_Urban", "Urban / Metro - Major City / Metropolitan Area"),
    ("Geo_SemiUrban", "Semi-Urban - Tier-2 / Tier-3 Town or Suburb"),
    ("Geo_Rural", "Rural Area - Village / Gram Panchayat / Taluka"),
]

LIVING_CATEGORIES: List[Tuple[str, str]] = [
    ("Living_DayScholar", "Day Scholar (Living with Family)"),
    ("Living_RentedFlat", "Rented Flat with Friends / Roommates"),
    ("Living_HostelPG", "Hostel / PG (Away from Home)"),
    ("Living_LongCommute", "Long Daily Commute (More than 2 hours round-trip)"),
]

LANG_CATEGORIES: List[Tuple[str, str]] = [
    ("Lang_Hinglish", "Hinglish / Mixed (Marathi-English or Hindi-English)"),
    ("Lang_Regional", "Regional Language (Marathi / Hindi / Mother Tongue)"),
    ("Lang_English", "English Only"),
]

REACH_CATEGORIES: List[Tuple[str, str]] = [
    ("Reach_Friend", "Close Friend / College Peer"),
    ("Reach_Parents", "Parents / Family Member"),
    ("Reach_NoOne", "No One - I would prefer to handle it completely alone"),
    ("Reach_FacultyCounselor", "College Faculty / Mentor / Counselor"),
    ("Reach_AnonymousOnline", "An Anonymous Online Helpline or Self-Help Tool"),
]

COUNSELOR_CATEGORIES: List[Tuple[str, str]] = [
    ("Counselor_Active", "Yes, Active Counselor (And I know how to book a session)"),
    ("Counselor_NotSure", "Not Sure / Never Informed"),
    ("Counselor_Awkward", "Yes, Counselor Exists (But the process feels awkward or unclear)"),
    ("Counselor_None", "No Counselor on Campus"),
]

COPING_OPTIONS: List[Tuple[str, str]] = [
    ("Cope_IsolateSleep", "Sleeping or isolating myself from others"),
    ("Cope_BottledUp", "Keeping it bottled up and focusing on work"),
    ("Cope_PrayerMeditation", "Praying, meditation, or spiritual practices"),
    ("Cope_Exercise", "Exercising, playing sports, or going for a walk"),
    ("Cope_TalkFriends", "Talking to close friends, classmates, or siblings"),
    ("Cope_MusicMedia", "Listening to music, watching movies, or scrolling social media"),
]

BARRIER_OPTIONS: List[Tuple[str, str]] = [
    ("Barrier_Stigma", 'Social Stigma ("Lok kay mahntil/Log Kya Kahenge" / Fear of being labeled)'),
    ("Barrier_ParentsFaculty", "Fear of Parents or Faculty finding out"),
    ("Barrier_Language", "Language Barrier (Most apps/counselors only use formal English)"),
    ("Barrier_HighCost", "High Cost of Therapy / Counseling sessions"),
    ("Barrier_Doubt", "Doubt about whether counseling actually helps"),
    ("Barrier_NoLocalCounselor", "No Local Counselors nearby (Especially in rural/semi-urban areas)"),
    ("Barrier_PoorInternet", "Poor Internet Connectivity or Heavy/Complex Apps"),
]

FEATURE_OPTIONS: List[Tuple[str, str]] = [
    ("Feat_AnonymousCheck", "100% Anonymous Self-Check Assessments (No login/email required)"),
    ("Feat_AIChat", "AI Chat Companion for venting without judgment"),
    ("Feat_RelaxAudio", "2-Minute Exam Anxiety & Sleep Relaxation Audio/Exercises"),
    ("Feat_RegionalLang", "Support in Marathi, Hindi, and Hinglish"),
    ("Feat_TeleMANAS", "Direct one-tap access to free Government Helplines (like Tele-MANAS)"),
    ("Feat_LightweightApp", "Lightweight web app that works smoothly on slow mobile data"),
]

RISK_LABELS = {0: "Low Risk", 1: "Moderate Risk", 2: "High Risk"}


def resolve_columns(df: pd.DataFrame) -> Dict[str, str]:
    """Map logical survey keys to exact dataframe column headers."""
    resolved: Dict[str, str] = {}
    for key, prefix in COLUMN_PATTERNS.items():
        matches = [c for c in df.columns if prefix in c]
        if matches:
            resolved[key] = matches[0]
    return resolved


def parse_phq_item(val: object) -> float:
    """Extract leading 0-3 score from PHQ-4 response strings."""
    if pd.isna(val):
        return np.nan
    m = re.match(r"^\s*([0-3])", str(val))
    return float(m.group(1)) if m else np.nan


def parse_hours(val: object) -> float:
    """Parse sleep duration strings such as '6.5 hours' into float hours."""
    if pd.isna(val):
        return np.nan
    m = re.search(r"(\d+(?:\.\d+)?)", str(val))
    return float(m.group(1)) if m else np.nan


def parse_pct(val: object) -> float:
    """Parse percentage strings such as '65%' into float 0-100."""
    if pd.isna(val):
        return np.nan
    m = re.search(r"(\d+(?:\.\d+)?)", str(val))
    return float(m.group(1)) if m else np.nan


def derive_phq4_targets(df: pd.DataFrame) -> pd.DataFrame:
    """Drop incomplete rows and compute validated PHQ-4 target scores and Risk_Level."""
    cols = resolve_columns(df)
    required_keys = [
        "q1_geo", "q2_acad", "q3_living", "q4_lang", "q5_eng_stress",
        "q6_sleep", "q7_screen", "q8_exercise", "q9_acad_pressure",
        "q10_fin_stress", "q11_peer_stress", "q12_interference",
        "q13_coping", "q14_crisis_reach", "q15_counselor", "q16_barriers",
        "q17_comfort", "q18_features", "q19_phq1", "q20_phq2",
        "q21_gad1", "q22_gad2",
    ]
    req_cols = [cols[k] for k in required_keys]
    clean_df = df.dropna(subset=req_cols).copy()
    for c in req_cols:
        clean_df = clean_df[clean_df[c].astype(str).str.strip() != ""]
    clean_df = clean_df.reset_index(drop=True)

    q19 = clean_df[cols["q19_phq1"]].apply(parse_phq_item)
    q20 = clean_df[cols["q20_phq2"]].apply(parse_phq_item)
    q21 = clean_df[cols["q21_gad1"]].apply(parse_phq_item)
    q22 = clean_df[cols["q22_gad2"]].apply(parse_phq_item)

    clean_df["PHQ2_Score"] = (q19 + q20).astype(int)
    clean_df["GAD2_Score"] = (q21 + q22).astype(int)
    clean_df["PHQ4_Total"] = clean_df["PHQ2_Score"] + clean_df["GAD2_Score"]

    def classify_risk(row: pd.Series) -> int:
        if row["PHQ2_Score"] >= 3 or row["GAD2_Score"] >= 3:
            return 2  # High Risk
        if row["PHQ4_Total"] >= 3:
            return 1  # Moderate Risk
        return 0      # Low Risk

    clean_df["Risk_Level"] = clean_df.apply(classify_risk, axis=1).astype(int)
    return clean_df


def _norm(series: pd.Series) -> pd.Series:
    """Normalize unicode em-dashes from raw survey exports to ASCII hyphens."""
    return series.astype(str).str.strip().str.replace("\u2014", "-", regex=False)


def build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Build strictly leak-free feature matrix X from Q1-Q18 only."""
    cols = resolve_columns(df)
    feats: Dict[str, pd.Series] = {}

    feats["Q2_Academic_Level_Ord"] = _norm(df[cols["q2_acad"]]).map(ACADEMIC_LEVEL_MAP)
    feats["Q5_English_Stress"] = pd.to_numeric(df[cols["q5_eng_stress"]], errors="coerce")
    feats["Q6_Sleep_Hours"] = df[cols["q6_sleep"]].apply(parse_hours)
    feats["Q7_Screen_Time_Ord"] = _norm(df[cols["q7_screen"]]).map(SCREEN_TIME_MAP)
    feats["Q8_Exercise_Days_Ord"] = _norm(df[cols["q8_exercise"]]).map(EXERCISE_MAP)
    feats["Q9_Academic_Pressure"] = pd.to_numeric(df[cols["q9_acad_pressure"]], errors="coerce")
    feats["Q10_Financial_Stress"] = pd.to_numeric(df[cols["q10_fin_stress"]], errors="coerce")
    feats["Q11_Peer_FOMO_Stress"] = pd.to_numeric(df[cols["q11_peer_stress"]], errors="coerce")
    feats["Q12_Stress_Interference_Ord"] = _norm(df[cols["q12_interference"]]).map(INTERFERENCE_MAP)
    feats["Q17_Tool_Comfort_Pct"] = df[cols["q17_comfort"]].apply(parse_pct)

    feats["Composite_Stress_Index"] = (
        feats["Q9_Academic_Pressure"]
        + feats["Q10_Financial_Stress"]
        + feats["Q11_Peer_FOMO_Stress"]
    ) / 3.0

    for groups, col_key in [
        (GEO_CATEGORIES, "q1_geo"),
        (LIVING_CATEGORIES, "q3_living"),
        (LANG_CATEGORIES, "q4_lang"),
        (REACH_CATEGORIES, "q14_crisis_reach"),
        (COUNSELOR_CATEGORIES, "q15_counselor"),
    ]:
        series = _norm(df[cols[col_key]])
        for feat_name, label in groups:
            feats[feat_name] = (series == label).astype(int)

    coping_count = pd.Series(0, index=df.index, dtype=int)
    coping_raw = df[cols["q13_coping"]].astype(str)
    for feat_name, opt in COPING_OPTIONS:
        ind = coping_raw.apply(lambda s, target=opt: int(target in s))
        feats[feat_name] = ind
        coping_count = coping_count + ind
    feats["Q13_Coping_Count"] = coping_count

    barrier_count = pd.Series(0, index=df.index, dtype=int)
    barrier_raw = df[cols["q16_barriers"]].astype(str)
    for feat_name, opt in BARRIER_OPTIONS:
        ind = barrier_raw.apply(lambda s, target=opt: int(target in s))
        feats[feat_name] = ind
        barrier_count = barrier_count + ind
    feats["Q16_Barrier_Count"] = barrier_count

    feat_raw = df[cols["q18_features"]].astype(str)
    for feat_name, opt in FEATURE_OPTIONS:
        feats[feat_name] = feat_raw.apply(lambda s, target=opt: int(target in s))

    X = pd.DataFrame(feats, index=df.index)
    return X


def build_single_response_vector(user_inputs: Dict[str, object], model_columns: List[str]) -> pd.DataFrame:
    """Convert single Streamlit/prototype response dict into aligned 1-row feature DataFrame."""
    row_dict = {
        COLUMN_PATTERNS["q1_geo"]: user_inputs["q1_geo"],
        COLUMN_PATTERNS["q2_acad"]: user_inputs["q2_acad"],
        COLUMN_PATTERNS["q3_living"]: user_inputs["q3_living"],
        COLUMN_PATTERNS["q4_lang"]: user_inputs["q4_lang"],
        COLUMN_PATTERNS["q5_eng_stress"]: user_inputs["q5_eng_stress"],
        COLUMN_PATTERNS["q6_sleep"]: user_inputs["q6_sleep"],
        COLUMN_PATTERNS["q7_screen"]: user_inputs["q7_screen"],
        COLUMN_PATTERNS["q8_exercise"]: user_inputs["q8_exercise"],
        COLUMN_PATTERNS["q9_acad_pressure"]: user_inputs["q9_acad_pressure"],
        COLUMN_PATTERNS["q10_fin_stress"]: user_inputs["q10_fin_stress"],
        COLUMN_PATTERNS["q11_peer_stress"]: user_inputs["q11_peer_stress"],
        COLUMN_PATTERNS["q12_interference"]: user_inputs["q12_interference"],
        COLUMN_PATTERNS["q13_coping"]: ", ".join(user_inputs.get("q13_coping", [])),
        COLUMN_PATTERNS["q14_crisis_reach"]: user_inputs["q14_crisis_reach"],
        COLUMN_PATTERNS["q15_counselor"]: user_inputs["q15_counselor"],
        COLUMN_PATTERNS["q16_barriers"]: ", ".join(user_inputs.get("q16_barriers", [])),
        COLUMN_PATTERNS["q17_comfort"]: f"{user_inputs['q17_comfort']}%",
        COLUMN_PATTERNS["q18_features"]: ", ".join(user_inputs.get("q18_features", [])),
    }
    df_one = pd.DataFrame([row_dict])
    X_one = build_feature_matrix(df_one)
    return X_one[model_columns]
