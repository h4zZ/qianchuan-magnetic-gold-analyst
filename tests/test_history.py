from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecommerce_ad_analyst.db import HistoryStore


class HistoryTests(unittest.TestCase):
    def test_reimport_replaces_same_date_level_entity(self):
        base = {
            "date": "2026-01-01", "level": "campaign", "entity_id": "p1", "entity_name": "Plan A",
            "product_id": "sku1", "spend": 100, "gmv": 300, "orders": 10,
            "net_gmv": 280, "net_orders": 9, "impressions": 1000, "clicks": 50,
            "cart_adds": 10, "card_clicks": 5, "target_roi": 3.0, "budget": 120,
        }
        with tempfile.TemporaryDirectory() as tmp:
            store = HistoryStore(Path(tmp) / "analyst.sqlite3")
            store.import_records([base], source_name="a.csv", source_hash="h1", rows_received=1, rows_skipped=0, warnings=[])
            changed = dict(base, spend=120, gmv=360)
            store.import_records([changed], source_name="b.csv", source_hash="h2", rows_received=1, rows_skipped=0, warnings=[])
            self.assertEqual(store.count_records(), 1)
            rows = store.load_records()
            self.assertEqual(rows[0]["spend"], 120)
            self.assertEqual(store.date_range(), ("2026-01-01", "2026-01-01"))
            store.close()


if __name__ == "__main__":
    unittest.main()