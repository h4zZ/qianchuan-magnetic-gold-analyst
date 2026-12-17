from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "examples" / "sample-data"
OUT.mkdir(parents=True, exist_ok=True)

HEADERS = [
    "date", "level", "entity_id", "entity_name", "product_id",
    "spend", "gmv", "orders", "net_gmv", "net_orders",
    "impressions", "clicks", "cart_adds", "card_clicks", "target_roi", "budget",
]


def row(day: str, level: str, entity_id: str, name: str, product_id: str = "", spend=0.0, gmv=0.0,
        orders=0.0, impressions=0.0, clicks=0.0, cart=0.0, card=0.0, target=None, budget=None):
    return {
        "date": day, "level": level, "entity_id": entity_id, "entity_name": name,
        "product_id": product_id, "spend": round(spend, 2), "gmv": round(gmv, 2),
        "orders": int(orders), "net_gmv": round(gmv * 0.93, 2), "net_orders": round(orders * 0.94, 2),
        "impressions": int(impressions), "clicks": int(clicks), "cart_adds": int(cart),
        "card_clicks": int(card), "target_roi": target, "budget": budget,
    }


ads = []
start = date(2026, 11, 1)
for i in range(14):
    day = (start + timedelta(days=i)).isoformat()
    alpha_spend = 320 + i * 8
    alpha = row(day, "campaign", "campaign_alpha", "Campaign Alpha", "sku_001",
                alpha_spend, alpha_spend * 3.85, 30 + i, 18000, 430, 110, 68, 3.2, 420)
    beta_spend = 180 + i * 3
    beta_gmv = beta_spend * 1.02
    beta_orders = 4
    beta_imp = 16000
    beta_clicks = 130
    if i == 7:
        beta_spend = 520
        beta_gmv = 0
        beta_orders = 0
        beta_imp = 23000
        beta_clicks = 90
    beta = row(day, "campaign", "campaign_beta", "Campaign Beta", "sku_002",
               beta_spend, beta_gmv, beta_orders, beta_imp, beta_clicks, 75, 42, 2.8, 260)
    campaigns = [alpha, beta]
    if i >= 9:
        gamma_spend = 110 + (i - 9) * 10
        gamma = row(day, "campaign", "campaign_gamma", "Campaign Gamma", "sku_003",
                    gamma_spend, gamma_spend * 3.1, 10 + (i - 9) * 2, 7200, 155, 48, 30, 3.0, 180)
        campaigns.append(gamma)
    ads.extend(campaigns)
    total_spend = sum(float(x["spend"]) for x in campaigns)
    total_gmv = sum(float(x["gmv"]) for x in campaigns)
    total_orders = sum(float(x["orders"]) for x in campaigns)
    ads.append(row(day, "account", "demo_account", "Demo Account", "",
                   total_spend, total_gmv, total_orders,
                   sum(float(x["impressions"]) for x in campaigns),
                   sum(float(x["clicks"]) for x in campaigns),
                   sum(float(x["cart_adds"]) for x in campaigns),
                   sum(float(x["card_clicks"]) for x in campaigns)))
    for campaign in campaigns:
        ads.append(row(day, "product", campaign["product_id"], {
            "sku_001": "Product One", "sku_002": "Product Two", "sku_003": "Product Three"
        }[campaign["product_id"]], campaign["product_id"], campaign["spend"], campaign["gmv"],
                   campaign["orders"], campaign["impressions"], campaign["clicks"], campaign["cart_adds"], campaign["card_clicks"]))
    video_a_ctr = 0.020 - i * 0.0002
    ads.append(row(day, "video", "video_alpha", "Video Alpha", "sku_001",
                   120, 680, 14, 6000, 6000 * video_a_ctr, 140, 80))
    ads.append(row(day, "video", "video_beta", "Video Beta", "sku_002",
                   130, 80, 0, 9000, 54, 30, 18))
    gamma_ctr = 0.022 if i < 11 else 0.009
    ads.append(row(day, "video", "video_gamma", "Video Gamma", "sku_003",
                   70 if i < 9 else 90, 260, 8, 4200, 4200 * gamma_ctr, 45, 28))

with (OUT / "ads_daily.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=HEADERS)
    writer.writeheader()
    writer.writerows(ads)

business_headers = [
    "product_id", "product_name", "unit_price", "cogs", "fulfillment_cost",
    "payment_fee_rate", "other_variable_cost", "refund_rate", "return_rate", "cancel_rate",
    "stock_available", "min_daily_budget", "max_daily_budget", "capacity_orders_per_day", "sku_status", "notes",
]
business_rows = [
    {"product_id": "sku_001", "product_name": "Product One", "unit_price": 139, "cogs": 55,
     "fulfillment_cost": 12, "payment_fee_rate": "2%", "other_variable_cost": 3, "refund_rate": "5%",
     "return_rate": "2%", "cancel_rate": "1%", "stock_available": 500, "min_daily_budget": 200,
     "max_daily_budget": 600, "capacity_orders_per_day": 500, "sku_status": "active", "notes": "fictional sample"},
    {"product_id": "sku_002", "product_name": "Product Two", "unit_price": 89, "cogs": 60,
     "fulfillment_cost": 10, "payment_fee_rate": "2%", "other_variable_cost": 2, "refund_rate": "8%",
     "return_rate": "4%", "cancel_rate": "1%", "stock_available": 120, "min_daily_budget": 100,
     "max_daily_budget": 260, "capacity_orders_per_day": 200, "sku_status": "active", "notes": "fictional sample"},
    {"product_id": "sku_003", "product_name": "Product Three", "unit_price": 199, "cogs": 75,
     "fulfillment_cost": 15, "payment_fee_rate": "2%", "other_variable_cost": 4, "refund_rate": "6%",
     "return_rate": "2%", "cancel_rate": "1%", "stock_available": 280, "min_daily_budget": 80,
     "max_daily_budget": 220, "capacity_orders_per_day": 300, "sku_status": "active", "notes": "fictional sample"},
]
with (OUT / "business_inputs.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=business_headers)
    writer.writeheader()
    writer.writerows(business_rows)

print(f"ads={len(ads)} business={len(business_rows)} output={OUT}")