# Risk register

The formal list of known risks to FusionToGitHub users and to the project
(maintainer decision Q17). It started from the v1.0 readiness audit
(2026-11-26) and is updated in every sprint and release.

**Rules**

- Every known risk is listed, with its severity, mitigation, and what would
  count as resolved.
- A risk is only **accepted** when the maintainer has explicitly agreed, and
  the rationale is recorded here. Until then it is **acceptance proposed**.
  New risks are never accepted silently.
- Likelihood (L) and impact (I) use a 1–5 scale. Severity = L × I
  (1–25): **High** ≥ 15, **Medium** 8–14, **Low** ≤ 7. Values are judgements,
  not measurements.
- Status: **Open** (work planned), **Mitigated** (reduced, residual remains),
  **Resolved** (resolution criteria met), **Accepted** (maintainer agreed),
  **Acceptance proposed**.

*Last reviewed: 2026-11-28, full review for the 1.0 release candidate (0.9.0, unpublished; S7); R-21 and R-28 updated for 0.9.1 (maintainer decisions, 2026-11-28); R-03, R-04, R-15, R-18 and R-21 updated and R-29 and R-30 added for 0.9.3 (corrections from the independent audit of 2026-12-05; no status was changed on the maintainer's behalf); R-30 corrected in 0.9.4 on the maintainer's decision of 2026-12-06, which also keeps R-21 and R-29 open until the maintainer's formal disposition; R-04, R-06, R-18 and R-30 annotated after the exploratory session of 2026-12-06 and the corrections of 0.9.5 (no status changed, nothing accepted, R-21 and R-29 still open); R-04, R-11 and R-18 updated for 0.9.6 (DEF-005 corrected; R-11 reinstated as a requirement of 1.0 on the maintainer's decision of 2026-12-06; no risk closed or accepted, R-21 and R-29 still open). Every open risk names the live criteria in [the acceptance matrix](../tests/ACCEPTANCE_MATRIX.md) that would resolve it.*

## Summary

| ID | Risk | Residual L×I | Status | Next step |
|----|------|-------------|--------|-----------|
| R-01 | Remote work overwritten by force push | 1×5 = 5 Low | **Resolved** (0.3.3, 0.4.0) | — |
| R-02 | Local uncommitted work misplaced by the push | 1×3 = 3 Low | **Resolved** (0.4.0) | — |
| R-03 | Private local commits published | 1×4 = 4 Low | **Resolved** (0.4.0) | — |
| R-04 | Fusion freezes during Git network work | 1×3 = 3 Low | Mitigated (S4: background thread; Cancel button present since 0.9.3) | Live I1, I2, F4 (residual: new-repository clone; the progress window was reported to leave Fusion usable in the exploratory session of 2026-12-06, formal I1 outstanding; DEF-002 and DEF-003 corrected in 0.9.5 and verified by the maintainer's retest; DEF-005 corrected in 0.9.6, live retest pending) |
| R-05 | Broken or empty public release | 1×2 = 2 Low | **Resolved** (0.3.3) | — |
| R-06 | Backups of designs with linked components can't be restored | 2×4 = 8 Medium | **Accepted, conditionally** (before 1.0 only, while communicated); `.f3z` export since 0.9.0 | Live J1, J2 (required for 1.0; reported working in the exploratory session of 2026-12-06, not yet run formally) |
| R-07 | Token exposed through helpers, URLs or logs | 1×3 = 3 Low | **Resolved** (0.4.0, 0.6.0) | — |
| R-08 | Proprietary design pushed to a public repository | 2×5 = 10 Medium | **Accepted** (2026-11-27) | Keep the mitigations |
| R-09 | macOS users can't find Git or sign in | 2×2 = 4 Low | Mitigated (labelled Experimental) | Live M1–M3, K8 (if a Mac is available) |
| R-10 | GitHub size limits exceeded | 2×2 = 4 Low | **Accepted** (2026-11-27) | LFS after 1.0 |
| R-11 | Autodesk App Store rejection | 2×2 = 4 Low (scored before the requirements were read) | **Open**: reinstated as a requirement of 1.0 (maintainer, 2026-12-06); requirements reviewed and the submission prepared in 0.9.6; nothing submitted | The start-up measurement (P3) and Autodesk's answer on it; the Publisher Agreement; P5, P6; after Autodesk's review, Z1–Z5 ([preparation](marketplace/README.md)) |
| R-12 | Single maintainer's capacity | 3×2 = 6 Low | **Accepted** (2026-11-27) | — |
| R-13 | Fusion API changes break the add-in | 2×3 = 6 Low | Mitigated | The live campaign every release, Fusion build recorded |
| R-14 | Git is an external dependency | 3×1 = 3 Low | **Accepted** (2026-11-27) | — (S5: Check My Setup states the minimum version) |
| R-15 | Two copies installed after an upgrade | 2×1 = 2 Low | Mitigated (S4: warning, no second button) | Live K6, H16 |
| R-16 | Supply-chain compromise of a release | 1×3 = 3 Low | **Resolved** (0.3.3) | Keep actions pinned |
| R-17 | Contributor attribution | 1×1 = 1 Low | **Resolved** (0.3.3) | — |
| R-18 | Fusion test doubles diverge from real Fusion | 3×3 = 9 Medium | Open (36 documented assumptions, each with its basis since 0.9.3; a third and a fourth mismatch found in Fusion on 2026-12-06) | The live campaign (acceptance matrix) every release |
| R-19 | Settings migration loses saved repositories | 1×3 = 3 Low | Mitigated (new in S3) | Live A3, A4, K3 |
| R-20 | Per-design folders surprise existing users | 1×2 = 2 Low | **Resolved** (0.8.0: dialog, summary and user documentation) | — |
| R-21 | A repository's own hooks or settings could expose the stored token | 1×3 = 3 Low | **Open**, not accepted (maintainer, 2026-11-28; kept open, 2026-12-06): review of the E4 mitigation pending. The E3 mitigation was incomplete until 0.9.3 (audit IA-02) | Maintainer review of the mitigation, the credential-file lifecycle and the residual same-user threat model, after the E3 correction has been verified; live R1, R2, R2b, D3 |
| R-22 | Masked token field unsupported in some Fusion builds | 2×3 = 6 Low | Open (new in S3) | Live D1, H5 |
| R-23 | Stored token sent to a server it wasn't stored for | 1×4 = 4 Low | **Resolved** (0.6.0) | — |
| R-24 | Two saved repositories for one GitHub repository allocate design folders independently | 1×2 = 2 Low | Mitigated (S5: folders checked against GitHub) | Live check U14 |
| R-25 | An update in a running Fusion loads the previous version's modules | 1×3 = 3 Low | Mitigated (S4, reported by DiegoV71) | Live K1, K2, K3, K5, K8 |
| R-26 | A failed or partial export is pushed as if it were a complete backup | 2×4 = 8 Medium | Mitigated (S4: all or nothing) | Live J6 |
| R-27 | Backups added straight to a repository's main branch | 2×2 = 4 Low | Mitigated (new in S5) | Live checks U8, U9, U16 |
| R-28 | An `.f3z` backup publishes the linked designs too | 2×3 = 6 Low | Mitigated (S7; question explicit since 0.9.1) | Live J1 (wording), J2 (what the archive contains) |
| R-29 | A folder's Git settings send a backup somewhere other than the saved repository | 1×4 = 4 Low | **Open**: mitigated in 0.9.3 (audit IA-02), not accepted; kept open until the maintainer's formal disposition (2026-12-06) | Live R2, R2b, E2; maintainer review together with R-21 |
| R-30 | Starting another Fusion command while the dialog is open starts a backup | 2×3 = 6 Low (not lowered before live verification) | **Mitigated in the implementation (0.9.4).** Reported working in the exploratory session of 2026-12-06; formal verification (H19) outstanding. Not accepted | Live H19 (previewed by step 3 of the exploratory checklist); maintainer acceptance |

## Details

### R-01 — Remote work overwritten by force push — Resolved
- **Was:** a saved "Force Push" option and a lease refreshed by the add-in's own pull could overwrite colleagues' commits (audit REL-01, reproduced).
- **Mitigation:** force push removed (0.3.3); exports built on GitHub's tip and pushed fast-forward only, rebuilt if GitHub moved (0.4.0).
- **Resolution evidence:** T_NOFORCE (no force option in source), T_PIPE_09 (overwrite scenarios, fails on the old code).

### R-02 — Local uncommitted work misplaced — Resolved
- **Was:** auto-stash identified by a fixed message; stash could be stranded, or the wrong one restored (REL-02/03/04/14).
- **Mitigation:** since 0.4.0 the add-in never touches the local working tree, index, stash or branches.
- **Resolution evidence:** every pipeline test asserts invariant I1 with a fixture proven to detect each kind of change.

### R-03 — Private local commits published — Resolved
- **Was:** snapshot branches forked from the local HEAD (SEC-01).
- **Mitigation:** exports are built on GitHub's branch tip (0.4.0).
- **Resolution evidence:** T_PIPE_03 (an unpushed private commit is not published).
- **0.9.3 (independent audit IA-03):** one route remained. With `push.followTags` in the user's Git settings, a backup could also publish annotated tags from the local folder (reproduced by the audit with local repositories). Every push now passes `--no-follow-tags` and `--no-signed`. Evidence: `TagTests` in `tests/unit/test_audit_corrections.py` (annotated and lightweight tags, the setting in local and global configuration, both history modes, the first commit of an empty repository and retried pushes; they fail on 0.9.2). Live C10. The status is unchanged.

### R-04 — Fusion freezes during Git network work — Mitigated
- **Cause:** Git runs on Fusion's main thread.
- **Mitigation so far:** every Git call has a time limit (60 s local, 600 s network) and kills the whole process tree when reached; the progress dialog repaints between steps. S3 separates the push into a main-thread plan and a Git-only execute step (`push_controller`), the boundary the background thread will use.
- **S4:** after the export and every question that can be asked up front (publication notice, identity, linked components, large files), the Git work runs on a background thread (`push_worker.py`) that never calls Fusion. Progress, the remaining question (reusing a branch), warnings and the result reach Fusion's main thread only through a custom event (`fusion_bridge.py`), as Autodesk's threading guide prescribes. A question waits at most 10 minutes and counts as No on timeout, cancel or shutdown, so the worker can't deadlock. Cancel kills the Git process tree and reports truthfully whether GitHub had already accepted the push. One push runs at a time; `stop()` cancels a running push.
- **Evidence:** `tests/unit/test_push_worker.py`, `tests/unit/test_worker_bridge.py`, `tests/unit/test_core_cancel_hooks.py` (real threads; the stand-in queues custom events and refuses UI calls off the main thread).
- **Resolved when:** the live checklist (section I) shows Fusion stays responsive during a slow push and during sign-in, and Cancel behaves as tested. The export itself still runs on the main thread (Fusion requires it).
- **0.9.3 (independent audit IA-01, IA-09):** the progress window of a backup never had a Cancel button in Fusion. Fusion shows one only when `isCancelButtonShown` is set ("false by default"), the add-in didn't set it, and the stand-in showed one by default, so every cancellation test passed. The add-in now sets it; the stand-in follows the documented default and fails a test that presses a button that isn't there. *Not yet seen in Fusion.* Whether Fusion stays usable while that window is open (I1) has never been observed and isn't documented by Autodesk: it is the first thing to look at in exploratory testing, and if the window blocks Fusion the maintainer chooses between changing the window and changing the claim.
- **The exploratory session of 2026-12-06 (0.9.4):** the maintainer reported that Fusion stayed usable while a backup was sent and that Cancel worked ("Good!"). These are reports of grouped workflows, not formal results: the session's log holds one backup, which wasn't cancelled. Criteria I1 and I2 stay *Not Run*.
- **0.9.5 (DEF-002, DEF-003):** in that session a progress window lay over a question, and the progress window had no background. Since 0.9.5 the add-in has one progress window, closes it before every prompt and no longer asks for a translucent one ([report](audit/RC4_Implementation_Report.md), §13). The backup still runs in the background. Live retest pending ([`tests/live/RETEST_0_9_5.md`](../tests/live/RETEST_0_9_5.md)). A log line from the same session shows `fireCustomEvent` reporting failure for a message that was delivered (DEF-005): recorded, not changed.
- **0.9.6 (DEF-005):** DEF-002 and DEF-003 were verified by the maintainer's focused retest of 0.9.5. The false result of `fireCustomEvent` is corrected: the worker no longer takes Fusion's answer as proof that a message was or wasn't delivered. It sends a question or a result again until the main thread has acknowledged it (every second, for at most 30 seconds), the main thread handles each message once however many copies arrive, an unshown question is withdrawn and counts as No, and a result that never arrives is kept and reported when the dialog is next opened or a backup or setup check is started ([report](audit/RC7_Implementation_Report.md)). The backup still runs in the background and nothing new calls Fusion from the worker's thread. Why Fusion gave the false result is not known; it was seen once. **New residual:** if a result truly never arrives, the progress window stays, with no further updates, until the user opens the dialog again; whether Fusion lets the user do that while its progress dialog is up has not been seen. Live retest pending ([`tests/live/RETEST_0_9_6.md`](../tests/live/RETEST_0_9_6.md)); criterion I8 added.
- **Known residual (S7 correctness review):** setting up a *new* repository clones it on Fusion's main thread, before the background push starts. A large repository, or a GitHub sign-in window during the clone, keeps Fusion busy until it finishes (at most the 10-minute network limit). Short local Git queries while planning a push also run on the main thread. Moving the clone to the background is a post-1.0 improvement; the installation guide recommends a new, empty repository.

### R-06 — Unrestorable backups of designs with linked components — Accepted conditionally (before 1.0)
- **Cause:** the add-in exported `.f3d`; for designs with external references Fusion may need `.f3z` (audit BUG-02, unverified live).
- **Impact:** a backup that looks fine but can't be opened on its own.
- **Finding (S4):** Fusion's documented API has no `.f3z` export. `createFusionArchiveExportOptions` writes `.f3d`; the only route seen is the undocumented text command `data.fileExport f3z`, which has reported naming problems and isn't used.
- **Mitigation (S4):** linked components are detected (`Occurrence.isReferencedComponent` across all occurrences) when F3D is exported. The add-in names them and asks before pushing ("this backup might not restore on its own"); declining pushes nothing. Accepting records a note in the design's `HISTORY.md`, so the backup is never presented as complete.
- **S7 research and change (0.9.0):**
  - **Research.** Autodesk's help says a design with external references can only be exported as `.f3z`, and documents no API for it. A community add-in (nofuturekid/fusion-export, read 2026-11-28) calls `createFusionArchiveExportOptions` with an `.f3z` name for designs with references and receives an archive that Fusion names `Name.f3z.f3d`. That add-in renames it (its issue #33). Older forum answers say true `.f3z` export isn't possible through the API. The evidence is mixed and nothing has been verified live.
  - **Change.** When linked components are found, the archive is requested as `<design>.f3z`, and a `Name.f3z.f3d` result is renamed. If Fusion fails or writes nothing, the add-in falls back to `.f3d` with a warning. The basic ZIP check applies to `.f3z` too.
  - **What stays the same.** The question before every such push, the `HISTORY.md` note, the README limitation and the CHANGELOG entry are unchanged in substance, so the conditional acceptance still holds. They now say the archive is `.f3z` but that restoring it hasn't been verified.
  - **Assumption 33** in `tests/fakes/README.md` records the reported Fusion behaviour.
- **Evidence:** `tests/unit/test_fusion_export.py` (f3z with the reported name quirk, exact name, fallback, broken archive), `tests/unit/test_dialog_exports.py` (the pushed `.f3z`, notes and the fallback), all against simulated Fusion.
- **Residual:** a user who accepts still has an F3D that may not restore alone; the linked designs stay in Fusion's cloud.
- **Decision (accepted by the maintainer on 2026-11-27):** accepted for distribution **before 1.0 only**, and only while incomplete recoverability is communicated explicitly. That means:
  - the confirmation question before every such push;
  - the `HISTORY.md` note;
  - the README's "Linked components" limitation;
  - the CHANGELOG.

  If any of these is removed, the acceptance lapses.
- **Open requirement for 1.0:** a live restore check (J2). A pushed `.f3z` (or the fallback `.f3d`) with linked components is re-opened in Fusion, ideally where the linked design isn't available, and the result is recorded. 1.0 can't ship until it is done and the warning text matches the result. If J2 shows the `.f3z` restores the linked designs, R-06 can move to Mitigated or Resolved, and the wording can drop "may not restore".

### R-08 — Proprietary design pushed to a public repository — Accepted
- **Cause:** the user chooses the repository; the add-in makes no GitHub API calls, so it can't see visibility.
- **Mitigation:** README warning in setup; a one-time notice per repository before the first push; PRIVACY.md.
- **Why accepted:** the risk is inherent to publishing to a user-chosen repository. Detecting visibility would need API access and a token with broader scope, which conflicts with the least-privilege design.
- **Decision:** accepted by the maintainer on 2026-11-27, with the mitigations above kept in place.

### R-10 — GitHub size limits exceeded — Accepted
- **Mitigation:** exports of 100 MB or more are refused before anything is pushed; over 50 MB needs confirmation; README "Size limits".
- **Why accepted:** Git LFS is deferred until after 1.0 (decision Q15). Repository growth over many versions is inherent to keeping every version.
- **Decision:** accepted by the maintainer on 2026-11-27, with the size checks kept in place.

### R-11 — Autodesk App Store rejection — Open (reinstated for 1.0 on 2026-12-06)
- **Decision (maintainer, 2026-12-06):** version 1.0 is to be published on the Autodesk Design and Make Marketplace (the Fusion App Store). This supersedes the earlier decision (Q7/Q8) that left the Autodesk track until after 1.0. The decision authorizes no submission, sets no price and does not widen macOS support.
- **Cause:** Autodesk reviews every submission against its Publisher Agreement and its guidelines, and can reject it or ask for changes.
- **Impact:** the goal of 1.0 is missed or delayed, or the add-in has to change after formal acceptance.
- **0.9.6:** Autodesk's published requirements were read on 2026-12-06 and are in the [compliance matrix](marketplace/COMPLIANCE_MATRIX.md), each with its source. What is known to stand in the way:
  - **Start-up time.** Autodesk asks for a load time under 0.005 s. It has not been measured Autodesk's way; the add-in's own log from Fusion suggests about 0.027 s. No code was changed for a target that hasn't been measured ([startup performance](marketplace/STARTUP_PERFORMANCE.md)).
  - **The Publisher Agreement** outranks the guidelines and is shown only to a signed-in publisher. It was not read.
  - **The bundle.** Autodesk's material doesn't say whether the publisher or Autodesk writes the bundle's `PackageContents.xml`, and gives no sample for Fusion. None was guessed ([packaging](marketplace/PACKAGING.md)).
  - **Autodesk's installer** doesn't exist until Autodesk builds it, so installing, upgrading and uninstalling through it are untested.
- **Mitigation:** one application for both channels: the submission package's add-in files are the release ZIP's, byte for byte (`scripts/package.py stage-marketplace`, the `T_PACKAGE` test, criterion P5). The listing, the quick start, the privacy review and the qualification plan are drafted ([preparation](marketplace/README.md)). Criteria P3 (amended), P5, P6 and Z1–Z5 were added to the acceptance matrix.
- **Resolved when:** Autodesk has reviewed the submission, and the maintainer has tested the package Autodesk built (Z1–Z5) and approved its publication. Preparing the submission resolves nothing.
- **For the maintainer:** [maintainer actions](marketplace/MAINTAINER_ACTIONS.md). The score predates the reading of the requirements: rescore it once the start-up time has been measured.

### R-12 — Single maintainer's capacity — Accepted
- **Mitigation:** CI gates, a release checklist, a sprint plan, contributor docs.
- **Decision:** accepted by the maintainer on 2026-11-27; support is best effort, as SECURITY.md states.

### R-13 — Fusion API changes — Mitigated
- **Mitigation:** the manual Fusion checklist runs before each release, with the Fusion build recorded; API calls with version differences already have fallbacks (format table, LogLevels).

### R-14 — Git is an external dependency — Accepted
- **Why accepted:** bundling Git would make the add-in far larger and leave security updates to this project. "Git not found" is explained in the dialog.
- **S5:** Check My Setup reports the Git version found and where, warns below 2.30 (the oldest version the add-in is meant for; older ones aren't tested), and reports a missing Git with a download link as soon as a new user opens the dialog.
- **Decision:** accepted by the maintainer on 2026-11-27.

### R-15 — Two copies installed after an upgrade — Mitigated
- **Mitigation:** upgrade instructions say to remove the old folder first. Since S4, a copy that finds another running copy of any version (an entry module with the same command id, outside its own folder) warns once and adds no button, event or handler; its `stop()` leaves the other copy alone. The check only reads other modules' attributes and changes nothing. Limits: a copy that crashed without stopping still counts as running until Fusion restarts (a false warning, no harm). If a pre-0.6.0 copy started after this one took over, that copy's own `stop()` can remove this copy's button, because older versions don't have the guard.
- **Evidence:** `tests/unit/test_addin_lifecycle.py`, `two_versions` in `tests/unit/test_package_isolation.py`.
- **0.9.3:** the add-in looked for its own and leftover buttons under an id (`…_Control`) that no button in Fusion ever had, because Fusion names a button after its command definition and the stand-in accepted an id argument that Fusion's `addCommand` doesn't have. Leftover buttons were therefore never found. The add-in now uses the definition's id; the stand-in has Autodesk's signature. Live K4, K9 (one button after restarts and a forced kill) are where this shows.
- **Resolved when:** the live duplicate check (checklist K) passes.

### R-18 — Fusion test doubles diverge from real Fusion — Open (new in S3)
- **Cause:** the dialog tests run against simplified stand-ins for Fusion's API (`tests/fakes/adsk`). They prove the add-in's logic, not Fusion's behaviour.
- **Mitigation:** the stand-ins are kept small and document their assumptions; every release runs the manual Fusion checklist (`tests/MANUAL_CHECKLIST.md`), which targets those assumptions.
- **S4:** the stand-ins became stricter: handlers are held weakly as in Fusion, UI calls from other threads fail, and custom events are queued and delivered only by a simulated message loop. They now also simulate assemblies and exports, so there are 25 documented assumptions (`tests/fakes/README.md`); checklist sections I–K target the new ones.
- **S5–S7:** assumptions 27–34 cover dialog validation, the OK button text, live text updates, toolbar promotion, icon resources, browser and clipboard, the reported `.f3z` naming, and main-thread-only access to exports and the active design (now enforced by the fakes). Each is targeted by a criterion in the acceptance matrix.
- **0.9.3 (independent audit IA-01, IA-11):** two releases in a row found a defect exactly where a stand-in was kinder than Fusion (DEF-001, then the missing Cancel button). The stand-ins were reviewed against the API definitions installed with Fusion, for the members the add-in uses. Corrected: the progress dialog's Cancel button (hidden by default), `addCommand` (no id argument; a button has its definition's id), a taken custom-event id (null as documented, or an exception), `Command` (no `isAutoTerminate`), table spacing defaults. `tests/fakes/README.md` now says for each assumption whether it rests on Autodesk's documentation, on observation, on other people's reports, or on nothing but this project's guess, and `tests/unit/test_fake_contract.py` holds the stand-ins to the documented facts. Not done: an automatic comparison with Autodesk's definitions in CI (they aren't redistributable), and anything the review didn't cover. About half of the assumptions are still unverified.
- **0.9.5 (exploratory session, 2026-12-06):** the first run in Fusion since 0.4.0 found two more places where a stand-in was kinder than Fusion. Assumption 9 (a progress dialog can be hidden and shown again around a message box) was contradicted: DEF-002. The add-in no longer relies on it, and the test harness now fails any test in which a prompt opens with a progress window showing or hidden part-way. Assumption 16 says `fireCustomEvent` returns true for a queued event; once it returned false for an event that was delivered (DEF-005, recorded for the maintainer's decision, stand-in unchanged). Assumption 36 was added for the dialog's size. What the session confirmed: the add-in loads as assumption 35 describes, and a backup runs end to end.
- **0.9.6:** the stand-in for `fireCustomEvent` can now misreport on request (`custom_event_fault`): false for an event it delivers, as observed; false for an event it drops, as documented; or an exception. It reports as documented unless a test asks otherwise. The observation was of one `done` message; the tests that apply it to questions and warnings extrapolate, and say so. The add-in no longer depends on this part of assumption 16.
- **Resolved when:** never fully; this is managed, not removed. Review if a release finds a mismatch.

### R-19 — Settings migration loses saved repositories — Mitigated (new in S3)
- **Mitigation:** the pre-0.5.0 file is copied once to `.fusion_git_repos.json.v0-backup` before its first rewrite; unreadable files are preserved; invalid entries are kept; saves are atomic. Covered by unit tests.
- **Resolved when:** a real settings file from 0.4.0 has been upgraded in Fusion without loss.

### R-20 — Per-design folders surprise existing users — Resolved (0.8.0)
- **Cause:** decision Q11 puts each design's exports and its `HISTORY.md` in a folder named after the design. Users upgrading from 0.4.0 will see new pushes land in `<design>/` instead of the repository root; the old `CHANGELOG.md` stays where it was and is referenced from each new history file.
- **Mitigation:** CHANGELOG and release notes explain the change. Since S5 the dialog's "Saves to" line shows the branch and folder before a backup, and the summary after it shows where it went, with a link to the folder on GitHub.
- **Resolved (S6, 0.8.0):** the user guide (*Where backups go*), the restore guide and the README describe the layout, including the snapshot branches of repositories set up earlier.

### R-21 — A repository's own hooks or settings could expose the stored token — Open (maintainer review pending)
- **Cause:** the token is passed to the network `git` process in its environment, and that process obeys the repository's own `.git/config`. Three routes were found and reproduced with a fake token and fake hosts:
  - a `pre-push` hook (it inherits the environment);
  - a program named in repository config: `url.<x>.insteadOf = ext::<command>` plus `protocol.ext.allow=always` ran that command during `ls-remote` and `push`, with the token visible (found in S4);
  - routing through someone else's proxy: `http.proxy` plus `http.sslVerify=false` sent the token, inside the `Authorization` header, to a TLS-terminating proxy. URL-specific forms (`http.https://github.com/.proxy`) beat any `-c` override on the command line. This needs no program at all (found by the S4 security review).
- **Mitigation (S4):** for every Git command that carries the token:
  - `core.hooksPath` points at an empty temporary folder, so no hook runs; a token can't be passed to Git without that folder;
  - `GIT_ALLOW_PROTOCOL=https` overrides every `protocol.*.allow` setting, so `ext::`, `file`, `ssh` and remote helpers can't run;
  - inherited `GIT_ASKPASS` and `SSH_ASKPASS` are removed and `core.askPass` is empty;
  - submodule recursion is off for fetch and push; the credential helper list is reset and the token is offered to one host only (R-07, R-23);
  - the push is **refused**, before anything is sent, while the repository's own config (with its includes) sets a proxy (`http.*proxy*`, `remote.*.proxy`) or TLS trust (`http.*sslVerify`, `sslCAInfo`, `sslCAPath`, `sslBackend`, client certificates, `curloptResolve`). It is checked in the dialog (dialog stays open, with an explanation) and again in the push. Global settings, such as a company proxy, are not affected.
- **Behaviour changes:** a repository's `pre-push` hook no longer runs when the add-in pushes with a stored token (pushes through Git Credential Manager, which carry no token, are unchanged). A repository with its own proxy or TLS settings can't be used with a stored token until they're moved to the global config. Documented in SECURITY.md.
- **Evidence:** `HookIsolationTests` in `tests/unit/test_core_cancel_hooks.py`: the hook and `ext::` reproductions, each with a control run that shows the attack works without the mitigation, plus the detection of proxy and TLS settings (including through `include.path`) and the refusal.
- **Decision (maintainer, 2026-11-27): not accepted.** The remaining exposure was investigated further.
- **Investigation (S4, after the decision):** `docs/audit/workpapers/r21_probe.py`. It used a synthetic token, local HTTPS servers on 127.0.0.1 with a throwaway certificate, and no system or global Git config.

  | # | Route | Result before | Now |
  |---|---|---|---|
  | E1 | Tracing in the user's environment (`GIT_TRACE_CURL` / `GIT_CURL_VERBOSE` with `GIT_TRACE_REDACT=0`) | The `Authorization` header, with the token in base64, was written to the trace file, to stderr, and from there into the add-in's error message, whose redaction knew only the raw token | **Fixed.** Token-carrying commands force `GIT_TRACE_REDACT=1` and drop the HTTP trace variables; redaction also covers the base64 `user:token` form |
  | E2 | Redirect to another host (`http.followRedirects=true`) | The other host received no token | Safe; no change needed |
  | E3 | Another repository on the **same** host (`remote.origin.pushurl`, `url.*.insteadOf` / `pushInsteadOf`) | The token, and the design, went to an attacker-chosen repository; the host check passed | **Fixed in 0.6.0 for one replaced address; incomplete until 0.9.3** (see *E3 correction* below). A token push is refused unless there is exactly one address to send to and every fetch, push and configured address is the repository saved for it. Checked in the dialog and again in the push |
  | E4 | Another program running as the same user reads the environment of a running `git` process | The token is readable | **Mitigated (0.7.0).** The token is no longer in any environment, see below |

- **E3 correction (0.9.3, independent audit IA-02):** the 0.6.0 check asked Git for *the* push address and *the* fetch address. Git answers with the first of each, but sends a push to every push address a remote has. A second `remote.origin.pushurl`, or a second `remote.origin.url`, therefore passed the check and received the token and the design (reproduced by the audit, and by this project's tests on 0.9.2, with a synthetic token and local repositories). The check now asks for all of them (`git remote get-url --all`, with and without `--push`), requires exactly one address to send to, and compares every address with the saved one. It runs before any command that carries the token or contacts a server, including the first commit in an empty repository. The same rule now applies to backups that use Git's own sign-in (R-29). Evidence: `DestinationTests` and `ControllerDestinationTests` in `tests/unit/test_audit_corrections.py`. The live checks are R2 and the new R2b. **This does not change R-21's status:** it is open, and its disposition stays with the maintainer once this correction has been verified independently.
- **E4 mitigation (0.7.0):**
  - **What was done.** For each Git command that carries the token, `git_run` writes the credential to a file and puts only that file's path in the environment (`FUSION_GIT_CREDENTIALS`). The inline helper `cat`s the file. Details:
    - **Location:** a new `mkdtemp` folder. On Windows it is under `%LOCALAPPDATA%\PushToGitHub\credentials`, per user and not synced. `%TEMP%` is avoided because it can be redirected to a shared folder (E4 review). On POSIX it is under the temporary folder, with mode 0700.
    - **File:** created exclusively (`O_EXCL`, mode 0600 where the OS honours it).
    - **Removal:** when the command ends, whether it succeeded or failed, the file is overwritten with zeros and deleted, with one retry.
    - **Leftovers:** folders left by a killed process are swept at most every 10 minutes once they are an hour old. That is longer than any Git command can run (10-minute limit). The sweep never follows links or junctions.
    - **Inputs:** inherited `FUSION_GIT_TOKEN` and `FUSION_GIT_USERNAME` variables are removed, and a token or username containing CR, LF or NUL is refused.
  - **What it removes.** The token no longer reaches every process Git starts: `git-remote-https`, the helper's shell, and anything a configuration could start. It no longer appears in environment listings, crash dumps or monitoring tools that record process environments. It only exists for the seconds a command runs, not for the whole push, including while a question is open.
  - **Threat model and residual.**
    - A program running as the same user can still find and read the file while a command runs. It needs the same rights it already needs to read the token from Windows Credential Manager (`CredRead`, no prompt), so there is no new reader.
    - Other standard users can't open the folder under default profile permissions. A changed profile ACL is outside the add-in's control and isn't checked.
    - The token now touches disk briefly. The file is overwritten before deletion, but an SSD may keep old blocks, and antivirus software may scan the file while it exists.
  - **Alternatives considered:**
    - A named pipe or loopback channel: needs a custom security descriptor on Windows, or a shell that can open sockets, which isn't available on every Git installation.
    - `credential-cache`: not available in Git for Windows.
    - Putting the token in `-c http.extraHeader`: visible on the command line to every user.
    - Letting Git Credential Manager supply it: would apply the token to every repository on the host, which breaks R-23.
  - **Evidence:**
    - `TokenOutOfEnvironmentTests` in `tests/unit/test_core_cancel_hooks.py`: no token or inherited variable in the environment, the helper answering for its host only, temporary folders with spaces, the file removed after a failure, mode 0600 on POSIX, line breaks refused, the stale-folder sweep.
    - The workpaper probe (`r21_probe.py`, E4) rerun against a local HTTPS server: the token was delivered (E1 "server got token=True"), another same-user process reading Git's environment block found no token, the file was readable during the command, and it was gone afterwards.
  - **Still possible later:** an OS store with per-application access control, which would protect the stored token itself.
  - Other repository settings that neither run a program nor redirect the connection (for example `http.extraHeader` or cookie files) are not refused, because none of them can send the token elsewhere.
  - Anything that can write a repository's `.git` folder can usually also run code as the user some other way.

  Review again whenever a Git command that carries the token is added.
- **Decision (maintainer, 2026-11-28): open.** R-21 stays open, and not accepted, until the maintainer has reviewed:
  1. the E4 mitigation as a whole (above);
  2. the temporary credential file's lifecycle: where it is created, its permissions, how long it exists, the zero-overwrite and deletion, the retry, and the sweep of leftovers after a crash;
  3. the residual threat from another program running as the same user (see *Threat model and residual*).

  The live campaign checks (R1, R2, D3) are evidence for that review, not a substitute for it. Whether it is then resolved, kept open or accepted is the maintainer's decision, recorded here.

### R-23 — Stored token sent to a server it wasn't stored for — Resolved (0.6.0)
- **Found by:** the S3 independent security review. Tokens were stored per repository name; pointing a saved repository at a clone on another server, or re-adding a removed repository's name, could have reused the token there.
- **Mitigation:** the server is stored with the token (Credential Manager comment field) and checked against the folder's actual push address, including the port, before every push; changing a repository's folder or server turns off Use stored token. Tokens from before 0.5.0 are bound on first use.
- **Resolution evidence:** `ReviewFixTests` in `tests/unit/test_push_controller.py`.

### R-24 — Design folders allocated independently by two saved repositories — Mitigated (S5)
- **Cause:** the design-to-folder map lives in each saved repository's settings. Two saved entries pointing at the same GitHub repository (or two computers) could each give a different design the folder "Bracket".
- **Impact:** two designs' files and histories in one folder.
- **Mitigation (S5):** each design's `HISTORY.md` carries a hidden marker with a hash of the design's Fusion id. Before building a commit, the push reads the markers of the design folders on the branch it builds on. A folder whose history belongs to another design is never used; the backup goes to the next free "<name> (n)". A design whose marked folder already exists under another name goes there. The settings then remember the folder. The marker is a 16-character SHA-256 prefix, so the Fusion id itself isn't published (PRIVACY.md).
- **Hardening from the S5 reviews:** the marker only counts on its own line right after the title, so marker text inside a design name or a note can't claim a folder. Folder names are read without Git's quoting, so non-ASCII names are checked too. A folder that differs only in letter case counts as the same folder (Windows and macOS can't hold both). A design that was never saved (a provisional, name-based id) doesn't mark its folder, so once saved it keeps that folder instead of moving. What a repository can make a push read is bounded: HISTORY.md files over 1 MB aren't opened, and at most 300 design folders are examined.
- **Limits:** a history written before 0.7.0, or by a never-saved design, has no marker, so it can't be told apart and is kept by whichever design uses it next (and marked). Two pushes racing on the same branch can still both pick a free name; the second is rejected as non-fast-forward and rebuilt on the first, which re-runs the check. A "Design folders go in" template that puts the design's name inside a longer folder name (for example `{filename}-{timestamp}`) gets no check. Anyone with write access to the repository can add a folder carrying another design's marker; such a person could change the repository in any way anyway. The marker is the same in every repository a design is backed up to, so it shows that two backups are of the same design (without saying which).
- **Evidence:** `tests/unit/test_core_design_folders.py` (real Git), `DesignFolderOwnershipTests` in `tests/unit/test_dialog_ux.py`.
- **Resolved when:** live check U14 passes.

### R-25 — An update in a running Fusion loads the previous version's modules — Mitigated (S4)
- **Reported by:** DiegoV71 ([issue #11](https://github.com/zcohen-nerd/FusionToGitHub/issues/11)), with a reproduction. A Community Store update from 0.3.3 to 0.4.0 in the same Fusion process on macOS (Fusion 2706.1.17) didn't start 0.4.0, and the Store rolled back to 0.3.3. Outside Fusion, with 0.3.3's `fusion_git_core` and `dialog_helpers` already loaded under their bare names, importing 0.4.0 raises `ImportError: cannot import name 'push_export' from 'fusion_git_core'`.
- **Cause:** the add-in's modules import each other by bare name (`import fusion_git_core`) and the add-in folder is put on `sys.path`. Python reuses a module already loaded under that name, from the old version or from another add-in with a module of the same name.
- **Impact:** an update, downgrade or restart in the same Fusion session fails to start (or runs mixed code) until Fusion is restarted. The Store's rollback limits the damage; Community Store 1.1.0 also unloads a stopped add-in's modules, but the add-in must not rely on that.
- **Mitigation (S4, ships in 0.6.0; 0.4.0 is not republished):**
  - every shipped module imports its siblings relatively, and nothing is put on `sys.path`;
  - the entry point refuses to load outside a package; `push_cli.py` and `diagnostic.py` remain standalone scripts;
  - on load, the entry point forgets its own package's earlier modules and bare-named modules an older version loaded *from the same folder*, never anything else;
  - a same-named package from another folder is refused instead of mixed;
  - `scripts/package.py` rejects a bare sibling import in the ZIP.
- **Evidence:** `tests/unit/test_package_isolation.py`, run in fresh isolated interpreters. It reproduces the reported failure with the real 0.3.3 and 0.4.0 files as a control, then shows 0.3.3 → 0.6.0 → 0.4.0 → 0.6.0 → 0.3.3 working in one process. It also covers stale bare names, two installed versions, an unrelated add-in's same-named module (untouched), repeated start/stop and standalone execution.
- **Assumption (wrong, DEF-001):** the tests emulated Fusion as a regular package import, which sets `__package__`. Fusion 2026 doesn't do that: it runs the main file in a "sandbox" module that has `__path__` but no `__package__` or `__spec__`. The entry point's package check therefore refused to start in Fusion, so 0.6.0–0.9.1 never ran there. The relative imports themselves were fine.
- **Fix (0.9.2):** the entry point works out its package as Python's import system does (`__package__`, then `__spec__.parent`, then `__name__` when `__path__` is set). The tests now load the add-in the way Fusion does. The isolation scenarios run under three loaders: Fusion's sandbox module (reused or new on each Run, which isn't known) and the old package import. A control run shows the old check fails under the sandbox loader with the error seen in Fusion. Checklist K must still pass before release.
- **Found in review (fixed):** forgetting a module in `sys.modules` isn't enough, because `from . import x` reads the package's attribute `x` first. The old version's dialog, bridge and logging modules came back after an update. The purge now also detaches them from the package; the update and rollback scenarios check every module the add-in reaches (26 references).
- **Resolved when:** the live checks (checklist K: stop → update → run, Community Store update, rollback, restarts, Run on Startup) pass in Fusion, ideally including DiegoV71's macOS Store retest.

### R-27 — Backups added straight to a repository's main branch — Mitigated (new in S5)
- **Cause:** decision 1 makes one running history on the repository's default branch the default for new repositories (audit UX-01). Someone who shares a repository with other work may not want commits on `main`, and a protected `main` refuses them.
- **Impact:** unexpected commits on `main`, or a refused backup.
- **Mitigation:** the dialog shows "Saves to: <branch> › <folder>" before every backup. Advanced → Backup branch sends backups to a branch of their own, which is created on the first backup. A refusal because of branch protection is explained ("…that branch is protected") with that suggestion. Commits are fast-forward only and touch only the design's folder, so nothing else on `main` is ever changed. Repositories saved by earlier versions keep their snapshot branches.
- **Evidence:** `HistoryModeTests` in `tests/unit/test_dialog_ux.py`, `ErrorCatalogTests` in `tests/unit/test_ux_helpers.py`.
- **Resolved when:** live checks U8, U9 and U16 pass.

### R-28 — An `.f3z` backup publishes the linked designs too — Mitigated (new in S7)
- **Cause:** from 0.9.0 a design with linked components is archived as `.f3z`, Fusion's format for a design together with the designs it links to (R-06). Those linked designs may belong to someone else, or be confidential.
- **Impact:** publishing more than the user expects, especially to a public repository (compare R-08).
- **Mitigation:** the question before **every** such backup names the linked components and, since 0.9.1, says explicitly that the archive can include the linked designs' content, that pushing it publishes them to the repository where anyone who can see it can download them, and that the user should check they may publish them (maintainer requirement, 2026-11-28: this must be communicated before any `.f3z` with linked designs is published). The one-time publication notice says linked designs are published too; PRIVACY.md, RESTORE.md and the README say so; `HISTORY.md` names them.
- **Evidence:** `test_question_and_history_note_wording` in `tests/unit/test_fusion_export.py`, `test_accepting_pushes_an_f3z_and_records_a_history_note` in `tests/unit/test_dialog_exports.py`.
- **Resolved when:** live check J1 shows the question in Fusion, J2 shows what an `.f3z` actually contains, and the wording matches.

### R-26 — A failed or partial export pushed as a complete backup — Mitigated (S4)
- **Was:** an export that raised was logged and skipped, so a push could contain only some of the requested formats (or none), and a file Fusion wrote empty or truncated was pushed as is.
- **Mitigation (S4):** every requested export must succeed and pass basic file checks before Git starts: the file exists, isn't empty, has the expected signature (ZIP for F3D, `ISO-10303-21` for STEP, a complete STL, an IGES start record), is under 100 MB, and no two files would overwrite each other on Windows or macOS. Any failure stops the push: nothing is pushed and `HISTORY.md` isn't changed. These checks don't prove a file opens in CAD software.
- **Evidence:** `tests/unit/test_names_checks.py`, `tests/unit/test_fusion_export.py`, `tests/unit/test_dialog_exports.py`.
- **Resolved when:** the live failure check (checklist J) behaves as tested.

### R-22 — Masked token field unsupported in some Fusion builds — Open (new in S3)
- **Cause:** `StringValueCommandInput.isPassword` is assumed to exist; if it doesn't, the add-in logs a warning and the token is visible while typed.
- **Resolved when:** the manual checklist confirms the field shows dots in the current Fusion build.

### R-29 — A folder's Git settings send a backup somewhere other than the saved repository — Open: mitigated, not accepted (new in 0.9.3)
- **Found by:** the independent audit of 0.9.2 (IA-02), reproduced with local repositories. R-21 E3 covered this for the stored token only, and incompletely.
- **Cause:** the add-in pushes to the folder's `origin`. Git decides where that is from the folder's settings, the files they include and the user's global settings: several addresses, a separate `pushurl`, or `url.*.insteadOf` rewriting. The dialog and the publication notice show the saved address, not what Git would do. With Git's own sign-in nothing was checked, so a design could be published to a repository the user never saw named, for example after cloning a repository prepared by someone else, or with a mirror configured long ago.
- **Impact:** an engineering design published where the user didn't choose (and, with a stored token, the token sent there: R-21).
- **Mitigation (0.9.3):** before every backup, with any sign-in, `destination_problem` asks Git for every address `origin` would fetch from and send to. The backup is refused before any server is contacted unless there is exactly one address to send to and all of them are the saved repository. With a stored token the match is exact; without one, on github.com only, the same repository reached by SSH for a saved https address (default ports) is accepted. `repo` and `repo.git`, and capital and small letters, are the same repository on a server (GitHub's rule, as since 0.6.0); folders on the same computer are compared exactly. A folder that sets `remote.origin.receivepack` or `uploadpack` is refused too (independent review of the 0.9.3 change: over SSH that setting delivered a backup to another repository while the address check passed). Git's settings are never changed. Checked in the dialog, in Check My Setup (reported as a problem), and again in the push; in the connection test only with a stored token.
- **Behaviour changes:** a folder deliberately set to push to two places is refused; a saved address that differs from the folder's is refused (Edit Repository… now says so); Check My Setup reports it as a problem, not a warning.
- **Evidence:** `DestinationTests`, `ControllerDestinationTests` in `tests/unit/test_audit_corrections.py`: each configuration with a second repository that must stay empty, including the first commit of an empty repository; they fail on 0.9.2.
- **Residual:** the check is about addresses. Settings that run programs or route the connection are outside it: a `pre-push` hook (without a stored token), `core.sshCommand`, the user's SSH configuration, a proxy, a remote helper. Addresses are compared after Git's rewriting, so two names for one repository are refused (safe side: a renamed repository, an SSH host alias), and a redirect by the server isn't seen. A server that treats `repo` and `repo.git` as two repositories isn't told apart. A program that rewrites the settings between the check and the push isn't detected; it can already run Git as the user. Not verified against GitHub or in Fusion.
- **Maintainer, 2026-12-06:** the rule for every sign-in method, and the corrections that came out of the independent reviews of the change, are approved as implemented. The risk stays open until the maintainer's formal disposition.
- **Resolved when:** live R2, R2b and E2 pass and the maintainer has reviewed it with R-21.

### R-30 — Starting another Fusion command while the dialog is open starts a backup — Mitigated in 0.9.4, awaiting live verification
- **Found by:** the review of the test doubles for 0.9.3, from Autodesk's documentation. It has not been observed.
- **Cause:** Autodesk documents `Command.isExecutedWhenPreEmpted` as true by default: "If true (the default), and all of the current inputs are valid, the command will be executed just the same as if the user clicked the OK button. If false, the command is terminated." The add-in left the default on in every version up to 0.9.3, and the test doubles didn't simulate pre-emption, so no test showed what happens.
- **Impact, if Fusion behaves as documented:** with a repository selected and a note typed, clicking another Fusion tool would export and push the design although **Back up now** was never clicked. It would go to the user's own saved repository. The publication notice is asked once for each repository, so on a repository that had been backed up to before, nothing would be asked. (The 0.9.3 entry said the questions would still be asked. That was wrong for this case; the test written for 0.9.4 shows it.)
- **Priority:** P0 until mitigated (maintainer, 2026-12-06).
- **Mitigation (0.9.4):** the dialog sets `isExecutedWhenPreEmpted = False` when Fusion creates the command, before any input is added (`PushDialog.build` in `src/push_dialog.py`). Fusion is then documented to end the dialog instead of executing it. **Back up now**, Cancel, validation and the background backup are unchanged.
- **Evidence (simulated Fusion only):** `PreEmptionTests` in `tests/unit/test_dialog.py`. The stand-in now plays the user starting another command as Autodesk describes it (`adsk.core.preempt`; held by `tests/unit/test_fake_contract.py`). On the 0.9.3 source two of these tests fail: the dialog leaves the default on, and a pre-empted dialog publishes the design. A third test restores Fusion's default on the corrected dialog and shows the same publication, without a question.
- **Residual:** whether Fusion honours the property as documented, which actions count as starting another command, and what the user sees when the dialog is ended that way, are known only from the documentation. No stand-in can show them.
- **Exploratory session, 2026-12-06 (0.9.4):** the maintainer tried it and reported "That worked": starting another command closed the dialog and no backup started. An exploratory observation, not a formal result; pre-emption leaves nothing in the log either way, so it rests on the report. H19 stays *Not Run*.
- **Resolved when:** live H19 passes in the formal campaign and the maintainer has accepted it. Until then: not formally verified, not accepted.
