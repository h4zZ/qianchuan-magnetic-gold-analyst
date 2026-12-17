# Contributing

Thanks for improving Qianchuan & Magnetic Gold Ad Analyst.

## Before opening an issue

- Search existing issues first.
- Reproduce with the current `main` branch.
- Use the fictional sample data in `examples/sample-data/` whenever possible.
- Never attach real store names, account IDs, cookies, tokens, customer data,
  advertising exports, browser profiles, local databases, or log files containing
  personal information.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m compileall -q src tests
python -m unittest discover -s tests -v
python -m pip check
```

The CI runs the same checks on Ubuntu and Windows with Python 3.10, 3.11 and
3.12.

## Provenance rules

- Do not copy platform collection code, browser automation, login logic,
  cookies, browser profiles, private endpoints or real data into this project.
- If a contribution changes diagnostic rules, document whether it is a new rule
  or a migration from another codebase in `PROVENANCE.md`.
- Do not add a third-party package without a compatible license and an entry in
  `THIRD_PARTY_NOTICES.md`.
- Do not claim a business rule as original if it is adapted from another
  project; mark it “Pending confirmation” until the maintainer has documented
  ownership or permission.

## Coding expectations

- Keep the public tool local-first and credential-free.
- Do not add platform login, browser automation, private endpoints, or
  anti-bot bypasses.
- Preserve missing values as missing; do not silently coerce them to zero.
- Add or update tests for changes to calculation, ingestion, anomaly detection,
  or report generation.
- Keep new sample data fictional and clearly labeled.
- Prefer small, focused changes over broad rewrites.
- Maintain compatibility with Python 3.10+ unless a major-version change is
  explicitly proposed.
- Use `pathlib.Path` and UTF-8 explicitly for file I/O.

## Pull requests

- Describe the user-facing problem and the smallest acceptable fix.
- List tests run and any behavior that could not be verified.
- Update documentation when column names, CLI options, output formats, or
  limitations change.
- Do not include generated local databases, real reports, or secrets.

## License

By contributing, you agree that your contribution may be distributed under the
license selected in `LICENSE` after the maintainer completes the provenance
review in `PROVENANCE.md`.