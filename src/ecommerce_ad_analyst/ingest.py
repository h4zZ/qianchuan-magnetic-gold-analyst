from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

CANONICAL_FIELDS = (
    "date", "level", "entity_id", "entity_name", "product_id",
    "spend", "gmv", "orders", "net_gmv", "net_orders",
    "impressions", "clicks", "cart_adds", "card_clicks",
    "target_roi", "budget",
)
NUMERIC_FIELDS = (
    "spend", "gmv", "orders", "net_gmv", "net_orders",
    "impressions", "clicks", "cart_adds", "card_clicks",
    "target_roi", "budget",
)
REQUIRED_FIELDS = ("date", "spend", "gmv", "orders")
LEVEL_ALIASES = {
    "account": {"account", "账户", "账号", "账户层级", "account_level"},
    "campaign": {"campaign", "plan", "adgroup", "ad_group", "广告计划", "计划", "计划层级"},
    "product": {"product", "item", "sku", "商品", "货品", "商品层级"},
    "video": {"video", "creative", "material", "素材", "视频", "视频层级"},
}
ALIASES: dict[str, set[str]] = {
    "date": {"date", "日期", "日报日期", "统计日期", "report_date", "stat_date", "day", "时间"},
    "level": {"level", "层级", "数据层级", "对象层级", "record_type", "对象类型"},
    "entity_id": {"entity_id", "id", "对象id", "账户id", "计划id", "商品id", "视频id", "account_id", "campaign_id", "plan_id", "product_id", "video_id", "creative_id"},
    "entity_name": {"entity_name", "name", "名称", "账户名称", "计划名称", "商品名称", "视频名称", "素材名称", "account_name", "campaign_name", "plan_name", "product_name", "video_name", "creative_name"},
    "product_id": {"product_id", "商品id", "货品id", "sku_id"},
    "spend": {"spend", "cost", "ad_spend", "花费", "消耗", "花费(元)", "消耗(元)", "广告花费"},
    "gmv": {"gmv", "revenue", "成交金额", "成交金额(元)", "gmv(元)", "销售额", "成交gmv"},
    "orders": {"orders", "order_count", "conversions", "订单", "订单数", "成交订单数", "成交订单"},
    "net_gmv": {"net_gmv", "netgmv", "净成交金额", "净成交金额(元)", "全站净成交金额", "全站净成交订单金额"},
    "net_orders": {"net_orders", "netorders", "净订单", "净订单数", "净成交订单数", "全站当日净成交订单数"},
    "impressions": {"impressions", "imp", "曝光", "曝光次数", "展示次数"},
    "clicks": {"clicks", "click", "点击", "点击次数", "点击量"},
    "cart_adds": {"cart_adds", "cart", "商品访问", "商品访问数", "加购", "加购数"},
    "card_clicks": {"card_clicks", "card", "商品卡点击", "商品卡点击数", "小黄车点击", "小黄车点击数"},
    "target_roi": {"target_roi", "roi_target", "目标roi", "当前目标roi", "roi目标"},
    "budget": {"budget", "daily_budget", "预算", "日预算", "当前预算", "每日预算"},
}

_NULLS = {"", "-", "—", "–", "none", "null", "n/a", "na", "nan", "缺失"}


def _norm(value: Any) -> str:
    text = str(value or "").strip().lower()
    text = text.replace("（", "(").replace("）", ")").replace("：", ":")
    return re.sub(r"\s+", "", text)


def _read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-16", "gb18030", "gbk", "cp936"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError(f"无法识别 CSV 编码: {path}")


def _delimiter(text: str) -> str:
    sample = text[:8192]
    try:
        return csv.Sniffer().sniff(sample, delimiters=",\t;").delimiter
    except csv.Error:
        return ","


def _rows(path: Path) -> tuple[list[dict[str, str]], str, str, list[str]]:
    text, encoding = _read_text(path)
    delimiter = _delimiter(text)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    headers = [str(h or "").strip().lstrip("\ufeff") for h in (reader.fieldnames or [])]
    if not headers:
        raise ValueError(f"CSV 没有表头: {path}")
    reader.fieldnames = headers
    rows: list[dict[str, str]] = []
    for raw in reader:
        rows.append({str(k or "").strip().lstrip("\ufeff"): "" if v is None else str(v).strip() for k, v in raw.items() if k is not None})
    return rows, encoding, delimiter, headers


def parse_number(value: Any) -> float | None:
    text = str(value or "").strip()
    if _norm(text) in _NULLS:
        return None
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]
    percent = "%" in text
    text = text.replace("￥", "").replace("¥", "").replace("$", "").replace("元", "")
    text = text.replace(",", "").replace("，", "").replace(" ", "").replace("%", "")
    try:
        number = float(text)
    except ValueError:
        return None
    if percent:
        number /= 100.0
    return -number if negative else number


def parse_date(value: Any) -> str | None:
    text = str(value or "").strip()
    if not text:
        return None
    text = text.split("T")[0].split(" ")[0]
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def normalize_level(value: Any, default: str = "campaign") -> str:
    text = _norm(value)
    if not text:
        text = _norm(default)
    for canonical, aliases in LEVEL_ALIASES.items():
        if text == canonical or text in {_norm(x) for x in aliases}:
            return canonical
    raise ValueError(f"不支持的数据层级: {value!r}；可选 account/campaign/product/video")


def _resolve_header(headers: list[str], canonical: str, explicit: dict[str, Any]) -> str | None:
    if canonical in explicit:
        wanted = str(explicit[canonical]).strip()
        for header in headers:
            if _norm(header) == _norm(wanted):
                return header
        return None
    aliases = {_norm(x) for x in ALIASES.get(canonical, set())}
    for header in headers:
        if _norm(header) in aliases:
            return header
    return None


def resolve_mapping(headers: list[str], explicit_mapping: dict[str, Any] | None = None) -> tuple[dict[str, str], list[str]]:
    explicit = {str(k): v for k, v in (explicit_mapping or {}).items()}
    mapping: dict[str, str] = {}
    warnings: list[str] = []
    unknown = sorted(set(explicit) - set(CANONICAL_FIELDS))
    if unknown:
        warnings.append(f"映射文件包含未知字段: {', '.join(unknown)}")
    for canonical in CANONICAL_FIELDS:
        header = _resolve_header(headers, canonical, explicit)
        if header:
            mapping[canonical] = header
        elif canonical in explicit:
            warnings.append(f"映射字段 {canonical} 指定的列未找到: {explicit[canonical]}")
    return mapping, warnings


def load_mapping(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    payload = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict):
        raise ValueError("映射 JSON 必须是 {canonical_field: source_column} 对象")
    return payload


def _auto_id(level: str, name: str) -> str:
    digest = hashlib.sha1(f"{level}|{name}".encode("utf-8")).hexdigest()[:12]
    return f"auto-{digest}"


def merge_duplicate_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    grouped: dict[tuple[str, str, str], dict[str, Any]] = {}
    duplicate_keys: list[str] = []
    merged_warnings: list[str] = []
    for record in records:
        key = (str(record["date"]), str(record["level"]), str(record["entity_id"]))
        if key not in grouped:
            grouped[key] = dict(record)
            continue
        duplicate_keys.append("|".join(key))
        current = grouped[key]
        if not current.get("entity_name") and record.get("entity_name"):
            current["entity_name"] = record["entity_name"]
        if not current.get("product_id") and record.get("product_id"):
            current["product_id"] = record["product_id"]
        for field in NUMERIC_FIELDS:
            if field in ("target_roi", "budget"):
                if current.get(field) is None and record.get(field) is not None:
                    current[field] = record[field]
                continue
            left, right = current.get(field), record.get(field)
            if left is None or right is None:
                if left is None and right is None:
                    current[field] = None
                else:
                    current[field] = None
                    merged_warnings.append(f"重复记录 {key} 的 {field} 存在缺失，聚合结果按缺失处理")
            else:
                current[field] = left + right
    return list(grouped.values()), duplicate_keys, merged_warnings


@dataclass
class IngestResult:
    records: list[dict[str, Any]]
    source_file: str
    source_name: str
    encoding: str
    delimiter: str
    mapping: dict[str, str]
    headers: list[str]
    rows_received: int
    rows_accepted: int
    rows_skipped: int
    duplicate_keys: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def ingest_file(
    path: Path,
    *,
    default_level: str = "campaign",
    mapping: dict[str, Any] | None = None,
    strict: bool = False,
) -> IngestResult:
    path = Path(path)
    rows, encoding, delimiter, headers = _rows(path)
    resolved, map_warnings = resolve_mapping(headers, mapping)
    missing = [field for field in REQUIRED_FIELDS if field not in resolved]
    if missing:
        raise ValueError(f"{path.name} 缺少必需字段映射: {', '.join(missing)}；表头: {', '.join(headers)}")
    warnings: list[str] = list(map_warnings)
    accepted: list[dict[str, Any]] = []
    skipped = 0
    for index, row in enumerate(rows, start=2):
        date = parse_date(row.get(resolved["date"], ""))
        if not date:
            skipped += 1
            warnings.append(f"第 {index} 行日期无法解析，已跳过")
            continue
        if "level" in resolved:
            try:
                level = normalize_level(row.get(resolved["level"], ""), default_level)
            except ValueError as exc:
                skipped += 1
                warnings.append(f"第 {index} 行{exc}，已跳过")
                continue
        else:
            try:
                level = normalize_level(default_level, "campaign")
            except ValueError as exc:
                skipped += 1
                warnings.append(f"默认层级错误: {exc}")
                continue
        entity_id = str(row.get(resolved.get("entity_id", ""), "")) if "entity_id" in resolved else ""
        entity_name = str(row.get(resolved.get("entity_name", ""), "")) if "entity_name" in resolved else ""
        if not entity_name and entity_id:
            entity_name = entity_id
        if not entity_id and entity_name:
            entity_id = _auto_id(level, entity_name)
        if not entity_id and not entity_name:
            skipped += 1
            warnings.append(f"第 {index} 行缺少对象 ID 和名称，已跳过")
            continue
        record: dict[str, Any] = {
            "date": date,
            "level": level,
            "entity_id": entity_id,
            "entity_name": entity_name,
            "product_id": str(row.get(resolved.get("product_id", ""), "")) if "product_id" in resolved else "",
        }
        row_invalid = False
        for field in NUMERIC_FIELDS:
            if field not in resolved:
                record[field] = None
                continue
            raw = row.get(resolved[field], "")
            value = parse_number(raw)
            if raw not in (None, "") and value is None:
                warnings.append(f"第 {index} 行 {field} 无法解析为数字: {raw!r}")
                row_invalid = True
            if field in REQUIRED_FIELDS and value is None:
                row_invalid = True
            record[field] = value
        if row_invalid and strict:
            skipped += 1
            warnings.append(f"第 {index} 行存在无效必填数字，严格模式已跳过")
            continue
        if record["spend"] is None or record["gmv"] is None or record["orders"] is None:
            skipped += 1
            warnings.append(f"第 {index} 行缺少花费/GMV/订单，已跳过")
            continue
        accepted.append(record)
    merged, duplicate_keys, merge_warnings = merge_duplicate_records(accepted)
    warnings.extend(merge_warnings)
    if not merged:
        raise ValueError(f"{path.name} 没有可导入的有效数据行")
    return IngestResult(
        records=merged,
        source_file=str(path),
        source_name=path.name,
        encoding=encoding,
        delimiter=delimiter,
        mapping=resolved,
        headers=headers,
        rows_received=len(rows),
        rows_accepted=len(merged),
        rows_skipped=skipped,
        duplicate_keys=duplicate_keys,
        warnings=list(dict.fromkeys(warnings)),
    )