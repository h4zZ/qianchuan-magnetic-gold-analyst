from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

from .business import load_business_inputs
from .db import HistoryStore, hash_file
from .engine import analyze
from .ingest import ingest_file
from .reporting import write_reports


def _relative_name(path: Path) -> str:
    return Path(path).name


def import_inputs(
    inputs: Iterable[Path],
    *,
    db_path: Path,
    default_level: str = "campaign",
    mapping: dict[str, Any] | None = None,
    strict: bool = False,
) -> list[dict[str, Any]]:
    store = HistoryStore(Path(db_path))
    metadata: list[dict[str, Any]] = []
    try:
        for path in inputs:
            path = Path(path)
            ingested = ingest_file(path, default_level=default_level, mapping=mapping, strict=strict)
            import_id = store.import_records(
                ingested.records,
                source_name=ingested.source_name,
                source_hash=hash_file(path),
                rows_received=ingested.rows_received,
                rows_skipped=ingested.rows_skipped,
                warnings=ingested.warnings,
            )
            metadata.append({
                "import_id": import_id,
                "source": _relative_name(path),
                "encoding": ingested.encoding,
                "delimiter": ingested.delimiter,
                "rows_received": ingested.rows_received,
                "rows_accepted": ingested.rows_accepted,
                "rows_skipped": ingested.rows_skipped,
                "duplicate_keys": len(ingested.duplicate_keys),
                "warnings": ingested.warnings[:50],
                "mapping": ingested.mapping,
            })
        return metadata
    finally:
        store.close()


def run_analysis(
    *,
    db_path: Path,
    output_dir: Path,
    inputs: Iterable[Path] = (),
    business_inputs: Path | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    default_level: str = "campaign",
    mapping: dict[str, Any] | None = None,
    strict: bool = False,
    no_import: bool = False,
) -> dict[str, Any]:
    inputs = [Path(x) for x in inputs]
    import_meta: list[dict[str, Any]] = []
    if inputs and not no_import:
        import_meta = import_inputs(
            inputs, db_path=Path(db_path), default_level=default_level,
            mapping=mapping, strict=strict,
        )
    store = HistoryStore(Path(db_path))
    try:
        records = store.load_records()
        data_start, data_end = store.date_range()
    finally:
        store.close()
    if not records or not data_start or not data_end:
        raise ValueError(f"数据库没有已导入数据: {db_path}")
    end = end_date or data_end
    if start_date:
        start = start_date
    else:
        default_start = (datetime.strptime(end, "%Y-%m-%d") - timedelta(days=6)).strftime("%Y-%m-%d")
        start = max(data_start, default_start)
    if start > end:
        raise ValueError("开始日期不能晚于结束日期")
    business = load_business_inputs(Path(business_inputs) if business_inputs else None)
    result = analyze(records, business, start_date=start, end_date=end, import_meta=import_meta)
    result["meta"]["input_files"] = [x["source"] for x in import_meta] if import_meta else []
    result["meta"]["data_available"] = {"start_date": data_start, "end_date": data_end}
    result["business_inputs"] = {
        "loaded": bool(business.get("loaded")),
        "source": business.get("source"),
        "products": len(business.get("products", {})),
        "warnings": business.get("warnings", []),
    }
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = f"ecommerce_ad_analysis_{start}_{end}_{stamp}"
    paths = write_reports(result, Path(output_dir), stem)
    return {
        "status": "ok",
        "analysis": {
            "start_date": start,
            "end_date": end,
            "records": len(records),
            "summary": result.get("summary", {}).get("metrics", {}),
            "business_inputs_loaded": bool(business.get("loaded")),
        },
        "imports": import_meta,
        "reports": paths,
        "db": str(Path(db_path)),
    }