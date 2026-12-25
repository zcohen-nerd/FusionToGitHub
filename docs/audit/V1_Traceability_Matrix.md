# v1.0 requirements traceability matrix

Every finding in the v1.0 readiness audit's backlog (§N of the
[audit report](FusionToGitHub_v1_Audit_Report.md)), traced to where it was
addressed, the automated evidence, and the live acceptance criteria that
still have to confirm it in real Fusion ([acceptance matrix](../../tests/ACCEPTANCE_MATRIX.md)).
State as of 0.9.1 (1.0.0 release candidate 2), 2026-11-28. The findings of the
independent audit of 0.9.2 (2026-12-05) are traced in the last section, as of
0.9.3 (its row on pre-emption as of 0.9.4).

**Status values**
- **Done:** implemented, with automated evidence, and no live check needed
  (or the live check is listed only as a release smoke test).
- **Done, live pending:** implemented and tested automatically (against
  simulated Fusion where Fusion is involved); not yet confirmed live.
- **Partial:** partly addressed; the remainder is stated.
- **Deferred:** intentionally after 1.0, with the reason.
- **Maintainer:** needs a repository setting or decision only the maintainer can make.

Test files are in `tests/unit/` unless a path is given; `T_…` ids are in
`tests/test_runner.py`.

## Release integrity and packaging

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| PKG-01 | 0.3.2 Latest, empty, mismatched | 0.3.3 | Done | 0.3.3 released with asset; 0.3.2 marked pre-release | — |
| PKG-02 | No pre-publication gate | 0.3.3 | Done | `release.yml` draft-only, `check_release.py` | P1 |
| PKG-03 | Weak package validator | 0.3.3 | Done | `scripts/package.py validate` (exact file set, ID, imports); `test_package_isolation.py` | P1 |
| PKG-04 | Dispatch artifact | 0.3.3 | Done | Release workflow `workflow_dispatch` dry run | — |
| PKG-05 | Committed stale ZIP | 0.3.3 | Done | No ZIP tracked; `dist/` ignored | — |
| PKG-06 | Tag only main SHAs | 0.3.3 | Done | `check_release.py --require-on-main` in `release.yml` | — |
| PKG-07 | Draft-first / immutable releases | 0.3.3 | Partial / Maintainer | Draft-first done; immutable releases **on** (GitHub API); a tag ruleset is not configured yet (only a `main` ruleset). Recommended ruleset and its release-workflow compatibility documented in CONTRIBUTING (0.9.1); `test_workflow_pins.py` checks that the release workflow never creates, moves or deletes tags | — |
| PKG-08 | Versioned asset name | 0.3.3 | Done | `Push_To_GitHub-<version>.zip` | — |
| PKG-09 | Exclude dev tools | 0.3.3 | Done | `EXCLUDED_FILES` in `package.py` | — |
| SEC-06 | Release permissions, reproducibility, provenance | 0.3.3 | Done | Pinned actions, minimal permissions, attestation, byte-reproducible ZIP | P1 |
| DOC-05 | CHANGELOG, credit, withdrawn note | 0.3.3 | Done | CHANGELOG (Keep a Changelog), DiegoV71 credited | P2 |
| OSS-02 | Dev setup / releasing docs | 0.3.3, 0.8.0 | Done | CONTRIBUTING (setup, checks, releasing, Community Store) | — |

## Data integrity (Git pipeline)

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| REL-01 | Force push / remote overwrite | 0.3.3, 0.4.0 | Done | Force push removed; fast-forward only; `T_NOFORCE`, `T_PIPE_09` | — |
| ARCH-05 | Worktree-independent commit path | 0.4.0 | Done | Temporary index + `commit-tree`; `T_PIPE_01–05` | C6 |
| REL-05 | Rebases the user's branch | 0.4.0 | Done | No checkout or rebase; `T_PIPE_03` snapshot (now incl. `.git/config`, HEAD, hooks) | C6 |
| SEC-01 | Publishes private local commits | 0.4.0 | Done | Commits built on GitHub's tip; `T_PIPE_03` | — |
| REL-02 | Wrong / stranded stash | 0.4.0 | Done | No stash used (ARCH-05) | — |
| REL-03 | Locale decoding | 0.4.0 | Done | `LC_ALL=C`, UTF-8 decoding; non-ASCII tests | — |
| REL-04 | False "restored"; CLI rc 0 | 0.4.0 | Done | Truthful results; CLI exit codes tested | — |
| REL-06 | Timeouts / prompts / UI blocking | 0.4.0, 0.6.0 | Done, live pending | Timeouts on every git call, `GIT_TERMINAL_PROMPT=0`, background push; `T_PIPE_12`, `test_push_worker.py`. Residual: new-repository clone on the main thread (R-04) | I1, F2, F4 |
| REL-07 | Failure residue on the user branch | 0.4.0 | Done | Nothing written locally; temporary ref removed even if cleanup fails (`test_release_review_fixes.py`) | — |
| REL-08 | Detached HEAD restore | 0.4.0 | Done | Moot: HEAD never changed (ARCH-05) | — |
| REL-09 | In-progress operation guard | 0.4.0 | Done | Moot: working tree and index never touched | — |
| REL-10 | Setup re-points origin | 0.4.0 | Done | Asks before re-pointing; `test_dialog.py` | B1 |
| REL-12 | `.gitattributes` / line endings | 0.4.0 | Done | `hash-object --no-filters`; `.gitattributes` on bootstrap; `T_PIPE_15` | — |
| REL-14 | `stash pop --index` | 0.4.0 | Done | Moot (no stash) | — |
| BUG-08 | `--` separators / ref validation | 0.4.0, 0.7.0 | Done | `--` before paths, `check-ref-format`, `branch_name_problem`; remote SHAs validated (0.9.0) | — |
| UX-09 | Override to main warning | 0.4.0 | Done | Distinct question for the default branch | I5 |
| PERF-01 | `push -u` growth | 0.4.0 | Done | No `-u`, no local branches created | — |
| TEST-02 | Failure-path test suite | 0.4.0 | Done | `tests/test_runner.py` pipeline cases | — |
| DOC-03 | Public-exposure and size warnings, size gate | 0.4.0 | Done | 100 MB refusal, 50 MB question, publication notice; `T_PIPE_13` | B4 |
| BUG-04 | Partial export reported as success | 0.6.0 | Done, live pending | All-or-nothing (`export_checks`); `test_dialog_exports.py` | J6 |
| R-24 | Design folders across profiles (risk) | 0.7.0 | Done, live pending | HISTORY markers; `test_core_design_folders.py`, `test_dialog_ux.py` | U14 |

## Security and privacy

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| SEC-02 | Helper persistence / override | 0.4.0 | Done | Helpers reset, one-host inline helper; `T_CORE_03` | D3 |
| SEC-03 | Token in URL | 0.4.0 | Done | Refused and redacted; `T_CORE_05` | B2 |
| SEC-04 | Token visible to hooks / any host | 0.4.0–0.9.0 | Done, live pending | Hooks off, `GIT_ALLOW_PROTOCOL`, destination checks, token out of environments (E4), alternate-refs and maintenance off; `test_core_cancel_hooks.py`, `test_release_review_fixes.py`, r21 probes | D3, R1, R2, S1 |
| SEC-05 | Symlink / junction containment | 0.4.0 | Done | Moot: nothing is written into the repository folder (ARCH-05); the credential sweep doesn't follow links | — |
| SEC-07 | Masked PAT input | 0.5.0 | Done, live pending | `isPassword`; `test_dialog.py` | D1, H5 |
| SEC-09 | File permissions / log redaction | 0.4.0 | Done, live pending | 0600 files, redacting formatter, end-to-end token scan (0.9.0) | G1 |
| SEC-10 | Document hook execution | 0.4.0 | Done | SECURITY.md | — |
| SEC-11 | CLI token via env / getpass | 0.4.0 | Done | `push_cli.py` env var or `getpass` | — |
| SEC-12 | Copilot agent / prompt files | 0.5.0 | Done | Removed (decision Q13) | — |
| SEC-08 | Private vulnerability reporting | — | Maintainer | Off (GitHub API, 2026-11-28); SECURITY.md has the fallback | — |
| COMP-03 | Privacy policy + notice | 0.4.0 | Done, live pending | PRIVACY.md, in-app link, notice once per repository | F1, B4, G2 |
| DOC-06 | SECURITY.md corrections | 0.4.0, 0.8.0, 0.9.0 | Done | Claims re-checked by the S7 security review | — |
| R-21 E4 | Token in process environments (risk) | 0.7.0 | Done, live pending; **risk open** pending maintainer review (2026-11-28) | Per-command credential file; `TokenOutOfEnvironmentTests` | S1, D3 |

## Fusion integration and exports

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| TEST-01 | Fake-adsk add-in tests | 0.5.0 | Done | `tests/fakes/adsk` with 34 documented assumptions | all H-items |
| BUG-02 | F3Z / xref | 0.6.0, 0.9.0, 0.9.1 | Done, live pending | Detection + question (0.6.0); `.f3z` export with fallback (0.9.0); the question says the linked designs are published (R-28, 0.9.1); `test_fusion_export.py`, `test_dialog_exports.py` | J1, J2 (required for 1.0) |
| COMP-01 | macOS git discovery and sign-in | 0.6.0 | Done, live pending | Homebrew-first discovery, Check My Setup helper check; macOS Experimental | M1–M3 |
| COMP-05 | Duplicate installs / migration | 0.3.3, 0.6.0 | Done, live pending | Duplicate guard; `two_versions` scenario | K6, H16 |
| ARCH-01 | Package-relative imports | 0.6.0 | Done, live pending | `test_package_isolation.py` with real 0.3.3/0.4.0 tags | K1, K3, K2 |
| BUG-03 | STEP option no-op | 0.7.0 | Done | Option removed | U5 |
| BUG-05 | STL units / per body | 0.6.0 | Done, live pending | `test_fusion_export.py` | J3, J4, J5 |
| BUG-06 | Filename regex / portable names | 0.6.0, 0.9.0 | Done, live pending | `portable_names`; version-suffix fix (0.9.0) | J7 |
| BUG-07 | addCommand positionID | 0.6.0 | Done, live pending | Control id passed as id; dedupe in all panels; `test_addin_lifecycle.py` | K4, K9, H10 |
| BUG-09 | Misnamed API members | 0.9.0 | Done, live pending | `isBackgroundTranslucent`; `CriticalLogLevel` looked up defensively | C5 |
| UX-03 | Active document validation; Fusion version | 0.7.0 | Done, live pending | Design line, version in HISTORY and summary | U6 |
| COMP-06 | Licence-tier export hints | — | Partial / Deferred | A failed IGES/SAT export stops the backup with Fusion's own reason; no licence-specific hint. Live C7 records what happens | C7 |
| COMP-07 | Windows git discovery | 0.6.0 | Done | `git_candidates` (Program Files, LocalAppData, GitHub Desktop) | U12 |
| REL-11 | Synced-folder warning | 0.6.0 | Done, live pending | `synced_folder_service` | L1, L2 |

## Architecture and quality

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| ARCH-02 | Extract push_controller | 0.5.0 | Done | `push_controller.py`, 91 % coverage | — |
| ARCH-03 | Config schema + edit/remove | 0.5.0 | Done, live pending | `settings_store.py` (schema, atomic, migrations) | E1–E4, A3, A4 |
| ARCH-04 | Dead code / stale docs | 0.5.0, 0.8.0 | Done | Stale documents removed in 0.8.0 | — |
| REL-13 | Config load robustness | 0.5.0 | Done, live pending | Corrupt/newer files preserved; `test_settings_store.py` | F3 |
| TEST-03 | Test isolation / cleanup | 0.5.0 | Done | GitSandbox, tempdir guard in CI | — |
| TEST-05 | Weak tests / manual criteria | 0.5.0, 0.9.0 | Done | Assertion lint in the coverage gate; criteria in the acceptance matrix are measurable | — |
| QUAL-01 | mypy on pure modules | — | Deferred | Not added; ruff and per-module coverage gates cover correctness. Post-1.0 | — |
| QUAL-02 | Broad excepts surfaced | 0.5.0 | Partial | Excepts at Fusion handler boundaries remain by design (an escaping exception breaks the dialog) and are logged; errors reach the user through the catalog | — |

## User experience

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| UX-01 | Single-history default | 0.7.0 | Done, live pending | `test_dialog_ux.py` | U8–U10 |
| UX-02 | validateInputs | 0.7.0 | Done, live pending | `test_dialog_ux.py` | U1 |
| UX-04 | Error catalog / no tracebacks | 0.7.0 | Done, live pending | `error_catalog.py`; every dialog test checks for tracebacks | U13 |
| UX-05 | Open on GitHub / success content | 0.7.0 | Done, live pending | `LinkTests` | U11 |
| UX-06 | Dialog information architecture | 0.7.0 | Done, live pending | S5 report §4 | U1–U7, X1–X4 |
| UX-07 | First-run preflight | 0.7.0 | Done, live pending | `setup_check.py`; `CheckMySetupTests` | U12, U15, N1 |
| UX-08 | Single display name | 0.3.3 | Done | "Push to GitHub"; `T_NAME` | A2 |
| UX-10 | Empty required message | 0.7.0 | Done, live pending | `ValidationTests` | U2 |
| UX-11 | Update / uninstall docs | 0.8.0 | Done, live pending | `docs/INSTALL.md` | W1, W4 |
| COMP-02 | Original icon + resources | 0.7.0 | Done, live pending | `scripts/make_icons.py`, icon tests | U3, W6 |
| COMP-13 | Forced promotion | 0.7.0 | Done, live pending | `test_addin_lifecycle.py` | U4 |

## Documentation, community and distribution

| ID | Finding | Version | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| DOC-01 | Install folder name | 0.3.3, 0.8.0 | Done | Docs guard rejects `AddIns/FusionToGitHub` | W1 |
| DOC-02 | Destructive troubleshooting advice | 0.3.3, 0.8.0 | Done | Rewritten; docs guard rejects `reset --hard` | — |
| DOC-04 | Restore procedure | 0.8.0 | Done, live pending | `docs/RESTORE.md` | W2, V1, X1–X3 |
| DOC-07 | Docs consolidation | 0.8.0 | Done | `docs/README.md`; 12 documents removed | — |
| DOC-08 | Overstated claims | 0.8.0 | Done | Independent documentation review | P2 |
| DOC-09 | Prerequisites consolidated | 0.8.0 | Done | `docs/INSTALL.md` → What you need | W1 |
| DOC-10 | Names / labels / icon in docs | 0.8.0 | Done, live pending | Labels checked against code | W3 |
| DOC-11 | Remove-repo / uninstall / glossary | 0.8.0 | Done | User guide, install guide | W4 |
| OSS-01 | Community health files | 0.8.0 | Done | GitHub community profile 100 % | — |
| OSS-03 | Repository settings hygiene | — | Maintainer | Wiki on; private vulnerability reporting off; tag ruleset missing (recommended one in CONTRIBUTING); SHA-pinning enforcement off, ready to turn on; description outdated after 0.7.0 (S6 report §5) | — |
| COMP-08 | Store artwork / screenshots | 0.8.0 | Partial | `community-store.json` with icon; screenshots not yet captured (real Fusion only) | W5, W6 |
| COMP-09 | Trusted-source request | — | Done | Owner already trusted (`trusted-stores.json`) | — |
| COMP-11 | Trademark disclaimer | 0.8.0 | Done | README footer, SUPPORT | — |
| FEAT-01 | Non-GitHub hosts untested | 0.8.0 | Done | README *Other Git servers* | — |
| TEST-04 | Native Fusion + macOS evidence | — | Pending | The live campaign (acceptance matrix) | all |

## Autodesk App Store track (reinstated for 1.0 on 2026-12-06)

Decision Q7/Q8 left this track until after 1.0. The maintainer's decision of
2026-12-06 makes publication on the Autodesk Marketplace the goal of 1.0 and
supersedes it. Nothing has been submitted. The requirements, each with its
source, are in the [compliance matrix](../marketplace/COMPLIANCE_MATRIX.md)
(MP-01 to MP-27); risk R-11 is open.

| ID | Finding | Status | Evidence | Live |
|---|---|---|---|---|
| COMP-04 | Autodesk EUA | Open: needs the Publisher Agreement, which could not be read (MP-01, MP-23). Maintainer | [Maintainer actions](../marketplace/MAINTAINER_ACTIONS.md) | — |
| COMP-10 | Load-time measurement | Open: Autodesk's target is under 0.005 s (MP-07). Procedure prepared, not measured; no code changed | [Startup performance](../marketplace/STARTUP_PERFORMANCE.md) | P3 |
| COMP-12 | Autodesk submission kit | Prepared in 0.9.6, not submitted | `docs/marketplace/` (listing, quick start, packaging, privacy review, qualification plan); `scripts/package.py stage-marketplace`; `T_PACKAGE` | P5, P6; Z1–Z5 after Autodesk's review |

## Maintainer decisions and risks

The maintainer's decisions (Q1–Q17 and those of 2026-11-26/27/28) are
recorded in the audit report's decision log and the
[risk register](../RISK_REGISTER.md); every open risk names the live criteria
that would resolve it.

## Independent audit of 0.9.2 (2026-12-05), as of 0.9.3

A second, independent audit examined 0.9.2 (`main` at `323efdb`) and found
that it should not be published as 1.0.0 as it stood. Its findings are numbered
IA-01 to IA-18. They were found by reading the code against Autodesk's API
definitions and by experiments with local repositories and synthetic
credentials, **not in live testing**, so they are traced here and not in the
[defect register](../../tests/DEFECT_REGISTER.md), which records problems
found in Fusion. The audit's own deliverables are kept by the maintainer
outside this repository. The maintainer's decisions on them, and what 0.9.3
changed, are in the [0.9.3 implementation report](RC4_Implementation_Report.md).

Priorities are the maintainer's (2026-12-05). "Corrected" means implemented
with a regression test that fails on 0.9.2; none has been confirmed in Fusion.

| ID | Finding | Priority | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| IA-01 | The background backup's progress window has no Cancel button | P1 | Corrected in 0.9.3, live pending | `fusion_bridge._show_progress` sets `isCancelButtonShown`; the stand-in follows Fusion's default; `test_worker_bridge.py`, `test_dialog_ux.py`, `test_fake_contract.py` | C5, I2, I3, H14 |
| IA-02 | A second or rewritten push address receives the stored token and the design | P0 | Corrected in 0.9.3 for every sign-in method, live pending | `fusion_git_core.destination_problem`, called in `PushController.plan`, Check My Setup and `push_export`, and with a stored token in the connection test; also refuses `remote.origin.receivepack`/`uploadpack` (independent review of the change); `DestinationTests`, `ControllerDestinationTests` in `test_audit_corrections.py`; risks R-21 (E3), R-29 | R2, R2b, E2 |
| IA-03 | A backup can publish local tags (`push.followTags`) | P1 | Corrected in 0.9.3, live pending | `--no-follow-tags --no-signed` on every push; `TagTests` | C10 |
| IA-04 | After a push failure the message can contradict what is on GitHub | P1 | Corrected in 0.9.3, live pending | `push_export` asks GitHub after a failed or timed-out push, and says "couldn't be confirmed" whenever that question can't be asked or answered; fixed outcome sentences; `error_catalog.explain`; `PushOutcomeTests`, `CliOutcomeTests`; `T_PIPE_09` | F4, I3 |
| IA-05 | Two backups at the same instant: the loser isn't retried and gets a misleading message | P2 | Deferred (after 1.0) | — | — |
| IA-06 | A file where the design folder should be gives a raw Git error | P3 | Deferred (after 1.0) | — | — |
| IA-07 | `Command.isAutoTerminate` isn't a member of Fusion's API | P3 | Deferred (after the campaign). The stand-in no longer has the member | `test_fake_contract.py` | — |
| IA-08 | A backup while Fusion can't supply the design's id may go to a second folder | P2 | Unverified: a live check was added | — | C9 |
| IA-09 | "Fusion stays usable while the backup is sent" depends on unverified behaviour of the progress window | P1 (verification) | Pending: exploratory testing | Exploratory checklist, step 4 | I1 |
| IA-10 | The DEF-001 fix, and every version since 0.5.0, has never run in Fusion | P0 (verification) | Pending: exploratory testing | Exploratory checklist, step 1 | K1, A2 |
| IA-11 | The Fusion stand-ins aren't checked against Autodesk's definitions | P2 | Partial: reviewed by hand for the members the add-in uses and corrected; contract test added. No automatic comparison in CI | `tests/fakes/README.md`, `test_fake_contract.py`; risk R-18 | all |
| IA-12 | CI doesn't run on the Python version Fusion uses | P2 | Done | `.github/workflows/ci.yml` (3.14 on Windows and Ubuntu) | — |
| IA-13 | First-time setup: the clone and first sign-in run on Fusion's main thread with no progress | P2 | Unverified: B1 now records it. Decision after exploratory testing | — | B1 |
| IA-14 | Release-day wording has no guard | P1 at release | Pending (release preparation) | — | P2 |
| IA-15 | 1.0.0 release notes would contain only the 1.0.0 changelog section | P1 at release | Pending (release preparation) | — | P2 |
| IA-16 | STL export doesn't set `sendToPrintUtility` explicitly | P3 | Deferred; observe during J3, J4 | — | J3, J4 |
| IA-17 | Inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` are passed to Git | P3 | Deferred (after 1.0) | — | — |
| IA-18 | Two Git processes per exported file | P4 | Deferred (after 1.0) | — | — |

Also deferred until after 1.0, by the maintainer's earlier decisions and
confirmed on 2026-12-05: Git LFS (R-10) and macOS support beyond
*Experimental* (R-09). The Autodesk App Store track (R-11) was deferred with
them until the maintainer reinstated it for 1.0 on 2026-12-06 (see the
Autodesk section above).

Found while correcting the stand-ins for 0.9.3 (not audit findings). The
maintainer approved the first two on 2026-12-06 and had the third corrected
as 0.9.4:

| Finding | Status | Evidence | Live |
|---|---|---|---|
| The add-in looked for its toolbar button under an id no button in Fusion has (`addCommand` takes no id) | Corrected in 0.9.3, live pending | `Push_To_GitHub.CONTROL_ID`; `test_addin_lifecycle.py`; risk R-15 | K4, K9 |
| A taken custom-event id reported as null (as documented) wasn't recovered from | Corrected in 0.9.3 | `WorkerBridge.register`; `test_worker_bridge.py` | K4 |
| An open dialog is executed when the user starts another command, unless the command says otherwise (`isExecutedWhenPreEmpted`). Requirement: only **Back up now** starts a backup | Corrected in 0.9.4, live pending (risk R-30: mitigated, not verified, not accepted) | `PushDialog.build` sets `isExecutedWhenPreEmpted = False`; `PreEmptionTests` in `test_dialog.py` (two fail on 0.9.3); the stand-in's `preempt` and its contract test in `test_fake_contract.py` | H19; exploratory checklist, step 3 |

## Found in Fusion with 0.9.4 (exploratory session, 2026-12-06), as of 0.9.6

The record of each is in the [defect register](../../tests/DEFECT_REGISTER.md).
"Corrected" means implemented with regression tests that fail on the source
of the version before. DEF-002 to DEF-004 were verified by the maintainer in
the focused retest of 0.9.5 and recorded by the maintainer in the defect
register; no formal criterion was marked by that. DEF-005 has not been seen
in Fusion since its correction; its focused retest is
[`tests/live/RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md).

| ID | Finding | Priority (maintainer) | Status | Implementation / evidence | Live |
|---|---|---|---|---|---|
| DEF-002 | A progress window lies over the linked-components question | P1, release blocker | Corrected in 0.9.5; **Verified** in the maintainer's retest of 0.9.5; formal criteria not run | `fusion_bridge.ProgressWindow` and `PromptUI`; the export phase of `push_dialog`; `test_prompt_sequencing.py`; the harness rule in `addin_harness.py` | J1, I5, C5 |
| DEF-003 | The progress window has no background | P2 (P1 if it prevents reliable use) | Corrected in 0.9.5 (the add-in no longer asks for a translucent window); **Verified** in the maintainer's retest of 0.9.5; formal criteria not run | `ProgressWindow.show`; `EveryWindowTests` | C5, I1 |
| DEF-004 | The dialog is cramped (reported as "UX-01"; not the first audit's UX-01) | P2, before 1.0 | Corrected in 0.9.5; **Verified** in the maintainer's retest of 0.9.5; formal criteria not run | `PushDialog.build` (size, Manage repository group, status lines, first-backup steps); `DialogLayoutTests` | H18, H20 |
| DEF-005 | A false result from `fireCustomEvent` is taken as proof that a message wasn't delivered | P1, before 1.0 (maintainer, assignment for 0.9.6) | Corrected in 0.9.6: **Fixed**, live retest pending, not Verified | `push_worker` (re-sending, acknowledgements, the kept result); `fusion_bridge` (each message handled once, `collect_lost_result`); `test_event_delivery.py`; [report](RC7_Implementation_Report.md) | C5, I5, I8; [`RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md) |
| DEF-001 | The add-in doesn't start in Fusion | — | Verified by the exploratory start-up with 0.9.4; formal criteria not run | Defect register | W1, K1, K3, K4, K5, K9, P3 |
| IA-09, IA-10 | Never run in Fusion; usability during a backup unverified | P0 / P1 (verification) | Exploratory observations made on 2026-12-06 (report §13.1); formal criteria not run | — | I1, K1, A2 |
