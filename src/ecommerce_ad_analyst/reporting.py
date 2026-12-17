from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def _fmt(value: Any, digits: int = 2) -> str:
    if value is None:
        return "缺失"
    if isinstance(value, bool):
        return "是" if value else "否"
    if isinstance(value, (int, float)):
        if abs(float(value)) >= 1000:
            return f"{float(value):,.{digits}f}"
        return f"{float(value):.{digits}f}"
    return html.escape(str(value))


def _pct(value: Any) -> str:
    if value is None:
        return "缺失"
    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "缺失"


def _money(value: Any) -> str:
    if value is None:
        return "缺失"
    try:
        return f"¥{float(value):,.2f}"
    except (TypeError, ValueError):
        return "缺失"


def _md(value: Any) -> str:
    return str(value if value is not None else "缺失").replace("|", "\\|").replace("\n", " ")


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(_md(x) for x in row) + " |")
    return "\n".join(lines)


def _campaign_rows(result: dict[str, Any]) -> list[list[Any]]:
    rows = []
    for item in result.get("campaigns", []):
        metrics = item.get("metrics", {})
        rows.append([
            item.get("entity_name") or item.get("entity_id"),
            metrics.get("spend"), metrics.get("gmv"), metrics.get("orders"),
            metrics.get("actual_roi"), metrics.get("platform_net_roi"),
            item.get("current_target_roi"), item.get("budget_usage"),
            (item.get("roi_recommendation") or {}).get("action"),
            (item.get("budget_recommendation") or {}).get("action"),
            "；".join(item.get("issues") or []),
        ])
    return rows


def _product_rows(result: dict[str, Any]) -> list[list[Any]]:
    rows = []
    for item in result.get("products", []):
        metrics = item.get("metrics", {})
        rows.append([
            item.get("entity_name") or item.get("entity_id"),
            metrics.get("spend"), metrics.get("gmv"), metrics.get("orders"),
            metrics.get("actual_roi"), metrics.get("platform_net_roi"),
            (item.get("business") or {}).get("break_even_roi"), item.get("priority"),
            "；".join(item.get("issues") or []), item.get("action"),
        ])
    return rows


def _video_rows(result: dict[str, Any]) -> list[list[Any]]:
    rows = []
    for item in result.get("videos", []):
        metrics = item.get("metrics", {})
        rows.append([
            item.get("entity_name") or item.get("entity_id"),
            metrics.get("spend"), metrics.get("impressions"), metrics.get("clicks"),
            metrics.get("ctr"), metrics.get("actual_roi"), metrics.get("platform_net_roi"),
            metrics.get("orders"), item.get("priority"), "；".join(item.get("issues") or []),
            item.get("action"),
        ])
    return rows


def _anomaly_rows(result: dict[str, Any]) -> list[list[Any]]:
    return [
        [x.get("severity"), x.get("scope"), x.get("object_id"), x.get("code"), x.get("message")]
        for x in result.get("anomalies", [])
    ]


def _window_rows(result: dict[str, Any]) -> list[list[Any]]:
    rows = []
    for item in result.get("campaigns", []):
        windows = item.get("windows", {})
        for days in ("1", "3", "7", "14", "30"):
            window = windows.get(days, {})
            rows.append([
                item.get("entity_name") or item.get("entity_id"), days,
                window.get("days_available"), window.get("spend"), window.get("gmv"),
                window.get("orders"), window.get("actual_roi"), window.get("platform_net_roi"),
                "完整" if window.get("complete") else "不完整",
            ])
    return rows


def render_markdown(result: dict[str, Any]) -> str:
    meta = result.get("meta", {})
    summary = result.get("summary", {})
    metrics = summary.get("metrics", {})
    lines = [
        "# Ecommerce Ad Analyst 分析报告",
        "",
        f"- 数据区间：{meta.get('start_date')} 至 {meta.get('end_date')}",
        f"- 生成时间：{meta.get('generated_at')}",
        f"- 数据范围：{meta.get('selection_scope')}",
        f"- 记录数：{meta.get('records_in_scope')}",
        f"- 业务成本数据：{'已加载' if meta.get('business_inputs_loaded') else '未加载'}",
        "",
        "## 核心指标",
        "",
        _table(
            ["花费", "GMV", "订单", "实际ROI", "平台净ROI", "CTR", "CPA", "客单价"],
            [[
                _money(metrics.get("spend")), _money(metrics.get("gmv")), _fmt(metrics.get("orders"), 0),
                _fmt(metrics.get("actual_roi"), 2), _fmt(metrics.get("platform_net_roi"), 2),
                _pct(metrics.get("ctr")), _money(metrics.get("cpa")), _money(metrics.get("aov")),
            ]],
        ),
        "",
        "## 最需要关注的问题",
        "",
    ]
    issues = result.get("top_issues") or ["暂无"]
    lines.extend([f"- {item}" for item in issues])
    lines.extend([
        "",
        "## 广告计划表现",
        "",
        _table(
            ["计划", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "目标ROI", "预算使用率", "ROI动作", "预算动作", "问题"],
            _campaign_rows(result),
        ),
        "",
        "## 商品表现",
        "",
        _table(
            ["商品", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "保本ROI", "优先级", "问题", "动作"],
            _product_rows(result),
        ),
        "",
        "## 视频素材表现",
        "",
        _table(
            ["素材", "花费", "曝光", "点击", "CTR", "实际ROI", "平台净ROI", "订单", "优先级", "问题", "动作"],
            _video_rows(result),
        ),
        "",
        "## 历史窗口",
        "",
        _table(
            ["计划", "窗口天数", "有数据天数", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "状态"],
            _window_rows(result),
        ),
        "",
        "## 异常与数据质量",
        "",
        _table(["级别", "范围", "对象", "代码", "说明"], _anomaly_rows(result)),
        "",
        "## 每日趋势",
        "",
        _table(
            ["日期", "花费", "GMV", "订单", "实际ROI", "平台净ROI"],
            [[x.get("date"), _money(x.get("spend")), _money(x.get("gmv")), _fmt(x.get("orders"), 0), _fmt(x.get("actual_roi")), _fmt(x.get("platform_net_roi"))] for x in summary.get("daily_trend", [])],
        ),
        "",
        "## 限制",
        "",
    ])
    lines.extend([f"- {item}" for item in result.get("limitations", [])])
    lines.extend(["", "本报告为本地只读分析结果，不自动修改广告账户。"])
    return "\n".join(lines) + "\n"


def _svg_chart(data: list[dict[str, Any]], width: int = 980, height: int = 280) -> str:
    if not data:
        return '<div class="empty">没有可绘制的趋势数据。</div>'
    points = data[-30:]
    left, right, top, bottom = 56, 18, 20, 42
    plot_w = width - left - right
    plot_h = height - top - bottom
    max_money = max([float(x.get("spend") or 0) for x in points] + [float(x.get("gmv") or 0) for x in points] + [1.0])
    max_roi = max([float(x.get("actual_roi") or 0) for x in points] + [1.0])
    step = plot_w / max(1, len(points) - 1)
    def x(i: int) -> float:
        return left + (step * i if len(points) > 1 else plot_w / 2)
    def y_money(value: float) -> float:
        return top + plot_h - (value / max_money * plot_h)
    def y_roi(value: float) -> float:
        return top + plot_h - (value / max_roi * plot_h * 0.55)
    spend_points = [(x(i), y_money(float(item.get("spend") or 0))) for i, item in enumerate(points)]
    gmv_points = [(x(i), y_money(float(item.get("gmv") or 0))) for i, item in enumerate(points)]
    roi_points = [(x(i), y_roi(float(item.get("actual_roi") or 0))) for i, item in enumerate(points)]
    def polyline(values: list[tuple[float, float]], color: str, label: str) -> str:
        pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in values)
        return f'<polyline fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" points="{pts}" aria-label="{label}"/>'
    grid = []
    for i in range(5):
        gy = top + plot_h * i / 4
        grid.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{width-right}" y2="{gy:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
    labels = []
    for i, item in enumerate(points):
        if i in (0, len(points) - 1) or i % max(1, len(points) // 7) == 0:
            labels.append(f'<text x="{x(i):.1f}" y="{height-14}" text-anchor="middle" font-size="11" fill="#64748b">{html.escape(str(item.get("date"))[5:])}</text>')
    dots = "".join(
        f'<circle cx="{x(i):.1f}" cy="{y_roi(float(item.get("actual_roi") or 0)):.1f}" r="3" fill="#f59e0b"><title>{html.escape(str(item.get("date")))} ROI {float(item.get("actual_roi") or 0):.2f}</title></circle>'
        for i, item in enumerate(points)
    )
    return f'''<svg viewBox="0 0 {width} {height}" role="img" aria-label="每日花费、GMV与ROI趋势">
{''.join(grid)}
{polyline(spend_points, '#2563eb', '花费')}
{polyline(gmv_points, '#059669', 'GMV')}
<polyline fill="none" stroke="#f59e0b" stroke-width="2" stroke-dasharray="5 5" points="{' '.join(f'{px:.1f},{py:.1f}' for px, py in roi_points)}"/>
{dots}
{''.join(labels)}
<text x="{left}" y="14" font-size="11" fill="#2563eb">花费</text>
<text x="{left+60}" y="14" font-size="11" fill="#059669">GMV</text>
<text x="{left+120}" y="14" font-size="11" fill="#f59e0b">实际ROI（虚线）</text>
</svg>'''


def render_html(result: dict[str, Any]) -> str:
    meta = result.get("meta", {})
    summary = result.get("summary", {})
    metrics = summary.get("metrics", {})
    cards = [
        ("花费", _money(metrics.get("spend"))),
        ("GMV", _money(metrics.get("gmv"))),
        ("订单", _fmt(metrics.get("orders"), 0)),
        ("实际 ROI", _fmt(metrics.get("actual_roi"), 2)),
        ("平台净 ROI", _fmt(metrics.get("platform_net_roi"), 2)),
        ("CPA", _money(metrics.get("cpa"))),
    ]
    card_html = "".join(f'<div class="card"><div class="label">{html.escape(k)}</div><div class="value">{v}</div></div>' for k, v in cards)
    issue_html = "".join(f"<li>{html.escape(str(x))}</li>" for x in (result.get("top_issues") or ["暂无"]))
    campaign_html = _html_table(
        ["计划", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "目标ROI", "预算使用率", "ROI动作", "预算动作", "问题"],
        _campaign_rows(result),
    )
    product_html = _html_table(
        ["商品", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "保本ROI", "优先级", "问题", "动作"],
        _product_rows(result),
    )
    video_html = _html_table(
        ["素材", "花费", "曝光", "点击", "CTR", "实际ROI", "平台净ROI", "订单", "优先级", "问题", "动作"],
        _video_rows(result),
    )
    anomaly_html = _html_table(["级别", "范围", "对象", "代码", "说明"], _anomaly_rows(result))
    window_html = _html_table(
        ["计划", "窗口天数", "有数据天数", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "状态"],
        _window_rows(result),
    )
    trend = summary.get("daily_trend", [])
    trend_html = _html_table(
        ["日期", "花费", "GMV", "订单", "实际ROI", "平台净ROI"],
        [[x.get("date"), _money(x.get("spend")), _money(x.get("gmv")), _fmt(x.get("orders"), 0), _fmt(x.get("actual_roi")), _fmt(x.get("platform_net_roi"))] for x in trend],
    )
    limitation_html = "".join(f"<li>{html.escape(str(x))}</li>" for x in result.get("limitations", []))
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ecommerce Ad Analyst 分析报告</title>
<style>
:root{{--bg:#f5f7fb;--card:#fff;--text:#172033;--muted:#64748b;--line:#e2e8f0;--blue:#2563eb;--green:#059669;--amber:#f59e0b}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",Arial,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:38px 22px 70px}}h1{{margin:0 0 8px;font-size:32px}}h2{{margin:34px 0 14px;font-size:22px}}h3{{margin:24px 0 10px;font-size:17px}}
.sub{{color:var(--muted);line-height:1.8}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;box-shadow:0 8px 22px rgba(15,23,42,.04)}}.label{{color:var(--muted);font-size:13px;margin-bottom:7px}}.value{{font-size:24px;font-weight:750;word-break:break-word}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;margin:16px 0;box-shadow:0 8px 22px rgba(15,23,42,.04)}}.panel h2{{margin-top:0}}
.wrap{{overflow:auto}}.table{{width:100%;border-collapse:collapse;background:var(--card);font-size:13px}}.table th,.table td{{padding:10px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}.table th{{background:#eff6ff;font-weight:650;white-space:nowrap}}.table tr:hover td{{background:#f8fafc}}
.tag{{display:inline-block;padding:2px 8px;border-radius:999px;background:#e0f2fe;color:#075985;font-size:12px}}.note{{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:12px;color:#475569;line-height:1.7}}.empty{{padding:18px;background:#f8fafc;border:1px dashed #cbd5e1;color:#64748b;border-radius:10px}}
ul{{line-height:1.85}}footer{{margin-top:34px;color:var(--muted);font-size:13px;line-height:1.7}}code{{background:#f1f5f9;padding:2px 5px;border-radius:4px}}
@media(max-width:640px){{main{{padding:22px 12px 50px}}h1{{font-size:26px}}h2{{font-size:20px}}.value{{font-size:20px}}}}
</style>
</head>
<body><main>
<h1>Ecommerce Ad Analyst 分析报告</h1>
<div class="sub">数据区间：{html.escape(str(meta.get('start_date')))} 至 {html.escape(str(meta.get('end_date')))} · 生成时间：{html.escape(str(meta.get('generated_at')))} · 范围：{html.escape(str(meta.get('selection_scope')))} · 记录数：{meta.get('records_in_scope')}</div>
<div class="cards">{card_html}</div>
<div class="note">口径说明：实际ROI = GMV / 花费；平台净ROI = 净GMV / 花费。业务净ROI与保本ROI需要单独导入商品成本、退款、退货、取消等数据。缺失值显示为“缺失”，不按 0 计算。</div>
<section class="panel"><h2>最需要关注的问题</h2><ul>{issue_html}</ul></section>
<section class="panel"><h2>趋势概览</h2><div class="wrap">{_svg_chart(trend)}</div><div class="note">图表中花费与GMV共用金额刻度；实际ROI使用虚线，并采用独立视觉刻度，请勿直接按高度与金额比较。缺失日期不按0计算。</div></section>
<section class="panel"><h2>广告计划表现</h2><div class="wrap">{campaign_html}</div></section>
<section class="panel"><h2>商品表现</h2><div class="wrap">{product_html}</div></section>
<section class="panel"><h2>视频素材表现</h2><div class="wrap">{video_html}</div><div class="note">工具未读取视频画面、字幕或口播内容，不对创意内容质量作结论。</div></section>
<section class="panel"><h2>历史窗口</h2><div class="wrap">{window_html}</div></section>
<section class="panel"><h2>异常与数据质量</h2><div class="wrap">{anomaly_html}</div></section>
<section class="panel"><h2>每日趋势</h2><div class="wrap">{trend_html}</div></section>
<section class="panel"><h2>限制</h2><ul>{limitation_html}</ul></section>
<footer>本报告由本地只读分析生成。所有预算、ROI、出价和计划状态调整必须由用户人工确认并执行。</footer>
</main></body></html>'''


def _html_table(headers: list[str], rows: list[list[Any]]) -> str:
    head = "".join(f"<th>{html.escape(str(x))}</th>" for x in headers)
    if not rows:
        return '<div class="empty">没有可展示的数据。</div>'
    body = []
    for row in rows:
        cells = "".join(f"<td>{html.escape(str(_display(x)))}</td>" for x in row)
        body.append(f"<tr>{cells}</tr>")
    return f'<table class="table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def _display(value: Any) -> str:
    if value is None:
        return "缺失"
    if isinstance(value, bool):
        return "是" if value else "否"
    if isinstance(value, float):
        return f"{value:,.4f}".rstrip("0").rstrip(".")
    if isinstance(value, list):
        return "；".join(str(x) for x in value) or "—"
    return str(value)


def _style_sheet(ws, freeze: str = "A2") -> None:
    header_fill = PatternFill("solid", fgColor="1F4E78")
    thin = Side(style="thin", color="D9E2F3")
    for cell in ws[1]:
        cell.font = Font(name="Microsoft YaHei", bold=True, color="FFFFFF", size=11)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = Border(bottom=thin)
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.lstrip().startswith(("=", "+", "-", "@")):
                cell.value = "'" + cell.value
            if cell.row > 1:
                cell.font = Font(name="Microsoft YaHei", size=10)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(bottom=thin)
    ws.freeze_panes = freeze
    for column in ws.columns:
        letter = get_column_letter(column[0].column)
        width = max(10, min(46, max(len(str(c.value or "")) for c in column) + 2))
        ws.column_dimensions[letter].width = width


def write_excel(result: dict[str, Any], path: Path) -> Path:
    wb = Workbook()
    wb.remove(wb.active)
    ws = wb.create_sheet("概览")
    meta = result.get("meta", {})
    summary = result.get("summary", {})
    metrics = summary.get("metrics", {})
    ws.append(["项目", "值"])
    for key, value in [
        ("数据区间", f"{meta.get('start_date')} 至 {meta.get('end_date')}"),
        ("生成时间", meta.get("generated_at")),
        ("数据范围", meta.get("selection_scope")),
        ("记录数", meta.get("records_in_scope")),
        ("花费", metrics.get("spend")),
        ("GMV", metrics.get("gmv")),
        ("订单", metrics.get("orders")),
        ("实际ROI", metrics.get("actual_roi")),
        ("平台净ROI", metrics.get("platform_net_roi")),
        ("CTR", metrics.get("ctr")),
        ("CPA", metrics.get("cpa")),
        ("客单价", metrics.get("aov")),
        ("业务数据", "已加载" if meta.get("business_inputs_loaded") else "未加载"),
    ]:
        ws.append([key, value])
    _style_sheet(ws)

    ws = wb.create_sheet("每日趋势")
    ws.append(["日期", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "CTR", "CPA"])
    for item in summary.get("daily_trend", []):
        ws.append([item.get("date"), item.get("spend"), item.get("gmv"), item.get("orders"), item.get("actual_roi"), item.get("platform_net_roi"), item.get("ctr"), item.get("cpa")])
    _style_sheet(ws)

    ws = wb.create_sheet("广告计划")
    ws.append(["计划ID", "计划名称", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "目标ROI", "预算", "预算使用率", "业务净ROI", "保本ROI", "置信度", "问题", "ROI动作", "预算动作"])
    for item in result.get("campaigns", []):
        m = item.get("metrics", {})
        b = item.get("business", {})
        ws.append([
            item.get("entity_id"), item.get("entity_name"), m.get("spend"), m.get("gmv"), m.get("orders"),
            m.get("actual_roi"), m.get("platform_net_roi"), item.get("current_target_roi"), item.get("current_budget"),
            item.get("budget_usage"), b.get("business_net_roi"), b.get("break_even_roi"), item.get("confidence"),
            "；".join(item.get("issues") or []), (item.get("roi_recommendation") or {}).get("action"),
            (item.get("budget_recommendation") or {}).get("action"),
        ])
    _style_sheet(ws)

    ws = wb.create_sheet("商品表现")
    ws.append(["商品ID", "商品名称", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "保本ROI", "优先级", "问题", "动作"])
    for item in result.get("products", []):
        m = item.get("metrics", {})
        b = item.get("business", {})
        ws.append([item.get("entity_id"), item.get("entity_name"), m.get("spend"), m.get("gmv"), m.get("orders"), m.get("actual_roi"), m.get("platform_net_roi"), b.get("break_even_roi"), item.get("priority"), "；".join(item.get("issues") or []), item.get("action")])
    _style_sheet(ws)

    ws = wb.create_sheet("视频素材")
    ws.append(["素材ID", "素材名称", "花费", "曝光", "点击", "CTR", "实际ROI", "平台净ROI", "订单", "优先级", "问题", "动作"])
    for item in result.get("videos", []):
        m = item.get("metrics", {})
        ws.append([item.get("entity_id"), item.get("entity_name"), m.get("spend"), m.get("impressions"), m.get("clicks"), m.get("ctr"), m.get("actual_roi"), m.get("platform_net_roi"), m.get("orders"), item.get("priority"), "；".join(item.get("issues") or []), item.get("action")])
    _style_sheet(ws)

    ws = wb.create_sheet("历史窗口")
    ws.append(["计划", "窗口天数", "有数据天数", "花费", "GMV", "订单", "实际ROI", "平台净ROI", "状态"])
    for row in _window_rows(result):
        ws.append(row)
    _style_sheet(ws)

    ws = wb.create_sheet("异常记录")
    ws.append(["级别", "范围", "对象", "代码", "说明"])
    for item in result.get("anomalies", []):
        ws.append([item.get("severity"), item.get("scope"), item.get("object_id"), item.get("code"), item.get("message")])
    _style_sheet(ws)

    ws = wb.create_sheet("数据质量")
    quality = result.get("data_quality", {})
    ws.append(["项目", "值"])
    for key, value in quality.items():
        ws.append([key, json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value])
    _style_sheet(ws)

    ws = wb.create_sheet("字段说明")
    ws.append(["字段", "说明"])
    for row in [
        ("spend", "广告花费"),
        ("gmv", "成交金额"),
        ("orders", "成交订单数"),
        ("net_gmv", "平台净成交金额，可选"),
        ("net_orders", "平台净成交订单数，可选"),
        ("impressions", "曝光次数，可选"),
        ("clicks", "点击次数，可选"),
        ("cart_adds", "商品访问/加购，可选"),
        ("card_clicks", "商品卡点击/小黄车点击，可选"),
        ("target_roi", "当前目标 ROI，可选"),
        ("budget", "当前日预算，可选"),
    ]:
        ws.append(list(row))
    _style_sheet(ws)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    wb.close()
    return path


def write_reports(result: dict[str, Any], output_dir: Path, stem: str) -> dict[str, str]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{stem}.json"
    markdown_path = output_dir / f"{stem}.md"
    html_path = output_dir / f"{stem}.html"
    excel_path = output_dir / f"{stem}.xlsx"
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    markdown_path.write_text(render_markdown(result), encoding="utf-8")
    html_path.write_text(render_html(result), encoding="utf-8")
    write_excel(result, excel_path)
    return {"json": str(json_path), "markdown": str(markdown_path), "html": str(html_path), "xlsx": str(excel_path)}