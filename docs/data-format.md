# Data format

## Recommended long format

One row should represent one date, one level and one entity ID.

| Field | Required | Meaning |
|---|---|---|
| `date` | yes | Report date. `YYYY-MM-DD`, `YYYY/MM/DD` and `YYYYMMDD` are accepted. |
| `level` | recommended | `account`, `campaign`, `product` or `video`. |
| `entity_id` | recommended | Stable ID for the account, campaign, product or video. |
| `entity_name` | recommended | Human-readable name. |
| `product_id` | optional | Product associated with a campaign row, used to match business inputs. |
| `spend` | yes | Advertising spend. |
| `gmv` | yes | Gross merchandise value or platform-reported conversion value. |
| `orders` | yes | Conversion or order count. |
| `net_gmv` | optional | Platform net GMV, after the platform's net-account definition. |
| `net_orders` | optional | Platform net orders. |
| `impressions` | optional | Impressions. |
| `clicks` | optional | Clicks. |
| `cart_adds` | optional | Product visits, cart adds or the platform's closest equivalent. |
| `card_clicks` | optional | Product-card clicks / small-cart clicks. |
| `target_roi` | optional | Current campaign target ROI. |
| `budget` | optional | Current daily budget. |

Missing values must be left blank. Do not enter `0` unless the source truly
reports zero.

Example:

```csv
date,level,entity_id,entity_name,product_id,spend,gmv,orders,net_gmv,net_orders,impressions,clicks,cart_adds,card_clicks,target_roi,budget
2026-11-01,campaign,campaign_alpha,Campaign Alpha,sku_001,320,1232,30,1145.76,28.2,18000,430,110,68,3.2,420
2026-11-01,account,demo_account,Demo Account,,320,1232,30,1145.76,28.2,18000,430,110,68,,
```

## Supported aliases

The importer automatically recognizes common aliases. Examples:

- Date: `日期`, `统计日期`, `report_date`, `day`
- Spend: `花费(元)`, `消耗`, `cost`
- GMV: `成交金额(元)`, `销售额`, `revenue`
- Orders: `成交订单数`, `订单数`, `conversions`
- Net GMV: `净成交金额`, `全站净成交金额`, `netgmv`
- Impressions: `曝光次数`, `展示次数`, `imp`
- Clicks: `点击次数`, `点击量`, `clicks`
- Cart adds: `商品访问数`, `加购`, `cart`
- Card clicks: `商品卡点击`, `小黄车点击`, `card`
- Target ROI: `目标ROI`, `当前目标ROI`, `roi_target`
- Budget: `日预算`, `当前预算`, `daily_budget`

Matching ignores spaces and is case-insensitive. Chinese full-width parentheses
are normalized.

## Explicit mapping

Use a JSON object where keys are canonical fields and values are the exact CSV
headers:

```json
{
  "date": "日期",
  "level": "层级",
  "entity_id": "计划ID",
  "entity_name": "计划名称",
  "spend": "花费(元)",
  "gmv": "成交金额(元)",
  "orders": "成交订单数",
  "impressions": "曝光次数",
  "clicks": "点击次数",
  "target_roi": "目标ROI",
  "budget": "日预算"
}
```

Pass it with:

```bash
qianchuan-magnetic-gold-analyst analyze --input my-report.csv --mapping mapping.json
```

If `level` is absent, pass `--level account`, `--level campaign`,
`--level product` or `--level video`.

## Duplicate rows

Rows with the same `date + level + entity_id` are merged:

- additive metrics such as spend, GMV, orders and impressions are summed;
- if one duplicate row has a missing metric while another has a value, the merged
  metric is kept as missing and a warning is emitted;
- target ROI and budget use the latest non-null value;
- duplicate keys are counted in the import metadata.

Prefer exporting one row per entity and date. Use duplicate rows only when they
represent genuine partitions that should be summed.

## Business inputs

Business inputs are optional but required for break-even ROI and business net
ROI.

| Field | Meaning |
|---|---|
| `product_id` | Must match a product-level entity ID or a campaign `product_id`. |
| `product_name` | Optional display name. |
| `unit_price` | Unit selling price. |
| `cogs` | Cost of goods sold per unit. |
| `fulfillment_cost` | Fulfillment / shipping cost per unit. |
| `payment_fee_rate` | Payment or platform fee as a rate, e.g. `2%` or `0.02`. |
| `other_variable_cost` | Other variable cost per unit. |
| `refund_rate` | Refund rate. |
| `return_rate` | Return rate. |
| `cancel_rate` | Cancellation rate. |
| `contribution_margin_rate` | Optional explicit contribution margin. If present, it takes priority. |
| `break_even_roi` | Optional explicit break-even ROI. If present, it takes priority. |
| `stock_available` | Available stock. |
| `min_daily_budget` | Minimum practical daily budget. |
| `max_daily_budget` | Maximum practical daily budget. |
| `capacity_orders_per_day` | Fulfillment or order capacity. |
| `sku_status` | Free-text SKU status. |
| `notes` | Free-text note. |

Rates may be written as `5%` or `0.05`. A value greater than `1` and less than
or equal to `100` is interpreted as a percentage.

If refund, return or cancellation rates are missing, the tool does not estimate
business net ROI and keeps the corresponding recommendation qualitative.

## Data quality rules

The tool emits P1/P2/P3 observations for:

- negative spend, GMV, orders, impressions or clicks;
- clicks greater than impressions;
- orders greater than clicks;
- spend at or above a small threshold with zero orders;
- zero spend with positive GMV;
- extreme ROI values;
- missing dates and missing critical fields.

These are review prompts, not automatic optimization commands.