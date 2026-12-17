# Security Policy

## Supported version

Security fixes are currently provided for the latest `0.1.x` release line.

## Reporting a vulnerability

Please report security issues privately to the repository maintainer rather than
opening a public issue with exploit details.

Do not include:

- real account credentials, cookies, tokens or API keys;
- personal data;
- actual advertising reports or store identifiers;
- browser profile contents;
- local database files;
- screenshots containing account information.

If the repository has GitHub private vulnerability reporting enabled, use that
channel. Otherwise contact the maintainer through the contact method shown on
their GitHub profile.

## Scope

The tool is intended to run locally. It does not require platform credentials,
does not make advertising-platform requests, and does not modify ad accounts.
Relevant security concerns include:

- unsafe file-path handling;
- spreadsheet formula injection in exported reports;
- cross-site scripting in HTML reports;
- accidental inclusion of credentials or real datasets;
- dependency vulnerabilities.

## Data handling

Users are responsible for the CSV files and business data they import. Keep
databases and generated reports in a private directory, review them before
sharing, and never attach real business data to a public issue or pull request.