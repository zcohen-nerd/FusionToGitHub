# Marketplace compliance matrix

As of candidate 0.9.6, from Autodesk's material read on 2026-12-06. Source
keys (FG, GS, PC, PG, FAQ, SO, MCP) are explained in the
[folder's README](README.md#sources).

**Class:** *Mandatory* is what Autodesk states as a rule or a required form
field. *Recommended* is what Autodesk recommends. *Optional* is offered, not
asked for. Whether Autodesk enforces a rule as written is not known for any
of them.

**Status:** *Met* means there is evidence for it now. *Met in draft* means
the material exists and awaits the maintainer's approval or use. *Partly
evidenced* means automated tests or an exploratory session support it, and
the formal check in Fusion has not been run. *Open* means it depends on
something not yet done or decided. *Not assessed* means the source could not
be read. *Not applicable* is explained in the row. No row claims compliance
on the strength of something that was not checked.

**Owner:** *M* the maintainer, *A* the assistant (on the maintainer's
authorization), *Autodesk*.

## Summary

| Status | Requirements |
|---|---|
| Met | MP-08, MP-10, MP-12, MP-17, MP-18, MP-19 |
| Met in draft | MP-06, MP-14, MP-15, MP-16 |
| Partly evidenced | MP-02, MP-05, MP-13 |
| Open | MP-03, MP-04, MP-07, MP-09, MP-11, MP-20, MP-21, MP-22, MP-26, MP-27 |
| Not assessed | MP-01, MP-23 |
| Not applicable | MP-24, MP-25 |

## The agreement, compatibility and stability

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-01 | The Publisher Agreement holds the complete requirements and takes precedence over the guidelines. It is accepted ("I agree") before a product can be submitted. | FG, SO | Mandatory | Yes | The agreement is shown only to a signed-in publisher and was not read. FAQ refers to its sections 1.8 and 4.3 (fees; none is charged at present) and its Exhibit A (minimum license terms). | **Not assessed** | Read the agreement before accepting it. Report anything in it that contradicts this matrix, especially on licensing, open-source code, fees and data. | Reading it | M |
| MP-02 | The product must be relevant to and usable with the latest version of Fusion. Marking a product compatible means the publisher has tested it with that product and can support it. | FG, PG, SO | Mandatory | Yes | 0.9.4 and 0.9.5 were run in Fusion (with Python 3.14) on 2026-12-06 in exploratory sessions: the add-in started and a backup reached GitHub. The Fusion build was not recorded. No formal acceptance criterion has been run. | Partly evidenced | Run the acceptance campaign on the Fusion build current at that time and record the build. | Acceptance steps 2 to 16; criterion P6 | M |
| MP-05 | The product should be stable and must not change Fusion's behavior in a way Autodesk finds unsuitable. Autodesk's examples include causing data loss. | FG | Mandatory | Yes | The add-in only exports; it does not modify the design. Git runs on a background thread. Every export is checked before anything is sent. History on GitHub is never rewritten. Automated suites cover these. DEF-001 to DEF-004 were verified in Fusion; DEF-005 is fixed and awaits its retest. | Partly evidenced | Focused retest of 0.9.6, then the acceptance campaign. | [Retest](../../tests/live/RETEST_0_9_6.md); acceptance workflows 10, 11 and 14 | M |
| MP-17 | The product must not use Autodesk API calls that are not in the product's documentation. | PG | Mandatory | Yes | The members of Fusion's API that the add-in uses were compared with the API definitions installed with Fusion in the review for 0.9.3, and `tests/unit/test_fake_contract.py` holds the test stand-ins to them. No text command is used: the undocumented `data.fileExport f3z` was considered and rejected (risk R-06). | Met | None. Repeat the comparison if a later change uses a new API member. | `test_fake_contract.py`; code review | A |

## Installation and packaging

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-03 | Autodesk strongly recommends its standard installer, which Autodesk creates from the submission, for Windows or Mac according to the platforms submitted. Fusion apps are installed per user. | FG, FAQ, SO | Recommended | Yes | The add-in has no installer and needs none: it is a folder of files that runs from any location ([packaging](PACKAGING.md)). In the form's Installation/Uninstallation field Autodesk asks for the words "standard text" when its installer is used. FG says the install needs administrator rights; the Japanese page says it does not. | Open | Use Autodesk's installer. Test the package Autodesk sends back. | Criteria Z1 to Z4 | Autodesk builds it; M tests it |
| MP-04 | The operating system is chosen for each submission (Win64, Mac OS and others). A product with a separate package per system is submitted once per system. | SO | Mandatory | Yes | Windows is supported. macOS is experimental and has never been run in Fusion; offering it on the Marketplace would widen the supported platforms, which is not authorized. | Open | Submit for Win64 only, unless the maintainer decides otherwise. The manifest's `supportedOS` stays `windows\|mac` for the GitHub package. | Decision | M |
| MP-09 | The installed add-in must be in a `.bundle` folder that contains `PackageContents.xml` and a `Contents` subfolder, in the per-user `Autodesk\ApplicationPlugins` folder (FG writes the folder name both with and without a space). | FG | Mandatory for the installed product | Yes | Autodesk's material does not say who writes the bundle. FAQ says Autodesk creates the installer and "can help you create" `PackageContents.xml`. SO asks for "your installer, your zipped app files, or PDF files". No sample `PackageContents.xml` for Fusion is published in any source read, and FG and its Japanese page disagree on whether the `.manifest` goes in the bundle's root or in `Contents`. A bundle was therefore not written: it could not be checked against anything. The add-in's files do not depend on their folder's name or place. | Open | Submit the application files and the help file in one ZIP (MP-12). Ask Autodesk at submission whether it needs a bundle from the publisher; if so, build it from Autodesk's template as a packaging-only change. | Autodesk's reply; criteria Z1 and Z2 | M asks; A packages |
| MP-10 | Each submission must have an updated version number. The version is given in the form and, in a bundle, in `PackageContents.xml`. | FG, FAQ | Mandatory | Yes | The version is defined once, in the manifest. `scripts/check_release.py` and the `T_VERSION` test hold the other places to it. | Met | A change after submission gets a new version number (MP-11). | `check_release.py` | A |
| MP-11 | Any change to the product after submission must be resubmitted for review. A change to the description alone is published without review; a change to the file, the price type or the compatibility is reviewed, and the published version stays until then. | PG, SO | Mandatory | Yes | Described in the [qualification plan](QUALIFICATION_PLAN.md#after-publication). | Open | Follow the plan for every later version. | The plan | M |
| MP-12 | The product files are submitted as one ZIP (no self-extracting executable), at most 600 MB, and Autodesk asks for the application and a help file (txt, doc, html or pdf) in it. | SO | Mandatory | Yes | `python scripts/package.py stage-marketplace` builds that archive from a commit: the release ZIP's add-in folder, byte for byte, and the quick start beside it. It is validated, and the integration suite checks it. About 0.12 MB. | Met | Build it from the commit that passed acceptance. | Criterion P5 | A |
| MP-13 | A product that is difficult to install, uninstall or maintain can be rejected. | PG | Mandatory | Yes | Settings, logs and stored tokens are outside the add-in's folder, so replacing or removing the add-in keeps them. A second installed copy gets a warning and no second button. Git, a prerequisite the user installs, is reported as missing with a download link when the dialog first opens. [Packaging](PACKAGING.md) lists what remains unknown. | Partly evidenced | Test Autodesk's package: install, two copies, upgrade, uninstall. | Criteria Z1 to Z4; W1, W4, K6, U15 | M |

## Startup and the user interface

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-07 | "Keep your load time under 0.005 seconds." `run()` should only connect command events, and libraries should be loaded when the command runs. | FG | Mandatory as written | Yes | Not measured Autodesk's way. The add-in's own log from Fusion (0.9.4, 2026-12-06) shows 0.027 s from its first start-up line to "Loaded and running", without the time to import the entry module. That is one observation of a manual start and not the figure Autodesk reads. | **Open; probably not met** | Measure it ([procedure](STARTUP_PERFORMANCE.md)). If it is above the target, the maintainer decides between a bounded change to start-up, which needs a new candidate, and asking Autodesk how the figure is applied. | Criterion P3 | M measures; A changes code only if authorized |
| MP-08 | Put commands in a logical place. Do not create a toolbar panel; use an existing one, or the Add-Ins panel. | FG | Mandatory | Yes | The button is added to Fusion's own Add-Ins panel (`SolidUtilitiesAddinsPanel`, or `SolidScriptsAddinsPanel` where the first does not exist). The add-in creates no panel or tab. The log of 2026-12-06 shows the second panel being found and used. The button is promoted to the toolbar by default and a user's own choice is kept; FG says users can promote commands themselves and does not forbid a default. | Met | None. If Autodesk objects to the default promotion, turning it off is a one-line change. | Criteria U3, K4; the log | A |

## Documentation, support and listing

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-06 | The submission form produces a quick-start help page that ships with the download. "General Usage Instructions" is a required field, and Autodesk asks for instructions that are clear and actionable. | FG, FAQ, SO | Mandatory | Yes | [Quick start](QUICK_START.md), written for the form and included in the staging archive. | Met in draft | Paste it into the form. Read the page Autodesk generates. | Criterion Z5 | M |
| MP-15 | "Support Information" must say how a customer can contact the publisher (at most 1000 characters). The publisher profile needs a support contact. | SO | Mandatory | Yes | [Listing](LISTING.md#support-information) points to the project's issue tracker and `SUPPORT.md`. Which contact is public is the maintainer's choice. | Met in draft | Choose the support contact for the publisher profile. | Criterion Z5 | M |
| MP-16 | Supporting material must be consistent, name Autodesk products correctly, cite Autodesk's trademarks correctly, and not suggest that Autodesk supplies or endorses the product. | PG | Mandatory | Yes | The documentation check rejects the old product name outside folder paths. The README, `SUPPORT.md` and the listing draft carry a trademark and non-affiliation statement. Autodesk's trademark guidelines themselves were not read, and neither was GitHub's policy on using its name in a product title. | Met in draft | Read both policies before choosing the listing title ([listing](LISTING.md#title)). | Criterion P6 | M |
| MP-20 | Listing assets. Icon: required; 120 × 120 pixels recommended; png, gif or jpg; at most 2 MB. Screenshots: up to 10; SO's text recommends at most 2000 × 2000 pixels and 20 MB, while the form shown in SO says at most 2 MB each. Video: optional link. Description: 4000 characters. Additional information: 2000. Known issues: 1000. | SO | Mandatory (icon); Optional (the rest) | Yes | `branding/png/icon-120.png` is 120 × 120 and under 2 KB. No screenshot of the add-in in Fusion exists yet. The icon guidelines could not be downloaded; SO says icons that are too small or illegible are not considered, and its sentence about borders is unclear. Drafts in the [listing](LISTING.md) fit the stated lengths. | Open | Capture the screenshots ([plan](LISTING.md#screenshot-plan)), each under 2 MB to satisfy both limits. Read the icon guidelines once signed in. | Criteria W5, P6 | M |
| MP-22 | Choose the compatible Autodesk products and versions, and up to four categories for each (at least one). | SO | Mandatory | Yes | The category list for Fusion is shown only in the form. | Open | Choose from the form's list; [suggestions](LISTING.md#keywords-and-categories). | The form's preview | M |

## Privacy, data and licensing

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-14 | A desktop app needs a publisher privacy policy. "Every app must include a link to its applicable privacy policy in the app description and within the app itself." The policy must identify the data collected, how, and all uses; confirm that third parties give the same protection; explain retention and deletion; and say how users revoke consent or ask for deletion. | GS | Mandatory | Yes | `PRIVACY.md`. In the add-in: **Help & Privacy → Privacy Policy…**. The listing draft carries the link. The four points are assessed in the [privacy review](PRIVACY_REVIEW.md), which proposes three additions for the maintainer's approval. | Met in draft | Approve or change the proposed wording. | Criteria G2, Z5 | M |
| MP-19 | A product must not gather confidential customer data without permission, and its internet communication must be consistent with Autodesk's guidelines. | PG | Mandatory | Yes | The add-in has no server and no telemetry. Its only network use is Git talking to the repository the user configured, after the user clicks **Back up now** (or **Check My Setup…**). Before the first backup to a repository it explains that the design is published there and asks. It checks where a backup would be sent and refuses anything but the saved repository. | Met | The live checks of these safeguards are part of the acceptance campaign. | Acceptance workflow 12 | M |
| MP-18 | The product must not make an Autodesk product subject to open-source license terms (Autodesk's examples are GPL and LGPL). | PG | Mandatory | Yes | The add-in is under the MIT license, which places no condition on other software. It contains no third-party code and no Autodesk code; Fusion's API definitions are not redistributed. Git is installed by the user and is not bundled. | Met | Confirm against the Publisher Agreement's wording (MP-01). | Reading it | M |
| MP-23 | Autodesk supplies a standard end-user license. A publisher's own license must not contradict it and must contain the minimum terms of the agreement's Exhibit A. The standard installer cannot show a custom license. | FAQ | Mandatory | Yes | The package contains the MIT `LICENSE` file. Whether MIT together with Autodesk's standard license satisfies Exhibit A is a legal question that needs the agreement. The license is not being changed. | **Not assessed** | Read Exhibit A. Decide whether anything is needed besides the `LICENSE` file. | Reading it | M |
| MP-27 | Autodesk tells the publisher about downloads by email and lets the publisher export download records, which contain customer information. | FAQ, SO | Consequence, not a rule | Yes | This would be the first time the maintainer receives data about users. The privacy policy says today that the maintainer receives nothing. | Open | Choose the notification setting. Approve the privacy wording for Marketplace downloads ([privacy review](PRIVACY_REVIEW.md#what-autodesk-gives-the-publisher)). | Decision | M |

## Commercial terms and the review

| ID | Requirement | Source | Class | Applies | Evidence | Status | Action | Verified by | Owner |
|---|---|---|---|---|---|---|---|---|---|
| MP-21 | Choose free, trial, paid or subscription. A PayPal account is needed only to charge. Autodesk charges no fee to publish at present. | GS, FAQ, SO | Mandatory choice | Yes | The add-in is free and open source on GitHub. No price is assumed for the Marketplace. | Open | Decide the price type. | Decision | M |
| MP-26 | Autodesk reviews the submission (SO: a reviewer makes contact within 24 to 48 hours; the form says review and approval can take up to two weeks), builds the final package and asks the publisher to review it. The publisher can download the unpublished package to test it. | SO, GS | Mandatory process | Yes | Not started; submitting is not authorized. | Open | After submission, test the package Autodesk built before agreeing to publication. | Criteria Z1 to Z5 | M |

## Not applicable

| ID | Requirement | Source | Why it does not apply |
|---|---|---|---|
| MP-24 | MCP server publishing: an MCP Tool Manifest and a Publisher Declaration Form. | GS, MCP | These are for products that expose tools to AI assistants through the Model Context Protocol. The add-in exposes none. That AI tools helped develop it is not what the requirement is about. |
| MP-25 | An APS Client ID; an IPN listener URL. | GS | The first is for Forma and BIM 360 apps. The second is optional and concerns payment notifications. |

Requirements written for AutoCAD, Revit, Inventor and other products
(certification, for instance, which SO limits to Inventor and Vault apps)
were not carried over to Fusion.
