from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecommerce_ad_analyst.engine import enrich, window
from ecommerce_ad_analyst.ingest import ingest_file, parse_number


class IngestTests(unittest.TestCase):
    def test_parse_number_does_not_turn_blank_into_zero(self):
        self.assertIsNone(parse_number(""))
        self.assertIsNone(parse_number("   "))
        self.assertIsNone(parse_number("-"))
        self.assertEqual(parse_number("1,234.50"), 1234.5)
        self.assertEqual(parse_number("￥88元"), 88.0)
        self.assertEqual(parse_number("2%"), 0.02)

    def test_alias_mapping_and_duplicate_merge(self):
        content = "日期,对象ID,名称,花费(元),GMV,订单数\n" \
                  "2026-01-01,p1,Plan A,100,300,10\n" \
                  "2026-01-01,p1,Plan A,50,120,4\n" \
                  "bad-date,p2,Plan B,10,20,1\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.csv"
            path.write_text(content, encoding="utf-8-sig")
            result = ingest_file(path, default_level="campaign")
            self.assertEqual(result.rows_received, 3)
            self.assertEqual(result.rows_accepted, 1)
            self.assertEqual(result.rows_skipped, 1)
            self.assertEqual(result.records[0]["spend"], 150.0)
            self.assertEqual(result.records[0]["gmv"], 420.0)
            self.assertEqual(result.records[0]["orders"], 14.0)
            self.assertEqual(len(result.duplicate_keys), 1)

    def test_missing_clicks_stays_none(self):
        content = "date,level,entity_id,entity_name,spend,gmv,orders,impressions,clicks\n" \
                  "2026-01-01,campaign,p1,Plan A,100,300,10,1000,\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.csv"
            path.write_text(content, encoding="utf-8-sig")
            record = ingest_file(path).records[0]
            self.assertIsNone(record["clicks"])
            metrics = enrich({**record, "missing_fields": []})
            self.assertIsNone(metrics["ctr"])


if __name__ == "__main__":
    unittest.main()