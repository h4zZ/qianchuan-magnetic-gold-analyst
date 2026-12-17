# GitHub Project Introduction

This page records the repository metadata used for the public release.

## Repository

- Repository name: `qianchuan-magnetic-gold-analyst`
- Owner: `h4zZ`
- URL: `https://github.com/h4zZ/qianchuan-magnetic-gold-analyst`
- Visibility: public

## Descriptions

### English

A general-purpose e-commerce advertising analytics tool. Import CSV data, analyze ROI, diagnose campaigns, and generate reports.

### 中文

抖音千川、快手磁力金牛广告数据分析工具，支持 CSV 导入、ROI 分析、广告诊断及多格式报告生成。

## Topics

- `qianchuan`
- `magnetic-gold`
- `kuaishou`
- `douyin`
- `roi`
- `ecommerce`
- `ad-analytics`
- `advertising`

## Feature highlights

- Local-first: CSV input, SQLite history, no login and no telemetry.
- Operator-oriented: produces JSON, Markdown, HTML and Excel from one command.
- Missing-data safe: blank metrics remain missing instead of becoming zero.
- Campaign diagnosis: target ROI, budget usage, wasted spend and low CTR.
- Product and creative review: ROI, break-even ROI, product visits and CTR trends.
- Data-quality first: flags negatives, impossible ratios, spend without orders and extreme ROI.
- Conservative advice: numeric recommendations are withheld when evidence is insufficient.

## Platform capability statement

This tool implements a generic CSV import and analysis framework. Qianchuan and
Magnetic Gold data adaptation is achieved through field aliases and mapping JSON.
The tool does not include platform API auto-collection, browser automation,
auto-login, or backend interface calls.
