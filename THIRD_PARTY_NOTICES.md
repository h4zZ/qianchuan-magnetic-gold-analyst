# Third-Party Notices

Status: release candidate. Dependencies listed here are installed by users or by
CI; they are not vendored into this repository.

## Runtime dependencies

### Python standard library

- Used for: CSV parsing, JSON, SQLite, date handling and CLI.
- License: Python Software Foundation License.
- Project: https://www.python.org/

### openpyxl

- Used for: `.xlsx` report generation.
- Version constraint: `>=3.1,<4`.
- License: MIT.
- Project: https://openpyxl.readthedocs.io/

### et_xmlfile

- Used for: Excel XML support, installed as an `openpyxl` dependency.
- License: MIT.
- Project: https://foss.heptapod.net/openpyxl/et_xmlfile

## Build dependency

### setuptools

- Used for: Python package build backend.
- License: MIT.
- Project: https://setuptools.pypa.io/

## GitHub Actions used in CI

### actions/checkout

- Version: `@v4`
- License: MIT
- Project: https://github.com/actions/checkout

### actions/setup-python

- Version: `@v5`
- License: MIT
- Project: https://github.com/actions/setup-python

## Excluded reference material

The internal source project contained adapted notes referencing
`tianqishi1/marketing-skills-cn` (recorded as MIT in that project's source
registry). Those notes are not copied into this public distribution. The public
implementation uses newly written generic scoring and diagnostic rules and does
not redistribute the referenced skill documents.

The release also excludes internal Kuaishou collection code, Playwright login
scripts, browser profiles, private request parameters, real advertising data,
local databases and logs.

## Ownership note

Before publishing, the maintainer must confirm ownership or permission for any
business logic or rule design intentionally migrated from the internal source
project. See `PROVENANCE.md` for the detailed provenance review. This repository
currently contains a new standalone implementation plus generic rules; it does
not include the source project's collector, credentials, browser state, private
data, or third-party skill documents.