# Manual-only test plan for 0.9.7

For the maintainer. These are the criteria of the 1.0 campaign that need your hands, your credentials or other people: the assistant can't type a token, can't pull the network without losing its own connection, and can't sit in for a newcomer. Everything else was run, or is listed at the end with the reason it wasn't.

Candidate: `Push_To_GitHub-0.9.7.zip`, SHA-256 `07d76d2ceffb0dc544d2fe57aaa07ca4d78fca8d50ae58da41fb44a521263119` (built from `e2a2c72`). Check **Help & Privacy → Open Log File…** says *Loaded and running. 0.9.7* before you start.

**Recording.** Each block ends with a line to send back: the criterion, *Pass* or *Fail*, and what you saw if it wasn't what the table expects. Screenshots: Win+Shift+S. The record is `tests/acceptance/criteria.csv`; the assistant fills it in from your report. Use only the `ftg-live-20261128` repositories and the designs in the Fusion project **FTG-Live-Test**.

**Stop and report straight away** if a backup starts that you didn't start, if anything reaches a repository other than the test ones, if a token appears in the log or in a message, or if Fusion hangs for more than two minutes.

**Read first.** The assistant's run of 0.9.7 on 2026-12-25 found DEF-009 to DEF-013; they are corrected for the next candidate (0.9.8). The campaign's rule is that the full mandatory suite passes on the final candidate, so work through this plan on 0.9.8, not on 0.9.7. Nothing below depends on the version; only the ZIP name and hash in the paragraph above change (the file keeps its name).

| Block | What | Time | Criteria | Mandatory |
|---|---|---|---|---|
| A | Stored token and where a backup may go | 25 min | 13 | 13 |
| B | Network loss and offline design | 20 min | 4 | 4 |
| C | Forced end, damaged settings, restart | 20 min | 7 | 7 |
| D | Upgrade from 0.4.0 | 30 min | 7 | 7 |
| E | How it looks | 10 min | 3 | 3 |
| F | Clean installation on a second account | 30 min | 5 | 4 |
| G | People | separate sessions | 4 | 4 |
| H | The release package | 20 min, after the Release workflow has run | 5 | 5 |
| I | Only where available |  | 14 | 0 |

## A. Stored token and where a backup may go

**You need:** a fine-grained token for **only** `ftg-live-20261128-a` (GitHub → Settings → Developer settings → Fine-grained tokens; Contents: Read and write), and a terminal in `%USERPROFILE%\FusionGitRepos\ftg-live-20261128-a`.

Type the token yourself; never paste it into a chat. Run each `git config` line exactly as written and undo it straight after its check: a line left behind makes every later backup fail (which is the safeguard working).

```
:: R1
git config --local http.proxy http://127.0.0.1:9
git config --local --unset http.proxy
:: R2
git config --local remote.origin.pushurl https://github.com/zcohen-nerd/ftg-live-20261128-b.git
git config --local --unset remote.origin.pushurl
:: R2b
git config --local --add remote.origin.url https://github.com/zcohen-nerd/ftg-live-20261128-b.git
git config --local --unset remote.origin.url ftg-live-20261128-b
:: C10
git tag -a local-only -m test
git config --local push.followTags true
git tag -d local-only
git config --local --unset push.followTags
```

After R2 and R2b, look at `ftg-live-20261128-b` on GitHub: it must have received nothing.

| | Do | Look for |
|---|---|---|
| **D1** | Advanced → Manage Token… → Yes. | The Token field shows dots. |
| **H5** | As D1. | isPassword works in this Fusion build. |
| **D2** | Save Token. | Confirmed; Use stored token ticked; the field is empty. |
| **D3** | Back up with the stored token. | It succeeds. |
| **S1** | Right after D3, look in %LOCALAPPDATA%\PushToGitHub\credentials. | It is empty (the per-command credential folder was removed). |
| **R1** | `git config --local http.proxy http://127.0.0.1:9` in the local folder, back up with the token, then unset it. | Refused before anything is sent, naming http.proxy. |
| **R2** | `git config --local remote.origin.pushurl https://github.com/<you>/<another-repo>.git`, back up with the token, then unset it. | Refused ("would send the push to …"). |
| **R2b** | `git config --local --add remote.origin.url https://github.com/<you>/<another-repo>.git` in the local folder (Git would now send to both), back up with the token, turn Use stored token off and back up again, then remove it: `git config --local --unset remote.origin.url another-repo`. | Refused both times before anything is sent ("more than one address to send to"); the other repository receives nothing; the token is not used. After removing the address a backup works. |
| **E1** | Edit Repository… → rename → Save Changes. | The list shows the new name; the stored token still works. |
| **D4** | Manage Token… → Replace, then → Delete. | Both work. |
| **G1** | Help & Privacy → Open Log File…; search it for the start of your token. | The log opens and contains no token. |
| **G2** | Clear Log; Privacy Policy…. | The log is deleted; PRIVACY.md opens in the browser. |
| **C10** | In the local folder: `git tag -a local-only -m test` and `git config --local push.followTags true`. Back up, look at the repository's tags on GitHub, then undo both (`git tag -d local-only`, `git config --local --unset push.followTags`). | The backup succeeds; GitHub has no `local-only` tag and its existing tags are unchanged; the local tag is still there before you delete it. |

Report: `D1 H5 D2 D3 S1 R1 R2 R2b E1 D4 G1 G2 C10`, each Pass or Fail.

## B. Network loss and offline design

**You need:** a way to cut the network quickly (Wi-Fi switch or cable), and for F4 a slow backup: the vase with all five file types and STL on High.

Take a photo or screenshot of each message before you reconnect. For F4, compare the message with GitHub afterwards: it must not contradict what is there.

| | Do | Look for |
|---|---|---|
| **F2** | Disconnect the network, then back up. | A readable error ("Couldn't reach GitHub.") within a few minutes; Fusion recovers. |
| **U13** | Read the network failure message from F2. | It starts "Couldn't reach GitHub." with Git's text under Technical details. No dialog in the whole campaign shows a Python traceback. |
| **F4** | Start a large backup, then disconnect the network while it is sending. | It fails with a readable message within the time limit. The message says GitHub didn't receive the backup, or that it couldn't be confirmed whether it arrived: compare it with the repository on GitHub, which it must not contradict. Fusion stays responsive. Reconnect; if GitHub doesn't have the backup, back up again: it succeeds, and the backup is in the history once. |
| **C9** | Put Fusion in offline mode (or disconnect the network), open that design from the offline cache and start a backup. Reconnect afterwards. | Record what happens: the backup is refused or fails with a readable message, or it goes to the design's existing folder. It must not silently create a second folder, Name (2). If it does, record it as a defect (audit IA-08). |

Report: `F2 U13 F4 C9`, each Pass or Fail.

## C. Forced end, damaged settings, restart

**You need:** to copy `%USERPROFILE%\.fusion_git_repos.json` somewhere safe first. Follow step 14 of `tests/MANUAL_CHECKLIST.md` for the order: copy the add-in folder (K6), end Fusion from Task Manager (K9), damage the settings file, start Fusion (K5, A1, H16, F3), then put the settings file back and delete `Push_To_GitHub_copy`.

| | Do | Look for |
|---|---|---|
| **K6** | Copy the add-in folder to Push_To_GitHub_copy and Run it. | A warning that another copy is running; no second button. Keep the copy for step 14. |
| **K9** | End Fusion from Task Manager while the add-in runs, then start Fusion. | Exactly one button; the add-in works. |
| **K5** | After the restart. | The candidate starts by itself, Run on Startup is still ticked, one button. |
| **A1** | After the restart. | The add-in works after the upgrade and a Fusion restart. |
| **H16** | After the restart. | The duplicate-install warning appears at startup. Then remove the copy. |
| **F3** | Open the dialog; then quit, put your settings file back, start Fusion. | A message names the .corrupt-… copy; after restoring, the repositories are listed. |
| **U4** | Move the button into the ADD-INS menu, then Stop and Run the add-in and restart Fusion. | It stays in the menu. |

Report: `K6 K9 K5 A1 H16 F3 U4`, each Pass or Fail.

## D. Upgrade from 0.4.0

**You need:** `Push_To_GitHub-0.4.0.zip` from the 0.4.0 release, the candidate ZIP, and your settings file copied somewhere safe. Follow steps 1 and 2 of `tests/MANUAL_CHECKLIST.md` (install 0.4.0, set up a test repository and push once, then replace the files with the candidate's **without restarting Fusion**). Put 0.9.7 and your settings back at the end.

| | Do | Look for |
|---|---|---|
| **K1** | Stop 0.4.0, replace the `Push_To_GitHub` folder's contents with the candidate's, and click Run. | The add-in starts; the log shows the new version; a backup works (step 3 is that backup). |
| **A2** | Look at the Add-Ins list and the toolbar after K1. | The Add-Ins list shows Push to GitHub; Run works; exactly one Push to GitHub button. |
| **A3** | Open the dialog after the update. | Every repository saved by 0.4.0 is still listed. |
| **A4** | Look in your home folder. | `.fusion_git_repos.json.v0-backup` exists next to `.fusion_git_repos.json` (first upgrade from 0.4.0 or earlier). |
| **U10** | Back up to the repository saved by 0.4.0 (step 1). | A new fusion-export/... branch per backup; Separate branch per backup is ticked for it. |
| **V1** | Follow docs/RESTORE.md to restore a backup from a fusion-export/... branch (step 1's repository). | The .f3d downloads and opens. |
| **K3** | Stop, bring back the 0.4.0 files and the .v0-backup settings (docs/INSTALL.md → Go back), Run; then Stop, put the candidate and your settings back, Run. | 0.4.0 starts and works in the same session; then the candidate starts again. |

Report: `K1 A2 A3 A4 U10 V1 K3`, each Pass or Fail.

## E. How it looks

**You need:** Windows display settings. Record the display scaling in H20; U3 asks for light and dark themes at 100 % and at 150 % or more.

| | Do | Look for |
|---|---|---|
| **U3** | Look at the toolbar button and Utilities → Add-Ins in light and dark themes, at 100 % and at 150 % or more display scale. | The blue cube with the orange branch is legible everywhere; the same icon is in the Add-Ins list. Screenshots recorded. |
| **H20** | Open the dialog with the saved repository selected. Open Advanced. Then choose Set up a new GitHub repository… in the Repository list. | At the size the dialog opens, every label and value can be read without being cut off. For a saved repository, Manage repository, Advanced and Help & Privacy are closed and no blank rows are left where a status line is empty. For a new repository, the first-backup steps are one to a line above the fields. Record the Windows display scaling. |
| **W5** | Capture the screenshots in docs/SCREENSHOTS.md. | All captured in real Fusion, recorded with the Fusion build and date. |

Report: `U3 H20 W5`, each Pass or Fail.

## F. Clean installation on a second account

**You need:** a second Windows account with no settings from this campaign.

| | Do | Look for |
|---|---|---|
| **W1** | Follow docs/INSTALL.md word for word, without other help. | The button appears; note any unclear or wrong step. |
| **N1** | Open the dialog with no saved repository; click Check My Setup…. | No unexpected messages at open; the report checks Git and the sign-in helper and says the connection test needs a repository. |
| **U15** *(if available)* | On an account or computer without Git, open the dialog with no saved repository. | "Git was not found" with a download link, before anything else. |
| **P3** | Follow docs/marketplace/STARTUP_PERFORMANCE.md: set APPLOG_FOR_PERFORMANCE=yes, start Fusion three times, and read the add-in's times from the "ran script" lines of Fusion's log. | The three measurements are recorded with the Fusion build and compared with Autodesk's stated target (under 0.005 s). A result above the target is recorded as a finding for the maintainer's decision before submission to Autodesk; measuring is what this criterion requires. |
| **W4** | Uninstall following docs/INSTALL.md → Uninstall. | The add-in disappears; only the files the table lists remain. |

Report: `W1 N1 U15 P3 W4`, each Pass or Fail.

## G. People

Three people who have never used Git, one at a time, with `docs/USABILITY_TEST.md`.

| | Do | Look for |
|---|---|---|
| **X1** | Participant 1, new to Git, follows docs/USABILITY_TEST.md: install, first backup, find the design on GitHub, restore an old version using the docs only. | First backup in under 10 minutes without help; finds the design on GitHub; restores an old version from the docs. Session sheet recorded. |
| **X2** | Participant 2, new to Git, follows docs/USABILITY_TEST.md: install, first backup, find the design on GitHub, restore an old version using the docs only. | First backup in under 10 minutes without help; finds the design on GitHub; restores an old version from the docs. Session sheet recorded. |
| **X3** | Participant 3, new to Git, follows docs/USABILITY_TEST.md: install, first backup, find the design on GitHub, restore an old version using the docs only. | First backup in under 10 minutes without help; finds the design on GitHub; restores an old version from the docs. Session sheet recorded. |
| **X4** | Summarise X1–X3 (and any more sessions). | At least three participants met every success criterion, or each failure has a defect and a decision. |

Report: `X1 X2 X3 X4`, each Pass or Fail.

## H. The release package

| | Do | Look for |
|---|---|---|
| **P1** | Download the candidate ZIP and its .sha256 from the Release workflow; check the hash; run `python scripts/package.py validate <zip>`; check the release asset's GitHub digest. | Hash matches; validation reports no problems; GitHub shows the SHA-256 digest; the attestation verifies (`gh attestation verify`). |
| **P2** | Read the draft release notes and the README at the tag. | They describe the candidate accurately: version, what changed, known limitations (linked components, macOS Experimental). |
| **P4** | Install the candidate from the release ZIP exactly as a user would (Install guide), over 0.4.0. | The same results as steps 2–3. |
| **P5** | From the commit of the candidate ZIP, run `python scripts/package.py stage-marketplace --expect-version <version>`; compare the add-in files in it with the candidate ZIP's. | The archive validates. Its Push_To_GitHub folder is the candidate ZIP's, byte for byte, with one help file beside it. Its SHA-256 is recorded. |
| **P6** | Read docs/marketplace/LISTING.md against the candidate and this campaign's results: version, requirements, platforms, known limitations, quick start, the privacy and support links, and the screenshots chosen for the listing. | Everything the listing says is true of the candidate; every screenshot is of this candidate in real Fusion with a test design and a test repository; nothing suggests that Autodesk or GitHub endorses the add-in. |

Report: `P1 P2 P4 P5 P6`, each Pass or Fail.

## I. Only where available

Community Store, a Mac, Autodesk's package, a synced folder, another CAD program. None is mandatory.

| | Do | Look for |
|---|---|---|
| **K2** *(if available)* | Update from the previous release through the Community Store in a running Fusion. | The Store reports the new version running; no rollback. |
| **W6** *(if available)* | Look at the add-in's card in the Community Store. | It shows the cube icon from community-store.json. |
| **K8** *(if available)* | On a Mac, update from the previous release through the Store in a running Fusion. | The new version runs; record the Fusion build. |
| **M1** *(if available)* | On a Mac, Check My Setup. | Git is found (Homebrew, Xcode Command Line Tools or git-scm); record which. |
| **M2** *(if available)* | On a Mac, back up to a new repository. | Sign-in through Git Credential Manager works, or record the exact message. |
| **M3** *(if available)* | On a Mac, repeat steps 3, 7, 9 and 12. | Same results as on Windows; record differences with the Fusion build. |
| **Z1** *(if available)* | On an account with no copy of the add-in, install Autodesk's package and start Fusion. | The add-in starts by itself; one Push to GitHub button in the ADD-INS panel; the log's "Loaded and running" line shows the submitted version; a backup to a test repository works. Record where the installer put the files. |
| **Z2** *(if available)* | With a hand-installed copy also present, start Fusion. | One button; a warning names both folders. After removing the hand-installed copy and restarting, no warning and one button. |
| **Z3** *(if available)* | Replace a hand-installed copy by Autodesk's package (uninstall the first as docs/INSTALL.md says, then install the package). Open the dialog and back up. | Saved repositories, settings and the stored token are still there; the backup goes to the same repository as before. |
| **Z4** *(if available)* | Uninstall Autodesk's package the way its help page says. Start Fusion. | The add-in and its button are gone. The settings file, the log folder, the local repository folders and everything on GitHub are untouched (docs/INSTALL.md → Uninstall lists them). |
| **Z5** *(if available)* | Read the help page that comes with Autodesk's package and the listing's preview page. In the add-in, click Help & Privacy → Privacy Policy…. | The help page's steps work as written with this package; the listing links to the privacy policy and says how to get support; the add-in's Privacy Policy… opens the same policy. |
| **U16** *(if available)* | Turn on branch protection for main (GitHub → Settings → Branches) and back up with the running history. | Fails with "…that branch is protected" and suggests a Backup branch. |
| **C8** *(if available)* | Open the backed-up STEP (and IGES/SAT if made) in another CAD program or viewer. | They open with the expected geometry. |
| **L1** *(if available)* | Choose or set up a repository folder inside OneDrive or Dropbox. | A note says the folder is synced; backing up is still allowed. |

Report: `K2 W6 K8 M1 M2 M3 Z1 Z2 Z3 Z4 Z5 U16 C8 L1`, each Pass or Fail.

## J. Left over from the assistant's pass

Not Pass after the assistant's run of 2026-12-25, and not in a block above. The last column says what is already known.

| | Do | Look for | Already known |
|---|---|---|---|
| **B3** | On an account where Git has no name/email: back up; answer No to "all repositories"; back up again. | Asked once; `git config --global user.name` stays unset; not asked again. | Needs Git's name and email unset first: `git config --global --unset user.name` and `user.email` (note the values and put them back). Not done by the assistant: it would change your Git identity. |
| **H8** | Cancel the name or email prompt. | The backup is cancelled (inputBox). | Same session as B3: the question for name and email is a text box. |
| **U11** | After a backup answer Yes; after another, No, then paste the link into the browser. | Yes opens the design's folder on GitHub; No says the link is on the clipboard, and it opens the same folder. | Seen: **No** shows *The link is on the clipboard*. Still to do: paste the link somewhere and check it opens the backup; press **Yes** once and check the browser opens the same page. |
| **H17** | Include a nested linked component and a broken link (a linked design you moved or deleted). | Both are detected or reported; nothing crashes. | Not reached. Needs a design with a link inside a linked design, and one whose linked design you then delete or move. |
| **J2** | Download that .f3z (or .f3d) and open it in Fusion, ideally in a project or account without the linked design. | Record whether the linked component's geometry is present and whether the linked design came with it. This decides the warning's wording and R-06. | Required for 1.0. `designs/FTG Assembly/FTG Assembly.f3z` is on `ftg-live-20261128-b` (commit 3023f4e). Download it, **File → Upload** it into the project folder *J2-restore*, wait for Job Status, and open it: the linked *FTG Plain* must come with it. |
| **I1** | During a long backup, watch the progress window, then try to orbit the view and open a menu. | Progress keeps changing and Fusion keeps responding (it repaints; Cancel can be pressed). The view and the menus don't respond until the progress window closes: it is modal, as the guides say. | Reworded (DEF-010). On 0.9.7 it behaved as the new wording expects: progress changed, menus and the view didn't respond, Cancel did. |
| **I4** | While a backup's progress window is showing, click Push to GitHub again. | Nothing starts: Fusion takes no clicks behind the progress window, and the log shows no second 'Execute handler'. The first backup completes. (The guard's own message is covered by the unit tests.) | Reworded (DEF-010). On 0.9.7 the second click did nothing and the first backup completed. Check the log for a second *Execute handler* line: there must be none. |
| **I3** | Cancel just after GitHub accepted the backup (large export). | The message says it did reach GitHub, naming the branch. | **Failed** on 0.9.7 (DEF-011): *nothing was pushed* was shown and the backup was on GitHub. Corrected for 0.9.8. Retest: with the vase and all five file types, press Cancel 0.5 to 1 s after *Pushing to GitHub…*, five times. Each time the window must say *Cancelling… checking what reached GitHub.*, and the message that follows must agree with the branch on GitHub ten seconds later. |
| **I6** | Try to close the design's document during a backup (Ctrl+W, or the X on its tab). | The document can't be closed while the progress window shows; the backup finishes; Fusion doesn't crash. | Reworded (DEF-010). Not tried by hand yet. |
| **E3** | Edit → change the address to a different server. | Use stored token is turned off, with an explanation. | Needs **Use stored token** on (block A). Then Edit Repository… → an address on another server → Save Changes. |
| **I7** | Try to open Scripts and Add-Ins (Shift+S) during a backup. When the backup has ended, Stop the add-in and Run it again. | Scripts and Add-Ins doesn't open during the backup. Afterwards Stop and Run work, Fusion doesn't hang, and there is one button. | Reworded (DEF-010). Not tried by hand yet; Stop and Run between backups passed (K4). |
| **K7** | Use the other add-ins you normally run. | They keep working. | Seen: the seven other running add-ins were still running after five Stop/Run cycles. Still to do: use one or two of them. |
| **W2** | Follow docs/RESTORE.md to download an earlier backup's .f3d from a file's History on GitHub and open it in Fusion; also open that backup's STEP. | It opens as a new design with its timeline; the original design is unchanged; the STEP opens as bodies. | Seen: the `.f3d` and `.step` of an earlier backup open in Fusion as new designs, and the original is untouched. Still to do: follow `docs/RESTORE.md` click by click on github.com and in Fusion, and note any button that is named differently. |
| **W3** | Compare the labels and messages quoted in docs/USER_GUIDE.md and docs/TROUBLESHOOTING.md with what Fusion showed in this campaign. | They match; list any that don't. | Seen: the dialog's labels match the guide. Two differences found on 0.9.7 are corrected (*Fusion stays usable*; the heading *Format settings*). Still to do: compare the messages quoted in `docs/TROUBLESHOOTING.md`. |

Report: `B3 H8 U11 H17 J2 I1 I4 I3 I6 E3 I7 K7 W2 W3`, each Pass or Fail.
