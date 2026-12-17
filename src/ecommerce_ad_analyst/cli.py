from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .analysis import import_inputs, run_analysis
from .ingest import load_mapping


def _common_import_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", action="append", default=[], help="CSV 文件，可重复传入多个")
    parser.add_argument("--level", default="campaign", help="没有 level 列时使用的默认层级: account/campaign/product/video")
    parser.add_argument("--mapping", help="字段映射 JSON，格式为 {canonical_field: source_column}")
    parser.add_argument("--strict", action="store_true", help="严格模式：无效必填数字行直接跳过")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qianchuan-magnetic-gold-analyst",
        description="千川与磁力金牛广告分析工具：导入 CSV，分析 ROI、计划、商品、素材并生成报告。",
    )
    parser.add_argument("--version", action="version", version=f"qianchuan-magnetic-gold-analyst {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    imp = sub.add_parser("import", help="将 CSV 导入本地 SQLite")
    _common_import_args(imp)
    imp.add_argument("--db", default="data/analyst.sqlite3", help="SQLite 路径")
    imp.add_argument("--quiet", action="store_true")

    ana = sub.add_parser("analyze", help="导入（可选）并生成 JSON/Markdown/HTML/Excel 报告")
    _common_import_args(ana)
    ana.add_argument("--db", default="data/analyst.sqlite3", help="SQLite 路径")
    ana.add_argument("--business-inputs", help="商品成本与库存 CSV")
    ana.add_argument("--start-date", help="报告开始日期 YYYY-MM-DD")
    ana.add_argument("--end-date", help="报告结束日期 YYYY-MM-DD；默认使用数据最新日期")
    ana.add_argument("--output-dir", default="reports", help="报告输出目录")
    ana.add_argument("--no-import", action="store_true", help="不导入 --input，直接分析现有数据库")
    ana.add_argument("--quiet", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stderr.encoding and sys.stderr.encoding.lower() not in ("utf-8", "utf8"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        mapping = load_mapping(Path(args.mapping)) if getattr(args, "mapping", None) else None
        if args.command == "import":
            if not args.input:
                raise ValueError("import 至少需要一个 --input CSV")
            result = import_inputs(
                [Path(x) for x in args.input], db_path=Path(args.db), default_level=args.level,
                mapping=mapping, strict=args.strict,
            )
            payload: dict[str, Any] = {"status": "ok", "imports": result, "db": str(Path(args.db))}
        else:
            result = run_analysis(
                db_path=Path(args.db), output_dir=Path(args.output_dir),
                inputs=[Path(x) for x in args.input], business_inputs=Path(args.business_inputs) if args.business_inputs else None,
                start_date=args.start_date, end_date=args.end_date, default_level=args.level,
                mapping=mapping, strict=args.strict, no_import=args.no_import,
            )
            payload = result
        if not args.quiet:
            print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())