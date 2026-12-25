# Live run of 0.9.8, 2026-12-25 (assistant's pass)

Formal run of the installed candidate in real Fusion, driven by the assistant on the maintainer's PC: every criterion that needs no hands, credentials or second person. The rest is in [MANUAL_ONLY.md](MANUAL_ONLY.md). The record is `tests/acceptance/criteria.csv`.

| | |
|---|---|
| Candidate | `Push_To_GitHub-0.9.8.zip`, SHA-256 `2584925438cbd2091fcad1b731e133861151a78110c9859dee1ee1210eb05885`, built from `dfe1aaf`; the installed folder is identical to the ZIP (23 of 23 files) and its sources to `main` at `606f85e` |
| Environment | Windows 11 build 26300, display scaling 100 %, Fusion 2707.1.38 (Education licence), Git 2.51.0.windows.1 |
| When | 11:27–11:52 EST; the log says *Loaded and running. 0.9.8* at 10:49:42 |
| Repositories | `zcohen-nerd/ftg-live-20261128-b` and `-a`; nothing else was backed up to |

## Result

**54 Pass, 0 Fail, 0 Blocked.** 56 mandatory criteria are not yet passed; they are the manual plan's.

Pass: A5 B1 B2 B4 C1 C2 C3 C4 C5 C6 C7 E2 E4 F1 H1 H2 H3 H4 H6 H7 H9 H10 H11 H12 H13 H14 H15 H18 H19 I1 I2 I3 I4 I5 I6 I7 I8 J1 J3 J4 J5 J6 J7 K4 L2 U1 U2 U5 U6 U7 U8 U9 U12 U14.

Not run in this pass (manual plan, block J): B3 H8 U11 H17 J2 E3 K7 W2 W3.

## The fixes of 0.9.8, seen in Fusion

| | |
|---|---|
| DEF-011 | Six cancels on the vase with all five file types. Three were 0.55 s, 0.9 s and 1.5 s after *Pushing to GitHub…*, and one came after the branch question (H14): each showed *Cancelling… checking what reached GitHub.* and then *Push cancelled, but GitHub had already received this export: it is on branch … (commit …)*, and GitHub had that commit. Two were during *Checking GitHub…*: *nothing was pushed*, and nothing arrived. The 0.55 s case and H14 are the timings that were reported falsely on 0.9.7 |
| DEF-010 | The reworded I1, I4, I6 and I7 passed: during the push a menu click, a click on **Push to GitHub**, Ctrl+W and Shift+S did nothing; the log shows one *Execute handler* for that backup |
| DEF-009 | *Saves to* named the folder of a renamed design, `Bracket (2)` for the second Bracket, and `fusion-backups` with *Use this branch instead*; the summaries agreed |
| DEF-012 | A new repository's form was empty after another repository had been selected |
| DEF-013 | After a removal: *'FusionToGitHub' is now selected.*, the note empty, **Back up now** off |
| Also | *1 hidden body was not exported as an STL file.*; no WARNING for *reported as not sent* (22 pushes, all INFO) |

Register: DEF-005 to DEF-013 are Verified except DEF-008, which waits for an inch design made by hand (its fix passed again with the API-made one: 10.0 × 10.0 × 10.0 mm).

## Observations

None of these is registered as a defect; say which you want registered.

- The *Cancelling…* window was blank (title only) for about a second in two of six cancels before its text or the result appeared.
- New-repository form: with the address of a repository that is already saved and no name typed, the suggested folder is that entry's folder, with *Repository path looks good.*; and *Listed here as: …* stays after a name is typed.
- A group header in the dialog ignores the first click after text was typed into a field; the second click works. Seen with synthetic clicks; worth trying by hand.
- Unchanged from 0.9.7: files under an old name stay in the design's folder after a rename or a change of STL layout; unsaved designs share `designs/(Unsaved)/`; the Design line's third row is cut off; the notice says *once per repository* and is shown once per saved entry.

## Deviations from the written procedures

- B1: the new entry was a second entry for a repository with content, and a name was typed. A first backup into an empty repository is block F's.
- C6: folder listing instead of git commands. K4, A5, H10, I7: Stop and Run through `app.scripts`. E2: the address wasn't put back; the throwaway entry was removed.
- Test designs were switched and made by script; every backup was started in the dialog with real clicks, and the summaries were closed with Esc.
- The Fusion window was not maximised at the start (the maintainer was using the PC); it was maximised for the run.

## What the run left behind

- `ftg-live-20261128-b`: 14 more commits on `main` (now `1d370fb`; four of them the vase with five file types, about 48 MB each) and three on `fusion-backups` (now `c06d63c`; one of them the vase). `ftg-live-20261128-a`: three commits (`5061907`, `6251e1e`, `3b66ab8`).
- Saved repositories: `ftg-live-20261128-b` is back to backups on main; five file types and one STL per body are still set. The entry `ftg-a-098` was added and removed; its folder `FusionGitRepos\ftg-a-098` is on disk, as is `ftg-a-second` from the 0.9.7 run.
- Fusion project *FTG-Live-Test*: one new design, *FTG H11b renamed*. All test documents were closed without saving; *Claude Vase* is open and unmodified.
- `FTG-Live-Evidence\k4_098.txt`. The evidence bundle (133 screenshots named by time, the log, working notes) is `evidence-0.9.8-formal.zip`, given to the maintainer and not in the repository.
