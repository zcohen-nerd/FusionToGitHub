# Documentation

Each topic is covered in exactly one place.

## Using the add-in

| Document | Covers |
|---|---|
| [README](../README.md) | What the add-in is, installing it, the first backup, everyday use |
| [Installation guide](INSTALL.md) | Requirements, installing (ZIP or Community Store), macOS, updating, going back to an earlier version, two copies, uninstalling |
| [User guide](USER_GUIDE.md) | Every part of the dialog, what happens on a backup, where backups go, stored tokens, glossary |
| [Backup and restore guide](RESTORE.md) | What a backup contains, finding and downloading a version, opening it in Fusion, linked components |
| [Troubleshooting](TROUBLESHOOTING.md) | Every message and symptom, with the fix |
| [Teams](TEAMS.md) | Several people and one repository: what works and what doesn't |
| [Privacy](../PRIVACY.md) | What is stored and sent, and how to delete it |
| [Security](../SECURITY.md) | Sign-in, stored tokens and their protections; reporting a problem |
| [Support](../SUPPORT.md) | Where to ask, what to include |
| [Changelog](../CHANGELOG.md) | What changed in each version |

## Developing and releasing

| Document | Covers |
|---|---|
| [Contributing](../CONTRIBUTING.md) | Development setup, checks, code layout, pull requests, releasing |
| [Testing](../tests/TESTING.md) | The test suites, simulated Fusion, the release checklist |
| [Acceptance matrix](../tests/ACCEPTANCE_MATRIX.md) | Every live acceptance criterion by user workflow, with results; the record is `tests/acceptance/criteria.csv` |
| [Live campaign (manual Fusion checklist)](../tests/MANUAL_CHECKLIST.md) | The order to run the live criteria in; the release gate |
| [Reporting problems in live testing](../tests/live/DEFECT_WORKFLOW.md) | The two test stages; describe problems in your own words; evidence and privacy |
| [Defect register](../tests/DEFECT_REGISTER.md) | Every defect found in live testing, with severity, fix and retest; the record is `tests/acceptance/defects.csv` |
| [Live test fixtures](../tests/live/README.md) | Test designs, disposable repositories, diagnostics snapshot |
| [Usability test](USABILITY_TEST.md) | The protocol for testing with people new to Git |
| [Simulated Fusion assumptions](../tests/fakes/README.md) | What the stand-ins assume about Fusion |
| [Branding](../branding/README.md) | The icon: provenance, colours, sizes, regenerating |
| [Screenshots](SCREENSHOTS.md) | The screenshots the documentation needs, and their status |
| [Risk register](RISK_REGISTER.md) | Known risks, mitigations and maintainer decisions |
| [Autodesk Marketplace preparation](marketplace/README.md) | Autodesk's requirements and their status, packaging, start-up time, privacy review, listing drafts, the qualification plan, maintainer actions |
| [Audit record](audit/README.md) | The v1.0 readiness audit, sprint reports and workpapers |
| [Code of Conduct](../CODE_OF_CONDUCT.md) | How we treat each other |

Documents replaced in 0.8.0 (the old installation, quick-start, quick
reference, team and index pages) are in the repository's Git history.
