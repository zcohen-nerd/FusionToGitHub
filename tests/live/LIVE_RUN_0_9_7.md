# Live run of 0.9.7, 2026-12-25 (assistant's pass)

Formal run of the installed candidate in real Fusion, driven by the assistant on the maintainer's PC. The parts that need the maintainer's hands were skipped at his request and are in [MANUAL_ONLY_0_9_7.md](MANUAL_ONLY_0_9_7.md). The record is `tests/acceptance/criteria.csv`; this page is the summary.

| | |
|---|---|
| Candidate | `Push_To_GitHub-0.9.7.zip`, SHA-256 `07d76d2ceffb0dc544d2fe57aaa07ca4d78fca8d50ae58da41fb44a521263119`, built from `e2a2c72`; the installed folder was compared file by file with the ZIP (17 of 17 identical) |
| Environment | Windows 11 build 26300, display scaling 100 %, Fusion 2707.1.38 (Python 3.14.7, Education licence), Git 2.51.0.windows.1 |
| When | 09:19–09:53 EST; the log's first line of the session is 08:23:58 *Loaded and running. 0.9.7* |
| Repositories | `zcohen-nerd/ftg-live-20261128-b` (new in this run) and `-a`; nothing else was backed up to |
| Fusion data | project *FTG-Live-Test* |

## Result

60 criteria were touched: **49 Pass, 2 Fail, 3 Blocked**, 6 partly seen and left Not Run. 61 mandatory criteria are not yet passed; they wait for the manual plan and for the next candidate.

**0.9.7 can't be the final candidate.** DEF-011 is a truthful-results failure.

| | Criteria |
|---|---|
| Pass | A5 B1 B2 B4 C1 C2 C3 C4 C5 C6 C7 E2 E4 F1 H1 H2 H3 H4 H6 H7 H9 H10 H11 H12 H13 H14 H15 H18 H19 I2 I5 I8 J1 J3 J4 J5 J6 J7 K4 L2 U1 U2 U5 U6 U7 U8 U9 U12 U14 |
| Fail | I1 (DEF-010), I3 (DEF-011) |
| Blocked | I4, I6, I7 (all by DEF-010) |
| Partly seen, Not Run | U11, E3, W2, W3, K7; H17 not reached |

## Defects found

Severity and impact are the assistant's proposals.

| | | Proposed | Criteria |
|---|---|---|---|
| DEF-011 | Cancel during the push said *nothing was pushed*; the backup was on GitHub seconds later | Critical, fix before 1.0 | I3 (I2, H14) |
| DEF-010 | Fusion can't be used while the backup is sent (Fusion's progress window is modal); the guides say it can | Minor, fix before 1.0; the maintainer chooses between rewording and a different progress display | I1 I4 I6 I7 W3 |
| DEF-009 | *Saves to* names a folder or branch the backup doesn't go to (renamed design, second design of the same name, *Use this branch instead*) | Minor, fix before 1.0 | U7 C2 C3 |
| DEF-013 | After *Remove Repository* the dialog stays open on the first saved repository, with the note kept and *Back up now* enabled | Minor, fix before 1.0 | E4 |
| DEF-012 | *Set up a new GitHub repository…* starts with the previous repository's address and folder | Minor, fix before 1.0 | B1 |

### DEF-011 in detail

```
09:44:27,500 Pushing to GitHub…
09:44:28,013 Push cancelled by the user
09:44:30,103 Push finished: Push cancelled — nothing was pushed.
```

Branch `fusion-backups` of `ftg-live-20261128-b` went from `ec80902` to `52a1e16` (*Claude Vase: H14 formal: cancel after a question*) with that backup's files. The cancel in the I2 run (09:37:51) was truthful: nothing arrived. `_cancelled_result` in `fusion_git_core.py` asks GitHub for the branch tip once, straight after stopping Git; when the pack has already been sent, GitHub is still processing it at that moment. This is analysis from the log and the code; no test reproduces it yet.

### DEF-010 in detail

During *Pushing to GitHub…* clicks on a toolbar menu and on **Push to GitHub** did nothing; the log shows no second command. A probe script showed Fusion's main window disabled (`IsWindowEnabled` False) for as long as a `ui.createProgressDialog()` window is shown. `README.md:71`, `docs/USER_GUIDE.md:116` and `:233`, and `docs/TROUBLESHOOTING.md:162` say Fusion stays usable.

## Fixes of 0.9.7 on the formal candidate

| | |
|---|---|
| DEF-006 | After a declined notice, a declined linked-components question, a failed export and a refused destination, the dialog was back with the repository and the note kept. H6 and J6 keep the words *stays open* (maintainer, 2026-12-25): that is what the user sees |
| DEF-007 | *Exporting the design…* was on screen 2–3 s after **Back up now** in every backup looked at, for up to 27 s |
| DEF-008 | Inch design: STL on GitHub measures 10.0 × 10.0 × 10.0 mm (`2ed99ec`). The design's units were set through the API; a design switched to inches in Fusion's own settings is still owed |
| DEF-005 | 23 backups, 23 results delivered once; no ERROR for a delivered result. Every push still logs one WARNING (*reported as not sent*) before the INFO line that says it arrived |

## After the run (2026-12-25)

The maintainer's decisions: DEF-011 is Critical and not a blocker (fix before 1.0); DEF-010 is settled by rewording the guides and the criteria; H6 and J6 keep *stays open*.

Corrected for the next candidate (0.9.8), with automated tests on the simulated Fusion; none of it has been seen in Fusion yet:

| | |
|---|---|
| DEF-011 | After an interrupted push GitHub is asked repeatedly, for up to 15 s, before *nothing was pushed* is said; meanwhile a window says *Cancelling… checking what reached GitHub.* |
| DEF-010 | README, USER_GUIDE and TROUBLESHOOTING say what is true; I1, I4, I6 and I7 are reworded and are Not Run again |
| DEF-009 | *Saves to* uses the folder recorded for the design and the branch typed in *Use this branch instead* |
| DEF-012 | A new repository's form starts empty |
| DEF-013 | After a removal the note is emptied and the message names the repository now selected |
| Also | *1 hidden body was not exported as an STL file.*; the per-push line *reported as not sent* is logged at INFO |

I3 stays Fail until it is retested on that candidate.

## Observations, not registered as defects

- After a rename, or a change from one STL to one per body, the files written under the old names stay in the design's folder (`designs/FTG H11/` holds `FTG H11.f3d` and `FTG H11 renamed.f3d`; `designs/Claude Vase/` holds both STL forms).
- A design that was never saved goes to `designs/(Unsaved)/`. That folder stays behind after the first save, and two different unsaved designs would share it.
- The Design line's third row (*…until you save*) is cut off in its two-row box.
- The publication notice says *shown once per repository*; it is shown once per saved entry (a second entry for the same repository showed it again).
- An export that fails as intended (empty design, STL) is logged at ERROR with a traceback.
- The group headers of the dialog sometimes ignored a click until the pointer had rested on them. Seen with synthetic clicks only; worth a look by hand.
- The summary's **Yes** (open in browser) was never pressed, and the clipboard wasn't read.

## Deviations from the written procedures

- C6: the local folder was checked by listing it, not with `git status`; there was no shell on the PC.
- K4, A5, H10: Stop and Run through `app.scripts` in Fusion's API, not the Scripts and Add-Ins window.
- E2: the address wasn't put back; the throwaway entry was removed (E4).
- W2: files fetched through GitHub's API and opened through Fusion's API; the guide's clicks are in the manual plan.
- The test designs were made and switched by script; every backup was started in the dialog with real clicks.

## What the run left behind

- `ftg-live-20261128-b`: `main` at `4859a05` (about 20 commits, five of them the vase with all five file types, roughly 200 MB in all) and branch `fusion-backups` at `52a1e16`. `ftg-live-20261128-a`: two commits (`d711a98`, `25653da`).
- Saved repositories: `ftg-live-20261128-b` added; its settings were left at five file types and one STL per body, backups to main. A second entry `ftg-a-second` was added and removed; its folder `FusionGitRepos\ftg-a-second` is still on disk.
- Fusion project *FTG-Live-Test*: new designs *FTG H11 renamed*, *Arm: v2/final?* and *J2-restore/Bracket*. All test documents were closed without saving; *Claude Vase* was left open and unmodified.
- `FTG-Live-Evidence\20261225-formal-0-9-7\`: the restore files of W2.
- Evidence (155 screenshots named by time, the log, working notes) is in `evidence-0.9.7-formal.zip`, given to the maintainer; it isn't in the repository because the screenshots show account details.
