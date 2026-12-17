# Provenance and License Review

Status: release candidate. This file records code origins for pre-publication
review. Do not publish until every item marked “Pending confirmation” is
confirmed by the repository owner.

## Review conclusion

- All implementation files in `src/` were newly written for this standalone
  release.
- The implementation reuses generic concepts from the internal project, but no
  substantial contiguous code block was copied.
- The right to publish the internal business-rule lineage still requires
  owner confirmation.
- No third-party source code is vendored.
- No platform collection, login, cookie, browser-profile or real-business-data
  code is included.
- All bundled sample data and reports are fictional.

## File-by-file provenance

| Path | Category | Internal source baseline | Status |
|---|---|---|---|
| `src/ecommerce_ad_analyst/__init__.py` | Original | None | New package metadata |
| `src/ecommerce_ad_analyst/__main__.py` | Original | None | New module entry |
| `src/ecommerce_ad_analyst/analysis.py` | Original with concept lineage | `magnetic_analyst/analysis.py` | Rewritten orchestration |
| `src/ecommerce_ad_analyst/business.py` | Original with concept lineage | business-input logic in `loader.py` | Rewritten business-input loader |
| `src/ecommerce_ad_analyst/cli.py` | Original | `magnetic_analyst/cli.py` | New argparse CLI |
| `src/ecommerce_ad_analyst/db.py` | Original with concept lineage | `magnetic_analyst/db.py` | Rewritten SQLite schema/upsert |
| `src/ecommerce_ad_analyst/engine.py` | Original with concept lineage | `magnetic_analyst/roi_engine.py` | Rewritten metric/diagnostic engine |
| `src/ecommerce_ad_analyst/ingest.py` | Original | CSV logic in `loader.py` / `playwright_payload.py` | New generic CSV importer |
| `src/ecommerce_ad_analyst/reporting.py` | Original with concept lineage | `reporting.py` / `html_reporting.py` / `period_reporting.py` | Rewritten JSON/MD/HTML/Excel reporter |
| `tests/test_cli.py` | Original | None | New CLI test |
| `tests/test_engine.py` | Original with concept lineage | parts of `tests/test_analysis_center.py` | New tests |
| `tests/test_history.py` | Original | None | New SQLite test |
| `tests/test_ingest.py` | Original | None | New importer tests |
| `tests/test_reports.py` | Original | end-to-end ideas in `tests/test_analysis_center.py` | New report test |
| `scripts/generate_sample_data.py` | Original | None | Generates fictional sample data |
| `.github/workflows/ci.yml` | Original | None | New CI configuration |
| `examples/sample-data/*.csv` | Original generated data | None | Fictional data |
| `examples/sample-report/*` | Original generated output | None | Generated from fictional data |
| Documentation and governance files | Original | None | Written for this release |

The internal source remains on disk and was not modified. The release directory
is independent.

## Internal-project lineage

The internal source project contained a Kuaishou/Magnetic Golden Bull workflow
and generic analysis ideas. The public release reuses the following concepts at
a high level:

- daily account/campaign/product/video snapshots;
- 1/3/7/14/30-day windows;
- actual ROI, platform net ROI and business net ROI;
- spend-without-orders and low-CTR observations;
- break-even ROI based on contribution margin;
- conservative refusal to give numeric advice when data is insufficient.

A lightweight exact-line comparison between the release source/tests and the
corresponding internal files found only generic boilerplate, field names,
function names and short SQL-style fragments. This is evidence of a rewritten
implementation, not a legal conclusion.

### Pending confirmation

The maintainer must confirm ownership or permission for publishing the internal
business logic and diagnostic rule design. If that cannot be confirmed, the
affected rule logic should be rewritten again, removed, or published only after
obtaining written permission.

## Third-party dependencies

### Runtime

| Package | Version constraint | License | Use |
|---|---|---|---|
| Python standard library | Python 3.10+ | PSF License | CLI, CSV parsing, SQLite, date handling |
| `openpyxl` | `>=3.1,<4` | MIT | Excel reports |
| `et_xmlfile` | installed as an `openpyxl` dependency | MIT | Excel XML support |

Dependencies are installed separately by the user; they are not vendored.

### Build tooling

| Package | License | Use |
|---|---|---|
| `setuptools` | MIT | Python package build backend |

### GitHub Actions

| Action | License | Use |
|---|---|---|
| `actions/checkout@v4` | MIT | Checkout source |
| `actions/setup-python@v5` | MIT | Install Python version |

## Excluded from this release

- browser automation and platform login scripts;
- browser profiles, cookies, tokens or login state;
- private platform endpoints and request parameters;
- real advertising reports, store names, account IDs or customer data;
- local databases, logs and historical collection directories;
- adapted notes from third-party marketing-skill repositories.

## Release decision

Do not publish until the maintainer confirms:

1. ownership or permission for the internal business-rule lineage;
2. ownership or permission for the copyright holder name used in `LICENSE`;
3. that no private data or credential-bearing file is accidentally added later;
4. the final license text and repository visibility.