# Autodesk Marketplace preparation

The maintainer decided on 2026-12-06 that version 1.0 is to be published on
the Autodesk Design and Make Marketplace (the Fusion App Store), in addition
to GitHub. This folder holds what that needs. It was prepared with candidate
0.9.6 (1.0.0 release candidate 7).

**Nothing has been submitted to Autodesk.** No publisher account was used, no
agreement was accepted, and no price or license was decided. Those steps are
the maintainer's ([maintainer actions](MAINTAINER_ACTIONS.md)).

| Document | What it is |
|---|---|
| [Compliance matrix](COMPLIANCE_MATRIX.md) | Every requirement found in Autodesk's published material, with its source, whether it applies, the evidence, the status and what remains |
| [Packaging and installation](PACKAGING.md) | What Autodesk asks for, what is submitted, how the GitHub and Marketplace packages relate, upgrades, uninstalling, two copies, Git as a prerequisite |
| [Startup performance](STARTUP_PERFORMANCE.md) | Autodesk's load-time target, what is known so far, and how to measure it in Fusion |
| [Privacy and security review](PRIVACY_REVIEW.md) | The privacy policy against Autodesk's four required points, and the wording that needs the maintainer's approval |
| [Listing materials](LISTING.md) | Draft text for every field of the submission form, the asset inventory, the screenshot plan and an optional video outline |
| [Quick start](QUICK_START.md) | The help text submitted with the package and pasted into the form's usage field |
| [Qualification plan](QUALIFICATION_PLAN.md) | The order of work from 0.9.6 to publication: what is checked before submission, and what after Autodesk's review |
| [Maintainer actions](MAINTAINER_ACTIONS.md) | Everything only the maintainer can do or decide, grouped |

## Sources

Autodesk's material was read on **2026-12-06**. Requirements change; read the
sources again before submitting. Where sources disagree, the matrix says so.
The Publisher Agreement outranks all of them and could not be read.

| Key | Source | Read? |
|---|---|---|
| FG | [Fusion publishing guidelines](https://aps.autodesk.com/marketplace/publisher-center/fusion-publisher-guidelines) | Yes, in full |
| GS | [Marketplace: getting started](https://aps.autodesk.com/marketplace/getting-started) | Yes |
| PC | [Publisher Center](https://aps.autodesk.com/marketplace/publisher-center) | Yes |
| PG | [Marketplace Product Guidelines, version 2.0](https://apps.autodesk.com/Publisher/ProductGuidelines) | Yes, through a summary of the page; check the exact wording of a clause before relying on it |
| FAQ | [Publisher frequently asked questions](https://damassets.autodesk.net/content/dam/autodesk/www/adn/pdf/frequently-asked-questions.pdf) (PDF) | Yes, in full |
| SO | [Desktop App Submission Process Overview](https://damassets.autodesk.net/content/dam/autodesk/www/adn/pdf/desktop-app-submission-process-overview.pdf) (PDF) | Yes; all but one page (the top of the submission form, with the name and short-description fields, could not be extracted) |
| MCP | [MCP publisher guide](https://aps.autodesk.com/app-store/mcp-publisher-guide) | Yes; it does not apply (see MP-24) |
| FG-ja | [The same guidelines, Japanese page](https://aps.autodesk.com/ja/node/3050) | Yes, through a summary; it differs from FG on where the manifest goes (MP-09) |
| — | Publisher Agreement | **No.** Shown only after signing in as a publisher |
| — | App submission form template (`app-submission-marketing-technical-information.doc`) | **No.** The download was refused (HTTP 403) |
| — | Icon guidelines and template (`icon-publishers.zip`) | **No.** The download was refused (HTTP 403) |
| — | Autodesk's trademark guidelines; the "Publisher Guide" PDF | **No.** Not retrieved |

No field length, image size or asset count in these documents is invented:
each one is quoted from SO, and where SO contradicts itself that is noted.

## Where things stand

- **The add-in's code needs no change for packaging.** It runs from whatever
  folder it is in, keeps its settings outside that folder, and already
  refuses to add a second button when two copies are installed.
- **One requirement is probably not met: startup time.** Autodesk asks for a
  load time under 0.005 seconds. The add-in's own log from Fusion shows about
  0.027 seconds between two of its start-up lines, which is not Autodesk's
  measurement but points the same way. It has to be measured Autodesk's way
  first ([startup performance](STARTUP_PERFORMANCE.md)); what follows is the
  maintainer's decision.
- **Open with Autodesk:** who writes the bundle's `PackageContents.xml`
  (MP-09), and whether the load-time figure is enforced (MP-07).
- **Not assessable yet:** anything in the Publisher Agreement, and the
  installer Autodesk builds.
