"""Zero-dependency verification of Python syntax, PNG figures, and CSV/Colab parity."""

from __future__ import annotations

import ast
import csv
import json
from pathlib import Path
import unittest


BASE_DIR = Path(__file__).resolve().parents[1]


class TestStaticAndCSVParity(unittest.TestCase):
    def test_python_files_parse_cleanly(self) -> None:
        for rel in [
            "model/feature_engineering.py",
            "model/train_pipeline.py",
            "app/app.py",
            "app/translations.py",
            "docs/build_report_from_template.py",
            "docs/build_presentation.py",
            "tests/test_prototype.py",
        ]:
            src = (BASE_DIR / rel).read_text(encoding="utf-8")
            ast.parse(src, filename=rel)

    def test_figures_exist_and_are_valid_png(self) -> None:
        for i, name in enumerate([
            "fig1_geo_risk_distribution.png",
            "fig2_barriers_comparison.png",
            "fig3_model_roc_comparison.png",
            "fig4_confusion_matrix.png",
            "fig5_shap_summary.png",
        ], 1):
            p = BASE_DIR / "model" / "figures" / name
            self.assertTrue(p.exists(), f"Missing {p}")
            data = p.read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"), f"Invalid PNG header in {p}")
            self.assertGreater(len(data), 10000, f"Figure {i} too small")

    def test_colab_metrics_match_raw_csv(self) -> None:
        summary = json.loads((BASE_DIR / "model" / "artifacts" / "metrics_summary.json").read_text(encoding="utf-8"))
        with (BASE_DIR / "data" / "Copy of Student Wellbeing Survey Responses - Form responses 1.csv").open(encoding="utf-8") as f:
            rows = list(csv.reader(f))[1:]
        valid = [r for r in rows if all(r[c].strip() for c in range(2, 24))]
        self.assertEqual(summary["dataset_total_rows"], len(rows))
        self.assertEqual(summary["dataset_valid_rows"], len(valid))

        phq2 = [int(r[20][0]) + int(r[21][0]) for r in valid]
        gad2 = [int(r[22][0]) + int(r[23][0]) for r in valid]
        self.assertAlmostEqual(summary["statistics"]["phq2_mean"], round(sum(phq2) / len(valid), 3), places=3)
        self.assertAlmostEqual(summary["statistics"]["gad2_mean"], round(sum(gad2) / len(valid), 3), places=3)


if __name__ == "__main__":
    unittest.main()
