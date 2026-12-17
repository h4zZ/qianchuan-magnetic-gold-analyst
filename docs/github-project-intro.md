# GitHub Project Introduction

This page is for the repository owner to copy into GitHub during release. It is
not displayed inside the normal user tutorial.

## Repository

- Repository name: `ecommerce-ad-analyst`
- Owner: `h4zZ`
- Visibility decision: private during review, public only after approval
- Do not initialize with a README, LICENSE or `.gitignore` when pushing the
  prepared release directory.

## Chinese repository description

本地优先的电商广告 CSV 分析工具：清洗字段、计算 ROI 与订单指标、诊断广告计划、商品和视频表现，并生成 JSON、Markdown、HTML、Excel 报告。

## English repository description

A local-first analytics toolkit for ecommerce advertising CSV data. Clean fields, calculate ROI and order metrics, diagnose campaigns, products and creatives, and generate JSON, Markdown, HTML and Excel reports.

## Topics

Use these in the GitHub “About” settings:

- `ecommerce`
- `advertising`
- `marketing-analytics`
- `roi`
- `csv`
- `reporting`
- `python`
- `openpyxl`
- `sqlite`
- `data-analysis`

Additional topics can be added later only when they reflect shipped features.

## Feature highlights

- Local-first: CSV input, SQLite history, no login and no telemetry.
- Operator-oriented: produces JSON, Markdown, HTML and Excel from one command.
- Missing-data safe: blank metrics remain missing instead of becoming zero.
- Campaign diagnosis: target ROI, budget usage, wasted spend and low CTR.
- Product and creative review: ROI, break-even ROI, product visits and CTR trends.
- Data-quality first: flags negatives, impossible ratios, spend without orders and extreme ROI.
- Conservative advice: numeric recommendations are withheld when evidence is insufficient.

## Recommended README first-page layout

1. Project title and one-line Chinese/English description.
2. Badge row: Python version, supported OS and release-candidate license.
3. Hero screenshot of the fictional HTML report.
4. “Why use this” section with three use cases.
5. Feature highlights.
6. Quick start command using bundled fictional data.
7. Installation for Windows, macOS and Linux.
8. CSV schema and business-input schema.
9. Sample report links and what to look for.
10. Limitations and safety boundary.
11. Documentation links.
12. Contributing, security and provenance/license links.
13. Roadmap.
14. License and pending-provenance notice.