# 千川与磁力金牛广告分析工具 / Qianchuan & Magnetic Gold Ad Analyst

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational)](#%E5%AE%89%E8%A3%85)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**English:** A general-purpose e-commerce advertising analytics tool for Qianchuan and Magnetic Gold CSV exports. Import data, analyze ROI and campaign performance, diagnose issues, and generate JSON, Markdown, HTML and Excel reports.

**中文：** 千川与磁力金牛广告数据分析工具：支持导入平台导出的 CSV，清洗字段、计算 ROI 与订单指标，诊断广告计划、商品和视频表现，并生成 JSON、Markdown、HTML、Excel 报告。

> 公开版 `0.1.0`。支持导入千川、磁力金牛等平台导出的 CSV 数据进行本地分析。所有示例数据和示例报告均为虚构数据。工具只读分析，不登录广告平台，不调用平台 API，不读取 Cookie，也不会修改预算、出价或计划状态。许可证与来源说明见 [PROVENANCE.md](PROVENANCE.md)。

![示例报告预览](examples/sample-report/preview.png)

---

## 快速导航

- [中文说明](#中文说明)
- [English](#english)
- [安装教程](#安装教程)
- [快速开始](#快速开始)
- [数据格式](#支持的数据格式)
- [示例报告](#示例运行效果)
- [限制](#当前限制)
- [路线图](#后续开发计划)
- [贡献与安全](#贡献与安全)

---

## 中文说明

### 适用场景

| 场景 | 你会得到什么 |
|---|---|
| 日报整理 | 自动汇总花费、GMV、订单、ROI、CTR 和 CPA，生成 HTML/Markdown 日报。 |
| 广告计划复盘 | 按 7 天窗口看实际 ROI、目标 ROI、预算使用率、高花费零成交和低 CTR。 |
| 商品诊断 | 观察商品花费、成交、ROI、保本 ROI、商品访问和库存相关建议。 |
| 素材复盘 | 查看视频 CTR、素材疲劳、花费无订单和净 ROI 提示。 |
| 历史追踪 | 多次导入后生成 1/3/7/14/30 天窗口和趋势。 |
| 数据质量检查 | 识别负值、点击大于曝光、花费无订单、极端 ROI 等异常。 |

### 为什么需要这个工具

千川、磁力金牛等广告后台通常能导出 CSV，但运营仍需要反复手工合并数据、计算 ROI、筛选异常计划、核对商品表现并整理日报。Qianchuan & Magnetic Gold Ad Analyst 把重复步骤整理为一条本地命令：

```text
CSV → 清洗/标准化 → SQLite 历史 → 指标计算 → 计划/商品/素材诊断 → 异常识别 → JSON/Markdown/HTML/Excel
```

### 主要功能

- **通用 CSV 导入**：支持 UTF-8、UTF-8 BOM、UTF-16、GB18030/GBK 编码，以及逗号、制表符、分号分隔。千川、磁力金牛的字段适配通过字段别名和映射 JSON 实现。
- **字段自动识别**：支持常见中英文字段名，也可以使用 JSON 映射文件指定列名。
- **数据清洗**：日期规范化、货币符号和千分位处理、重复行聚合、缺失值保留。
- **核心指标**：花费、GMV、订单、净 GMV、净订单、实际 ROI、平台净 ROI、CTR、CVR、CPA、CPC、CPM、客单价。
- **历史窗口**：按 1、3、7、14、30 天计算趋势和完整性；缺失值不按 0 计算。
- **广告计划诊断**：目标 ROI、预算使用率、高花费零成交、低 CTR、业务净 ROI 与保本 ROI 对比。
- **商品表现**：商品花费、GMV、订单、ROI、保本 ROI、商品访问和库存相关建议。
- **视频素材表现**：CTR、素材疲劳、花费无订单、净 ROI 和内容分析限制提示。
- **异常识别**：负值、零花费正 GMV、点击大于曝光、无点击有订单、极端 ROI 等。
- **多种报告**：JSON 便于二次开发，Markdown 便于日报，HTML 便于分享，Excel 便于运营复核。
- **本地优先**：无需 API Key、Cookie 或平台登录；数据默认保存在本机。

> **平台能力说明**：本工具当前实现为通用 CSV 导入和分析框架。千川、磁力金牛的数据适配通过字段别名和映射 JSON 实现，不包含平台 API 自动采集、自动登录或后台接口调用。

### 适合谁使用

- 已能从广告后台导出 CSV 的电商运营人员。
- 希望本地保存数据、不把账号凭证交给第三方服务的个人或团队。
- 需要把日报、计划复盘、商品诊断和素材诊断放在一起的运营助手。

---

## 安装教程

### 第 0 步：准备 Python

需要 Python 3.10 或更高版本。

Windows 用户建议从 [python.org](https://www.python.org/downloads/) 安装，并在安装界面勾选 **Add python.exe to PATH**。

安装后打开 PowerShell 或终端检查：

```powershell
python --version
```

如果显示 `Python 3.10.x` 或更高版本，就可以继续。如果命令不可用，请重新安装 Python 或修复 PATH。

### 第 1 步：进入项目目录

Windows PowerShell：

```powershell
cd "D:\path\to\qianchuan-magnetic-gold-analyst"
```

macOS / Linux：

```bash
cd /path/to/qianchuan-magnetic-gold-analyst
```

### 第 2 步：创建虚拟环境

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

如果 Windows 提示脚本执行被禁止，可以在当前 PowerShell 窗口执行下面命令；它只影响当前窗口，不建议永久关闭系统策略：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 第 3 步：安装

激活虚拟环境后执行：

```powershell
python -m pip install --upgrade pip
python -m pip install -e .
```

### 第 4 步：确认安装成功

```powershell
qianchuan-magnetic-gold-analyst --help
```

如果命令不可用，可以改用模块方式：

```powershell
python -m ecommerce_ad_analyst --help
```

如果看到 `analyze` 和 `import` 子命令，说明安装成功。

### 不使用虚拟环境

也可以安装到当前 Python 环境，但不推荐：

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ecommerce_ad_analyst --help
```

---

## 快速开始

示例数据位于 `examples/sample-data/`。示例业务成本数据位于 `examples/sample-data/business_inputs.csv`。

Windows PowerShell：

```powershell
qianchuan-magnetic-gold-analyst analyze `
  --input examples/sample-data/ads_daily.csv `
  --business-inputs examples/sample-data/business_inputs.csv `
  --db data/analyst.sqlite3 `
  --output-dir reports `
  --start-date 2026-11-01 `
  --end-date 2026-11-14
```

macOS / Linux：

```bash
qianchuan-magnetic-gold-analyst analyze \
  --input examples/sample-data/ads_daily.csv \
  --business-inputs examples/sample-data/business_inputs.csv \
  --db data/analyst.sqlite3 \
  --output-dir reports \
  --start-date 2026-11-01 \
  --end-date 2026-11-14
```

执行后会生成四个文件：

```text
reports/
  ecommerce_ad_analysis_2026-11-01_2026-11-14_YYYYMMDD_HHMMSS.json
  ecommerce_ad_analysis_2026-11-01_2026-11-14_YYYYMMDD_HHMMSS.md
  ecommerce_ad_analysis_2026-11-01_2026-11-14_YYYYMMDD_HHMMSS.html
  ecommerce_ad_analysis_2026-11-01_2026-11-14_YYYYMMDD_HHMMSS.xlsx
```

### 使用自己的 CSV

把广告后台导出的 CSV 放到一个私有目录，例如 `data/`，然后运行：

```powershell
qianchuan-magnetic-gold-analyst analyze `
  --input "C:\my-data\ads-export.csv" `
  --business-inputs "C:\my-data\products.csv" `
  --db data\analyst.sqlite3 `
  --output-dir reports
```

如果 CSV 没有 `level` 列，指定默认层级：

```powershell
qianchuan-magnetic-gold-analyst analyze --input account.csv --level account --db data/analyst.sqlite3 --output-dir reports
```

如果列名不同，创建 `mapping.json`：

```json
{
  "date": "日期",
  "level": "层级",
  "entity_id": "计划ID",
  "entity_name": "计划名称",
  "spend": "花费(元)",
  "gmv": "成交金额(元)",
  "orders": "成交订单数"
}
```

运行：

```powershell
qianchuan-magnetic-gold-analyst analyze --input my-report.csv --mapping mapping.json --db data/analyst.sqlite3 --output-dir reports
```

### 只导入历史，不生成报告

```powershell
qianchuan-magnetic-gold-analyst import --input day-01.csv --db data/analyst.sqlite3
```

### 已有数据库，只分析

```powershell
qianchuan-magnetic-gold-analyst analyze --no-import --db data/analyst.sqlite3 --output-dir reports
```

---

## 支持的数据格式

推荐使用“长表”格式，一行表示某一天、某一层级、某个对象的数据：

```csv
date,level,entity_id,entity_name,product_id,spend,gmv,orders,net_gmv,net_orders,impressions,clicks,cart_adds,card_clicks,target_roi,budget
2026-11-01,campaign,campaign_alpha,Campaign Alpha,sku_001,320,1232,30,1145.76,28.2,18000,430,110,68,3.2,420
2026-11-01,account,demo_account,Demo Account,,320,1232,30,1145.76,28.2,18000,430,110,68,,
```

- `level` 可选：`account`、`campaign`、`product`、`video`。没有该列时用 `--level` 指定默认层级。
- 必需字段：`date`、`spend`、`gmv`、`orders`。
- 推荐字段：`entity_id`、`entity_name`、`net_gmv`、`net_orders`、`impressions`、`clicks`、`target_roi`、`budget`。
- `target_roi` 和 `budget` 通常只放在 `campaign` 行。
- `product_id` 可用于把计划关联到商品成本数据。
- 同一 `date + level + entity_id` 的重复行会按指标求和，并在导入结果中记录重复键。

支持的常见中文别名包括：`日期`、`花费(元)`、`消耗`、`成交金额`、`成交订单数`、`净成交金额`、`曝光次数`、`点击次数`、`商品访问数`、`小黄车点击`、`目标ROI`、`日预算`。完整别名、映射格式和业务输入格式见 [docs/data-format.md](docs/data-format.md)。

## 商品成本与保本 ROI

业务净 ROI 需要额外的商品成本数据。示例字段：

```csv
product_id,product_name,unit_price,cogs,fulfillment_cost,payment_fee_rate,other_variable_cost,refund_rate,return_rate,cancel_rate,stock_available,min_daily_budget,max_daily_budget,capacity_orders_per_day
sku_001,Product One,139,55,12,2%,3,5%,2%,1%,500,200,600,500
```

计算逻辑：

```text
净收入 = 单价 × (1 - 退款率 - 退货率 - 取消率)
变动成本 = 商品成本 + 履约成本 + 单价 × 支付费率 + 其他变动成本
贡献毛利率 = (净收入 - 变动成本) / 单价
保本 ROI = 1 / 贡献毛利率
```

缺少商品成本、退款/退货/取消口径、库存或预算容量时，工具会保留定性建议，但不会输出不可靠的定量扩量金额。

## 示例运行效果

示例 CSV 是 2026-11-01 至 2026-11-14 的虚构数据，共 122 行，包含 1 个账户、3 个广告计划、3 个商品和 3 个视频素材。

示例报告结果（虚构数据）：

- 花费：¥8,970.00
- GMV：¥24,709.64
- 订单：633
- 实际 ROI：2.75
- 平台净 ROI：2.56
- 识别到 Campaign Beta 持续低 ROI、业务净 ROI 低于保本 ROI、Video Beta 花费无订单等异常。

查看完整示例：

- [HTML 示例报告](examples/sample-report/sample-report.html)
- [Markdown 示例报告](examples/sample-report/sample-report.md)
- [JSON 示例结果](examples/sample-report/sample-report.json)
- [Excel 示例报告](examples/sample-report/sample-report.xlsx)

这些数字只用于验证工具，不代表真实业务表现或性能承诺。

## 当前限制

- 不提供平台登录、浏览器自动化、Cookie 读取或广告后台采集。
- 不自动修改预算、ROI 目标、出价、计划状态或素材。
- 不同平台、不同统计范围的数据不能直接相加；账户、计划、商品、视频应分别导入并保留 `level`。
- 缺少成本、退款/退货/取消、库存或容量数据时，不输出具体利润结论或扩量金额。
- 没有视频画面、字幕或口播时，只分析数据表现，不推断创意内容质量。
- 当前版本不包含统计显著性检验、归因建模或多平台自动适配器。
- 当前版本以单文件 SQLite 保存历史；并发写入和多用户服务不在支持范围内。

## 后续开发计划

- 增加常见平台 CSV 预设映射，但不包含平台自动登录和内部接口。
- 增加命令行配置文件和更细的字段校验报告。
- 增加可选的趋势图、商品分层和素材疲劳分析。
- 增加对更多日期粒度、币种和千分位格式的支持。
- 增加英文界面和更多可访问性改进。
- 持续补充测试，确保缺失值、重复行和异常金额不会被误算。

---

## English

### Use cases

| Use case | What you get |
|---|---|
| Daily reporting | Spend, GMV, orders, ROI, CTR and CPA in HTML/Markdown reports. |
| Campaign review | Seven-day ROI, target ROI, budget usage, wasted spend and low-CTR signals. |
| Product review | Spend, GMV, orders, break-even ROI, product visits and inventory caveats. |
| Creative review | Video CTR, fatigue, spend-without-orders and net-ROI observations. |
| History tracking | 1/3/7/14/30-day windows after repeated CSV imports. |
| Data quality | Negative values, impossible ratios, spend without orders and extreme ROI. |

### Features

- Generic CSV ingestion with UTF-8, UTF-16 and GB18030/GBK support.
- Automatic mapping for common English and Chinese column names, plus optional JSON mapping.
- Cleaning for dates, currency symbols, thousands separators and duplicate rows.
- Spend, GMV, orders, net GMV, net orders, actual ROI, platform net ROI, CTR, CVR, CPA, CPC, CPM and AOV.
- 1/3/7/14/30-day history windows with explicit missing-data handling.
- Campaign diagnostics for target ROI, budget usage, wasted spend and low CTR.
- Product and video performance analysis.
- Anomaly detection for invalid negatives, clicks greater than impressions, spend without orders, extreme ROI, and related cases.
- Four report formats: JSON, Markdown, HTML and Excel.
- Local SQLite history; no login, API key or telemetry.

### Install

#### Windows PowerShell

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/) and check **Add python.exe to PATH**.
2. Open PowerShell in the project folder.

   ```powershell
   cd "D:\path\to\qianchuan-magnetic-gold-analyst"
   ```

3. Create and activate a virtual environment.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this in the current window only:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

4. Install.

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -e .
   ```

5. Verify.

   ```powershell
   qianchuan-magnetic-gold-analyst --help
   ```

#### macOS / Linux

```bash
git clone https://github.com/h4zZ/qianchuan-magnetic-gold-analyst.git
cd qianchuan-magnetic-gold-analyst
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
qianchuan-magnetic-gold-analyst --help
```

### Quick start

```bash
qianchuan-magnetic-gold-analyst analyze \
  --input examples/sample-data/ads_daily.csv \
  --business-inputs examples/sample-data/business_inputs.csv \
  --db data/analyst.sqlite3 \
  --output-dir reports \
  --start-date 2026-11-01 \
  --end-date 2026-11-14
```

If the console command is unavailable, run:

```bash
python -m ecommerce_ad_analyst --help
```

### CSV schema

Recommended long-format columns:

```text
date, level, entity_id, entity_name, product_id,
spend, gmv, orders, net_gmv, net_orders,
impressions, clicks, cart_adds, card_clicks, target_roi, budget
```

Required: `date`, `spend`, `gmv`, `orders`. `level` may be supplied by `--level`.

See [docs/data-format.md](docs/data-format.md) for aliases, JSON mapping and business inputs.

### Limitations

- No platform API auto-collection, browser automation, cookie access or ad-account changes is included. Qianchuan and Magnetic Gold support is via CSV import and field mapping.
- No automatic budget, bid or campaign changes.
- ROI recommendations depend on imported data quality and optional cost inputs.
- The tool does not perform creative-content understanding or statistical causal inference.
- Missing values are preserved as missing rather than treated as zero.
- The single-file SQLite history is not designed for concurrent multi-user writes.

### Security

No credentials are required. Report security issues privately as described in [SECURITY.md](SECURITY.md). Do not include real advertising exports or customer information in public issues.

---

## 文档

- [数据格式与字段映射](docs/data-format.md)
- [从 CSV 到报告的完整教程](docs/tutorial.md)
- [常见问题](docs/faq.md)
- [来源与许可证审查](PROVENANCE.md)
- [GitHub 项目介绍草稿](docs/github-project-intro.md)

## 贡献与安全

- 贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 安全问题请私下报告，不要在 Issue 中粘贴真实账号、广告报表、商品数据、日志或浏览器配置。
- 请勿提交包含真实数据的 `data/`、`reports/`、SQLite 数据库或截图。

## 许可证与来源

`LICENSE` 使用 MIT。来源与依赖审查见 [PROVENANCE.md](PROVENANCE.md) 和 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 项目名称 / Project names

- English: **Qianchuan & Magnetic Gold Ad Analyst**
- 中文：**千川与磁力金牛广告分析工具**
- Repository: `h4zZ/qianchuan-magnetic-gold-analyst`

## Suggested GitHub topics

`qianchuan`, `magnetic-gold`, `kuaishou`, `douyin`, `roi`, `ecommerce`, `ad-analytics`, `advertising`