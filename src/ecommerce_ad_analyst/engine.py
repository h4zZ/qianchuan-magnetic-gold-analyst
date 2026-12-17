from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import median
from typing import Any, Iterable

METRIC_FIELDS = (
    "spend", "gmv", "orders", "net_gmv", "net_orders",
    "impressions", "clicks", "cart_adds", "card_clicks",
)
CRITICAL_FIELDS = ("spend", "gmv", "orders")
WINDOWS = (1, 3, 7, 14, 30)


def _div(numerator: Any, denominator: Any) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    try:
        return float(numerator) / float(denominator)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _round(value: float | None, digits: int = 4) -> float | None:
    return None if value is None else round(value, digits)


def _date(value: str) -> date:
    return date.fromisoformat(value)


def _date_list(start: str, end: str) -> list[str]:
    first, last = _date(start), _date(end)
    return [(first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]


def aggregate(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    rows = [dict(x) for x in rows]
    metrics: dict[str, float | None] = {}
    missing_fields: list[str] = []
    for field in METRIC_FIELDS:
        values = [row.get(field) for row in rows]
        if not rows or not any(v is not None for v in values):
            metrics[field] = None
            missing_fields.append(field)
        elif any(v is None for v in values):
            metrics[field] = None
            missing_fields.append(field)
        else:
            metrics[field] = round(sum(float(v) for v in values), 4)
    return {**metrics, "missing_fields": sorted(set(missing_fields)), "row_count": len(rows)}


def enrich(metrics: dict[str, Any]) -> dict[str, Any]:
    out = dict(metrics)
    spend = out.get("spend")
    gmv = out.get("gmv")
    net_gmv = out.get("net_gmv")
    orders = out.get("orders")
    clicks = out.get("clicks")
    impressions = out.get("impressions")
    out["actual_roi"] = _round(_div(gmv, spend))
    out["platform_net_roi"] = _round(_div(net_gmv, spend))
    out["ctr"] = _round(_div(clicks, impressions))
    out["cvr"] = _round(_div(orders, clicks))
    out["cpa"] = _round(_div(spend, orders))
    out["cpc"] = _round(_div(spend, clicks))
    out["cpm"] = _round((float(spend) / float(impressions) * 1000) if spend is not None and impressions else None)
    out["aov"] = _round(_div(gmv, orders))
    out["cart_rate"] = _round(_div(out.get("cart_adds"), impressions))
    out["card_rate"] = _round(_div(out.get("card_clicks"), impressions))
    return out


def window(rows: list[dict[str, Any]], end: str, days: int) -> dict[str, Any]:
    end_date = _date(end)
    start = (end_date - timedelta(days=days - 1)).isoformat()
    subset = [x for x in rows if start <= str(x["date"]) <= end]
    available_dates = sorted({str(x["date"]) for x in subset})
    metrics = enrich(aggregate(subset))
    metrics.update({
        "window_days": days,
        "start_date": start,
        "end_date": end,
        "days_available": len(available_dates),
        "available_dates": available_dates,
        "missing_days": max(0, days - len(available_dates)),
        "complete": len(available_dates) == days and not any(f in CRITICAL_FIELDS for f in metrics["missing_fields"]),
    })
    return metrics


def _latest(rows: list[dict[str, Any]], field: str) -> Any:
    values = [(str(x["date"]), x.get(field)) for x in rows if x.get(field) is not None]
    if not values:
        return None
    values.sort(key=lambda item: item[0], reverse=True)
    return values[0][1]


def _entity_rows(records: list[dict[str, Any]], level: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        if record.get("level") == level:
            grouped[str(record["entity_id"])].append(dict(record))
    for rows in grouped.values():
        rows.sort(key=lambda x: str(x["date"]))
    return grouped


def _business_for(entity: dict[str, Any], business: dict[str, Any]) -> dict[str, Any] | None:
    product_id = str(entity.get("product_id") or "")
    if product_id and product_id in business.get("products", {}):
        return business["products"][product_id]
    name = str(entity.get("entity_name") or "")
    if name and name in business.get("by_name", {}):
        return business["by_name"][name]
    if entity.get("level") == "product":
        entity_id = str(entity.get("entity_id") or "")
        if entity_id in business.get("products", {}):
            return business["products"][entity_id]
    return None


def _confidence(days: int, orders: float | None) -> str:
    if orders is None or days < 3 or orders < 3:
        return "低"
    if days < 7 or orders < 10:
        return "低"
    if days < 14 or orders < 30:
        return "中"
    return "高"


def _step_toward(current: float, desired: float, pct: float = 0.10) -> float:
    if desired > current:
        return min(desired, current * (1.0 + pct))
    return max(desired, current * (1.0 - pct))


def _quality_issue(severity: str, scope: str, object_id: str, code: str, message: str) -> dict[str, Any]:
    return {
        "severity": severity,
        "scope": scope,
        "object_id": object_id,
        "code": code,
        "message": message,
    }


def analyze_entity(
    level: str,
    entity_id: str,
    rows: list[dict[str, Any]],
    end_date: str,
    business: dict[str, Any],
) -> dict[str, Any]:
    windows = {str(days): window(rows, end_date, days) for days in WINDOWS}
    w1, w3, w7 = windows["1"], windows["3"], windows["7"]
    entity_name = next((str(x.get("entity_name") or "") for x in reversed(rows) if x.get("entity_name")), entity_id)
    latest_budget = _latest(rows, "budget")
    latest_target = _latest(rows, "target_roi")
    business_row = _business_for({
        "level": level, "entity_id": entity_id, "entity_name": entity_name,
        "product_id": next((x.get("product_id") for x in reversed(rows) if x.get("product_id")), ""),
    }, business)
    refund = float(business_row.get("refund_rate") or 0) if business_row else 0.0
    returns = float(business_row.get("return_rate") or 0) if business_row else 0.0
    cancel = float(business_row.get("cancel_rate") or 0) if business_row else 0.0
    net_factor = max(0.0, 1.0 - refund - returns - cancel)
    actual_roi = w7.get("actual_roi")
    rates_known = bool(business_row) and all(
        business_row.get(field) is not None
        for field in ("refund_rate", "return_rate", "cancel_rate")
    )
    business_net_roi = _round(actual_roi * net_factor) if actual_roi is not None and rates_known else None
    break_even = business_row.get("break_even_roi") if business_row else None
    daily_spend = _div(w7.get("spend"), w7.get("days_available")) if w7.get("days_available") else None
    budget_usage = _div(daily_spend, latest_budget)
    spend, orders = w7.get("spend"), w7.get("orders")
    issues: list[str] = []
    if spend is not None and orders == 0:
        issues.append(f"近7天花费{spend:.2f}但成交0单")
    if actual_roi is not None and latest_target is not None and actual_roi < float(latest_target):
        issues.append(f"近7天实际ROI {actual_roi:.2f} 低于目标 {float(latest_target):.2f}")
    if budget_usage is not None and budget_usage >= 0.95:
        issues.append(f"预算使用率偏高（{budget_usage:.0%}）")
    if budget_usage is not None and budget_usage < 0.50 and orders is not None and orders >= 10:
        issues.append(f"预算使用率偏低（{budget_usage:.0%}），存在放量空间待核实")
    if break_even is not None and business_net_roi is not None and business_net_roi < float(break_even):
        issues.append(f"业务净ROI {business_net_roi:.2f} 低于保本ROI {float(break_even):.2f}")
    if w7.get("impressions") is not None and w7.get("clicks") is not None and w7["impressions"] >= 1000 and w7.get("ctr") is not None and w7["ctr"] < 0.01:
        issues.append(f"近7天CTR偏低（{w7['ctr']:.2%}）")
    gates: list[str] = []
    if w7.get("days_available", 0) < 7:
        gates.append("历史不足7天，暂不给出定量建议")
    if orders is None or orders < 10:
        gates.append("近7天订单少于10单，样本不足")
    if latest_budget is None:
        gates.append("缺少当前预算")
    if latest_target is None:
        gates.append("缺少当前目标ROI")
    if business_row is None or break_even is None:
        gates.append("缺少商品成本或毛利，无法判断业务净ROI")
    if business_row is not None and not rates_known:
        gates.append("缺少退款/退货/取消口径，不估算业务净ROI")
    if business_row is not None and not business_row.get("inventory_known"):
        gates.append("缺少库存数据，不给出扩量金额")
    if business_row is not None and not business_row.get("budget_capacity_known"):
        gates.append("缺少预算容量数据，不给出扩量金额")
    numeric_allowed = not any(
        "历史不足" in x or "订单少于10" in x or "缺少商品成本" in x
        or "缺少当前目标ROI" in x or "缺少退款/退货/取消口径" in x for x in gates
    )
    suggested_target = None
    roi_action = "观察"
    roi_reason = "等待更多历史与订单样本"
    if actual_roi is not None and latest_target is not None:
        current = float(latest_target)
        if actual_roi >= current:
            roi_action = "维持当前目标"
            roi_reason = "实际ROI已达到当前目标"
        elif break_even is not None and actual_roi < float(break_even):
            roi_action = "先优化成本或转化"
            roi_reason = "实际ROI低于保本ROI，直接放宽目标会扩大亏损风险"
            if numeric_allowed:
                suggested_target = round(_step_toward(current, float(break_even)), 2)
        else:
            roi_action = "小幅校正目标"
            roi_reason = "实际ROI低于目标，但仍有可验证的调整空间"
            if numeric_allowed:
                suggested_target = round(_step_toward(current, max(float(break_even or 0), actual_roi)), 2)
    if numeric_allowed and suggested_target is not None and latest_target is not None and abs(suggested_target - float(latest_target)) < 0.01:
        suggested_target = None
    suggested_budget = None
    budget_action = "观察"
    budget_reason = "缺少预算或业务数据，暂不给出调整金额"
    if latest_budget is not None and daily_spend is not None:
        current = float(latest_budget)
        if budget_usage is not None and budget_usage >= 0.95 and actual_roi is not None:
            budget_action = "检查预算撞线"
            budget_reason = "预算使用率接近上限；先确认是否为主动限制，再决定是否扩量"
        elif budget_usage is not None and budget_usage < 0.50 and orders is not None and orders >= 10:
            budget_action = "评估放量"
            budget_reason = "预算使用率低且订单样本足够，可进行小步测试"
        if not any("历史不足" in x or "订单少于10" in x or "缺少商品成本" in x for x in gates) and business_row is not None:
            can_expand = (
                business_net_roi is not None and break_even is not None
                and business_net_roi >= float(break_even)
                and budget_usage is not None and budget_usage < 0.85
                and business_row.get("inventory_known") and business_row.get("budget_capacity_known")
            )
            can_reduce = (
                business_net_roi is not None and break_even is not None
                and business_net_roi < float(break_even)
                and budget_usage is not None and budget_usage >= 0.50
            )
            if can_expand:
                budget_action = "小步扩量"
                budget_reason = "业务净ROI高于保本、预算未撞线，且库存与容量数据齐全"
                cap = float(business_row.get("max_daily_budget") or current)
                suggested_budget = round(min(current * 1.1, cap), 2)
            elif can_reduce:
                budget_action = "小步降预算"
                budget_reason = "业务净ROI低于保本，先控制损失并继续排查"
                suggested_budget = round(max(current * 0.9, 0.0), 2)
    confidence = _confidence(int(w7.get("days_available") or 0), w7.get("orders"))
    return {
        "level": level,
        "entity_id": entity_id,
        "entity_name": entity_name,
        "product_id": next((x.get("product_id") for x in reversed(rows) if x.get("product_id")), ""),
        "current_target_roi": latest_target,
        "current_budget": latest_budget,
        "latest": w1,
        "windows": windows,
        "metrics": w7,
        "business": {
            "matched": business_row is not None,
            "break_even_roi": break_even,
            "business_net_roi": business_net_roi,
            "margin_rate": business_row.get("contribution_margin_rate") if business_row else None,
            "refund_rate": business_row.get("refund_rate") if business_row else None,
            "return_rate": business_row.get("return_rate") if business_row else None,
            "cancel_rate": business_row.get("cancel_rate") if business_row else None,
        },
        "budget_usage": _round(budget_usage),
        "issues": list(dict.fromkeys(issues)),
        "data_gates": gates,
        "confidence": confidence,
        "roi_recommendation": {
            "action": roi_action,
            "reason": roi_reason,
            "suggested_target_roi": suggested_target,
            "confidence": confidence,
            "review_time": "建议在完成一次人工调整并积累至少3天数据后复查",
        },
        "budget_recommendation": {
            "action": budget_action,
            "reason": budget_reason,
            "suggested_budget": suggested_budget,
            "confidence": confidence,
            "review_time": "建议观察3天花费、订单和ROI后再调整",
        },
    }


def _product_analysis(entity: dict[str, Any]) -> dict[str, Any]:
    metrics = entity["metrics"]
    business = entity["business"]
    issues: list[str] = []
    spend, orders = metrics.get("spend"), metrics.get("orders")
    if spend is not None and orders == 0:
        issues.append(f"近7天花费{spend:.2f}但成交0单")
    if metrics.get("cart_adds") is not None and metrics.get("cart_adds") >= 50 and orders == 0:
        issues.append("商品访问较高但成交为0，检查价格、库存和详情页")
    if business.get("break_even_roi") is not None and business.get("business_net_roi") is not None:
        if business["business_net_roi"] < business["break_even_roi"]:
            issues.append(f"业务净ROI {business['business_net_roi']:.2f} 低于保本ROI {business['break_even_roi']:.2f}")
    opportunity = None
    if business.get("break_even_roi") is not None and metrics.get("actual_roi") is not None and metrics["actual_roi"] >= business["break_even_roi"] and orders is not None and orders >= 10:
        opportunity = "达到保本门槛，可进入扩量候选；仍需人工确认库存"
    priority = "P1" if (spend is not None and spend >= 10 and orders == 0) or (business.get("break_even_roi") is not None and business.get("business_net_roi") is not None and business["business_net_roi"] < business["break_even_roi"]) else ("P2" if issues else "P3")
    if spend is not None and orders == 0:
        action = "先核查回传与商品承接，再决定是否降预算"
    elif business.get("break_even_roi") is not None and business.get("business_net_roi") is not None and business["business_net_roi"] < business["break_even_roi"]:
        action = "检查毛利、退款、价格和详情页转化"
    elif metrics.get("actual_roi") is not None and metrics["actual_roi"] >= (business.get("break_even_roi") or 0):
        action = "保持观察，人工确认库存后再考虑扩量"
    else:
        action = "继续积累样本"
    return {
        **entity,
        "priority": priority,
        "issues": list(dict.fromkeys(issues)),
        "opportunity": opportunity,
        "action": action,
    }


def _video_analysis(entity: dict[str, Any]) -> dict[str, Any]:
    metrics = entity["metrics"]
    w3 = entity["windows"]["3"]
    issues: list[str] = []
    priority = "P3"
    if metrics.get("impressions") is not None and metrics.get("impressions") >= 1000 and metrics.get("ctr") is not None and metrics["ctr"] < 0.01:
        issues.append(f"近7天CTR偏低（{metrics['ctr']:.2%}）")
        priority = "P2"
    if metrics.get("spend") is not None and metrics.get("spend") >= 10 and metrics.get("orders") == 0:
        issues.append(f"近7天花费{metrics['spend']:.2f}但成交0单")
        priority = "P1"
    if w3.get("ctr") is not None and metrics.get("ctr") is not None and metrics["ctr"] > 0 and w3["ctr"] <= metrics["ctr"] * 0.7:
        issues.append(f"近3天CTR较7天均值下降超过30%（{w3['ctr']:.2%} vs {metrics['ctr']:.2%}）")
        priority = "P2"
    if metrics.get("platform_net_roi") is not None and metrics.get("spend") is not None and metrics["spend"] >= 10 and metrics["platform_net_roi"] < 1:
        issues.append(f"近7天净ROI偏低（{metrics['platform_net_roi']:.2f}）")
        priority = "P2" if priority == "P3" else priority
    return {
        **entity,
        "priority": priority,
        "issues": list(dict.fromkeys(issues)),
        "action": "优先复盘素材前3秒、卖点与承接页" if issues else "继续观察素材趋势",
        "content_limit": "未提供视频画面、字幕或口播内容，本工具只判断数据表现，不推断创意内容质量。",
    }


def analyze(records: list[dict[str, Any]], business: dict[str, Any], *, start_date: str, end_date: str, import_meta: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    if not records:
        raise ValueError("数据库中没有可分析的数据")
    end_date = end_date or max(str(x["date"]) for x in records)
    start_date = start_date or end_date
    if _date(start_date) > _date(end_date):
        raise ValueError("开始日期不能晚于结束日期")
    selected = [x for x in records if start_date <= str(x["date"]) <= end_date]
    if not selected:
        raise ValueError(f"日期范围 {start_date} 至 {end_date} 没有数据")
    account_in_range = [x for x in selected if x["level"] == "account"]
    campaign_in_range = [x for x in selected if x["level"] == "campaign"]
    selection_rows = account_in_range or campaign_in_range
    selection_scope = "account" if account_in_range else "campaign_aggregate"
    period_metrics = enrich(aggregate(selection_rows))
    expected_dates = _date_list(start_date, end_date)
    daily_rows = []
    for day in expected_dates:
        day_account = [x for x in records if x["level"] == "account" and str(x["date"]) == day]
        day_source = day_account or [x for x in records if x["level"] == "campaign" and str(x["date"]) == day]
        if day_source:
            metrics = enrich(aggregate(day_source))
            daily_rows.append({"date": day, "has_data": True, **metrics})
        else:
            daily_rows.append({"date": day, "has_data": False, **{field: None for field in METRIC_FIELDS}, "missing_fields": list(METRIC_FIELDS)})
    missing_dates = [x["date"] for x in daily_rows if not x["has_data"]]
    incomplete_dates = [x["date"] for x in daily_rows if x["has_data"] and any(f in CRITICAL_FIELDS for f in x.get("missing_fields", []))]
    campaigns = []
    for entity_id, rows in sorted(_entity_rows(records, "campaign").items()):
        entity = analyze_entity("campaign", entity_id, rows, end_date, business)
        campaigns.append(entity)
    products = []
    for entity_id, rows in sorted(_entity_rows(records, "product").items()):
        entity = analyze_entity("product", entity_id, rows, end_date, business)
        products.append(_product_analysis(entity))
    videos = []
    for entity_id, rows in sorted(_entity_rows(records, "video").items()):
        entity = analyze_entity("video", entity_id, rows, end_date, business)
        videos.append(_video_analysis(entity))
    account_rows = [x for x in records if x["level"] == "account"]
    account_windows = {str(days): window(account_rows, end_date, days) for days in WINDOWS} if account_rows else {str(days): window([x for x in records if x["level"] in ("account", "campaign") and start_date <= str(x["date"]) <= end_date], end_date, days) for days in WINDOWS}
    anomalies: list[dict[str, Any]] = []
    for record in selected:
        scope = str(record["level"])
        object_id = str(record["entity_id"])
        date_value = str(record["date"])
        if any((record.get(field) is not None and record[field] < 0) for field in ("spend", "gmv", "orders", "impressions", "clicks")):
            anomalies.append(_quality_issue("P1", scope, object_id, "NEGATIVE_METRIC", f"{date_value} 存在负值指标，请检查原始报表"))
        if record.get("spend") == 0 and record.get("gmv") is not None and record["gmv"] > 0:
            anomalies.append(_quality_issue("P2", scope, object_id, "ZERO_SPEND_POSITIVE_GMV", f"{date_value} 花费为0但GMV大于0，可能为自然流量或归因异常"))
        if record.get("spend") is not None and record["spend"] >= 10 and record.get("orders") == 0:
            anomalies.append(_quality_issue("P1", scope, object_id, "SPEND_NO_ORDERS", f"{date_value} 花费{record['spend']:.2f}但成交0单"))
        if record.get("clicks") is not None and record.get("impressions") is not None and record["clicks"] > record["impressions"]:
            anomalies.append(_quality_issue("P1", scope, object_id, "CLICKS_GT_IMPRESSIONS", f"{date_value} 点击数大于曝光数，请核对口径"))
        if record.get("orders") is not None and record.get("clicks") is not None and record["clicks"] == 0 and record["orders"] > 0:
            anomalies.append(_quality_issue("P2", scope, object_id, "ORDERS_WITHOUT_CLICKS", f"{date_value} 有订单但点击为0，可能为归因差异"))
        roi = _div(record.get("gmv"), record.get("spend"))
        if roi is not None and roi > 100:
            anomalies.append(_quality_issue("P2", scope, object_id, "EXTREME_ROI", f"{date_value} ROI {roi:.2f} 异常偏高，请确认金额单位"))
    previous_end = (_date(start_date) - timedelta(days=1)).isoformat()
    previous_start = (_date(previous_end) - timedelta(days=(_date(end_date) - _date(start_date)).days)).isoformat()
    previous_rows = [x for x in records if previous_start <= str(x["date"]) <= previous_end and x["level"] in ("account", "campaign")]
    previous_metrics = enrich(aggregate(previous_rows)) if previous_rows else None
    period_change = {}
    for field in ("spend", "gmv", "orders", "actual_roi"):
        current = period_metrics.get(field)
        previous = previous_metrics.get(field) if previous_metrics else None
        period_change[field] = _round(_div(current - previous, previous)) if current is not None and previous not in (None, 0) else None
    top_issues = []
    spend_no_orders: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for issue in anomalies:
        if issue["severity"] != "P1":
            continue
        if issue["code"] == "SPEND_NO_ORDERS":
            spend_no_orders[(issue["scope"], issue["object_id"])].append(issue)
        else:
            message = f"{issue['scope']} {issue['object_id']}：{issue['message']}"
            if message not in top_issues:
                top_issues.append(message)
    for (scope, object_id), rows in sorted(spend_no_orders.items(), key=lambda item: len(item[1]), reverse=True):
        total = 0.0
        dates = []
        for row in rows:
            message = str(row.get("message") or "")
            dates.append(message[:10])
            try:
                total += float(message.split("花费", 1)[1].split("但", 1)[0])
            except (IndexError, ValueError):
                pass
        if dates:
            top_issues.append(f"{scope} {object_id}：{len(rows)}次花费达到异常阈值但成交0单，合计约{total:.2f}元（{min(dates)} 至 {max(dates)}）")
    for entity in campaigns:
        for issue in entity.get("issues", []):
            message = f"{entity['entity_name']}：{issue}"
            if message not in top_issues:
                top_issues.append(message)
    if missing_dates:
        top_issues.append(f"分析区间有 {len(missing_dates)} 天无数据：{', '.join(missing_dates[:5])}{'…' if len(missing_dates) > 5 else ''}")
    if account_in_range and campaign_in_range:
        account_spend = aggregate(account_in_range).get("spend")
        campaign_spend = aggregate(campaign_in_range).get("spend")
        if account_spend is not None and campaign_spend is not None and abs(account_spend - campaign_spend) > 0.01:
            top_issues.append(f"账户花费与计划花费合计存在差异：{account_spend - campaign_spend:.2f}")
    result = {
        "meta": {
            "tool": "qianchuan-magnetic-gold-analyst",
            "version": "0.1.0",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "start_date": start_date,
            "end_date": end_date,
            "records_in_scope": len(selected),
            "selection_scope": selection_scope,
            "business_inputs_loaded": bool(business.get("loaded")),
            "imports": import_meta or [],
        },
        "summary": {
            "metrics": period_metrics,
            "windows": {str(days): window(selection_rows, end_date, days) for days in WINDOWS},
            "previous_period": previous_metrics,
            "period_change": period_change,
            "daily_trend": daily_rows,
            "missing_dates": missing_dates,
            "incomplete_dates": incomplete_dates,
        },
        "account": {
            "windows": account_windows,
            "latest": window(account_rows, end_date, 1) if account_rows else None,
        },
        "campaigns": campaigns,
        "products": products,
        "videos": videos,
        "anomalies": anomalies,
        "data_quality": {
            "records_in_scope": len(selected),
            "start_date": start_date,
            "end_date": end_date,
            "expected_days": len(expected_dates),
            "available_days": len(expected_dates) - len(missing_dates),
            "missing_dates": missing_dates,
            "incomplete_dates": incomplete_dates,
            "levels_present": sorted({x["level"] for x in selected}),
            "level_counts": {level: sum(1 for x in selected if x["level"] == level) for level in ("account", "campaign", "product", "video")},
            "issue_count": len(anomalies),
        },
        "top_issues": list(dict.fromkeys(top_issues))[:20],
        "limitations": [
            "分析结果基于导入 CSV 的字段口径；不同平台、不同统计范围的数据不应直接相加。",
            "实际ROI与平台净ROI来自导入数据；业务净ROI需要商品成本、退款、退货、取消等业务输入。",
            "缺少库存、履约容量和业务成本时，不输出定量扩量建议。",
            "视频分析只基于数据表现，不包含画面、字幕、口播或创意内容审阅。",
            "本工具只读分析，不修改任何广告账户、预算、出价或计划状态。",
        ],
    }
    return result