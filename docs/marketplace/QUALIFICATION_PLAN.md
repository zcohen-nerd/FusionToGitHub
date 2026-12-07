# Release qualification plan: from 0.9.6 to the Marketplace

The order of work from candidate 0.9.6 to a published listing on the Autodesk
Design and Make Marketplace, and what has to be checked at each point. Written
on 2026-12-06 for the maintainer.

It adds to the existing acceptance records; it replaces none of them:

- the criteria are in [`tests/ACCEPTANCE_MATRIX.md`](../../tests/ACCEPTANCE_MATRIX.md),
  generated from `tests/acceptance/criteria.csv`;
- the run order, step by step, is [`tests/MANUAL_CHECKLIST.md`](../../tests/MANUAL_CHECKLIST.md);
- results are recorded in `criteria.csv` and rendered with
  `python scripts/acceptance.py render`. The generated files are never edited
  by hand.

**State on 2026-12-06:** every criterion is *Not Run*. Nothing below has been
performed. Exploratory sessions are not acceptance results and are not
recorded as such.

- [The sequence](#the-sequence)
- [Why the gates are not circular](#why-the-gates-are-not-circular)
- [What changed in the criteria for 0.9.6](#what-changed-in-the-criteria-for-096)
- [Step 1: focused retest and start-up measurement](#step-1-focused-retest-and-start-up-measurement)
- [Step 2: decisions that can change the product](#step-2-decisions-that-can-change-the-product)
- [Stage A: before Autodesk submission](#stage-a-before-autodesk-submission)
- [Stage B: submission](#stage-b-submission)
- [Stage C: after Autodesk's review, before Marketplace publication](#stage-c-after-autodesks-review-before-marketplace-publication)
- [After publication](#after-publication)
- [What a change requires](#what-a-change-requires)
- [Evidence](#evidence)

## The sequence

| | What | Who | Ends when |
|---|---|---|---|
| 1 | Focused retest of 0.9.6 and the start-up measurement (one session, under an hour) | Maintainer | DEF-005 has a disposition; three start-up times are known |
| 2 | Decisions that can change the product (start-up, Publisher Agreement, questions to Autodesk, privacy wording, title) | Maintainer | Each is decided, and any resulting change is in a new candidate |
| A | Formal acceptance of the final candidate; risk dispositions; the release decision | Maintainer | Every mandatory criterion has a result and the maintainer has decided to release |
| B | Submission to Autodesk | Maintainer only | The form is submitted and its preview saved |
| C | Checks on the package Autodesk builds | Maintainer | Criteria Z1 to Z5 have results and the maintainer approves publication |

Steps 1 and 2 come first on purpose. Each of them can lead to a change in the
add-in's code, and a change in the code after formal acceptance means doing
acceptance again. Settling them first means acceptance is done once.

## Why the gates are not circular

Two releases are involved, and neither waits for something that waits for it.

- **The GitHub release (1.0.0)** needs Stage A and nothing from Autodesk.
  Criteria Z1 to Z5 are marked *if available*: they can only run on a package
  that Autodesk has built, so they do not hold back a release that Autodesk
  has not seen.
- **The Marketplace listing** needs Stage A, then B, then C. Stage C tests
  what Autodesk built from the released files; it does not reopen Stage A.

**One decision is the maintainer's:** whether the GitHub release is published
before the submission, or held until Autodesk has reviewed it.

| | GitHub first (recommended) | Both together |
|---|---|---|
| How | Merge, tag and publish 1.0.0 after Stage A. Submit the same files to Autodesk. | Submit after Stage A from the release commit. Publish on GitHub when Autodesk approves. |
| The listing's links | Show 1.0.0 from the day of submission: they point at the `main` branch | Show whatever `main` holds while Autodesk reviews: a candidate's documentation, unless the release is merged without being published |
| If Autodesk asks for a change | It ships as 1.0.1 on both channels | 1.0.0 changes before anyone has it, and acceptance of the changed parts is repeated before either release |
| Waiting | None for GitHub users. Autodesk's stated review time is up to two weeks | Everyone waits for Autodesk |
| Meaning of "1.0" | 1.0.0 exists before it is on the Marketplace | 1.0.0 appears on both at once |

The recommendation follows from the first three rows. The last row is the
argument for the other choice, given that the Marketplace is the goal of
version 1.0. Either way, a version that Autodesk has is never changed: a
changed file gets a new version number (MP-10).

## What changed in the criteria for 0.9.6

The matrix has 125 criteria, 110 of them mandatory. None was removed or
weakened. Added or amended, each for a stated reason:

| Criterion | Change | Reason |
|---|---|---|
| I8 (mandatory) | New: after the backups of step 9, the log has no false failure line, and every summary and question appeared once | DEF-005 |
| P3 (mandatory) | Amended: the start-up time is measured Autodesk's way, three times, and compared with Autodesk's target | Marketplace requirement MP-07 |
| P5 (mandatory) | New: the submission package has the release ZIP's add-in files, byte for byte | Marketplace packaging; one application, two channels |
| P6 (mandatory) | New: the listing's text and screenshots are true of the candidate | Marketplace requirements MP-14, MP-16, MP-19 |
| Z1 to Z5 (if available) | New: clean install, two copies, upgrade from a hand-installed copy, uninstall, help page and privacy link, all on Autodesk's package | Marketplace installation and upgrade; Stage C |

P3's expected result is a recorded measurement and a comparison, not a pass
mark for being under 0.005 seconds. A result above the target is a finding
that the maintainer decides on before submission
([startup performance](STARTUP_PERFORMANCE.md)).

## Step 1: focused retest and start-up measurement

One session in Fusion with 0.9.6.

1. [`tests/live/RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md): the
   retest for DEF-005. It records no Pass or Fail.
2. In the same session, the measurement in
   [startup performance](STARTUP_PERFORMANCE.md). Done now, it is a
   preliminary figure on which to decide; criterion P3 repeats it on the
   final candidate for the record.

**Stop conditions** are in the retest itself. In short: a summary that never
appears, a question that cannot be answered, a backup that nobody started, or
anything sent to a repository other than the test one.

**Outcome:** the maintainer decides whether DEF-005 becomes *Verified*. Until
then it is *Fixed*.

## Step 2: decisions that can change the product

Each of these could require a change to the add-in's files. Decide them
before formal acceptance. The full list of maintainer decisions, including
those that cannot change the product, is in
[maintainer actions](MAINTAINER_ACTIONS.md).

| Decision | Why it comes before acceptance |
|---|---|
| **Start-up time.** With the three measurements: submit as it is and ask Autodesk whether the figure is enforced, or change how the add-in starts | A change to start-up is a change to the lifecycle code |
| **The Publisher Agreement.** Create the publisher account, read the agreement, and decide whether to accept it | It outranks the published guidelines and may contain a requirement that nothing here anticipates. Reading it is not accepting it |
| **Two questions to Autodesk** (appsubmissions@autodesk.com): does Autodesk build the bundle and its `PackageContents.xml` from plain add-in files, and is the load-time figure a condition of acceptance | The first could add files to the package; the second decides the item above |
| **The wording of the two-copies warning** ([packaging](PACKAGING.md#two-copies-installed)) | It is a string in the add-in |
| **Privacy additions A, B and C** ([privacy review](PRIVACY_REVIEW.md#proposed-additions)) | Documentation only, but the policy the listing links to should be final before the listing is written |
| **Title and platform (Windows only)** | The listing and the form depend on them |

If any of these changes a file in the package, the result is a new candidate
(0.9.7, release candidate 8) and step 1 is repeated for the part that
changed ([what a change requires](#what-a-change-requires)).

## Stage A: before Autodesk submission

Formal acceptance of the final candidate, as the acceptance records already
define it. This plan adds only the order and the Marketplace items.

**Entry conditions**

- Steps 1 and 2 are done.
- The candidate is the one intended for release: no known change is waiting.
- CI is green on its commit.

**The campaign**

Follow [`tests/MANUAL_CHECKLIST.md`](../../tests/MANUAL_CHECKLIST.md), steps
0 to 19, in order. It is arranged so that each step starts from the state the
one before it left: the same test designs (from `FTG_TestDesigns`) and the
same disposable repositories (`ftg-live-…-a`, `-b` and `-protected`) serve
the whole campaign. Do not rebuild them between steps.

Marketplace items inside the campaign:

| Step | Item | Note |
|---|---|---|
| 9 | I8 | Read the log once, after the step's backups |
| 15 | W5, and the listing's screenshots | One capture session for both sets ([shot list](LISTING.md#screenshot-plan)). The designs and backups made in steps 3 to 9 are what the shots need |
| 16 | P3 | On a clean installation, as the step already arranges. Record Fusion's build number here; the listing's compatibility field needs it |
| 16 | U15 | Git absent. Marketplace users are the ones most likely to meet it |
| 19 | P5, P6 | On the release package. P6 is the last thing before submission |

**Stop conditions for the campaign**

- A backup reaches a repository other than the test one, or a token appears
  in a log, a message or a repository: stop, and do not continue with any
  later step.
- Fusion hangs or loses work.
- A mandatory criterion fails in a way that blocks the steps after it.

Otherwise record the failure, with its evidence, and go on: one campaign that
finds five defects is worth more than five campaigns that find one each.

**Exit conditions**

1. Every mandatory criterion has a result. *Not Run* is not a result. A
   criterion that is *if available* and could not be run says why.
2. Every failure is in the [defect register](../../tests/DEFECT_REGISTER.md)
   with a disposition by the maintainer.
3. The maintainer has given each open risk a formal disposition, R-21 and
   R-29 among them, and R-11 as far as it can be judged before Autodesk's
   review ([risk register](../RISK_REGISTER.md)).
4. The maintainer decides to release.

**Then, for the GitHub release:** the steps in
[CONTRIBUTING → Releasing](../../CONTRIBUTING.md#releasing). The version
becomes 1.0.0, which changes the version's text in two files of the package
and nothing else; [what a change requires](#what-a-change-requires) says what
is repeated for that.

## Stage B: submission

Only the maintainer can do this, and nothing in this repository does it.

**Entry conditions**

- Stage A's exit conditions are met.
- The Publisher Agreement has been read and accepted by the maintainer.
- Price, title, platform, publisher identity and support contact are decided.
- The pages the listing links to (`main` branch) describe the version being
  submitted, or the maintainer has chosen "both together" knowing that they
  do not yet.

**Steps**

1. Read Autodesk's sources again ([index](README.md#sources)): they were
   read on 2026-12-06 and can change.
2. From the release commit:
   `python scripts/package.py stage-marketplace --out dist/marketplace --expect-version <version>`.
   Keep the archive's SHA-256.
3. Fill in the form from the [listing](LISTING.md). Check the drafts against
   the form's real limits. Operating system: Win64.
4. Upload the archive, the icon and the screenshots.
5. Save the form's preview page as a PDF.
6. Submit.

**Stop conditions**

- The form asks for something this preparation did not find (a field, a
  declaration, a file). Stop, record it, and decide before submitting.
- The agreement or the form asks for a commitment about data, support,
  warranty or license that the project's documents do not make.

**Evidence:** the archive's name, size and SHA-256; the commit; the preview
PDF; the date of submission; Autodesk's confirmation.

## Stage C: after Autodesk's review, before Marketplace publication

Autodesk reviews the submission, builds the final package, and asks the
publisher to review it. The publisher can download the unpublished package
from the publisher pages.

**Entry condition:** Autodesk has made its package available.

**Steps**

1. Download Autodesk's package. Record its file name, size and SHA-256.
2. **Compare its add-in files with the release ZIP's.** Autodesk may wrap
   the files in a bundle and add its own; that is expected. A difference
   inside one of the add-in's own files is not.
3. Run step 20 of the checklist: criteria Z1 to Z5. Z1 and Z4 need a Windows
   account, or a computer, that has no copy of the add-in.
4. Read the listing as Autodesk will show it.
5. Tell Autodesk the result. Approve publication only if the conditions
   below are met.

**Stop conditions:** do not approve publication if

- one of the add-in's files differs from the release;
- installing does not give a working add-in with one button (Z1);
- upgrading from a hand-installed copy loses settings or a stored token
  (Z3);
- uninstalling removes user data: the settings file, the log, a local
  repository folder (Z4);
- the listing or the help page says something untrue, or the privacy link is
  missing (Z5).

**Exit conditions**

1. Z1 to Z5 have results; any that could not be run says why, and the
   maintainer accepts that.
2. The maintainer approves publication.
3. R-11 gets its disposition from the maintainer once the listing is
   published. It is not closed before that.

If Autodesk asks for a change to the files: make it as a new version
(1.0.1), with [what a change requires](#what-a-change-requires), release it
on GitHub too, and submit again. The two channels carry the same files at
every version.

## After publication

- **Every later version** goes the same way: release on GitHub, build the
  submission package from the release commit, submit, and run Z1, Z3 and Z5
  on Autodesk's package before approving it. Add Z2 and Z4 when the installer
  or the add-in's start-up or shutdown changed.
- **Each submission needs a new version number** (MP-10). A change to the
  description alone is published without review; a change to the file, the
  price type or the compatibility is reviewed, and the published version
  stays until then (MP-11).
- **Keep the two channels at the same version.** A user with both an old
  hand-installed copy and a Marketplace copy is the case criterion Z2 covers.
- **Add to the documentation what Stage C showed:** a Marketplace section in
  `docs/INSTALL.md`, and the Marketplace way of uninstalling in
  `PRIVACY.md`. Describing them before seeing the installer would be
  guessing.
- **When Fusion is updated:** Autodesk expects a listed product to work with
  the latest version. Run the smoke test below on each new Fusion version
  and update the listing's compatibility.

## What a change requires

"The package" means the files in the release ZIP.

| What changed | Automated | In Fusion |
|---|---|---|
| **Documentation or listing text only.** No file of the package | Documentation checks | Nothing. P6 again if the listing changed after it was run |
| **Packaging only.** The build script, the help file, the package's file list; every add-in file byte-identical to the accepted candidate's (compare with `same_addin_files` in `scripts/package.py`) | Full CI, including package validation | **The smoke test** below, on the new package. Then P1 and P5 |
| **The version number only** (for example 0.9.x to 1.0.0): the manifest and the version constant | Full CI; `check_release.py --tag` | **The smoke test**, and step 19 (P1, P2, P4, P5, P6) on the release package |
| **A string shown to the user**, no logic | Full CI | The smoke test, and the criteria that quote that string |
| **Code in the add-in** | Full CI, with a regression test for the change | The criteria traced to the changed module ([traceability](../audit/V1_Traceability_Matrix.md)), the smoke test, and step 19. **All mandatory criteria again** if the change touches how the add-in starts and stops, the background worker and its messages, where a backup is sent, or credentials. In doubt, all of them |

**The smoke test** (about fifteen minutes), the least that is done for any
new package:

1. Check the ZIP's SHA-256 and run `python scripts/package.py validate` on
   it.
2. Install it over the previous candidate, as the installation guide says.
   Start Fusion. One button; the log's "Loaded and running" line has the new
   version.
3. One backup of a test design to the test repository, with a question
   answered (a design with a linked component gives one). A summary appears;
   the commit is on GitHub.
4. Start a backup and cancel it. The message says what happened, and GitHub
   agrees.
5. Stop the add-in and run it again in the same session. One button.
6. Search the log for ERROR lines.

Stop if any of these is not as described. The smoke test supports a decision
that nothing broke; it is not acceptance and marks no criterion.

## Evidence

Kept outside the repository, in the campaign's evidence folder
(`%USERPROFILE%\FTG-Live-Evidence\`), as the checklist already asks. Nothing
with a real design, a real repository name, a token or a personal path goes
into the repository or a pull request.

| For | Keep |
|---|---|
| Every step | The candidate's version and commit, Fusion's build, the date; what `scripts/live/collect_diagnostics.py` collects when something goes wrong |
| P3 | The three `ran script` lines, and the comparison add-ins' lines |
| I8 | The lines found, or the fact that none was |
| P5 | Both archives' SHA-256 and the comparison's output |
| P6, W5 | The screenshots, and the listing text as checked |
| Stage B | See that stage |
| Stage C | Autodesk's package's SHA-256, the file comparison, the results of Z1 to Z5 |
