# FAQ

## Does this tool connect to an advertising platform?

No. It only reads CSV files that you provide. It does not log in to a platform,
read cookies, call private endpoints, or modify ad accounts.

## Which platforms are supported?

The ingestion layer is platform-neutral. Any export that can be mapped to the
canonical columns can be analyzed. The bundled sample uses a generic schema.

## Do I need programming experience?

No. You need to install Python, open PowerShell or Terminal, and copy the commands
from the README. The tutorial gives step-by-step instructions:
[docs/tutorial.md](tutorial.md).

## Why is ROI blank instead of zero?

Blank values mean the source data did not provide enough information. Treating a
missing value as zero would understate spend, GMV or orders. The result is
therefore reported as missing.

## Why is there no recommended budget amount?

A numeric budget suggestion requires sufficient history and order samples,
business cost / break-even data, refund/return/cancellation rates, inventory data
and budget capacity. If one of these is missing, the report keeps the
recommendation qualitative.

## What is the difference between actual ROI, platform net ROI and business net ROI?

- Actual ROI: `gmv / spend`.
- Platform net ROI: `net_gmv / spend`, using the platform's net definition.
- Business net ROI: an estimate that applies refund, return and cancellation
  adjustment to observed performance. It requires business inputs.

These three metrics are not interchangeable.

## How do I import multiple files?

Pass `--input` more than once:

```bash
qianchuan-magnetic-gold-analyst import --input a.csv --input b.csv --db data/analyst.sqlite3
```

Or import files one at a time into the same database.

## What if my columns have different names?

Create a JSON mapping. Example:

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

Run with `--mapping mapping.json`. See [docs/data-format.md](data-format.md).

## What if PowerShell blocks the virtual environment activation?

Run this in the current PowerShell window only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Do not permanently disable the system execution policy.

## What if `qianchuan-magnetic-gold-analyst` is not recognized?

Use the module form:

```bash
python -m ecommerce_ad_analyst --help
```

Check that the virtual environment is active and that installation succeeded.

## Can I commit the SQLite database and reports?

Do not commit real business data to a public repository. Use `.gitignore` and
keep reports in a private directory. The sample report in `examples/` is
generated from fictional data.

## Can I use it commercially?

The license status is documented in [PROVENANCE.md](../PROVENANCE.md). Do not
publish until the maintainer confirms ownership and permission for the internal
business-rule lineage. Also confirm that your imported data and modifications
comply with your organization's requirements.

## How do I report a bug without sharing secrets?

Create a minimal reproduction with fictional data. Do not attach real exports,
browser profiles, databases, logs or screenshots containing account details.