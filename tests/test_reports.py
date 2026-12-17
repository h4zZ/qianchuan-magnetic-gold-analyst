from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecommerce_ad_analyst.analysis import run_analysis


class ReportTests(unittest.TestCase):
    def test_sample_end_to_end_generates_four_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            result = run_analysis(
                db_path=output / "sample.sqlite3",
                output_dir=output / "reports",
                inputs=[ROOT / "examples" / "sample-data" / "ads_daily.csv"],
                business_inputs=ROOT / "examples" / "sample-data" / "business_inputs.csv",
                start_date="2026-11-01",
                end_date="2026-11-14",
            )
            reports = result["reports"]
            for kind in ("json", "markdown", "html", "xlsx"):
                self.assertTrue(Path(reports[kind]).exists(), kind)
            payload = json.loads(Path(reports["json"]).read_text(encoding="utf-8"))
            metrics = payload["summary"]["metrics"]
            self.assertEqual(metrics["actual_roi"], round(metrics["gmv"] / metrics["spend"], 4))
            self.assertEqual(metrics["spend"], 8970.0)
            html = Path(reports["html"]).read_text(encoding="utf-8")
            self.assertIn("Ecommerce Ad Analyst 分析报告", html)
            self.assertIn("Campaign Beta", html)
            wb = load_workbook(reports["xlsx"], read_only=True)
            try:
                self.assertIn("概览", wb.sheetnames)
                self.assertIn("广告计划", wb.sheetnames)
                self.assertIn("异常记录", wb.sheetnames)
                self.assertGreaterEqual(len(wb.sheetnames), 8)
            finally:
                wb.close()


if __name__ == "__main__":
    unittest.main()