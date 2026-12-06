# 0.9.3 implementation report: corrections from the independent audit

**Candidate:** 0.9.3 = 1.0.0 release candidate 4. Unreleased, feature-frozen, pending live verification.
**Superseded as the candidate by 0.9.4, then 0.9.5** (release candidates 5 and 6, 2026-12-06): §12 records the maintainer's decisions on §7 and the one correction they added; §13 records the first session in Fusion and the three corrections that followed it. §1 to §11 are kept as written for 0.9.3, §12 as written for 0.9.4.
**Date:** 2026-12-05
**Baseline:** `main` at `323efdb` (0.9.2, release candidate 3).
**Branch:** `release/0.9.3-audit-corrections`. The final commit is the head of that branch; the pull request names it.
**Authority:** the maintainer's decisions of 2026-12-05 on the independent audit of 0.9.2.

## 1. Summary

An independent audit of 0.9.2 concluded that it should not be published as
1.0.0. It confirmed four defects by reading the code against Autodesk's API
definitions and by experiments with local repositories and synthetic
credentials (IA-01 to IA-04). The maintainer approved their correction, a
review of the simulated Fusion API, Python 3.14 in CI and five added live
checks.

All four defects are corrected. Each has regression tests that fail on the
0.9.2 source and pass on 0.9.3. An independent review of the change then
found one remaining way to a false message (IA-04) and one way around the
address check (IA-02); both are corrected as well (§6.1). What was run, and
with what result, is in §6.

**None of this has run in Fusion.** No live criterion has been executed or
marked. 0.9.3 is a candidate for exploratory testing
([checklist](../../tests/live/EXPLORATORY_CHECKLIST.md)), not for release.
This report does not say the add-in is ready for 1.0.

## 2. Scope

Done: IA-01, IA-02, IA-03, IA-04; the test-double review (IA-11, in part);
Python 3.14 in CI (IA-12); five acceptance checks; documentation, risk and
traceability records; version 0.9.3; a candidate ZIP.

Not done, by decision: IA-05, IA-06, IA-07, IA-16, IA-17, IA-18, Git LFS, the
Autodesk App Store track, macOS beyond Experimental (§9). No feature was
added. No architecture was changed.

Not done, because only Fusion can do it: everything in §8.

## 3. The four corrections

### IA-01 (P1): the progress window of a backup had no Cancel button

- **Cause.** Fusion shows a progress dialog's Cancel button only when
  `isCancelButtonShown` is set; Autodesk documents it as "false by default".
  The add-in set the button's label but never asked for the button.
- **Why nothing caught it.** The simulated progress dialog showed the button
  by default and let tests "press" it in any case, so every cancellation
  test passed. Nothing since 0.4.0 has run in Fusion, and the background
  backup arrived in 0.6.0.
- **Change.** `WorkerBridge._show_progress` (`src/fusion_bridge.py`) sets
  `isCancelButtonShown = True`. The export window in `src/push_dialog.py`,
  which can't be stopped part-way, sets it to False explicitly. The stand-in
  now defaults to False, and `press_cancel()` fails when the button isn't
  shown.
- **Reproduction.** With the corrected stand-in and the 0.9.2 source, six
  bridge tests fail for this reason (those that press Cancel, and the new
  test that looks for the button), and so does the Check My Setup test in
  `test_dialog_ux.py`. With 0.9.3 they pass.
- **Tests.** `test_the_progress_window_of_a_backup_has_a_cancel_button`,
  `test_the_export_window_offers_no_cancel_it_could_not_honour`,
  `StandInFidelityTests` (`test_worker_bridge.py`); `test_fake_contract.py`.
- **Still unknown.** Whether the button appears and works in Fusion, and
  whether Fusion is usable while the window is open (IA-09).

### IA-02 (P0): a second or rewritten address received the token and the design

- **Cause.** The check that guards the stored token (R-21 E3) asked Git for
  *the* push address and *the* fetch address. `git remote get-url` answers
  with the first of each, but `git push` sends to every push address a remote
  has. A second `remote.origin.pushurl` or `remote.origin.url` passed the
  check and received the token and the design. With Git's own sign-in there
  was no check at all.
- **Why nothing caught it.** The E3 tests replaced one address with another;
  none configured two. The risk was framed as a token risk, so backups
  without a stored token were never examined for where they go.
- **Change.** `destination_problem` (`src/fusion_git_core.py`) replaces the
  body of `token_destination_problem`. It asks Git for every address
  (`git remote get-url --all origin`, with and without `--push`, so Git's own
  `insteadOf` and `pushInsteadOf` rewriting from every configuration file is
  applied) and reads the configured `remote.origin.url` values. It refuses
  unless there is exactly one address to send to and every address is the
  saved repository. It also refuses a folder whose settings replace the
  program that receives the push (`remote.origin.receivepack`, `uploadpack`;
  added after the independent review, §6.1). It reads Git's settings and
  never changes them. It is called:
  - in `PushController.plan` (`src/push_controller.py`), before the export,
    so the dialog stays open with the explanation;
  - at the start of `push_export`, before `ls-remote`, the fetch, the first
    commit in an empty repository, and any command that carries the token;
  - in Check My Setup (`src/setup_check.py`), which now reports it as a
    problem;
  - wherever the stored token is fetched (`_token_for`), which includes the
    connection test **when a stored token is used**. The connection test
    with Git's own sign-in is read-only and does not run the check.
- **What counts as the same repository** (`_repository_key`,
  `_same_repository`). A default port written out, the short SSH form, a
  trailing slash and GitHub's SSH on port 443 change nothing. On a server,
  `repo` and `repo.git`, and capital and small letters, are the same
  repository (GitHub's rule, applied to every server since 0.6.0). Folders
  on the same computer are compared exactly. On servers other than
  github.com an SSH address keeps its user and its leading slash, because
  there a path can be relative to that user's home folder.
- **Decision taken, for the maintainer to confirm (§7.1).** The audit
  recommended the check for the stored token. The assignment asked whether it
  should apply to every sign-in method, because the requirement is about
  where the design is sent. It does: the rule now covers every backup. With a
  stored token the addresses must match exactly; with Git's own sign-in,
  and on github.com only, the same repository reached by SSH for a saved
  https address (or the reverse, default ports only) is accepted, so that a
  user's ordinary https-to-SSH rewriting keeps working. Nowhere else does
  one protocol stand in for another.
- **Reproduction.** On the 0.9.2 source the new destination tests fail: the
  second repository receives the commits, with and without a token, and
  `token_destination_problem` returns no problem. On 0.9.3 the backup is
  refused and the second repository stays empty.
- **Tests.** `DestinationTests` and `ControllerDestinationTests`
  (`tests/unit/test_audit_corrections.py`): one address (works, both history
  modes); a second push address; several `url` values; `pushurl` differing
  from `url`; rewriting in the folder's settings, an included file and the
  global settings; a saved address that differs; the same repository by
  another protocol; a folder with no `origin`; an unreadable address; an
  empty repository that must not receive its first commit; a table of
  address pairs that are and aren't the same repository; a neighbouring
  folder that differs only by `.git`; `receivepack` and `uploadpack` in the
  folder's and the global settings; and, with a token, a spy that proves no
  token-carrying and no network command ran.
- **Limits.** The check is about addresses. Settings that run other programs
  or route the connection are outside it: a `pre-push` hook (without a stored
  token), `core.sshCommand`, the user's SSH configuration, a proxy, a remote
  helper. `SECURITY.md` says so. Two names for one repository are refused
  (the safe side): a renamed repository's old address, an SSH host alias. A
  server-side redirect isn't seen. A server that treats `repo` and
  `repo.git` as two repositories isn't told apart. A program that rewrites the settings
  between the check and the push isn't detected. Not verified against
  GitHub.

### IA-03 (P1): a backup could publish local tags

- **Cause.** `git push origin <commit>:refs/heads/<branch>` obeys
  `push.followTags`. With it set, annotated tags that point into the pushed
  history went along.
- **Why nothing caught it.** The unusual-configuration job does set
  `push.followTags`, but no test had a tag in the local folder and none
  looked at the remote's tags afterwards.
- **Change.** `_PUSH_OPTIONS = ("--no-follow-tags", "--no-signed")` on every
  push (`src/fusion_git_core.py`): the first commit of an empty repository,
  the backup, and each retry. `--no-signed` keeps a user's `push.gpgSign`
  from failing or changing a backup; it was optional in the audit's plan.
- **Reproduction.** On 0.9.2 the tag appears in the remote. On 0.9.3 it
  doesn't, and local and remote tags are unchanged.
- **Tests.** `TagTests`: annotated and lightweight tags; the setting in the
  folder's and the global configuration; both history modes; tags already on
  the remote; and a spy that every push, including the rejected and retried
  ones, carries the option.

### IA-04 (P1): after a failure the message could contradict GitHub

- **Cause.** Any push that ended with an error other than a rejection raised
  "git push failed. Nothing on GitHub was changed." A push that GitHub had
  accepted, whose reply was lost, was reported that way. The same fixed
  sentence stood in the catalog of plain-language messages.
- **Why nothing caught it.** The failure tests used rejections and
  unreachable servers, where nothing is received. No test broke the
  connection after acceptance.
- **Change.** In `push_export`, a push that fails or times out is followed by
  one question to GitHub (`_cancelled_result`, at most 60 seconds). Then:
  - GitHub has the commit: the backup is reported as a success, with a
    warning in the log;
  - GitHub doesn't: "GitHub didn't receive this backup; nothing on GitHub was
    changed.";
  - only the first commit of an empty repository arrived: the message says
    so;
  - GitHub can't be asked, the branch has moved to something else (also
    while an empty repository was being set up), or anything else goes wrong
    before the answer is known (including Git not starting at all): "It
    couldn't be confirmed whether this backup arrived. Look at the
    repository on GitHub before backing up again."

  The sentences are constants (`OUTCOMES`). `error_catalog.explain` puts the
  one that applies directly under the headline and no longer adds a claim of
  its own. A failure before anything was sent still says nothing was changed,
  which is true. `push_cli.py` reports a cancelled push that had set up an
  empty repository; its exit codes are unchanged (0 success, 1 failure, 3
  cancelled).
- **Duplicates.** The add-in never sends a backup a second time by itself
  after such a failure: it asks GitHub and reports. (It still rebuilds and
  resends when GitHub *rejects* a push because the branch moved; a rejected
  push changed nothing.) Before 0.9.3 a user told "nothing was changed"
  backed up again and got a second history entry for the same files. When
  the outcome can't be confirmed, the message asks the user to look first,
  for that reason.
- **Reproduction.** On 0.9.2, with a push that is applied and then reported
  as failed, the message says nothing changed while the remote has the
  commit. On 0.9.3 the same fault is reported as a success.
- **Telling a refusal from a failure.** A push that GitHub *refuses*
  because the branch moved is rebuilt and sent again, so the two must not be
  confused. 0.9.2 looked for the words "[rejected]", "non-fast-forward" or
  "fetch first" anywhere in Git's output, which also quotes the repository's
  address. Now only Git's status line for the branch counts (found in the
  independent review, §6.1).
- **Tests.** `PushOutcomeTests` (fault injection around the real `git`
  against local repositories: applied but reply lost; not applied; the check
  fails; the check times out; the check or the push can't be started at all;
  another push arrives in between, also onto the first commit of an empty
  repository; cancel during the check; cancel after a
  refused push; time-outs; each first-commit case; an error before anything
  is sent; an unexpected error while a push is unsettled; an address that
  contains the words of a refusal; a failing clean-up) and
  `CliOutcomeTests`; `T_PIPE_09` in `tests/test_runner.py`.
- **Limits.** The question to GitHub can itself fail; then the message says
  it couldn't be confirmed. GitHub is asked once: a server that applied a
  push *after* answering that question would still contradict the message
  (not reproduced; a stopped push ends its connection first). Faults were
  injected at the `git` process, not on a real network.

### Reproduction summary

| Tests (Python 3.14) | On the 0.9.2 source | On 0.9.3 |
|---|---|---|
| `test_audit_corrections.py`, 45 tests | 41 don't pass (30 failures, 11 errors) | pass |
| `test_worker_bridge.py`, 31 tests, corrected stand-in | 7 don't pass | pass |
| `test_dialog_ux.py`, 19 tests, corrected stand-in | 5 don't pass | pass |
| `test_addin_lifecycle.py`, 20 tests, corrected stand-in (§4) | 10 don't pass | pass |

How to read this. The 0.9.2 figures were measured in a scratch copy: the
0.9.2 `src/` with the 0.9.3 tests and stand-ins. Not every test that
doesn't pass there reproduces a defect: the 11 errors, some of the
failures, and four of the five in `test_dialog_ux.py` stop because they call
something 0.9.2 doesn't have, such as `destination_problem`. The defects
themselves are shown by the tests that
run the old code to its end (a second repository that received the commits,
a tag on the remote, "Nothing on GitHub was changed" with the commit there,
no Cancel button, a leftover toolbar button not found) and by the audit's
experiments below.

Four tests of `test_audit_corrections.py` pass on both and are controls: a
time-out (0.9.2 already asked GitHub after a time-out, not after an error),
an error before anything was sent, a failing clean-up after a successful
push, and tags that are already on the remote.

The audit's own experiment scripts were also run again, from a copy, against
the corrected source (local repositories, a synthetic token, no system or
global Git configuration):

| Audit experiment | On 0.9.2 (audit) | On 0.9.3 |
|---|---|---|
| E1 annotated tag with `push.followTags` | Defect: tag published | No tag published |
| E2 two `remote.origin.pushurl` entries | Defect: second destination not detected | Detected, refused |
| E10, E10b several `remote.origin.url` values, with the token | Defect: the fork received the design | Refused; the fork is unchanged |
| E4 push applied, connection dropped | Defect: "Nothing on GitHub was changed" | Reported as a success |
| E3a, E3b, E5, E6, E9 (controls: local state, simultaneous backups, a file in the way, credential helpers) | Pass | Pass, unchanged |

A side effect seen in E12: with `push.gpgSign` set, a backup used to fail and
now succeeds, because of `--no-signed`.

## 4. Review of the simulated Fusion API

The stand-ins in `tests/fakes/adsk` were compared with the API definitions
installed with Fusion (build `dad436f0…`), for the members the add-in uses.

| Stand-in | Was | Autodesk documents | Now |
|---|---|---|---|
| `ProgressDialog.isCancelButtonShown` | True | "false by default" | False; pressing a hidden button fails the test |
| `ToolbarControls.addCommand` | took a control id as second argument | `(commandDefinition, positionID, isBefore)`; the id "is inherited from the associated command definition" | Autodesk's signature; returns a `CommandControl` |
| `registerCustomEvent` for a taken id | raised | "null in the case of failure" | returns None by default, raises on request; the add-in is tested with both |
| `Command.isAutoTerminate` | present | no such member | removed (the add-in's assignment to it stays: IA-07, deferred) |
| `Command.isExecutedWhenPreEmpted` | absent | true by default | present with the default; pre-emption itself isn't simulated |
| `TableCommandInput` spacing | 0 | 1 | 1 |
| `addCommand` for a button the panel already has | raised | "null in the case of failure"; this case isn't described | returns None by default, raises on request; the add-in is tested with both |

No stand-in was made more permissive, and nothing undocumented was added
except where noted in `tests/fakes/README.md`. That file now states, for each
of its 35 assumptions, whether it rests on Autodesk's documentation, on
observation in Fusion, on other people's reports, or is unverified.
`tests/unit/test_fake_contract.py` holds the stand-ins to the documented
facts.

Correcting two stand-ins exposed two defects in the add-in, which were
corrected because the corrected stand-ins made the existing tests fail
(§7.2):

- **The toolbar button's id.** The add-in passed `CMD_ID + "_Control"` to
  `addCommand` as if it were the button's id, and looked for its button under
  that id when cleaning up. In Fusion that argument is a position, and the
  button has the command's id. A button left by a crash was therefore never
  found. `CONTROL_ID` is now the command's id and `addCommand` is called
  with the definition only (`src/Push_To_GitHub.py`).
- **A taken event id.** `WorkerBridge.register` recovered from an exception
  but not from the documented null result.

In the same way, `run()` now reuses an existing button when `addCommand`
returns nothing, as it already did when `addCommand` raised.

A consequence that only Fusion can show: with the button found under its
real id, `run()` and `stop()` now delete every button that has the command's
id, where 0.9.2 found none. If two installed copies both believed they owned
the command, one would remove the other's button. The duplicate-copy check
exists to prevent that state.

The independent review found four rows of the new table in
`tests/fakes/README.md` labelled "Documented" on more than the definitions
say (assumptions 11, 15, 30, 31). They now say what is documented and what
isn't.

One finding was **not** corrected and needs a decision (§7.3): by Autodesk's
documentation, an open dialog with valid inputs is executed when the user
starts another Fusion command.

Not covered: an automatic comparison with Autodesk's definitions in CI (they
can't be redistributed), and any API member the review didn't reach.

## 5. CI and acceptance

- **CI.** The test matrix adds Python 3.14 on Windows and Ubuntu (3.10, 3.11,
  3.12 stay; macOS stays on 3.12). Coverage, the unusual-configuration job,
  the pinned actions and every gate are unchanged.
- **Acceptance matrix.** 115 criteria, 105 mandatory (was 112 and 102). The
  five approved checks: **R2b** (a second address is refused), **C10** (no
  tag is published), **C9** (a backup while Fusion is offline keeps its
  folder), the Cancel button's presence (**C5**, **I2** extended), and the
  first sign-in during setup (**B1** extended). Two expectations follow the
  corrected behaviour: **E2** and **F4**. Every criterion is *Not Run*.
- **Defect register.** Unchanged. It records problems found in Fusion; the
  audit's findings were not found there, so they are traced in the
  [traceability matrix](V1_Traceability_Matrix.md). DEF-001 stays *Fixed*,
  not *Verified*: its retest is step 1 of the exploratory checklist.

## 6. Verification

Run locally, one suite at a time, on Windows 11 with Git 2.51, on the tree
of commit `44300e7`. The commit after it changes one test file and documents
only, and the one after that the same test file again (see "Earlier runs"
below); that file was run again each time (45 tests pass).
CI's result for the head of the branch is on the pull request.

| Check | Result |
|---|---|
| Unit tests, Python 3.14 | 394 tests pass (3 skipped: one that writes to the real Windows Credential Manager, two for POSIX file permissions) |
| Unit tests, Python 3.12 | 394 tests pass (the same 3 skipped) |
| Integration tests (`tests/test_runner.py`), Python 3.14 and 3.12 | 35 of 35 pass on each |
| Both suites on Python 3.12 with `GIT_CONFIG_GLOBAL=tests/hostile.gitconfig`, with the temporary-folder guard | 35 of 35 and 394 pass; nothing left behind |
| Lint (ruff 0.16.5) | Pass |
| Documentation links and guards | Pass |
| Acceptance matrix check | Pass: 115 criteria, rendered files current |
| Release consistency (`check_release.py`) | Pass for 0.9.3 |
| The audit's experiment scripts, re-run from a copy (§3) | The four defects no longer reproduce; the controls are unchanged |
| Package build and validation | Pass (§10) |

Earlier runs, for the record. The first complete run after the independent
review failed in two unit tests: a new test that depended on timing (now
deterministic), and an existing stored-token test that a too-strict address
rule had broken (the rule was restored). On this computer, which was busy
with other work, the integration test `T_PIPE_05` twice ran into its own
60-second limit in runs that were otherwise complete; it passed in every run
of the final sequence above.

CI's first run on the pull request (commit `44300e7`) failed on Windows and
macOS in one new test, `test_exit_codes_follow_what_is_on_github`, and
passed on Ubuntu. The test injected its fault by comparing folder paths as
text; the command-line harness resolves the path it is given, and CI's
temporary folders have a second spelling (a short Windows name, a link on
macOS), so the fault was never applied there. The comparison now recognises
one folder written two ways, and the test checks that its fault was applied.
Reproduced locally with a linked temporary folder: the old test fails, the
corrected file passes. The add-in's code was not involved.

CI's second run (commit `5aac3ed`) passed every test job and failed the
coverage gate on its rule that every test must contain an assertion: one new
test made its assertions through a variable, which the gate doesn't
recognise. Every coverage minimum was met. The test now asserts directly,
and the gate's assertion check, which needs no coverage data, was run
locally (no findings).

Not run locally:

- **The coverage gate.** Its Windows Credential Manager tests write to the
  real Credential Manager and run only on CI's disposable machines
  (`FTG_REAL_VAULT_TESTS`). Without them the credentials module is below its
  threshold locally, so the gate is CI's to report.
- **Python 3.10 and 3.11, Ubuntu and macOS.** CI.
- **Anything in Fusion or against GitHub.**

### 6.1 Independent review

The change was examined by reviewers that had not written any of it: AI
agents started for the purpose, given the audit's findings and the task of
refuting the corrections by reading the code and by their own experiments in
a scratch copy (local repositories, isolated Git configuration, no token, no
server). This is not a human review, and it does not replace the
maintainer's.

**First review, of the corrections as first written.**

| | Result |
|---|---|
| IA-01 | Confirmed by reading; it can't be run outside Fusion |
| IA-03 | Confirmed: 12 configurations, both history modes, no tag published |
| IA-02 | Every address-level configuration tried was refused, and the token was never used on a refusal (several addresses, `pushurl`, rewriting in the folder, in included and conditionally included files, in the global settings, in the environment, in a worktree's settings). **Two gaps:** `remote.origin.receivepack` delivered a backup elsewhere while the addresses matched; and the comparison was too loose (a neighbouring folder differing only by `.git`, other ports, other protocols) |
| IA-04 | **Refuted for one path:** when Git couldn't be started for the question to GitHub, the message fell back to "Nothing on GitHub was changed". Otherwise confirmed |
| Other | A repository whose address contains the words of a refusal made a failed push look refused (already so in 0.9.2). Errors in this report's figures and in four "Documented" labels. The rules held: one `push` in the source, no force, no tags, no mirror, nothing written to Git's settings |

**Second review, of the corrections made after the first.** No blocker.
Four things to correct: on servers other than github.com, an SSH path
relative to the user's home folder was treated as the same as an absolute
one, and SSH was accepted for a saved https address; when someone else
pushed onto the first commit of a just-initialised empty repository, the
message said GitHub had received nothing; and three sentences in the
documents claimed more than the code did. It confirmed by experiment that
real refusals are still recognised and retried, that `receivepack` is caught
in every place Git reads settings from, and that `remote.origin.mirror`,
`remote.origin.push`, `remote.pushDefault` and `remote.origin.vcs` don't
deliver a backup elsewhere.

**Final check, of the corrections made after the second review.** The same
reviewer re-ran its reproductions against the final code: all four items are
fixed, the corrections do what they say, no new way was found for two
different repositories to be judged the same, and real refusals are still
recognised and retried. It noted one cautious side effect, left as it is: if
someone else pushes to a just-initialised repository and the user cancels
before the backup itself is sent, the message says the outcome couldn't be
checked, although the first commit is known to have arrived and the backup
was never sent.

**What was changed in response** (each with a regression test in
`tests/unit/test_audit_corrections.py` unless noted):

| Finding | Change |
|---|---|
| A false "nothing changed" when the check can't start | `_cancelled_result` and the push treat an operating-system error like any other failure; while a push is unsettled, the last handler says "couldn't be confirmed" whatever went wrong |
| The same after someone else's push onto the first commit | A branch that moved to something else is "couldn't be confirmed" in both phases |
| `receivepack` and `uploadpack` | Refused when set at all, in any settings file |
| Address comparison | Folders compared exactly; ports and protocols compared; SSH for https on github.com only; on other servers the SSH user and the leading slash count; a query string counts; an unreadable address equals only itself |
| A refusal read from the wrong words | Only Git's status line, with exactly Git's reason |
| Cancel after a refused push said "couldn't be checked" | It now says nothing was pushed, which is known |
| A null result from `addCommand` | Handled like an exception (`test_addin_lifecycle.py`) |
| Documents | `SECURITY.md` (what the check covers and doesn't), `PRIVACY.md`, `CHANGELOG.md`, `docs/TROUBLESHOOTING.md`, the risk register, `tests/fakes/README.md`, this report |

**Reported and not changed** (limits, all recorded in this report or in
`SECURITY.md`):

- GitHub is asked once, straight away. A server that applied a push after
  answering would contradict the message. Not reproduced.
- Hooks, `core.sshCommand`, SSH configuration, proxies, remote helpers and
  credential helpers are outside the address check. Configured push options
  are sent along.
- A reused toolbar button belongs to the command definition that `run()`
  has just replaced, and `stop()` reports an error if that button can't be
  deleted. Both are as in 0.9.2 and can only be observed in Fusion.
- The unusual-configuration job reaches the Git engine through the
  integration tests and the add-in's own calls. Unit tests that build their
  own sandbox replace the global settings and so don't see it. As before
  0.9.3.
- Addresses that are the same repository but written differently are
  refused in some cases (a renamed repository, an SSH host alias, `www.`, a
  relative folder path; and, on servers other than github.com, SSH for a
  saved https address or the short SSH form against `ssh://`). The safe
  side.
- A repository at the very root of an SSH server (`ssh://host/`) is not
  told apart from one at the user's home folder (`host:`).

## 7. Deviations and decisions for the maintainer

*The maintainer decided these points on 2026-12-06: see §12.1. The text
below is as it was put to the maintainer.*

1. **The destination rule covers every backup, not only stored-token
   backups.** This is wider than the audit's recommendation and changes
   behaviour for three setups: a folder set to push to two places is refused;
   a saved address that differs from the folder's is refused (Edit
   Repository… now says so when you keep the folder on the old address);
   Check My Setup reports the mismatch as a problem. *To confirm or narrow.*
2. **Two small corrections beyond IA-01 to IA-04** came out of the approved
   stand-in review: the toolbar button's id, and the taken event id (§4).
   Both are a few lines, have tests, and change code that runs when the
   add-in starts. *To confirm, or to revert before live testing.*
3. **Pre-emption (risk R-30) was found and not corrected.** One documented
   line (`isExecutedWhenPreEmpted = False`) would make Fusion cancel the
   dialog instead of executing it. It is outside the approved corrections.
   Step 3 of the exploratory checklist observes it. *To decide.*
4. **The audit's plan listed defect-register entries for the four defects.**
   They are in the traceability matrix instead, because the register is for
   problems found in live testing.
5. **`--no-signed`** was added with `--no-follow-tags` (optional in the
   audit's plan).
6. **R-29 and R-30 were added to the risk register** as new risks. No
   existing risk's status was changed. R-21 stays open and not accepted.
7. **Corrections made after the independent review** (§6.1) go beyond the
   wording of IA-02 and IA-04 but serve the same two requirements: the
   refusal of `remote.origin.receivepack` and `uploadpack`; stricter
   address comparison (folders, ports, protocols); and reading a refusal only from Git's
   status line. The last one changes code that 0.9.2 already had. *To
   confirm.*

## 8. What remains unverified

- Whether 0.9.3 starts in Fusion (DEF-001 retest, IA-10).
- Whether the Cancel button appears and works; whether Fusion is usable
  while a backup is sent (IA-09). If the progress window blocks Fusion, the
  maintainer chooses between changing the window and changing the claim.
- The new messages as a user meets them; the destination refusals against
  GitHub.
- First-time setup and sign-in (IA-13); a backup while offline (IA-08).
- Linked components: the `.f3z` export and its restoration (J1, J2; R-06).
- Pre-emption (R-30).
- Every one of the 115 acceptance criteria.

## 9. Deferred, recorded and not implemented

| Item | Why |
|---|---|
| IA-05 simultaneous backups: the loser isn't retried | After 1.0; integrity held in the audit's experiment |
| IA-06 raw Git error when a file is where the design folder should be | After 1.0; the refusal itself is correct |
| IA-07 `Command.isAutoTerminate` assignment | After the campaign, so its removal can't be mistaken for a behaviour change |
| IA-16 `sendToPrintUtility` not set explicitly | Observe during J3, J4 |
| IA-17 inherited `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` | After 1.0 |
| IA-18 two Git processes per exported file | After 1.0 (performance) |
| Git LFS | After 1.0 (R-10) |
| Autodesk App Store track | After 1.0 (R-11) |
| macOS beyond Experimental | After 1.0 (R-09) |

## 10. The candidate

`Push_To_GitHub-0.9.3.zip` and its `.sha256` are built with
`python scripts/package.py build --out dist/candidate-0.9.3 --expect-version 0.9.3`
from the branch's head commit. `dist/` is ignored by Git, so the ZIP is not
in the repository. The commit and the checksum are in the pull request.

It is a **local test build**: validated by the packaging script, not built or
attested by the Release workflow. CI's Package job uploads its own build of
the same commit as the `Push_To_GitHub-test-build` artifact. Because this
computer's Python compresses with a different zlib, the two ZIPs have the
same files but different bytes (see the readiness assessment, §1). Either can
be installed for exploratory testing; a published release always uses CI's.

Install: quit Fusion; delete the old `Push_To_GitHub` folder in
`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`; unzip the candidate so
that `AddIns\Push_To_GitHub\Push_To_GitHub.py` exists; start Fusion.

## 11. From 0.9.3 to 1.0.0

Nothing below is authorized by this report. Each step needs the maintainer.
*Steps 1, 3 and 4 were changed by the maintainer's decisions of 2026-12-06:
see §12.5.*

| Step | Who | What | Done when |
|---|---|---|---|
| 1 | Maintainer | Review and merge the pull request, or ask for changes; decide §7.1 to §7.3 | Merged, or changes requested |
| 2 | Maintainer | Repository settings still open: private vulnerability reporting, the tag ruleset, SHA-pinning enforcement | Settings on |
| 3 | Maintainer | **Exploratory session in Fusion** with the [checklist](../../tests/live/EXPLORATORY_CHECKLIST.md), 1.5 to 2 hours | Each step has an observation |
| 4 | Assistant, on instruction | Fix what step 3 found, with regression tests, as 0.9.4. Decisions: the progress window (IA-09), first-time setup (IA-13), the linked-components wording after J2, pre-emption (R-30) | A candidate with no known defect |
| 5 | Maintainer | Formal campaign on that candidate: the mandatory criteria, with evidence. Any later change to `src/` repeats it | No mandatory criterion Not Run, Failed or Blocked |
| 6 | Maintainer and three people new to Git | Usability sessions X1 to X4 | Three session sheets |
| 7 | Maintainer | Review and decide R-21 (and R-29 with it) | Decision recorded |
| 8 | Assistant, on instruction | Release preparation: release-day wording and its guard (IA-14), consolidated 1.0.0 notes (IA-15), screenshots, version 1.0.0 | `check_release.py --tag 1.0.0` passes; `src/` differs from the final candidate only in the version |
| 9 | Maintainer | Tag, draft release, package checks, publish | Published |

## 12. Addendum: 0.9.4 (release candidate 5), 2026-12-06

The maintainer reviewed this report, decided the points §7 had left open, and
asked for one more correction before exploratory testing. 0.9.4 is 0.9.3 with
that correction. Nothing else in `src/` changed except the version number;
the feature freeze holds; nothing has run in Fusion.

### 12.1 The maintainer's decisions (2026-12-06)

| # | Decision | Effect |
|---|---|---|
| 1 | The destination check applies with every sign-in method (§7.1) | Approved as implemented in 0.9.3 |
| 2 | Both start-up corrections stay: the toolbar button's id, and the recovery from a taken event id (§7.2) | Approved as implemented in 0.9.3 |
| 3 | Pre-emption (risk R-30, §7.3) is corrected, with regression tests. P0 until mitigated | Done in 0.9.4: §12.2 |
| 4 | The corrections that came out of the independent reviews stay (§6.1, §7.7) | Approved as implemented in 0.9.3 |
| 5 | `--no-signed` stays on every push (§7.5) | Approved as implemented in 0.9.3 |
| 6 | R-21 and R-29 stay open until the maintainer's formal disposition | No status changed; noted in the risk register |
| 7 | The candidate is rebuilt and the automated verification repeated before exploratory testing | §12.3, §12.4 |
| 8 | The pull request stays unmerged until the first live testing in Fusion has succeeded | §12.5 |

§7.4 (the audit's findings are in the traceability matrix, not the defect
register) was not among the decisions and stands as reported.

### 12.2 The correction: only Back up now starts a backup (R-30)

- **Autodesk's documentation**, from the API definitions installed with
  Fusion (the build named in `tests/fakes/README.md`), read again on
  2026-12-06, on `Command.isExecutedWhenPreEmpted`: "Specifies what the
  behavior will be when a command is preempted by the user executing another
  command. If true (the default), and all of the current inputs are valid,
  the command will be executed just the same as if the user clicked the OK
  button. If false, the command is terminated."
- **Change.** One line: `PushDialog.build` in `src/push_dialog.py` sets
  `isExecutedWhenPreEmpted = False`. `build` runs in the add-in's
  command-created handler, where a command's properties are set: before any
  input is added, before the execute handler is attached, and before Fusion
  shows the dialog. The add-in has one command, created in this one place.
- **Unchanged.** **Back up now** (the execute event), Cancel, validation,
  the input handlers, the background backup and its clean-up. The add-in
  starts no Fusion command itself, so it can't end its own dialog this way.
- **If the assignment failed in Fusion** (it has no reason to), the handler
  would report an error and the dialog would have no execute handler, so no
  backup could start: it fails on the safe side.
- **The stand-in.** Its default was already the documented one (True); what
  was missing was the behaviour. `adsk.core.preempt(command)` now plays the
  user starting another command, as quoted above. One thing in it is
  assumed and not documented: that a pre-empted command ends even when its
  execute handler sets `executeFailed`. `tests/fakes/README.md`, assumption
  18, says so.
- **A correction to the 0.9.3 risk entry.** It said the publication notice
  would still be asked. The notice is asked once for each repository, so on
  a repository backed up to before, a pre-empted dialog would have published
  without any question. The risk register now says so.

| Test | On the 0.9.3 source | On 0.9.4 |
|---|---|---|
| `PreEmptionTests.test_the_dialog_switches_off_execution_on_pre_emption` | **Fails**: the property is still True | Pass |
| `PreEmptionTests.test_starting_another_command_closes_the_dialog_and_backs_up_nothing` | **Fails**: the backup was executed | Pass |
| `PreEmptionTests.test_with_fusions_default_the_same_action_publishes_the_design` (restores Fusion's default on the dialog: the design is on the remote, and nothing was asked) | Pass | Pass |
| `PreEmptionTests.test_back_up_now_still_starts_the_backup` | Pass | Pass |
| `PreEmptionTests.test_cancel_and_an_incomplete_dialog_are_as_before` | Pass | Pass |
| `test_fake_contract`: `test_a_pre_empted_command_is_executed_unless_it_says_otherwise` (the stand-in follows the quoted text) | Pass | Pass |

The first five are in `tests/unit/test_dialog.py`. "On the 0.9.3 source"
means a scratch copy of `src/` at `fa241d4` with the 0.9.4 tests and
stand-ins, on Python 3.14.

**Focused review.** The change and its tests were re-read against the
documentation by their author, not by an independent reviewer (the maintainer
asked for a focused review, not another audit). Checked: that the property is
set on every command the add-in creates and before the dialog can be shown;
that nothing depends on a pre-empted dialog being executed; that the tests
fail without the correction and for the right reason; that the test of
"nothing was backed up" compares the remote, the local repository, the
messages, the questions, the progress windows and the settings before and
after; that each test asserts directly and none depends on timing.

**What this doesn't show.** Everything above is the simulated Fusion.
Whether Fusion honours the property, which user actions count as starting
another command, and what the user sees when the dialog is ended that way,
can only be seen in Fusion: step 3 of the exploratory checklist, then
criterion H19.

### 12.3 Verification of 0.9.4

Run locally, one suite at a time, on Windows 11 with Git 2.51, on the final
`src/` and `tests/`. Only this section's figures were written afterwards; the
lint, documentation, acceptance and release checks were run again after
that. CI's result for the head of the branch is on the pull request.

| Check | Result |
|---|---|
| Unit tests, Python 3.14 | 400 tests pass (3 skipped: one that writes to the real Windows Credential Manager, two for POSIX file permissions) |
| Unit tests, Python 3.12 | 400 tests pass (the same 3 skipped) |
| Integration tests (`tests/test_runner.py`), Python 3.14 and 3.12 | 35 of 35 pass on each |
| Both suites on Python 3.12 with `GIT_CONFIG_GLOBAL=tests/hostile.gitconfig`, with the temporary-folder guard | 35 of 35 and 400 pass; nothing left behind |
| The R-30 tests, and the same tests on the 0.9.3 source | §12.2 |
| The stand-ins' contract tests (`test_fake_contract.py`) | 8 pass |
| Lint (ruff), documentation links and guards | Pass |
| Acceptance matrix check | Pass: 116 criteria (106 mandatory), rendered files current, all *Not Run* |
| Release consistency (`check_release.py`) | Pass for 0.9.4 |
| The coverage gate's "every test asserts" rule | Pass |
| Package build and validation | Pass (§12.4) |

**The 0.9.3 corrections.** `src/fusion_git_core.py` differs from 0.9.3 in its
version line only, and `src/Push_To_GitHub.py`, `fusion_bridge.py`,
`push_worker.py` and `push_controller.py` not at all. Their regression tests
(`test_audit_corrections.py`, `test_addin_lifecycle.py`,
`test_worker_bridge.py`, `test_dialog_ux.py`) are part of the unit runs
above. The audit's own experiment scripts (§3) were not run again.

Not run locally, as before: the coverage gate's thresholds (its Credential
Manager tests run only in CI), Python 3.10 and 3.11, Ubuntu, macOS, and
anything in Fusion or against GitHub. The maintainer's Credential Manager was
not read or written.

### 12.4 The candidate

`Push_To_GitHub-0.9.4.zip` and its `.sha256`, built with
`python scripts/package.py build --out dist/candidate-0.9.4 --expect-version 0.9.4`
from the branch's head commit. `dist/` is ignored by Git, so the ZIP is not
in the repository; the commit and the checksum are in the pull request. As
in §10, it is a **local test build**: CI's Package job builds the same commit
separately (same files, different bytes), and a published release would use
neither but the Release workflow's own build.

To install it, keeping the installed version for going back, follow
"Install, keeping the old version" in the
[exploratory checklist](../../tests/live/EXPLORATORY_CHECKLIST.md). That
replaces the install note in §10.

### 12.5 What happens next

Nothing below is authorized by this report. Steps 5 to 9 of §11 are
unchanged.

| Step | Who | What |
|---|---|---|
| 1 | Maintainer | Exploratory session in Fusion with 0.9.4 and the checklist. The pull request stays a draft and unmerged |
| 2 | Assistant, on instruction | Record what was found; fix defects with regression tests as the next candidate. Still to decide after the session: the progress window (IA-09), first-time setup (IA-13), the linked-components wording after J2 |
| 3 | Maintainer | When the first live testing has succeeded: review and merge the pull request, and the repository settings of §11 step 2 |

## 13. Addendum: 0.9.5 (release candidate 6), 2026-12-06

The maintainer ran 0.9.4 in Fusion on 2026-12-06 (an exploratory session, not
formal acceptance), reported what worked and three problems with what is on
screen, and approved a targeted correction of those three. 0.9.5 is 0.9.4
with them. No Git, credential, export or worker code changed:
`src/fusion_git_core.py` differs in its version line only, and
`push_worker.py`, `push_controller.py`, `fusion_export.py` and
`dialog_helpers.py` not at all. The feature freeze holds. **0.9.5 has not run
in Fusion.**

### 13.1 What the session with 0.9.4 showed

| Area | The maintainer's report | In the diagnostic log |
|---|---|---|
| The add-in starts; its button; the dialog opens | Successful | One start of 0.9.4 at 06:05:22, no error |
| An ordinary backup, and GitHub has it | "Yep, backup worked perfectly." | Not in the log (see below) |
| Starting another command with the dialog open backs up nothing (R-30) | "That worked" | Not logged by design |
| Cancel during a backup (IA-01); Fusion usable during a backup (IA-09) | "Good!" (one answer for both) | Not in the log |
| A design with linked components: exported, backed up, restored | "That works!" | One such backup: started 06:07:26, exported as `.f3z` at 06:07:27, pushed 06:08:31 to 06:08:39 |
| Stopping and running the add-in again; restarting | "That worked. Ive done that while doing other tests" | Not in the log |
| Collecting diagnostics | Successful | The snapshot itself |
| Network interruption | Skipped | |
| Destination and credential safeguards, design identity offline, STL dimensions | Not tested in Fusion | |

- **Evidence.** The snapshot
  `%USERPROFILE%\FTG-Live-Evidence\20261206-061013-exploratory-0-9-4`
  (`note.txt`, the redacted log, the settings), on the maintainer's computer
  and not in the repository. For 2026-12-06 the log holds one start and one
  backup, then nothing until the snapshot at 06:10:13. The other backups, the
  cancellation and the stop-and-run rest on the maintainer's reports alone;
  why they are not in the log is not known (they may have come after the
  snapshot).
- **Exploratory, not formal.** Several answers confirm a group of steps
  without saying what was seen at each. No acceptance criterion changed
  status because of them: all 117 are *Not Run*.
- **The maintainer's screenshots** of the three problems were not available
  to the assistant. §13.2 rests on the maintainer's descriptions, the log
  and the code.
- **Not as the checklist asked:** the backup in the log went to one of the
  maintainer's own saved repositories, not the disposable test repository,
  and no copy of the previous install was kept for going back. The retest
  list asks for both.
- **DEF-001** (0.9.1 failed to start in Fusion): the start-up above is its
  retest, so the register now says *Verified*, by an exploratory
  observation. Its formal criteria (W1, K1, K3, K4, K5, K9, P3) stay *Not
  Run*.

### 13.2 Causes

| | Seen in Fusion | Cause | How sure |
|---|---|---|---|
| **DEF-002** (blocker) | A progress window lay over the question about linked components; the question couldn't be answered. It didn't happen on a later attempt | The dialog showed "Exporting the design…", hid that window with its bar at 0 of 2, kept the object, and then asked its questions. The background backup hid its own window in the same unfinished way before its messages, and not at all for a message from the dialog | **The order of events is confirmed** in the 0.9.4 code and agrees with the log (64 seconds between the export and the start of the push, when the questions were on screen). **Why a hidden window was on screen is a hypothesis**: that Fusion shows an unfinished, hidden progress dialog again when a message box opens. Not reproduced; nothing in Autodesk's documentation says so |
| **DEF-003** | The progress window had no background; the model showed through | Both progress windows set `isBackgroundTranslucent = True`. Up to 0.4.0 the code set a property that doesn't exist, so Fusion's default (not translucent) applied; the real property came in with commit `41d14dd` | **Confirmed in the code.** That this is all of what the maintainer saw can only be seen in Fusion |
| **DEF-004** (reported as "UX-01") | The dialog was cramped; labels and values were cut off | No size was asked for, so Fusion's default width applied. Three full-width buttons sat in the middle of the Repository group, empty status lines took two rows each, and the first-backup help was one paragraph under the fields | **Inferred** from the code and the description |

"UX-01" already names a finding of the first audit (used in code comments and
criteria), so the cramped dialog is recorded as DEF-004.

**DEF-005, found in the log and not corrected.** At 06:08:39,004 the add-in
logged an error that the result of the backup "couldn't be passed to Fusion";
8 ms later Fusion delivered it and the summary appeared. `fireCustomEvent`
returned a false value for an event it did deliver (no exception was logged).
Autodesk documents the return as "Returns true if the event was successfully
added to the event queue". In this session the only effect was a misleading
log line. In the code the same false value could drop a summary or count a
question as answered No (the safe side: nothing is published). It is outside
the approved scope, so it is recorded (register: *Confirmed*, proposed "fix
before 1.0") and left for the maintainer to decide.

### 13.3 The corrections

Documentation: Autodesk's API definitions installed with Fusion (the build
named in `tests/fakes/README.md`), read on 2026-12-06. Only documented
members are used; no HTML overlay, palette or new dependency.

- **One progress window, and a prompt has the screen to itself (DEF-002).**
  `ProgressWindow` in `src/fusion_bridge.py` owns the add-in's only progress
  dialog. Closing it runs the bar to its maximum, hides it and drops the
  object, as Autodesk's own progress sample does; showing it again makes a
  new dialog. `PromptUI` wraps Fusion's `UserInterface`: every `messageBox`
  and `inputBox` of the dialog and of the bridge, and the folder dialog,
  first closes the window, and nothing can show it while a prompt is open.
  A backup that is still running gets a new window when the prompt has been
  answered; one that ended meanwhile doesn't.
- **The export window** is closed in a `finally`, before any question,
  message or error.
- **Cancel is not lost.** Before a prompt closes the window, the bridge
  reads its Cancel state, so a Cancel pressed just before a message still
  stops the backup (IA-01).
- **Not translucent (DEF-003).** Every window sets
  `isBackgroundTranslucent = False`, Fusion's documented default. The
  window is still Fusion's non-blocking progress dialog and the backup still
  runs on its worker thread; nothing was made blocking.
- **The dialog (DEF-004).** `setDialogInitialSize(540, 600)` and
  `setDialogMinimumSize(440, 320)` ("Sets the initial size of the dialog when
  it is first displayed. If this is not set, Fusion will use a default size
  for the dialog."); a Fusion that refuses them still opens the dialog. Check
  My Setup, Edit Repository and Remove Repository moved to a group of their
  own, **Manage repository**, closed for an everyday backup and open while a
  new repository is set up. The first-backup steps are one to a line, above
  the fields they describe. A status line with nothing to say is hidden.
  Every input, validation rule and handler is the same; nothing was removed.
  The sizes are in pixels and are a first choice: how they look at the
  maintainer's display scaling is step 3 of the retest.

### 13.4 Regression tests

- `tests/unit/test_prompt_sequencing.py` (new): the linked-components
  question answered Yes and No, an error while it is open, an error and a
  refused file type during the export, the publication and identity
  questions, messages and questions during a running backup, Cancel just
  before a message, the folder dialog, a backup that ends while a message is
  open, the summary, every window's settings, and `ProgressWindow` itself.
- `DialogLayoutTests` in `tests/unit/test_dialog_ux.py`: size, order of the
  dialog, the new group, the help text, the status lines.
- `test_fake_contract.py`: the stand-in's dialog-size methods follow the
  documented signature.
- **A rule in the harness for every add-in test**, old and new: the test
  fails if a message box, input box or folder dialog opened while a progress
  dialog was showing, or had been hidden before reaching its maximum. No
  existing test needed changing to pass it.

On the 0.9.4 source (a scratch copy of `src/` at `2a05fa4` with the 0.9.5
tests and stand-ins, Python 3.14), 29 of the 33 new sequencing and layout
tests fail. The four that pass test the harness rule itself and a Fusion
that can't size a dialog. Read that figure with two cautions. Ten of the 29
fail because what they test is new (`ProgressWindow`, the sizes), not
because an assertion about behaviour failed. And "hidden before reaching its
maximum" is a rule of the stand-in, written from the hypothesis in §13.2: it
shows that the tests detect the 0.9.4 order of events, not that each case
was a visible fault in Fusion. The stand-in draws nothing; it does not
simulate rendering.

**Focused review.** As for 0.9.4, the changes and tests were re-read against
the documentation by their author, not by an independent reviewer.

### 13.5 Verification of 0.9.5

Run locally, one suite at a time, on Windows 11 with Git 2.51, on the final
`src/` and `tests/`. Only this section's figures were written afterwards; the
lint, documentation, acceptance and release checks were run again after
that. CI's result for the head of the branch is on the pull request.

| Check | Result |
|---|---|
| Unit tests, Python 3.14 | 434 tests pass (3 skipped: one that writes to the real Windows Credential Manager, two for POSIX file permissions) |
| Unit tests, Python 3.12 | 434 tests pass (the same 3 skipped) |
| Integration tests (`tests/test_runner.py`), Python 3.14 and 3.12 | 35 of 35 pass on each |
| Both suites on Python 3.12 with `GIT_CONFIG_GLOBAL=tests/hostile.gitconfig`, with the temporary-folder guard | 35 of 35 and 434 pass; nothing left behind |
| The new tests, and the same tests on the 0.9.4 source | §13.4 |
| The stand-ins' contract tests (`test_fake_contract.py`) | 9 pass |
| Lint (ruff), documentation links and guards | Pass |
| Acceptance matrix check | Pass: 117 criteria (107 mandatory), rendered files current, all *Not Run* |
| Release consistency (`check_release.py`) | Pass for 0.9.5 |
| The coverage gate's "every test asserts" rule | Pass |
| Package build and validation | Pass (§13.6) |

**What worked in 0.9.4.** The regression tests of the earlier corrections
(IA-01 to IA-04, R-30, DEF-001, the destination, consent, credential and
transaction tests) are unchanged and part of the runs above.

Not run locally, as before: the coverage gate's thresholds (its Credential
Manager tests run only in CI), Python 3.10 and 3.11, Ubuntu, macOS, and
anything in Fusion or against GitHub. The maintainer's Credential Manager was
not read or written.

### 13.6 The candidate

`Push_To_GitHub-0.9.5.zip` and its `.sha256`, built with
`python scripts/package.py build --out dist/candidate-0.9.5 --expect-version 0.9.5`
from the branch's head commit. `dist/` is ignored by Git, so the ZIP is not
in the repository; the commit, the size and the checksum are in the pull
request. As before it is a **local test build**: CI's Package job builds the
same commit separately (same files, different bytes), and a published
release would use neither but the Release workflow's own build.

### 13.7 Where each thing stands, and what is left before 1.0.0

| | Shown by the automated tests | Still to be seen in Fusion |
|---|---|---|
| DEF-002 | No prompt opens while a progress window is showing or part-way; Yes, No and errors leave nothing on screen; the progress comes back for a running backup; consent and Cancel behave as before | That the question is on top and can be answered, every time (retest steps 5 and 6). The cause of the window appearing is a hypothesis, so this is the correction most in need of the retest |
| DEF-003 | Every window asks for an opaque background | What the window looks like (step 7) |
| DEF-004 | The size is asked for; the order, groups and status lines are as designed | Whether it reads well at the maintainer's display scaling (step 3) |
| DEF-005 | Nothing: not changed | The log of the retest shows whether it happens again |

**Not conclusively diagnosed:** why Fusion had a progress window over the
question (DEF-002), why it happened once and not the next time, and why
`fireCustomEvent` reported a failure for an event it delivered (DEF-005).

The focused retest is
[`tests/live/RETEST_0_9_5.md`](../../tests/live/RETEST_0_9_5.md): ten steps,
about half an hour. Nothing in it records a Pass or Fail.

**Remaining before 1.0.0** (nothing here is authorized by this report):

1. Maintainer: the focused retest of 0.9.5, with a diagnostic snapshot.
2. Maintainer: decide DEF-005 (fix before 1.0, or accept).
3. If the retest succeeds: formal release qualification, not another
   development sprint. That is the acceptance matrix in Fusion, all 107
   mandatory criteria, including those the exploratory session touched and
   those it didn't (network interruption, the destination and credential
   safeguards, design identity offline, STL dimensions, R-30 as H19).
4. Maintainer: the disposition of **R-21** and **R-29**, which stay open,
   and of R-30.
5. Maintainer: review and merge the pull request, and the repository
   settings of §11 step 2.
6. Release preparation and publication: §11 steps 8 and 9.
