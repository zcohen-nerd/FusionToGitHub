# 0.9.6 implementation report: 1.0.0 release candidate 7

**Date:** 2026-12-07 (begun 2026-12-06)
**Branch:** `release/0.9.3-audit-corrections`. Pull request #29, which carried
this branch up to 0.9.5, was merged into `main` by the maintainer on
2026-12-06 (2026-12-07, 01:18 UTC), so 0.9.6 is in a new draft pull request from the same branch.
**Basis:** the maintainer's assignment "0.9.6 Stabilization and Autodesk
Marketplace Readiness" of 2026-12-06; the maintainer's verification of
DEF-002 to DEF-004 in 0.9.5 (commits `70c523a` and `bdece54`); the
maintainer's decision of 2026-12-06 that 1.0 is to be published on the
Autodesk Design and Make Marketplace.

This report is a snapshot. The current state of each risk is in the
[risk register](../RISK_REGISTER.md), of each defect in the
[defect register](../../tests/DEFECT_REGISTER.md).

- [1. Summary](#1-summary)
- [2. What was and wasn't done](#2-what-was-and-wasnt-done)
- [3. DEF-005](#3-def-005)
- [4. Marketplace preparation](#4-marketplace-preparation)
- [5. Files changed](#5-files-changed)
- [6. Verification](#6-verification)
- [7. The candidate and the five packages](#7-the-candidate-and-the-five-packages)
- [8. Decisions and deviations](#8-decisions-and-deviations)
- [9. What remains unverified](#9-what-remains-unverified)
- [10. What happens next](#10-what-happens-next)

## 1. Summary

- **DEF-005 is corrected.** The add-in no longer treats a false result from
  Fusion's `fireCustomEvent` as proof that a message was lost. It is *Fixed*,
  not *Verified*: the correction has not run in Fusion.
- **The correction is covered by regression tests,** most of which fail or
  cannot run on the 0.9.5 source, and was reviewed independently. The review
  found nothing critical or high.
- **Why Fusion gave the false result is not known.** It was seen once and
  cannot be reproduced outside Fusion. The correction does not depend on the
  cause.
- **The Autodesk Marketplace track is reinstated** as a requirement of 1.0.
  Autodesk's published requirements were read and recorded with their
  sources. The submission is prepared, not made.
- **The packaging needs no change to the add-in and no custom installer.**
  Autodesk builds the installer from the submitted files. One new command
  builds the submission package from the same files as the GitHub release.
- **One Autodesk requirement is probably not met:** a load time under 0.005
  seconds. It has not been measured Autodesk's way. Nothing was changed for
  an unmeasured target.
- **Nothing was merged, tagged, published or submitted by this work.** The
  maintainer merged pull request #29 (0.9.5) into `main`; 0.9.6 is not on
  `main`. No risk was accepted or closed. No formal criterion was marked.
  R-21 and R-29 are open.

## 2. What was and wasn't done

| Assignment | Done |
|---|---|
| WP-A: correct DEF-005 | §3 |
| WP-B: reinstate the Marketplace track; requirements review | §4.1; [compliance matrix](../marketplace/COMPLIANCE_MATRIX.md); R-11 updated, open |
| WP-C: packaging and installation | §4.2; [packaging](../marketplace/PACKAGING.md) |
| WP-D: start-up performance | §4.3; [startup performance](../marketplace/STARTUP_PERFORMANCE.md) |
| WP-E: privacy and security | §4.4; [privacy review](../marketplace/PRIVACY_REVIEW.md) |
| WP-F: listing materials | §4.5; [listing](../marketplace/LISTING.md), [quick start](../marketplace/QUICK_START.md) |
| WP-G: qualification plan | §4.6; [qualification plan](../marketplace/QUALIFICATION_PLAN.md) |
| WP-H: verification | §6 |
| Candidate 0.9.6 | §7 |
| Maintainer action list | [Maintainer actions](../marketplace/MAINTAINER_ACTIONS.md) |

**Not done, because not authorized:** merging; tagging; a GitHub release; a
submission to Autodesk; registering or accepting anything with Autodesk;
price, license or platform decisions; acceptance or closure of any risk;
marking any formal criterion; new features; changes to repository settings.

**Not done, by choice, and why:** a `PackageContents.xml` and bundle (§4.2);
any change to how the add-in starts (§4.3); any change to the privacy
policy's substance (§4.4).

## 3. DEF-005

### 3.1 What the evidence shows

The only evidence is the add-in's log from the exploratory session with
0.9.4 on 2026-12-06. No further diagnostics were collected after the retest
of 0.9.5.

| | |
|---|---|
| **Confirmed by the log** | One ERROR line, "The push finished but its result couldn't be passed to Fusion: done", and 8 milliseconds later the line "Push finished", which only the main thread writes when it handles that same result. So `fireCustomEvent` returned false (or raised) for a `done` message that Fusion then delivered. It happened once, for one backup, of a design with a linked component |
| **Inferred from the source** | What 0.9.5 does with such a report in other places: a question is counted as No at once, although Fusion may still show it, to a worker that is no longer waiting; the bridge forgets the job, so a result that arrives late finds nothing and its summary is never shown; a result that really is lost leaves no trace but the log line |
| **Not known** | Why Fusion returned false; how often it does; whether it does so for messages other than `done`; whether an event reported as not queued can also really be lost |
| **Depends on real Fusion** | Whether the correction behaves there as in the tests; whether the situation occurs again at all |

Autodesk documents the return value as "true if the event was successfully
added to the event queue". The observation contradicts the natural reading
of that sentence. The 8 milliseconds are one measurement, not a bound, and
nothing in the correction relies on them.

### 3.2 The cause in the add-in

The worker's `post` returned what `fireCustomEvent` returned, and three
places took a false as final:

1. `PushWorker.ask`: a question reported as not sent was answered No
   immediately.
2. The end of `PushWorker.run`: a result reported as not sent was logged as
   an error and otherwise dropped.
3. `WorkerBridge`: on the same report the bridge forgot the job, so that
   the add-in would not stay "busy" forever. A result arriving afterwards
   was ignored.

Each was a reasonable reading of the documentation. Together they made one
unverified answer from Fusion decide what the user was told.

### 3.3 The correction

The background-worker architecture is unchanged: one worker thread that
never calls Fusion, one custom event, messages as JSON. No new messaging
mechanism was added. The change is in what a false report is allowed to
decide: nothing.

**In the worker (`src/push_worker.py`)**

- Every message already carried `job` and an increasing `seq`. A question
  or a last message that is sent again keeps its `seq`.
- **Acknowledgements.** The main thread calls `question_shown(id)` before it
  asks a question and `result_received()` when it has the last message.
  These are ordinary method calls into the worker, guarded by its lock; they
  are the worker's only proof of delivery.
- **A question reported as not sent** is sent again every second until
  Fusion takes it, the main thread shows it, it is answered, or a cancel or
  a shutdown releases it. After 30 seconds without any of these it is
  withdrawn and counts as **No**. It never counts as Yes.
- **A last message reported as not sent** is kept in `terminal` and sent
  again every second until Fusion takes it or the main thread has it. After
  30 seconds `terminal_delivered` becomes false and the result stays on the
  worker.
- **The first answer stands.** A question released as No by a cancel or a
  shutdown cannot be turned into Yes by an answer that arrives afterwards.
- **Warnings and errors** are not sent again, because the push does not wait
  for them. Those reported as not sent are kept, and the main thread shows
  the ones it never received before the result that refers to them.
- **The log.** One line of information per push counts the sends reported as
  not sent, by message type. A result that is being sent again is a warning.
  An error is logged only for a result with no sign of arrival after the
  full wait. The wording is "reported as not sent" throughout, because the
  worker cannot tell Fusion's false from an unregistered event or a raising
  call.

**On the main thread (`src/fusion_bridge.py`, `src/Push_To_GitHub.py`)**

- **Each message is handled once.** The bridge remembers the `seq` values it
  has handled for the current job and ignores copies.
- **A late or withdrawn question is not asked.** Before showing a question
  the bridge calls `question_shown`; the worker answers whether anyone is
  still waiting for it.
- **A kept result is collected.** `collect_lost_result()` reports a result
  that no event brought. It runs when the dialog is opened and when a backup
  or a setup check is started. If the event turns up afterwards, it finds no
  job and is ignored.

The two durations are `DELIVERY_RETRY_SECONDS` and `DELIVERY_GRACE_SECONDS`.
They are bounds chosen by judgment so that nothing waits forever, not
claims about Fusion's timing.

### 3.4 The assignment's requirements

| Requirement | How it is met |
|---|---|
| No definitive failure on a false return alone | A false return starts re-sending; the error line needs 30 seconds without any sign of arrival |
| Recognize results delivered afterwards | `result_received()`; the log then says the result reached Fusion although reported as not sent |
| Never discard a valid result | It is kept in `terminal` until the main thread has it, by event or by `collect_lost_result()` |
| An undelivered or delayed question is not consent | Yes comes only from `answer(id, True)` for a question that is still pending; everything else is No |
| Fail closed | Timeout, cancel, shutdown, withdrawal and a raising `post` all give No; no backup is sent without the answer |
| No duplicate publication or confirmation | Copies share a `seq` and are handled once; a question is on screen at most once; the first answer stands |
| No unbounded waiting | Re-sending ends after `DELIVERY_GRACE_SECONDS`; the 10-minute limit for an answer is unchanged |
| Genuine delivery failures reported truthfully | The log says what is known ("no sign that … reached Fusion"), and the user gets the kept result at the next opportunity |
| Cancellation and shutdown preserved | Both end the waits at once; tests for a cancel and a shutdown with a message outstanding |
| Fusion API calls on their threads | The worker still calls nothing but `post`; the acknowledgements are calls from the main thread into the worker; `collect_lost_result()` runs on the main thread only |
| The progress dialog's lifecycle preserved | Unchanged code path: the window is closed before a prompt and by the result. The harness rule from 0.9.5 (no prompt over a progress window) applies to every new test |
| Not merely suppressing the log line | The line is gone because the condition it reported is no longer assumed, and the behavior behind it changed (§3.2, 1 to 3) |

### 3.5 Regression tests

`tests/unit/test_event_delivery.py`, 36 tests. Seventeen drive the worker
alone, with a `post` that can refuse, raise or accept by message type.
Nineteen drive the whole add-in against the simulated Fusion, whose
`fireCustomEvent` can now misreport on request (`custom_event_fault`): false
for an event it delivers, false for an event it drops, or an exception. By
default it behaves as documented.

| Scenario the assignment asks for | Tests (class: method) |
|---|---|
| False return, then the result is delivered | `ResultDeliveryTests`: `test_the_sequence_seen_in_fusion_ends_with_one_summary_and_no_error`; `WorkerResultTests`: `test_a_result_reported_as_not_sent_that_arrives_is_not_called_lost` |
| False return, then a delayed question is delivered | `QuestionDeliveryTests`: `test_a_question_reported_as_not_queued_that_arrives_is_asked_once_and_its_answer_counts`; `WorkerQuestionTests`: `test_a_question_reported_as_not_sent_that_is_shown_waits_for_its_answer` |
| False return, nothing delivered | `LostResultTests` (dialog next opened, next backup started, a setup check); `LostQuestionTests`: `test_a_question_that_never_arrives_backs_up_nothing` |
| Genuine posting failure | The `…_whose_posting_raises_…` tests in four classes |
| Duplicate or late delivery | `test_a_result_sent_several_times_is_shown_once`; `test_a_result_that_arrives_after_the_worker_stopped_waiting_is_still_shown_once`; `test_a_question_that_arrives_after_the_push_stopped_waiting_is_not_asked`; `test_a_late_copy_of_one_question_is_not_taken_for_the_next` |
| Cancellation with an event outstanding | `test_cancel_while_a_question_is_on_its_way_backs_up_nothing_and_asks_nothing`; `test_cancel_ends_the_wait_for_a_question_that_has_not_arrived`; `test_a_yes_after_a_cancel_does_not_count` |
| Shutdown with an event outstanding | `StopTests` (three); the two `test_shutdown_ends_…` worker tests |
| A normal backup | `test_when_fusion_takes_every_message_nothing_is_sent_twice`; the two `…_fusion_takes_is_sent_once` worker tests; and every earlier backup test, unchanged |

**No test lets a backup through without the user's answer.** Every test
with a question asserts either the answer that was given or that the remote
repository received nothing.

**On the 0.9.5 source** (commit `579502d`, with only this test file and the
stand-in's fault switch added): of the 36 tests, 6 pass.

- The 17 worker tests cannot run: the 0.9.5 worker has no delivery
  parameters (`TypeError`).
- Of the 19 add-in tests, 13 fail for reasons of behavior: the old error
  line is logged for a delivered result; a question reported as not sent is
  shown with nobody waiting; summaries are missing; a result is not sent
  again; a lost warning is not shown.
- The 6 that pass describe behavior 0.9.5 already had: a normal backup, a
  question whose posting raises, a stop of the add-in with a question
  outstanding or on screen, and two cases of a message arriving after all.

Four existing tests were changed. Three asserted the old behavior: a
question that cannot be delivered is now No after a bounded wait and not at
once; the worker's lost-result test now expects the result to be kept and
the new log line; the bridge's test now expects the lost result to be
reported and not dropped. The fourth, a DEF-002 test, hands the bridge a
made-up question that no worker is waiting for; since the bridge now asks
only questions that are still wanted, the test says that this one is. That
one was found by the full run of the suites, not by the runs of the affected
files during development (§6).

### 3.6 Independent review

A separate reviewer read the correction and its tests without the author's
reasoning and ran the three affected test files.

- **Critical or high findings:** none.
- **Medium (plausible, not demonstrated):** if a result truly never arrives,
  the progress window stays on screen, without further updates, and the user
  learns nothing until the dialog is next opened or a backup or setup check
  is started. If Fusion's progress dialog keeps the user from reaching the
  toolbar, that may be hard to do. **Disposition:** documented as a residual
  (§9, the risk register under R-04, the changelog), and named as a stop
  condition in the focused retest. Not changed: closing the window from the
  worker's side would mean calling Fusion from the wrong thread, and no case
  of a truly lost result has been seen.
- **Low, all applied:**
  - an answer arriving after a cancel could have turned a released question
    into Yes: the first answer now stands, with a test;
  - an unreachable branch in `collect_lost_result()` was removed;
  - the log said "Fusion reported", which the worker cannot know: it now
    says "reported as not sent";
  - a raising `post` logged a traceback on every attempt: now once per push;
  - `busy` can show messages and is main-thread only: now in its docstring;
  - missing tests were added: a question on screen when the wait for its
    arrival ends; a late copy of one question next to a second question; a
    setup check whose result never arrives; a stop of the add-in with a
    question on screen;
  - the stand-in's documentation now says that the observation was of a
    `done` message only.

### 3.7 What remains uncertain

- **The cause in Fusion.** Unknown. If it is tied to something the add-in
  does (for example, firing the event while a prompt closes), the correction
  tolerates it without explaining it.
- **Bounds by judgment.** One second and 30 seconds are not derived from
  Fusion. If Fusion delivers an event later than 30 seconds after reporting
  it as not sent, the result is still shown (by the late event or by
  collection), but a question would already count as No.
- **While a result is being re-sent,** the add-in is still busy, for up to
  30 seconds: a new backup is refused until then, or until the dialog is
  opened.
- **The pre-existing 10-minute limit** for answering a question is
  unchanged: a Yes given later than that is not used.
- **Nothing here has run in Fusion.**

## 4. Marketplace preparation

### 4.1 Requirements

Autodesk's published material was read on 2026-12-06: the Fusion publishing
guidelines, the getting-started and publisher-center pages, the product
guidelines, the publisher FAQ, the desktop submission overview and the MCP
publisher guide. Each source, its address and whether it could be read in
full are in the [index](../marketplace/README.md#sources).

The [compliance matrix](../marketplace/COMPLIANCE_MATRIX.md) has 27
requirements, MP-01 to MP-27, each with its source, class, applicability,
evidence, status, action, verification and owner.

| Status | Count | Which |
|---|---|---|
| Met | 6 | Toolbar placement, version numbering, the submission archive, no undocumented API, license compatibility, no hidden data gathering |
| Met in draft | 4 | Help text, privacy policy and link, support information, naming and trademarks |
| Partly evidenced | 3 | Compatibility with current Fusion, stability, ease of installation |
| Open | 10 | Start-up time, the bundle, Autodesk's installer, operating system choice, resubmission, listing assets, price, categories, review of Autodesk's package, download records |
| Not assessed | 2 | The Publisher Agreement; the end-user license terms |
| Not applicable | 2 | MCP server publishing; APS client ID and payment notifications |

**Could not be read:** the Publisher Agreement (shown only to a signed-in
publisher), the submission form template and the icon guidelines (downloads
refused), Autodesk's trademark guidelines. The agreement outranks everything
that was read. Requirements for AutoCAD, Revit and other products were not
assumed to apply to Fusion. The MCP requirements were found not to apply:
they concern products that expose tools to AI assistants, which the add-in
does not.

### 4.2 Packaging

**Finding:** Autodesk asks for the application files and a help file in one
ZIP and builds the installer itself. Its Fusion guidelines say the installed
add-in lives in a `.bundle` folder with a `PackageContents.xml`, but no
source that could be read says who writes that file or gives a sample for
Fusion, and two Autodesk pages disagree on where the manifest goes.

**Decision:** no custom installer, and no guessed `PackageContents.xml`. A
guessed bundle could not be tested without Autodesk's installer. The
question is put to Autodesk
([maintainer actions](../marketplace/MAINTAINER_ACTIONS.md), 2.5).

**Implemented:** `python scripts/package.py stage-marketplace` builds
`Push_To_GitHub-<version>-marketplace-staging.zip` from a commit: the
release ZIP's `Push_To_GitHub` folder, byte for byte, with the
[quick start](../marketplace/QUICK_START.md) beside it as the help file. The
`T_PACKAGE` integration test checks that the build is reproducible, that the
add-in files equal the release ZIP's, that the archive is not mistaken for
an installable release, and that broken archives are refused.

**Assessed, no change needed:** the add-in runs from whatever folder it is
in; settings, log and stored tokens are outside that folder, so upgrades and
removal keep them; a second installed copy adds no second button and warns;
a missing Git is reported with a download link when the dialog first opens.
Nothing installs software, changes system-wide Git configuration or bundles
a third-party program.

**Not claimed:** anything about Autodesk's installer. It does not exist
until Autodesk builds it. Criteria Z1 to Z5 are for that.

### 4.3 Start-up performance

Autodesk's guideline: "Keep your load time under 0.005 seconds." The add-in's
own log from Fusion shows about 0.027 seconds between its first start-up
line and "Loaded and running" (0.9.4, one manual start). That is not
Autodesk's measurement, which is read from Fusion's performance log, and it
leaves out the import of the entry module. It suggests the target is not
met.

The initialization path was reviewed and four candidate changes are
described, none made: each changes the start-up and shutdown code where
DEF-001 was, and the target is unmeasured. A measurement procedure with
`APPLOG_FOR_PERFORMANCE=yes` is in
[startup performance](../marketplace/STARTUP_PERFORMANCE.md), and criterion
P3 now uses it. Python import timing outside Fusion was not used as
evidence.

### 4.4 Privacy and security

`PRIVACY.md` and `SECURITY.md` were compared with Autodesk's four required
points. The policy covers what the add-in sends and stores. Two points are
covered in substance but not in so many words (third parties; revoking
consent and requesting deletion). One fact changes with the Marketplace:
Autodesk offers publishers download records, while the policy says the
maintainer receives nothing.

Three additions are drafted for the maintainer's approval. None was applied:
each is a statement to users. No telemetry, retention period or legal
commitment was invented. The in-app link (**Help & Privacy → Privacy
Policy…**) already exists and is reused. Only the policy's version line was
changed.

### 4.5 Listing

[Listing materials](../marketplace/LISTING.md): title recommendation, short
and full description, capabilities, benefits, formats, requirements, known
limitations, installation text, support and additional information, links,
version description, category guidance, icon assessment, asset inventory, a
ten-shot screenshot plan and an optional video outline. Every length limit
is quoted from Autodesk's submission overview; where that document gives
none, none is assumed. No screenshot exists: they must be captured in real
Fusion, with synthetic designs and a disposable repository.

### 4.6 Qualification

The [qualification plan](../marketplace/QUALIFICATION_PLAN.md) orders the
remaining work: the focused retest with the start-up measurement; the
decisions that can still change the product; Stage A (formal acceptance,
before submission); Stage B (submission); Stage C (Autodesk's package,
before Marketplace publication). The GitHub release does not wait for
Autodesk, and Autodesk's package is tested without reopening acceptance, so
no gate waits for itself. The plan defines a smoke test for packaging-only
changes and says when a code change repeats acceptance.

Acceptance matrix: 125 criteria, 110 mandatory. I8, P5 and P6 are new and
mandatory; P3 is amended; Z1 to Z5 are new, *if available*. No criterion was
removed or weakened. All are *Not Run*. The records were changed through
`scripts/acceptance.py`; the generated files were rendered, not edited.

## 5. Files changed

**Production (the add-in)**

| File | Change |
|---|---|
| `src/push_worker.py` | DEF-005: re-sending, acknowledgements, the kept result, the first answer stands, log lines |
| `src/fusion_bridge.py` | DEF-005: each message handled once; `question_shown` before asking; `collect_lost_result()` |
| `src/Push_To_GitHub.py` | DEF-005: collect a kept result when the dialog is opened |
| `src/fusion_git_core.py`, `src/Push_To_GitHub.manifest` | Version 0.9.6 |

**Build and checks**

| File | Change |
|---|---|
| `scripts/package.py` | `stage-marketplace`, `validate_marketplace`, `same_addin_files`; the release build is unchanged in form |
| `scripts/acceptance.py` | Workflow 21 (Autodesk's package) |
| `.github/scripts/check-docs.mjs` | The old-product-name guard allows Fusion's log folder path |

**Tests**

| File | Change |
|---|---|
| `tests/unit/test_event_delivery.py` | New: 36 tests (§3.5) |
| `tests/unit/test_push_worker.py`, `tests/unit/test_worker_bridge.py`, `tests/unit/test_prompt_sequencing.py` | Four tests follow the corrected behavior (§3.5) |
| `tests/fakes/adsk/core.py`, `tests/fakes/README.md` | `custom_event_fault` and the three fault modes; assumption 16 |
| `tests/test_runner.py` | `T_PACKAGE` covers the submission package |

**Records and documentation**

`tests/acceptance/*.csv` and the three rendered files; `tests/live/`
(`RETEST_0_9_6.md` and the index); `docs/marketplace/` (new, nine files);
this report; the risk register (R-04, R-11, R-18); the traceability matrix;
the readiness assessment (§11); the changelog; `README.md`,
`CONTRIBUTING.md`, `PRIVACY.md` (version line), `docs/README.md`,
`docs/SCREENSHOTS.md`, `docs/audit/README.md`.

No Marketplace requirement led to a change in the add-in's own code.

## 6. Verification

Run locally, one suite at a time, on Windows 11 with Git 2.51, on the final
`src/` and `tests/`. Only this section's figures were written afterwards;
the lint, documentation, acceptance and release checks were run again after
that. CI's result for the head of the branch is on the pull request.

| Check | Result |
|---|---|
| Unit tests, Python 3.14 | 470 tests pass (3 skipped), Python 3.14.7 |
| Unit tests, Python 3.12 | 470 tests pass (the same 3 skipped), Python 3.12.4 |
| Integration tests (`tests/test_runner.py`), Python 3.14 and 3.12 | 35 of 35 pass on each |
| Both suites on Python 3.12 with `GIT_CONFIG_GLOBAL=tests/hostile.gitconfig`, with the temporary-folder guard | 35 of 35 and 470 pass (3 skipped); the guard found nothing left behind |
| The DEF-005 tests, and the same tests on the 0.9.5 source | §3.5 |
| The regression tests of the earlier corrections (IA-01 to IA-04, R-30, DEF-001 to DEF-004) | Unchanged and part of the runs above |
| The stand-ins' contract tests (`test_fake_contract.py`) | 9 tests pass, part of the unit runs above |
| Lint (ruff), documentation links and guards | Pass |
| Acceptance matrix check | Pass: 125 criteria (110 mandatory), rendered files current, all *Not Run* |
| Release consistency (`check_release.py`) | Pass for 0.9.6 |
| The coverage gate's "every test asserts" rule | Pass: no test without an assertion |
| Package build and validation, release ZIP and submission package | Pass (§7) |

**Skipped tests:** three, on every run and for the same reasons as in 0.9.5: one test that
writes to the real Windows Credential Manager (it runs only with
`FTG_REAL_VAULT_TESTS=1`, which only CI sets) and two tests of POSIX file
permissions, which do not apply on Windows.

**What the full runs found.** The suites were run in full three times. The
figures above are from the third run, on commit `b7e87d0`, which has the
final `src/` and `tests/`.

1. The first run failed one existing DEF-002 test on each Python: it hands
   the bridge a made-up question, and the bridge now asks only questions
   that are still wanted. The test was corrected (§3.5). In the same run,
   under the hostile configuration, three tests of that class timed out
   after 60 seconds in their set-up push while Git was very slow. That did
   not happen again in either later run and its cause was not found.
2. The second run passed every test, and the temporary-folder guard
   failed: one folder was left behind. The cause was in a new test, not in
   the add-in. The test captured the log with `assertLogs`, which sets a
   logger's own handlers aside and puts them back afterwards; the add-in
   was stopped inside the capture, so its log file was never closed and
   Windows could not remove the folder. The capture now stands beside the
   add-in's handlers. In the add-in itself `stop()` closes the log file as
   before; nothing in `src/` changed for this.
3. The third run passed everything, with nothing left behind.

**Not run locally,** as before: the coverage gate's thresholds (its
Credential Manager tests run only in CI), Python 3.10 and 3.11, Ubuntu,
macOS, and anything in Fusion or against GitHub. The maintainer's Windows
Credential Manager was not read or written, and no test that would do so was
enabled.

**Limits of this verification:** every test of DEF-005 runs against a
simulated `fireCustomEvent`. The simulation of a false result for a
delivered event rests on one observation, of one message type.

## 7. The candidate and the five packages

Built from the branch's head commit with

- `python scripts/package.py build --out dist/candidate-0.9.6 --expect-version 0.9.6`
- `python scripts/package.py stage-marketplace --out dist/candidate-0.9.6 --expect-version 0.9.6`

`dist/` is ignored by Git, so neither archive is in the repository. The
commit, the sizes and the checksums are in the pull request.

| | Package | State |
|---|---|---|
| 1 | **Local exploratory candidate:** `dist/candidate-0.9.6/Push_To_GitHub-0.9.6.zip` with its `.sha256` | Built and validated. For the focused retest. Not a release |
| 2 | **CI candidate:** the Package job's artifact for the same commit | Built by CI: the same files, different bytes (another build) |
| 3 | **Proposed Marketplace submission package:** `Push_To_GitHub-0.9.6-marketplace-staging.zip` | Built and validated as a rehearsal. **Not to be submitted:** the one to submit is built from the release commit |
| 4 | **Future GitHub 1.0.0 artifact** | Does not exist. Built by the Release workflow from the tag, after formal acceptance and the maintainer's authorization |
| 5 | **Future Autodesk-generated installer** | Does not exist. Built by Autodesk after submission; untested by definition |

## 8. Decisions and deviations

Decisions for the maintainer are collected in
[maintainer actions](../marketplace/MAINTAINER_ACTIONS.md). The ones this
work turned up:

1. **Start-up time** is probably above Autodesk's target. Measure, ask
   Autodesk, then decide (§4.3).
2. **The Publisher Agreement** must be read before formal acceptance, in
   case it requires a change.
3. **The order of the two releases:** GitHub first (recommended) or both
   together.
4. **Three privacy additions,** and a contact for privacy questions.
5. **Title, price, publisher identity, support contact, categories.**
6. **The two-copies warning** names Fusion's Add-Ins list as the place to
   remove a copy, which is not how a Marketplace copy is removed. Left
   unchanged until Autodesk's installer has been seen.

**One deviation from the assignment.** It asked for 0.9.6 to be delivered by
updating draft pull request #29 and leaving it unmerged. The maintainer
merged #29 into `main` on 2026-12-06 (2026-12-07, 01:18 UTC; it then held 0.9.5), and a merged pull
request cannot take new commits. 0.9.6 was pushed to the same branch and is
offered in a new draft pull request, which is not merged.

Where the assignment allowed a choice, the smaller one was taken: no bundle,
no start-up refactoring, no change to the privacy policy's substance.

**Automated review of #29, received after the merge.** GitHub's Copilot
reviewer posted six comments on #29 a few minutes after it was merged. They
concern 0.9.3 to 0.9.5, not this work. None was acted on: the feature freeze
and the scope of 0.9.6 do not cover them, and none comes with evidence from
Fusion. They are listed so that they are not lost; the assessment is from
reading the code, without running anything.

| Comment | Assessment | Suggested handling |
|---|---|---|
| `src/Push_To_GitHub.py`: if a leftover toolbar button can't be deleted and adding a new one fails, the retained button belongs to a command definition that was just deleted, and may not open the dialog | Plausible, on a path that needs two failures at once. Whether Fusion keeps a button after its definition is deleted is not known. This is start-up code | Maintainer's decision before formal acceptance, since a change here is a change to the lifecycle |
| `tests/acceptance/criteria.csv`, C10: the procedure tags the local `HEAD`, which a backup doesn't send, so the check can pass without testing that local tags stay local | Looks correct. The unit test for the same thing tags the commit the backup builds on | Amend C10's procedure before the formal campaign |
| `docs/TROUBLESHOOTING.md`: the fix given for "more than one address to send to" removes extra `pushurl` entries, but not a second `remote.origin.url` | Looks correct | A documentation correction |
| `tests/live/RETEST_0_9_5.md`: the expected commit count ignores a late Cancel and an empty repository's starting commit | Correct for that file, which is kept as it was used. The retest of 0.9.6 allows for a late Cancel | None needed |
| `src/push_cli.py`: its cancellation message doesn't distinguish a backup that was already published | Looks correct. The file is a developer tool and is not in the package | After 1.0, or with the next change to that file |
| `tests/acceptance/defects.csv`: DEF-002 to DEF-004 are *Verified* while other records still said the retest was pending | Was true of 0.9.5's records | Reconciled in 0.9.6: the readiness assessment (§11), the traceability matrix and the risk register now say so |

## 9. What remains unverified

| | Shown by the automated tests | Still to be seen in Fusion |
|---|---|---|
| DEF-005 | A false report decides nothing; each question and result appears once; no backup without an answer; a kept result is reported; cancel and shutdown end every wait | Whether Fusion gives the false report again; what the add-in then does; that summaries and questions appear once in ordinary use (the focused retest; criterion I8) |
| A truly lost result | It is reported when the dialog is next opened | Whether the user can open the dialog while Fusion's progress dialog is up. Not seen; no such loss has been observed |
| DEF-001 to DEF-004 | Their regression tests, unchanged | Verified in exploratory and focused retests; their formal criteria are *Not Run* |
| Marketplace packaging | The submission package holds the release's files | Everything about Autodesk's installer (Z1 to Z5) |
| Start-up time | Nothing | The measurement (P3) |
| The listing | The drafts fit the limits that are known | The form's real limits; the screenshots; P6 |

**Remaining risks and blockers for 1.0:** the formal campaign has not been
run (110 mandatory criteria, all *Not Run*); R-21 and R-29 await the
maintainer's disposition; R-06 requires J2; the usability sessions are
outstanding; R-11 is open, with the start-up target, the unread agreement
and the untested installer as its known obstacles.

**Known software defects:** none open without a correction. DEF-005 is
*Fixed* and awaits its retest.

## 10. What happens next

Nothing here is authorized by this report.

1. Maintainer: the focused retest
   ([`tests/live/RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md)) and,
   in the same session, the start-up measurement.
2. Maintainer: the decisions that can change the product (qualification
   plan, step 2).
3. Formal release qualification on the final candidate (Stage A), not
   another development sprint.
4. Release and submission, each on the maintainer's explicit authorization
   (Stages B and C).
