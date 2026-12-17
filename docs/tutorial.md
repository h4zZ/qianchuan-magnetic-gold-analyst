# Tutorial: from CSV to report

This tutorial is written for operators who may not have used Python before.

## 1. Install Python

You need Python 3.10 or newer.

1. Open [python.org/downloads](https://www.python.org/downloads/).
2. Download the installer for your operating system.
3. On Windows, check **Add python.exe to PATH** during installation.
4. Open PowerShell or Terminal.

Verify:

```powershell
python --version
```

The output should be `3.10`, `3.11`, `3.12`, or a higher stable version.

## 2. Download or copy the project

Place the project in a folder you control, for example:

- Windows: `D:\Tools\qianchuan-magnetic-gold-analyst`
- macOS/Linux: `/Users/your-name/Tools/qianchuan-magnetic-gold-analyst`

Do not put real advertising exports inside a public code directory. Keep them in a
private folder such as `data/`.

## 3. Create and activate a virtual environment

Windows PowerShell:

```powershell
cd "D:\Tools\qianchuan-magnetic-gold-analyst"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell says script execution is disabled, run this in the current window
only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
cd /Users/your-name/Tools/qianchuan-magnetic-gold-analyst
python3 -m venv .venv
source .venv/bin/activate
```

When activated, the prompt usually starts with `.venv`.

## 4. Install

```powershell
python -m pip install --upgrade pip
python -m pip install -e .
```

Check:

```powershell
qianchuan-magnetic-gold-analyst --help
```

If the command is unavailable, use:

```powershell
python -m ecommerce_ad_analyst --help
```

## 5. Try the fictional sample

Windows PowerShell:

```powershell
qianchuan-magnetic-gold-analyst analyze `
  --input examples/sample-data/ads_daily.csv `
  --business-inputs examples/sample-data/business_inputs.csv `
  --db data/analyst.sqlite3 `
  --output-dir reports `
  --start-date 2026-11-01 `
  --end-date 2026-11-14
```

macOS / Linux:

```bash
qianchuan-magnetic-gold-analyst analyze \
  --input examples/sample-data/ads_daily.csv \
  --business-inputs examples/sample-data/business_inputs.csv \
  --db data/analyst.sqlite3 \
  --output-dir reports \
  --start-date 2026-11-01 \
  --end-date 2026-11-14
```

Four files appear in `reports/`:

- `.html`: open this in a browser for the main review.
- `.xlsx`: open this in Excel or WPS for detailed review.
- `.md`: paste into a daily report or private note.
- `.json`: use for scripts or backups.

## 6. Understand what to check first

Open the HTML report and start from these sections:

1. Core metrics: spend, GMV, orders, actual ROI and platform net ROI.
2. Top issues: missing dates, spend without orders and impossible ratios.
3. Trend overview: whether spend, GMV and ROI look continuous.
4. Campaign table: compare actual ROI with target ROI and check budget usage.
5. Product table: compare ROI with break-even ROI.
6. Video table: check CTR, fatigue and spend without orders.
7. Anomaly table: investigate P1 items before making decisions.

The tool does not apply changes to an advertising account. You must check data and
make changes manually.

## 7. Prepare your own CSV

Minimum columns:

```csv
date,level,entity_id,entity_name,spend,gmv,orders
```

Recommended additional columns:

```csv
net_gmv,net_orders,impressions,clicks,cart_adds,card_clicks,target_roi,budget
```

Put each date and each entity on its own row. Use `campaign` for ad plans,
`product` for SKUs and `video` for creatives. See
[data-format.md](data-format.md) for aliases.

Save as UTF-8, UTF-8 BOM, UTF-16, GB18030 or GBK. If your tool has an “Excel CSV”
option, UTF-8 BOM or GB18030 usually works better for Chinese headers.

## 8. Analyze your own CSV

Windows PowerShell:

```powershell
qianchuan-magnetic-gold-analyst analyze `
  --input "C:\my-data\ads-export.csv" `
  --business-inputs "C:\my-data\products.csv" `
  --db data\analyst.sqlite3 `
  --output-dir reports
```

If the CSV has only one level, pass `--level`:

```powershell
qianchuan-magnetic-gold-analyst analyze --input account.csv --level account --db data/analyst.sqlite3 --output-dir reports
```

If the columns differ, create `mapping.json`:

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
  "clicks": "点击次数"
}
```

Run:

```powershell
qianchuan-magnetic-gold-analyst analyze --input my-report.csv --mapping mapping.json --db data/analyst.sqlite3 --output-dir reports
```

## 9. Build history over multiple days

Import each export into the same database:

```powershell
qianchuan-magnetic-gold-analyst import --input day-01.csv --db data/analyst.sqlite3
qianchuan-magnetic-gold-analyst import --input day-02.csv --db data/analyst.sqlite3
qianchuan-magnetic-gold-analyst analyze --no-import --db data/analyst.sqlite3 --output-dir reports
```

Rows are upserted by `date + level + entity_id`. Re-importing a corrected export
for the same key replaces the stored row.

## 10. Handle common problems

| Problem | Likely fix |
|---|---|
| `python` is not recognized | Reinstall Python and enable **Add python.exe to PATH**, or use the full Python path. |
| PowerShell blocks `Activate.ps1` | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the current window only. |
| `qianchuan-magnetic-gold-analyst` is not recognized | Use `python -m ecommerce_ad_analyst --help`. |
| CSV cannot decode | Re-export as UTF-8 BOM or GB18030. Do not save sensitive files to a public folder. |
| Missing date / spend / GMV / orders | Rename columns or create a JSON mapping. |
| Reports have “缺失” instead of 0 | The source data was missing. Do not manually replace missing with zero. |
| Report includes an extreme ROI | Check currency units, refund adjustments and duplicated rows. |
| Commands produce garbled Chinese | Use Windows Terminal or set `PYTHONIOENCODING=utf-8`. |

## 11. Keep private data private

The tool runs locally, but generated reports and SQLite files contain your business
data. Keep them private. Do not attach real exports, databases, logs or screenshots
containing account information to public issues.