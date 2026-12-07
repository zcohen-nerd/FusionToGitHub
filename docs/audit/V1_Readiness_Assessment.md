# v1.0 readiness assessment

**Current candidate:** 0.9.6 — 1.0.0 release candidate 7, feature-frozen, unpublished, pending a focused live retest and the formal campaign (§11). This document was written for 0.9.1; §7 to §11 record what changed since.

**Candidate at the time of writing:** 0.9.1 — 1.0.0 release candidate 2, feature-frozen, unpublished. 0.9.0 was approved as release candidate 1 by the maintainer on 2026-11-28; 0.9.1 adds only the maintainer's pre-testing changes (§6).
**Date:** 2026-11-28
**Basis:** the v1.0 readiness audit (2026-11-26) and its Definition of Done (§R), the maintainer's decisions to date, the sprint reports S3–S7, and the independent pre-release reviews of S7.

## Verdict

**Feature-complete and automatically verified; not yet release-ready.**

Every engineering item the audit planned for 1.0 is implemented and covered by automated tests on Windows, macOS and Ubuntu. Two independent reviews in S7 (security, correctness) found no release-blocking problems, and every finding they raised has been fixed or documented. A third review (test quality) found no blockers either.

What stands between this candidate and 1.0 is evidence that only real Fusion, GitHub and people can provide:

1. **The live verification campaign** (102 mandatory criteria in the [acceptance matrix](../../tests/ACCEPTANCE_MATRIX.md)). None has been run yet.
2. **The linked-component restore check, J2**, which R-06's conditional acceptance requires before 1.0.
3. **The usability test** with at least three people new to Git (X1–X4).
4. A small number of **maintainer settings and decisions** (§5), and the maintainer's review of **R-21**, which is open (§3).

Nothing in this assessment, or in the code, has been verified in real Fusion. Simulated tests are never counted as live evidence.

## 1. Definition of Done (audit §R)

| Area | Item | State |
|---|---|---|
| Release integrity | Tag on main; CI on that SHA; version surfaces agree | Ready in the tooling (`check_release.py`, release workflow); applies at tagging |
| | Draft release with ZIP, `.sha256`, attestation; digest checked; human smoke test; immutable releases; tag ruleset | Draft, attestation and immutable releases in place; **tag ruleset not yet configured** (maintainer; the recommended ruleset and its compatibility with the release workflow are in CONTRIBUTING → Releasing); smoke test = live P1/P4 |
| | Byte-identical builds; commit SHA in the ZIP comment | Done with one toolchain: two builds with the same zlib are byte-identical. A build with a different zlib (this maintainer's Python uses zlib-ng) has identical files, names, timestamps and permissions but different compression, so the published ZIP is always CI's |
| | Validator rejects bad packages; exact contents; tools and tests absent | Done (now including `resources/`) |
| | No binaries tracked | Done (icons are small PNGs by design; no ZIPs) |
| Data integrity | I1 tree, index, stash, HEAD, local refs unchanged | Done (snapshot now also covers `.git/config`, HEAD, hooks); the dirty-tree and private-commit cases are tested, detached HEAD and mid-merge only by design (nothing is checked out) |
| | I2 no force push | Done (`T_NOFORCE`, `T_PIPE_09`) |
| | I3 no local-only commit published | Done (`T_PIPE_03`) |
| | I4 truthful results; CLI exit codes | Done; S7 fixed three misreporting edge cases |
| | I5 timeouts, non-interactive | Done (`T_PIPE_12`) |
| | Non-ASCII names, identities, messages | Done |
| | Size gate before any Git command | Done (`T_PIPE_13`) |
| | Coverage: core ≥ 85 %, add-in layer + controller ≥ 60 %, floor enforced | Done (see §3) |
| | Passes under a hostile global Git config; no temp directories left | Done (CI job with `tempdir_guard`) |
| Security and privacy | I6 no credential in config, logs, `.git/config`, helper stores; none visible to hooks; token URLs rejected | Done; plus token out of every process environment (R-21 E4) and an end-to-end scan test |
| | Masked token input; symlink escapes refused | Done (masking live check D1); symlink escapes moot (nothing written into the repository folder) |
| | PRIVACY.md published and linked; publication notice | Done |
| | Every SECURITY.md claim re-verified; private vulnerability reporting enabled | Claims re-verified by the S7 security review; **private vulnerability reporting off** (maintainer) |
| | Release workflow permissions, `persist-credentials: false`, SHA-pinned actions | Done; every pin checked against its tag on 2026-11-28 and guarded by `test_workflow_pins.py`, so enforcement can be turned on (maintainer setting) |
| Fusion and platform | Live procedure passes on Windows 11 (build recorded) | **Pending: the campaign** |
| | macOS passes or is labelled Experimental everywhere | Labelled Experimental everywhere; macOS criteria are *if available* |
| | One toolbar button after Stop/Run ×3 and a forced kill; two installs warn | Implemented and simulated; live K4, K9, K6 pending |
| | Linked components: restorable archive or explicit warning | `.f3z` export with explicit warning; **J2 pending (required)** |
| | Network loss: readable failure within the timeout; Fusion responsive | Implemented and tested; live F2, F4 pending |
| | Load time measured | Live P3 pending |
| User experience | Usability test with 3+ people new to Git | **Pending** (protocol ready: `docs/USABILITY_TEST.md`) |
| | Single history default; snapshots under Advanced; no Force Push or STEP protocol options | Done |
| | OK disabled until valid; no traceback in any dialog; plain first line and next step | Done (simulated); live U1, U13 pending |
| | Success dialog: Open on GitHub, Copy link, short SHA, Fusion version | Done |
| | One display name; original icon with 16/32 px and 120 px | Done |
| Documentation and OSS | README outline; install from the release ZIP; restore, uninstall, size limits, public-repo warning, trademark | Done |
| | Each procedure once; grep guards | Done (guards in the docs check) |
| | CHANGELOG Keep-a-Changelog with credits incl. DiegoV71 | Done |
| | CONTRIBUTING, SUPPORT, issue forms, PR template, Code of Conduct; community profile 100 % | Done (profile 100 %) |
| Distribution | Community Store: install action, icon, screenshots; upgrade from 0.3.x tested; trusted source | Trusted source done; icon via `community-store.json`; **screenshots and Store live checks pending** |
| | Autodesk track | Deferred (decision Q7/Q8) at the time of writing; **reinstated for 1.0 on 2026-12-06** (§11) |

## 2. Automated verification (S7, local Windows; CI on the pull request)

See the closing section of the [S7 report](S7_Implementation_Report.md) for the
exact counts, coverage per module and CI run.

## 3. Risks

The [risk register](../RISK_REGISTER.md) was reviewed in full for this
candidate. No risk is High.

The two Medium risks are:
- **R-06** (linked components): accepted conditionally, with J2 required for 1.0.
- **R-18** (the simulated Fusion may differ from Fusion): managed by the live campaign.

New in S7: **R-28**, `.f3z` backups also publish the linked designs. It is mitigated by the notice and PRIVACY.md and, since 0.9.1, by the question asked before every such backup, which says explicitly that the linked designs are published to the repository (maintainer requirement, 2026-11-28).

**R-21** is **open** (maintainer, 2026-11-28), pending the maintainer's review of the E4 mitigation, the temporary credential file's lifecycle, and the residual threat from programs running as the same user. Its last open route (E4) is mitigated in code, but it is not accepted.

## 4. Live campaign and usability

- **[Acceptance matrix](../../tests/ACCEPTANCE_MATRIX.md):**
  - 112 criteria, 102 of them mandatory;
  - organised by the 20 user workflows;
  - each with a requirement or risk reference, prerequisites, procedure and expected result;
  - fields for the actual result, evidence, status and defect;
  - all *Not Run*.
- **[Run order](../../tests/MANUAL_CHECKLIST.md):** about three hours for steps 0–16, starting from 0.4.0.
- **[Fixtures](../../tests/live/README.md):** test designs and disposable repositories.
- **[Usability protocol](../USABILITY_TEST.md).**
- **Two stages** (maintainer, 2026-11-28): exploratory bug hunting and usability review, with defects fixed in new candidates; then formal execution of the mandatory criteria against a corrected candidate.
- **Defects:** the tester describes problems in their own words ([defect workflow](../../tests/live/DEFECT_WORKFLOW.md)). The assistant records each one in the [defect register](../../tests/DEFECT_REGISTER.md), with reproduction, severity, affected requirements and criteria, the fix, the regression test and the retest. The affected criteria are re-run, and before 1.0 the complete mandatory suite is repeated on the final candidate.

## 5. Outstanding maintainer actions

1. **Run the live campaign** on the candidate and record the results in `tests/acceptance/criteria.csv`. Include J2, and the usability sessions with 3+ people.
2. **Repository settings:**
   - turn on private vulnerability reporting;
   - add the tag ruleset recommended in CONTRIBUTING → Releasing (block updating and deleting version tags);
   - turn on SHA-pinning enforcement for actions (every action is already pinned), then do one Release dry run;
   - consider turning off the unused wiki.
3. **When a running-history release is published,** update the repository description (S6 report §5).
4. ~~Decide the release-candidate naming.~~ **Decided (2026-11-28):** 0.9.0 is release candidate 1; defect-resolution candidates increment the patch version (0.9.1 = candidate 2).
5. ~~Master icon and author name.~~ **Decided (2026-11-28):** `branding/icon-master.png` is committed; the author is Zachary Cohen everywhere.
6. **Publishing:** nothing is published. 0.4.0 remains the public release, and the intermediate development versions are skipped (maintainer, 2026-11-28). Publishing any candidate, or 1.0.0, needs your explicit authorization.
7. **Keep DiegoV71 informed** (issue #11) when a candidate is ready for an independent macOS and Community Store test.
8. **Review R-21** (above): the E4 mitigation, the credential file's lifecycle, and the residual same-user threat model.

## 6. Release candidate 2 (0.9.1)

The maintainer approved 0.9.0 as release candidate 1 on 2026-11-28 and asked
for these changes before live testing. None is a new feature.

| Change | In the package | Evidence |
|---|---|---|
| The linked-components question states that an `.f3z` publishes the linked designs (R-28) | Yes | `test_fusion_export.py`, `test_dialog_exports.py`; live J1 |
| Author standardised as Zachary Cohen | Yes (`LICENSE`) | — |
| Master icon committed as `branding/icon-master.png` | No | SHA-256 in `branding/README.md` |
| R-21 open, pending maintainer review | No | Risk register |
| Actions pinning verified; tag ruleset and enforcement documented | No | `test_workflow_pins.py`; CONTRIBUTING → Releasing |
| Defect workflow, register and diagnostics snapshot | No | `tests/live/DEFECT_WORKFLOW.md`, `test_acceptance_matrix.py`, `test_live_tools.py` |

The 112-criterion acceptance matrix is unchanged in scope. J1's expected
result now includes the R-28 wording. Every criterion is still *Not Run*.

## 7. Release candidate 3 (0.9.2)

Exploratory testing of 0.9.1 found **DEF-001** at the first step: the add-in
didn't start in Fusion. The cause was the R-25 load check, which depended on
how the tests loaded the add-in, not on how Fusion does. Every version since
0.6.0 was affected. The tests now load the add-in the way Fusion's host does
(fakes README assumption 35). See the [defect register](../../tests/DEFECT_REGISTER.md).
This confirms R-18: simulated tests can't stand in for the live campaign.

## 8. Release candidate 4 (0.9.3)

An independent audit of 0.9.2 (2026-12-05) concluded that 0.9.2 should not be
published as 1.0.0: it confirmed four defects by reading and by experiment
(IA-01 to IA-04), and found that nothing since 0.4.0 had run in Fusion. The
maintainer approved their correction as 0.9.3, with the priorities in the
[traceability matrix](V1_Traceability_Matrix.md). What was done, the evidence
and what is still open are in the
[0.9.3 implementation report](RC4_Implementation_Report.md).

- **The verdict above is unchanged:** not release-ready. 0.9.3 is a candidate
  for exploratory testing in Fusion
  ([checklist](../../tests/live/EXPLORATORY_CHECKLIST.md)). No correction in it
  has been confirmed in Fusion.
- **§1, "I4 truthful results":** the audit showed one case that was not
  truthful (a push failure after GitHub had accepted the backup). Corrected in
  0.9.3.
- **§1, security:** the claim that a stored token reaches only the chosen
  repository was false for a folder with a second push address. Corrected in
  0.9.3, and the rule now covers every backup (risk R-29).
- **§3, risks:** R-21 remains open and not accepted; its disposition stays
  with the maintainer. R-06's conditional acceptance and its J2 requirement
  are unchanged. New: R-29 (mitigated, not accepted) and R-30 (open).
- **§4:** the acceptance matrix has 115 criteria, 105 of them mandatory (three
  added: R2b, C9, C10; C5, I2, B1, E2 and F4 extended). All are *Not Run*.
- **CI** also runs on Python 3.14.

## 9. Release candidate 5 (0.9.4)

On 2026-12-06 the maintainer decided the points the 0.9.3 report had left
open and asked for one more correction before exploratory testing. 0.9.4 is
0.9.3 with that correction and nothing else
([0.9.3 implementation report](RC4_Implementation_Report.md), §12).

- **The verdict is unchanged:** not release-ready. 0.9.4 is the candidate for
  exploratory testing in Fusion. Nothing in it has been confirmed in Fusion.
- **Approved as implemented in 0.9.3:** the destination check for every
  sign-in method, the two start-up corrections, the corrections from the
  independent reviews, and `--no-signed` on every push.
- **R-30** (starting another Fusion command executes the open dialog) is
  corrected: mitigated in the implementation, awaiting live verification. It
  is neither verified nor accepted.
- **R-21 and R-29 stay open** until the maintainer's formal disposition.
- **§4:** the acceptance matrix has 116 criteria, 106 of them mandatory (H19
  added for R-30). All are *Not Run*. Exploratory testing comes before the
  formal campaign and records no Pass or Fail.
- **The pull request stays unmerged** until the first live testing in Fusion
  has succeeded.

## 10. Release candidate 6 (0.9.5)

On 2026-12-06 the maintainer tried 0.9.4 in Fusion: the first run of any
version since 0.4.0. The backup worked. Three problems of the user interface
were found and are corrected in 0.9.5
([implementation report](RC4_Implementation_Report.md), §13).

- **The verdict is unchanged:** not release-ready. What changed is that the
  core workflow has now been seen working in Fusion, in an exploratory
  session.
- **Exploratory observations are not acceptance results.** The maintainer
  reported start-up, an ordinary backup, publication to GitHub, pre-emption
  (R-30), cancellation, Fusion staying usable during a backup, a linked
  design and stop/run as working. The session's log corroborates one
  start-up and one backup of a linked design; the rest rests on
  the reports, some of which cover several workflows at once. The network
  interruption was skipped. The destination and credential safeguards, the
  offline design identity and the STL dimensions were not tried.
- **Corrected in 0.9.5, live retest pending:** DEF-002 (a progress window
  over a question; release blocker), DEF-003 (the progress window had no
  background) and DEF-004 (the cramped dialog).
- **Recorded, not changed:** DEF-005 (a log line that reports a delivered
  result as lost). It needs the maintainer's decision.
- **DEF-001** is verified by the exploratory start-up; its formal criteria
  are still to run.
- **R-30** has a successful exploratory observation; formal verification
  (H19) and acceptance are outstanding. **R-21 and R-29 stay open.**
- **§4:** the acceptance matrix has 117 criteria, 107 of them mandatory (H20
  added for the dialog; H18, C5, J1 and I5 amended). All are *Not Run*.
- **Next:** the focused retest
  ([`tests/live/RETEST_0_9_5.md`](../../tests/live/RETEST_0_9_5.md)). If it
  succeeds, formal release qualification follows (report §13.7), not another
  development sprint. The pull request stays a draft and unmerged.

## 11. Release candidate 7 (0.9.6)

After 0.9.5 the maintainer retested it in Fusion and recorded DEF-002,
DEF-003 and DEF-004 as verified. On the same day the maintainer decided that
1.0 is to be published on the Autodesk Design and Make Marketplace, and had
DEF-005 corrected ([implementation report](RC7_Implementation_Report.md)).

- **The verdict is unchanged:** not release-ready. No formal criterion has
  been run.
- **DEF-005 is corrected in 0.9.6, live retest pending.** It is *Fixed*, not
  *Verified*. With it, no known software defect is open. Why Fusion reported
  a delivered message as not sent is still not known, so the retest may not
  meet the situation at all
  ([`tests/live/RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md)).
- **DEF-001 to DEF-004** stay verified, by exploratory and focused retests.
  Their formal criteria are still to run.
- **The Definition of Done gains the Autodesk track** (§1, Distribution).
  R-11 is open and is a requirement of 1.0. Autodesk's published
  requirements were read and recorded with their sources in the
  [compliance matrix](../marketplace/COMPLIANCE_MATRIX.md). The submission
  is prepared, not made.
- **New obstacles to 1.0 that the Autodesk track brings:**
  1. Autodesk's start-up target (under 0.005 seconds) is probably not met.
     It has to be measured Autodesk's way before anything is decided.
  2. The Publisher Agreement, which outranks the published guidelines, could
     not be read.
  3. The installer is Autodesk's and does not exist yet; installing,
     upgrading and uninstalling through it are untested.
- **§4:** the acceptance matrix has 125 criteria, 110 of them mandatory (I8,
  P5 and P6 added; P3 amended; Z1 to Z5 added as *if available*, for the
  package Autodesk builds). All are *Not Run*.
- **R-21 and R-29 stay open.** Nothing was accepted or closed.
- **Next:** the focused retest of 0.9.6 with the start-up measurement, then
  the decisions that could still change the product, then formal release
  qualification, then submission, in the order of the
  [qualification plan](../marketplace/QUALIFICATION_PLAN.md). The
  maintainer merged pull request #29 (0.9.5) into `main` on 2026-12-06 (2026-12-07, 01:18 UTC);
  0.9.6 is in a new draft pull request and is not merged. Nothing is
  tagged, published or submitted.
