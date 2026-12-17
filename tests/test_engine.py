from __future__ import annotations

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecommerce_ad_analyst.engine import analyze, aggregate, enrich


def record(day: str, *, spend: float = 100.0, gmv: float = 300.0, orders: float = 10.0) -> dict:
    return {
        "date": day, "level": "campaign", "entity_id": "p1", "entity_name": "Plan A",
        "product_id": "sku1", "spend": spend, "gmv": gmv, "orders": orders,
        "net_gmv": gmv * 0.9, "net_orders": orders * 0.9,
        "impressions": 1000.0, "clicks": 50.0, "cart_adds": 10.0, "card_clicks": 5.0,
        "target_roi": 3.0, "budget": 120.0,
    }


class EngineTests(unittest.TestCase):
    def test_roi_is_gmv_divided_by_spend(self):
        metrics = enrich(aggregate([record("2026-01-01")]))
        self.assertAlmostEqual(metrics["actual_roi"], 3.0)
        self.assertAlmostEqual(metrics["platform_net_roi"], 2.7)
        self.assertAlmostEqual(metrics["ctr"], 0.05)
        self.assertAlmostEqual(metrics["cpa"], 10.0)

    def test_missing_clicks_does_not_become_zero(self):
        item = record("2026-01-01")
        item["clicks"] = None
        metrics = enrich(aggregate([item]))
        self.assertIsNone(metrics["ctr"])
        self.assertIsNone(metrics["cvr"])

    def test_wasted_spend_is_flagged_and_numeric_budget_is_withheld(self):
        rows = []
        start = date(2026, 1, 1)
        for i in range(7):
            rows.append(record((start + timedelta(days=i)).isoformat(), spend=100, gmv=0, orders=0))
        result = analyze(rows, {"loaded": False, "products": {}, "by_name": {}}, start_date="2026-01-01", end_date="2026-01-07")
        campaign = result["campaigns"][0]
        self.assertIsNone(campaign["roi_recommendation"]["suggested_target_roi"])
        self.assertIsNone(campaign["budget_recommendation"]["suggested_budget"])
        self.assertTrue(any(x["code"] == "SPEND_NO_ORDERS" for x in result["anomalies"]))
        self.assertTrue(campaign["data_gates"])

    def test_missing_refund_rates_keep_business_net_roi_missing(self):
        rows = []
        start = date(2026, 1, 1)
        for i in range(7):
            rows.append(record((start + timedelta(days=i)).isoformat()))
        business = {"loaded": True, "products": {"sku1": {"refund_rate": None, "return_rate": None, "cancel_rate": None, "break_even_roi": 2.5}}, "by_name": {}}
        result = analyze(rows, business, start_date="2026-01-01", end_date="2026-01-07")
        campaign = result["campaigns"][0]
        self.assertIsNone(campaign["business"]["business_net_roi"])
        self.assertTrue(any("缺少退款/退货/取消口径" in x for x in campaign["data_gates"]))

    def test_missing_date_is_reported_not_zero_filled(self):
        rows = []
        for day in ("2026-01-01", "2026-01-03"):
            rows.append(record(day))
        result = analyze(rows, {"loaded": False, "products": {}, "by_name": {}}, start_date="2026-01-01", end_date="2026-01-03")
        self.assertEqual(result["summary"]["missing_dates"], ["2026-01-02"])
        self.assertIsNone(result["summary"]["daily_trend"][1]["spend"])


if __name__ == "__main__":
    unittest.main()