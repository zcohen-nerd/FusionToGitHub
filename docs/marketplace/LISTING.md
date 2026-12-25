# Listing materials (draft)

Draft text for Autodesk's submission form, the inventory of what the form
needs, and the plan for the screenshots. Prepared with candidate 0.9.6 on
2026-12-06. **Nothing here has been submitted.**

The field names and limits are the ones in Autodesk's *Desktop App Submission
Process Overview* (source SO in the [index](README.md#sources)). Where that
document gives a limit, the draft's length is stated next to it. Where it
gives none that could be read, none is assumed: the page of SO with the top
of the form (the name and short-description fields) could not be extracted,
so **check those two drafts against the form itself**.

Text in a box is meant to be pasted as it is. Everything else is a note for
the maintainer.

- [Decisions that are the maintainer's](#decisions-that-are-the-maintainers)
- [Title](#title)
- [Short description](#short-description)
- [Full description](#full-description)
- [Capabilities, benefits, formats](#capabilities-benefits-formats)
- [System requirements and prerequisites](#system-requirements-and-prerequisites)
- [Known limitations](#known-limitations)
- [Installation and uninstallation](#installation-and-uninstallation)
- [Usage instructions](#usage-instructions)
- [Support information](#support-information)
- [Additional information](#additional-information)
- [Links](#links)
- [Version description](#version-description)
- [Keywords and categories](#keywords-and-categories)
- [Icon](#icon)
- [Asset inventory](#asset-inventory)
- [Screenshot plan](#screenshot-plan)
- [Video outline (optional)](#video-outline-optional)
- [Before pasting](#before-pasting)

## Decisions that are the maintainer's

None of these is assumed anywhere below. They are collected, with the rest,
in [maintainer actions](MAINTAINER_ACTIONS.md).

| Decision | Where it shows |
|---|---|
| The listing's title | [Title](#title) |
| Price type (free, trial, paid, subscription) | The form's price field; one word in the full description |
| Publisher identity: the name and, if any, the company URL shown | Publisher profile |
| The public support contact | Publisher profile; [Support information](#support-information) |
| Which Fusion versions to mark compatible | The form's compatibility section |
| Categories | [Keywords and categories](#keywords-and-categories) |
| Whether to offer macOS | The drafts assume **Windows only**. Offering macOS would widen the supported platforms, which has not been approved |

## Title

**Recommended: `Push to GitHub`**

It is the name the add-in already has in Fusion: on its button, in the
Add-Ins list and in every message. A user who installs it from the listing
finds the same words in the toolbar.

Two things to check before settling it:

- **Autodesk's trademark rules.** The project and its repository are called
  *FusionToGitHub* / *Fusion to GitHub*. Autodesk's product guidelines reject
  listings that misuse Autodesk's product names, and its trademark guidelines
  (not retrieved) decide whether a third party's product name may contain
  "Fusion". *Push to GitHub* avoids the question.
- **GitHub's trademark rules.** Either name contains "GitHub". GitHub
  publishes its own rules for naming things that work with it; read them
  before submitting. The description says plainly that the add-in is not an
  official GitHub product.

Nothing is renamed by this recommendation: both names exist today, and the
repository keeps its name.

## Short description

Limit: not known (see the top of this page).

```text
Back up your Autodesk Fusion designs to a GitHub repository you own, with a note for every version and a history you can go back to.
```

If the field is shorter:

```text
Back up Fusion designs to your own GitHub repository, with a note for every version.
```

## Full description

Limit: 4000 characters (SO). The draft is under it; the exact count is in
[Before pasting](#before-pasting). It is plain text, because whether the
field accepts formatting is not documented.

```text
Push to GitHub is a design backup and revision-history tool for Autodesk Fusion. Each time you click its button, it exports the open design and adds it, with your note about what changed, to a GitHub repository you own. The result is an independent, annotated history of your design, kept outside Fusion in formats that other programs can open.

It is made for engineers, designers, educators, students, makers and hobbyists, including people who have never used Git. You click a button and type what changed. The add-in does the rest.

WHAT IT DOES
- Exports the open design as a Fusion archive (F3D), STEP, STL, IGES or SAT. You choose which.
- Sends the files to your GitHub repository with your note, the date and the design's Fusion version.
- Keeps each design in its own folder, with a HISTORY.md file that lists every backup.
- Checks every exported file before anything is sent. If one export fails, nothing is sent.
- Sends the backup in the background, so Fusion stays usable, with a progress window and a Cancel button.
- Tells you where the backup went, and offers to open it on GitHub or copy its link.
- Includes Check My Setup, which checks Git, your GitHub sign-in and your repository, and says what to fix.

WHY USE IT
- An independent copy: your backups are in a repository you control, in addition to Fusion's own storage.
- A history you can read: every version has a date and your own words about what changed.
- Open formats: STEP, STL, IGES and SAT files can be opened without Fusion.
- Any earlier version can be downloaded from GitHub and opened in Fusion again.
- Nothing is overwritten: the add-in never deletes a backup and never rewrites the repository's history.
- No server, no account, no telemetry: the add-in sends your files to the repository you chose and nowhere else.

WHAT IT IS NOT
Push to GitHub works alongside Fusion's built-in version history and does not replace it. It is not a product data management (PDM or PLM) system or a configuration management system. It does not merge, compare or lock designs, and it does not back up on its own: you decide when.

WHAT YOU NEED
- Autodesk Fusion on Windows 10 or 11.
- Git for Windows, a free program that you install yourself from https://git-scm.com/downloads. The add-in does not install it. If Git is missing, the add-in says so and gives the link.
- A GitHub account (the free plan is enough) and a repository you created for your designs.
- An internet connection while a backup is sent.

GOOD TO KNOW
- In a public repository, anyone can see and download everything you back up. Use a private repository for designs you don't want to publish. The add-in reminds you before the first backup to each repository.
- GitHub does not accept files of 100 MB or more, so the add-in does not either.
- A design that contains components linked from other designs is backed up as an archive that can include those designs. The add-in asks first. Restoring such a backup on its own has not been verified.

Open source under the MIT license. Source code, documentation and issue tracker: https://github.com/zcohen-nerd/FusionToGitHub

Privacy policy: https://github.com/zcohen-nerd/FusionToGitHub/blob/main/PRIVACY.md

Push to GitHub is an independent project. It is not affiliated with, endorsed by or sponsored by Autodesk or GitHub. Autodesk and Fusion are registered trademarks or trademarks of Autodesk, Inc., and/or its subsidiaries and/or affiliates in the USA and/or other countries. GitHub is a trademark of GitHub, Inc.
```

Notes:

- The draft does not say "free". On GitHub the add-in is free; whether the
  listing is free is the price decision. If it is, "Free and open source"
  can open that line.
- "Any earlier version can be downloaded … and opened in Fusion again" is
  what the restore guide describes, and restoring is part of formal
  acceptance (workflow W). If that result is anything but a pass, change the
  sentence before submitting (criterion P6).
- The privacy link is in the description because Autodesk requires it there
  (MP-14), in addition to the form's own privacy-policy field.

## Capabilities, benefits, formats

The description above carries these. They are listed here once more, for the
form's other fields, the screenshots' captions and the video.

**Key capabilities**

1. One-click backup of the open design, with a required note about what
   changed.
2. Five export formats, chosen per repository.
3. A per-design folder and a readable `HISTORY.md` on GitHub.
4. All-or-nothing export checks before anything is sent.
5. Background upload with progress and Cancel; a truthful summary at the end.
6. **Check My Setup**: a diagnosis of Git, sign-in and repository that
   changes nothing.
7. Sign-in through Git Credential Manager; optionally a token stored in
   Windows Credential Manager.

**Benefits**

- An independent, off-platform copy of engineering work.
- An annotated revision history that people who do not use Fusion can read.
- Neutral formats for exchange and long-term keeping.
- No Git knowledge needed.

**Supported file formats**

| Format | Extension | Typical use |
|---|---|---|
| Fusion archive | `.f3d` (`.f3z` for a design with linked components) | Restoring the complete design in Fusion, with its timeline |
| STEP | `.step` | Other CAD programs |
| STL | `.stl` | 3D printing and mesh tools; one file, or one per body |
| IGES | `.igs` | Older CAD programs |
| SAT | `.sat` | Programs based on the ACIS kernel |

## System requirements and prerequisites

| | |
|---|---|
| Autodesk product | Autodesk Fusion, a current version. The add-in uses Fusion's documented API only |
| Operating system on the Marketplace | Windows 10 or 11, 64-bit ("Win64" in the form) |
| Prerequisite the user installs | Git for Windows, 2.30 or newer recommended, with Git Credential Manager (part of the default installation) |
| Accounts | A GitHub account; a repository the user creates |
| Network | Access to github.com while a backup or Check My Setup runs |
| Disk | The exported files, temporarily, and Git's local copy of the repository |
| Other software | None. The add-in is Python that runs inside Fusion; it bundles nothing |

**Which Fusion versions to mark compatible** is open. Marking one means, in
Autodesk's words, that the publisher has tested with it and can support it.
The exploratory sessions of 2026-12-06 did not record Fusion's build number.
Record it during formal acceptance (it is asked for in the campaign's
environment record) and mark that version.

**macOS** is experimental, has never been run inside Fusion, and is left out
of the Marketplace drafts. It remains available from GitHub, labeled
experimental.

## Known limitations

For the form's "Known Issues" field. Limit: 1000 characters (SO).

```text
- Windows only on the Autodesk App Store.
- Git must be installed separately; the add-in does not install it.
- Backups start when you click. There is no automatic or scheduled backup.
- Files of 100 MB or more cannot be backed up (a GitHub limit). The add-in asks before sending a file over 50 MB.
- Designs with components linked from other designs are backed up as an archive that can include those designs. Restoring such a backup on its own has not been verified.
- Made and tested for GitHub. Other Git servers may work but are not tested.
- The add-in does not create the GitHub repository for you.
- If two copies of the add-in are installed (for example one from the App Store and one installed by hand), only one adds its button, and a message asks you to remove the other.
```

To add if they are still true at submission:

- The start-up time, if the measurement (criterion P3) is above Autodesk's
  target and the maintainer decides to submit as it is.
- Any defect left open by formal acceptance.

## Installation and uninstallation

SO says to write "standard text" in this field when Autodesk's installer is
used, and Autodesk then supplies its own wording. That is the plan
([packaging](PACKAGING.md)):

```text
standard text
```

One sentence belongs with it, and has to go into "Additional information" if
this field must hold exactly those two words:

```text
If you installed Push to GitHub by hand before (from the project's GitHub page), remove that copy first: delete the Push_To_GitHub folder from Fusion's API\AddIns folder. Your settings and backups are kept.
```

For the GitHub ZIP, installing, updating and removing are in the
[installation guide](../INSTALL.md).

## Usage instructions

For the form's required "General Usage Instructions" field: the
[quick start](QUICK_START.md), from "Before you start" to the end. The same
file is the help file in the submission package. No limit for this field was
found in SO.

## Support information

Limit: 1000 characters (SO).

```text
Push to GitHub is an open-source project with one volunteer maintainer. Support is best effort; there is no guaranteed response time.

First, in the add-in's dialog, open Manage repository and click Check My Setup. It finds most problems and says what to do. The troubleshooting guide lists every message the add-in shows:
https://github.com/zcohen-nerd/FusionToGitHub/blob/main/docs/TROUBLESHOOTING.md

Questions and problem reports:
https://github.com/zcohen-nerd/FusionToGitHub/issues

The issue tracker is public. Remove private information (folder paths, repository addresses, design names) from anything you post, and never post a token.

Security problems:
https://github.com/zcohen-nerd/FusionToGitHub/blob/main/SECURITY.md

For problems with Fusion or GitHub themselves, contact Autodesk or GitHub.
```

The publisher profile also needs a support contact, which SO marks as
required. Whether that is an email address, and which, is the maintainer's
decision. The draft above publishes none.

## Additional information

Limit: 2000 characters (SO).

```text
Signing in to GitHub: Git Credential Manager, which is part of Git for Windows, opens a GitHub sign-in window in your browser the first time. The add-in never sees your password. As an option, you can store a GitHub access token in Windows Credential Manager from the add-in's Advanced section.

Where things are kept: your saved repositories are in a settings file in your user folder, and the add-in's log is in a folder next to it. Neither is in the add-in's own folder, so updating or removing the add-in keeps them. Removing the add-in never deletes your local repository folders, your GitHub repositories or any backup.

What is published: your exported design files, your note, and the name and email address Git records for you. Use a private repository unless you mean to publish, and use GitHub's "noreply" email address if you don't want your address in the history.

The add-in never changes your design. It never deletes or overwrites a backup, and it never replaces what is on GitHub.

Full documentation (user guide, backup and restore guide, troubleshooting, teams, security): https://github.com/zcohen-nerd/FusionToGitHub#readme
```

## Links

| Field | Value |
|---|---|
| Publisher Privacy Policy | `https://github.com/zcohen-nerd/FusionToGitHub/blob/main/PRIVACY.md` |
| Learn More URL | `https://github.com/zcohen-nerd/FusionToGitHub#readme` |
| Company URL (publisher profile) | The maintainer's choice; the repository's address is one option |
| Repository | `https://github.com/zcohen-nerd/FusionToGitHub` |
| Documentation | `https://github.com/zcohen-nerd/FusionToGitHub/tree/main/docs` |
| Issue tracker | `https://github.com/zcohen-nerd/FusionToGitHub/issues` |

Every one of these shows the `main` branch. Since the maintainer merged
0.9.5 on 2026-12-06, `main` describes an unreleased candidate, and says so.
The listing must not be published before the release it describes is on
`main` ([qualification plan](QUALIFICATION_PLAN.md)).

## Version description

For the form's "Version Description" field, with version number `1.0.0`. A
draft: finish it from the changelog when 1.0.0 is cut.

```text
First version on the Autodesk App Store.

- Back up the open design to your GitHub repository with one click and a note about what changed.
- Export as Fusion archive (F3D), STEP, STL, IGES and SAT.
- One folder and one readable history file per design.
- Backups are sent in the background, with progress and Cancel.
- Check My Setup diagnoses Git, sign-in and repository problems.
```

For later versions: Autodesk requires a new version number for every
submission (MP-10), and reviews any change to the file (MP-11).

## Keywords and categories

**Categories.** The form allows up to four per compatible product and needs
at least one. The list for Fusion is shown only inside the form, so no
category name is assumed here. Choose by what the add-in is, in this order:

1. data management, or backup and archiving;
2. interoperability, or file export and translation;
3. utilities and productivity;
4. collaboration.

Leave out anything about manufacturing, simulation, rendering or generative
design: the add-in does none of them.

**Keywords.** SO shows no keyword field. If the form has one, or for the
wording of captions:

```text
backup, version history, revision history, GitHub, Git, export, STEP, STL, IGES, SAT, F3D, archive, design history, open source
```

## Icon

| Autodesk's statement (SO) | The project's icon |
|---|---|
| Required | [`branding/png/icon-120.png`](../../branding/png/icon-120.png) |
| "We recommend 120x120 pixels" | 120 × 120 pixels |
| At most 2 MB; png, gif, jpg or jpeg | PNG, under 2 KB |
| "Icons that are too small, not legible, or do not have a border/are framed will not be considered." | A blue cube with an orange branch symbol on a dark rounded square that fills the image. Legible at this size. Whether Autodesk wants a border or wants none cannot be told from that sentence |

The same design is the toolbar button and the icon in Fusion's Add-Ins list,
so the listing and the product match.

**Open:** Autodesk's icon guidelines and template are a download that was
refused to this review. Read them once signed in as a publisher, and settle
the border question there. Larger versions (256 and 512 pixels) and the
vector original are in [`branding/`](../../branding/README.md) if Autodesk
asks for another size. The icon contains no Autodesk or GitHub logo.

## Asset inventory

| Asset | Form field | State |
|---|---|---|
| Title | App Name | Draft; the maintainer's decision |
| Short description | App Short Description | Draft; limit to be checked in the form |
| Full description | App Description | Draft, within 4000 characters |
| Submission package | App File | Built by `scripts/package.py stage-marketplace` from the final commit ([packaging](PACKAGING.md)). The one built from 0.9.6 is a rehearsal, not the one to submit |
| Help file | Inside the package | [Quick start](QUICK_START.md), included by the same command |
| Icon | App Icon | Ready; guidelines to be read |
| Screenshots | Screenshots (up to 10) | **None exist.** [Plan](#screenshot-plan) |
| Video | Video link | None; optional. [Outline](#video-outline-optional) |
| Usage instructions | General Usage Instructions | Ready (quick start) |
| Installation text | Installation/Uninstallation | "standard text" |
| Support text | Support Information | Draft, within 1000 characters |
| Additional text | Additional Information | Draft, within 2000 characters |
| Known issues | Known Issues | Draft, within 1000 characters |
| Privacy policy | Publisher Privacy Policy | Published at the address above; three additions await approval ([privacy review](PRIVACY_REVIEW.md)) |
| Version and its description | Version Number, Version Description | Draft, for 1.0.0 |
| Price | Price | The maintainer's decision |
| Compatibility and categories | Compatibility | To choose in the form |
| Publisher profile | First and last name, email, company URL, support contact | The maintainer's |

## Screenshot plan

No screenshot of the add-in in Fusion exists yet. They can only be made in
real Fusion, by the maintainer. The same captures serve the repository's
documentation ([`docs/SCREENSHOTS.md`](../SCREENSHOTS.md) lists those and
their file names), so one session can produce both sets.

**Limits (SO).** Up to 10 screenshots. SO's text recommends at most
2000 × 2000 pixels at 96 or 72 PPI and says 20 MB; the form pictured in the
same document says "Maximum upload size: 2 MB" and png, gif, jpg or jpeg.
Keeping every image under 2 MB and within 2000 × 2000 pixels satisfies both.
The Community Store's limit in `docs/SCREENSHOTS.md` is tighter (1 MiB): an
image that meets it can be used everywhere.

**Rules for every capture**

- Real Fusion and the real add-in, at the version being submitted. No
  mock-ups, no edited pixels beyond cropping.
- A synthetic design made for the purpose (a bracket, a knob), with a name
  such as *Bracket*. Never a real engineering design.
- A disposable GitHub repository made for the purpose, private, under an
  account whose name you are willing to show.
- No real email address, no personal folder path, no token, no other project
  names, no notifications or browser tabs from elsewhere. Use GitHub's
  "noreply" address as the Git email for the session, and a local folder
  whose path shows nothing private.
- Light theme and 100 % display scale, as `docs/SCREENSHOTS.md` asks; crop to
  the window or panel, so that text stays readable when the image is scaled
  down.
- PNG.

**Shot list**, in the order to show them in the listing:

| # | Shot | What must be visible | Also serves |
|---|---|---|---|
| 1 | Toolbar placement | The Design workspace with the ADD-INS panel open and **Push to GitHub** in it; the synthetic design behind | `toolbar-light.png` |
| 2 | Main dialog | The dialog for a saved repository: design name and version, repository, *Saves to*, a note typed in *What changed?*, **Back up now** enabled | `dialog-everyday.png` |
| 3 | Export format selection | *Files to include* with several formats selected and the STL settings showing | `dialog-formats.png` |
| 4 | First-time setup | *Set up a new GitHub repository…* with a test address pasted | `dialog-first-backup.png` |
| 5 | Progress | The progress window during a backup, with Cancel | `progress.png` |
| 6 | Success confirmation | The success summary: repository, branch and folder, commit, files, and the offer to open on GitHub | `summary-success.png` |
| 7 | GitHub history | The design's folder on GitHub with `HISTORY.md` open, showing several dated backups with notes | `github-folder.png` |
| 8 | A file's versions | A file's **History** page on GitHub | `github-history.png` |
| 9 | Restoration | The restored design open in Fusion after **File → Open** of a downloaded `.f3d`, named for example *Bracket (restored)* | `restored-design.png` |
| 10 | Check My Setup | A Check My Setup report with every line OK | `check-my-setup.png` |

Shots 1, 2, 3, 6, 7 and 9 are the minimum set. Shots 6 to 9 need at least
three backups of the design with different notes, which the acceptance
campaign produces anyway: capture them during it, from the campaign's
synthetic design and test repository.

**Captions**, if the form takes them: one plain sentence each, saying what
the user is looking at ("Type what changed and click Back up now").

**After capturing:** look at each image at full size for anything private
before uploading it. Criterion P6 compares the screenshots with the
candidate.

## Video outline (optional)

The form takes a link to a video on YouTube or Autodesk Screencast. None is
required. If one is made, about a minute, with no narration needed:

| Seconds | On screen | Caption |
|---|---|---|
| 0–8 | A synthetic design in Fusion; the pointer opens the ADD-INS panel | "Back up a Fusion design to your own GitHub repository" |
| 8–20 | The dialog; a note is typed; **Back up now** | "Type what changed. Click Back up now." |
| 20–30 | The progress window, Fusion still usable behind it | "The backup is sent in the background" |
| 30–38 | The success summary; **Yes** opens GitHub | "The add-in tells you where it went" |
| 38–50 | GitHub: the design's folder, then `HISTORY.md` with several entries | "Every version, with its date and your note" |
| 50–60 | A file's History; download; the design opens in Fusion | "Get any version back" |
| 60–65 | The icon and the repository's address | "Open source. Not affiliated with Autodesk or GitHub." |

The same rules as for screenshots apply to what may be on screen.

## Before pasting

1. Check each draft against the form's real limit. The lengths of the boxed
   drafts on 2026-12-06, counted in characters with line breaks as one each:

   | Draft | Length | Limit (SO) |
   |---|---|---|
   | Short description | 132 | Not known |
   | Short description, shorter form | 84 | Not known |
   | Full description | 3514 | 4000 |
   | Known limitations | 783 | 1000 |
   | Support information | 807 | 1000 |
   | Additional information | 1145 | 2000 |

2. Replace anything formal acceptance has changed: the version, the Fusion
   version tested, known limitations, and the restore sentence.
3. Read the listing's preview page before submitting; Autodesk's form shows
   one.
4. Record what was pasted: save the preview page as a PDF with the
   campaign's evidence.
