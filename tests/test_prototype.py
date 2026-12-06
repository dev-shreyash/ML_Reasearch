"""Automated verification tests for feature alignment, zero leakage, and crisis safety override."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.app import build_personalized_tips, evaluate_safety_override, load_artifacts, predict_wellbeing
from app.translations import LANG_EN, LANG_HI, LANG_MR, OPTION_I18N, UI_TEXT, translate_option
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
    SCREEN_TIME_MAP,
    build_single_response_vector,
)


def sample_payload(high_stress: bool = False) -> dict:
    return {
        "q1_geo": GEO_CATEGORIES[2][1],
        "q2_acad": "Postgraduate - First Year (MCA / MBA / MSc / MA)",
        "q3_living": LIVING_CATEGORIES[2][1],
        "q4_lang": LANG_CATEGORIES[1][1],
        "q5_eng_stress": 5 if high_stress else 1,
        "q6_sleep": "4 hours" if high_stress else "8 hours",
        "q7_screen": "More than 5 hours per day" if high_stress else "1 to 3 hours per day",
        "q8_exercise": "0 days (Rarely or never)" if high_stress else "5 or more days per week",
        "q9_acad_pressure": 9 if high_stress else 3,
        "q10_fin_stress": 9 if high_stress else 2,
        "q11_peer_stress": 8 if high_stress else 2,
        "q12_interference": "Frequently (3 or more days a week)" if high_stress else "Never",
        "q13_coping": [COPING_OPTIONS[0][1], COPING_OPTIONS[1][1]] if high_stress else [COPING_OPTIONS[3][1]],
        "q14_crisis_reach": REACH_CATEGORIES[2][1] if high_stress else REACH_CATEGORIES[0][1],
        "q15_counselor": COUNSELOR_CATEGORIES[3][1] if high_stress else COUNSELOR_CATEGORIES[0][1],
        "q16_barriers": [BARRIER_OPTIONS[0][1], BARRIER_OPTIONS[2][1], BARRIER_OPTIONS[5][1]] if high_stress else [],
        "q17_comfort": 85,
        "q18_features": [FEATURE_OPTIONS[0][1], FEATURE_OPTIONS[3][1], FEATURE_OPTIONS[4][1]],
    }


class TestWellbeingPrototype(unittest.TestCase):
    def test_zero_leakage_and_schema_alignment(self) -> None:
        _, _, cols = load_artifacts()
        self.assertEqual(len(cols), 51)
        for col in cols:
            self.assertNotIn("PHQ", col)
            self.assertNotIn("GAD", col)
            self.assertNotIn("19.", col)
            self.assertNotIn("20.", col)
            self.assertNotIn("21.", col)
            self.assertNotIn("22.", col)
        vec = build_single_response_vector(sample_payload(False), cols)
        self.assertEqual(list(vec.columns), cols)
        self.assertFalse(vec.isna().any().any())

    def test_deterministic_safety_override(self) -> None:
        tier, triggered, _ = evaluate_safety_override(sample_payload(high_stress=True), ml_pred=1)
        self.assertEqual(tier, 2)
        self.assertTrue(triggered)

    def test_end_to_end_prediction(self) -> None:
        res_low = predict_wellbeing(sample_payload(high_stress=False))
        self.assertEqual(res_low["final_tier"], 0)
        self.assertAlmostEqual(sum(res_low["probabilities"].values()), 1.0, places=2)

        mod_payload = sample_payload(high_stress=False)
        mod_payload.update({
            "q9_acad_pressure": 6,
            "q10_fin_stress": 6,
            "q11_peer_stress": 6,
            "q6_sleep": "6 hours",
            "q12_interference": "Sometimes (1 to 2 days a week)",
        })
        res_mod = predict_wellbeing(mod_payload)
        self.assertEqual(res_mod["final_tier"], 1)

        res_high = predict_wellbeing(sample_payload(high_stress=True))
        self.assertEqual(res_high["final_tier"], 2)
        self.assertAlmostEqual(sum(res_high["probabilities"].values()), 1.0, places=2)

    def test_full_question_and_option_translations(self) -> None:
        all_canonical_options = (
            [lbl for _, lbl in GEO_CATEGORIES]
            + list(ACADEMIC_LEVEL_MAP.keys())
            + [lbl for _, lbl in LIVING_CATEGORIES]
            + [lbl for _, lbl in LANG_CATEGORIES]
            + list(SCREEN_TIME_MAP.keys())
            + list(EXERCISE_MAP.keys())
            + list(INTERFERENCE_MAP.keys())
            + [opt for _, opt in COPING_OPTIONS]
            + [lbl for _, lbl in REACH_CATEGORIES]
            + [lbl for _, lbl in COUNSELOR_CATEGORIES]
            + [opt for _, opt in BARRIER_OPTIONS]
            + [opt for _, opt in FEATURE_OPTIONS]
        )
        for key in [f"q{i}" for i in range(1, 19)] + [
            "analyzing", "prob_hdr", "override_badge", "calibrated_badge", "tips_hdr",
            "breathe_hdr", "breathe_sub", "breathe_label", "call_btn",
            "tip_sleep", "tip_exercise", "tip_stress", "tip_connect", "tip_healthy",
        ]:
            self.assertNotEqual(UI_TEXT[LANG_MR][key], UI_TEXT[LANG_EN][key])
            self.assertNotEqual(UI_TEXT[LANG_HI][key], UI_TEXT[LANG_EN][key])
        tips = build_personalized_tips(sample_payload(high_stress=True), UI_TEXT[LANG_MR], tier=2)
        self.assertGreaterEqual(len(tips), 3)
        for opt in all_canonical_options:
            self.assertIn(opt, OPTION_I18N)
            self.assertTrue(translate_option(opt, LANG_MR).strip())
            self.assertTrue(translate_option(opt, LANG_HI).strip())
            self.assertNotEqual(translate_option(opt, LANG_MR), opt)
            self.assertNotEqual(translate_option(opt, LANG_HI), opt)


if __name__ == "__main__":
    unittest.main()
