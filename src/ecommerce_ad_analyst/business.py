from __future__ import annotations

from pathlib import Path
from typing import Any

from .ingest import _norm, _rows, parse_number

ALIASES: dict[str, set[str]] = {
    "product_id": {"product_id", "商品id", "货品id", "sku_id"},
    "product_name": {"product_name", "商品名称", "货品名称", "sku名称"},
    "unit_price": {"unit_price", "price", "单价", "商品单价", "售价"},
    "cogs": {"cogs", "cost_of_goods", "商品成本", "成本", "货品成本"},
    "fulfillment_cost": {"fulfillment_cost", "履约成本", "物流成本", "发货成本"},
    "payment_fee_rate": {"payment_fee_rate", "支付费率", "平台费率"},
    "other_variable_cost": {"other_variable_cost", "其他变动成本", "其他成本"},
    "refund_rate": {"refund_rate", "退款率"},
    "return_rate": {"return_rate", "退货率"},
    "cancel_rate": {"cancel_rate", "取消率"},
    "contribution_margin_rate": {"contribution_margin_rate", "贡献毛利率", "毛利率", "margin_rate"},
    "break_even_roi": {"break_even_roi", "保本roi", "盈亏平衡roi"},
    "stock_available": {"stock_available", "可用库存", "库存", "stock"},
    "min_daily_budget": {"min_daily_budget", "最低日预算"},
    "max_daily_budget": {"max_daily_budget", "最高日预算"},
    "capacity_orders_per_day": {"capacity_orders_per_day", "日订单容量", "每日订单容量", "履约容量"},
    "sku_status": {"sku_status", "sku状态", "商品状态"},
    "notes": {"notes", "备注"},
}
NUMERIC = {
    "unit_price", "cogs", "fulfillment_cost", "payment_fee_rate", "other_variable_cost",
    "refund_rate", "return_rate", "cancel_rate", "contribution_margin_rate",
    "break_even_roi", "stock_available", "min_daily_budget", "max_daily_budget",
    "capacity_orders_per_day",
}


def _rate(value: Any) -> float | None:
    number = parse_number(value)
    if number is None:
        return None
    if 1 < number <= 100:
        return number / 100.0
    return number


def _resolve(headers: list[str], canonical: str) -> str | None:
    aliases = {_norm(x) for x in ALIASES.get(canonical, set())}
    for header in headers:
        if _norm(header) in aliases:
            return header
    return None


def load_business_inputs(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"loaded": False, "products": {}, "by_name": {}, "warnings": [], "source": None}
    path = Path(path)
    rows, encoding, delimiter, headers = _rows(path)
    mapping = {field: _resolve(headers, field) for field in ALIASES}
    if not mapping.get("product_id") and not mapping.get("product_name"):
        raise ValueError("业务数据 CSV 至少需要 product_id 或 product_name 列")
    products: dict[str, dict[str, Any]] = {}
    by_name: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    for index, row in enumerate(rows, start=2):
        product_id = str(row.get(mapping.get("product_id") or "", "")).strip()
        product_name = str(row.get(mapping.get("product_name") or "", "")).strip()
        if not product_id and not product_name:
            warnings.append(f"业务数据第 {index} 行缺少商品 ID 和名称，已跳过")
            continue
        data: dict[str, Any] = {
            "product_id": product_id,
            "product_name": product_name,
        }
        for field in NUMERIC:
            header = mapping.get(field)
            data[field] = _rate(row.get(header, "")) if field.endswith("_rate") else parse_number(row.get(header, "")) if header else None
        explicit_margin = data.get("contribution_margin_rate")
        price = data.get("unit_price")
        cogs = data.get("cogs")
        fulfillment = data.get("fulfillment_cost")
        payment_fee = data.get("payment_fee_rate")
        other = data.get("other_variable_cost")
        refund = data.get("refund_rate")
        returns = data.get("return_rate")
        cancel = data.get("cancel_rate")
        margin = explicit_margin
        if margin is None and price is not None and price > 0 and all(x is not None for x in (cogs, fulfillment, payment_fee, other, refund, returns, cancel)):
            net_revenue = price * max(0.0, 1.0 - refund - returns - cancel)
            variable = cogs + fulfillment + price * payment_fee + other
            margin = (net_revenue - variable) / price
        break_even = data.get("break_even_roi")
        if break_even is None and margin is not None and margin > 0:
            break_even = 1.0 / margin
        data["contribution_margin_rate"] = margin
        data["break_even_roi"] = break_even
        data["cost_known"] = margin is not None and break_even is not None
        data["inventory_known"] = data.get("stock_available") is not None
        data["budget_capacity_known"] = data.get("min_daily_budget") is not None and data.get("max_daily_budget") is not None
        if product_id:
            products[product_id] = data
        if product_name:
            by_name[product_name] = data
    return {
        "loaded": True,
        "products": products,
        "by_name": by_name,
        "warnings": warnings,
        "source": path.name,
        "encoding": encoding,
        "delimiter": delimiter,
    }