from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


class HistoryStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._schema()

    def _schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS imports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                imported_at TEXT NOT NULL,
                source_name TEXT NOT NULL,
                source_hash TEXT NOT NULL,
                rows_received INTEGER NOT NULL,
                rows_imported INTEGER NOT NULL,
                rows_skipped INTEGER NOT NULL,
                start_date TEXT,
                end_date TEXT,
                warnings_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS daily_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                import_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                level TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                entity_name TEXT,
                product_id TEXT,
                spend REAL,
                gmv REAL,
                orders REAL,
                net_gmv REAL,
                net_orders REAL,
                impressions REAL,
                clicks REAL,
                cart_adds REAL,
                card_clicks REAL,
                target_roi REAL,
                budget REAL,
                UNIQUE(date, level, entity_id)
            );
            CREATE INDEX IF NOT EXISTS idx_daily_records_range
                ON daily_records(date, level, entity_id);
            """
        )
        self.conn.commit()

    def import_records(
        self,
        records: list[dict[str, Any]],
        *,
        source_name: str,
        source_hash: str,
        rows_received: int,
        rows_skipped: int,
        warnings: list[str],
    ) -> int:
        dates = sorted({str(x["date"]) for x in records})
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO imports(imported_at, source_name, source_hash, rows_received, rows_imported,
                                    rows_skipped, start_date, end_date, warnings_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now().isoformat(timespec="seconds"), source_name, source_hash,
                rows_received, len(records), rows_skipped, dates[0] if dates else None,
                dates[-1] if dates else None, json.dumps(warnings, ensure_ascii=False),
            ),
        )
        import_id = int(cursor.lastrowid)
        for record in records:
            cursor.execute(
                """INSERT INTO daily_records(
                    import_id, date, level, entity_id, entity_name, product_id, spend, gmv, orders,
                    net_gmv, net_orders, impressions, clicks, cart_adds, card_clicks, target_roi, budget
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(date, level, entity_id) DO UPDATE SET
                    import_id=excluded.import_id,
                    entity_name=excluded.entity_name,
                    product_id=excluded.product_id,
                    spend=excluded.spend,
                    gmv=excluded.gmv,
                    orders=excluded.orders,
                    net_gmv=excluded.net_gmv,
                    net_orders=excluded.net_orders,
                    impressions=excluded.impressions,
                    clicks=excluded.clicks,
                    cart_adds=excluded.cart_adds,
                    card_clicks=excluded.card_clicks,
                    target_roi=excluded.target_roi,
                    budget=excluded.budget
                """,
                (
                    import_id, record["date"], record["level"], record["entity_id"],
                    record.get("entity_name"), record.get("product_id"), record.get("spend"),
                    record.get("gmv"), record.get("orders"), record.get("net_gmv"),
                    record.get("net_orders"), record.get("impressions"), record.get("clicks"),
                    record.get("cart_adds"), record.get("card_clicks"),
                    record.get("target_roi"), record.get("budget"),
                ),
            )
        self.conn.commit()
        return import_id

    def load_records(self, start: str | None = None, end: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if start:
            clauses.append("date >= ?")
            params.append(start)
        if end:
            clauses.append("date <= ?")
            params.append(end)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        rows = self.conn.execute(
            "SELECT date, level, entity_id, entity_name, product_id, spend, gmv, orders, "
            "net_gmv, net_orders, impressions, clicks, cart_adds, card_clicks, target_roi, budget "
            "FROM daily_records" + where + " ORDER BY date, level, entity_id",
            params,
        ).fetchall()
        return [dict(row) for row in rows]

    def date_range(self) -> tuple[str | None, str | None]:
        row = self.conn.execute("SELECT MIN(date) AS min_date, MAX(date) AS max_date FROM daily_records").fetchone()
        return (row["min_date"], row["max_date"]) if row else (None, None)

    def count_records(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS n FROM daily_records").fetchone()
        return int(row["n"]) if row else 0

    def close(self) -> None:
        self.conn.close()


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()