# Exploratory testing of 0.9.4 in Fusion

> **Run on 2026-12-06 with 0.9.4.** Steps 1 to 5 and 7 were reported as
> working, with three problems of the user interface (DEF-002, DEF-003,
> DEF-004) that 0.9.5 corrects. Step 6 was skipped; steps 8 and 9.1 to 9.2
> weren't tried. The retest of 0.9.5 ([`RETEST_0_9_5.md`](RETEST_0_9_5.md))
> followed; **for 0.9.6, run [`RETEST_0_9_6.md`](RETEST_0_9_6.md).** The
> steps not done here are covered by the formal campaign;
> the text below is kept as it was used.

For the maintainer. About 1.5 to 2 hours in real Fusion on Windows. This is
the first time anything since 0.4.0 runs in Fusion, so its purpose is to find
out what only Fusion can show, before the long formal campaign
([`../MANUAL_CHECKLIST.md`](../MANUAL_CHECKLIST.md)).

**Nothing here records a Pass or Fail.** Say what you see, in your own words
([how to report](DEFECT_WORKFLOW.md)). The formal criteria stay *Not Run*, and
this session doesn't start the formal campaign.

The steps are in order of how much they could change the plan. Each names the
formal criteria it previews, in brackets.

## Before you start

| You need | Notes |
|---|---|
| The candidate ZIP | `Push_To_GitHub-0.9.4.zip` in `dist/candidate-0.9.4/` of the repository folder, with its `.sha256` |
| Two **private** test repositories on GitHub | `ftg-live-20261128-a` and `-b` exist and are empty. Use nothing that holds real work |
| Test designs | Run the `FTG_TestDesigns` script once ([`README.md`](README.md)) and save the three designs into a test project. **No real designs** |
| A fine-grained token | Limited to the two test repositories, Contents: Read and write. Only for step 8 |
| Screenshots | Win+Shift+S; paste into the chat or save to `%USERPROFILE%\FTG-Live-Evidence\` |
| The Fusion build number | Help (?) → About. Write it down first |

## Install, keeping the old version

1. Quit Fusion.
2. **Keep what is installed now.** If
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns` contains a
   `Push_To_GitHub` folder, move it (don't delete it) to a place outside
   `AddIns`, for example `%USERPROFILE%\FTG-Rollback\Push_To_GitHub-previous`.
   Don't leave a copy anywhere inside `AddIns`: Fusion would list both.
3. Check the ZIP: `certutil -hashfile Push_To_GitHub-0.9.4.zip SHA256` prints
   the value in `Push_To_GitHub-0.9.4.zip.sha256`.
4. Unzip the candidate so that `AddIns\Push_To_GitHub\Push_To_GitHub.py`
   exists. Start Fusion.

**To go back:** quit Fusion, delete `AddIns\Push_To_GitHub`, move the folder
you kept back into `AddIns` under the name `Push_To_GitHub`, start Fusion. If
the version you kept is 0.4.0, also follow
[Go back to an earlier version](../../docs/INSTALL.md#go-back-to-an-earlier-version)
for its settings file.

## Stop conditions

Stop and report straight away, without going on, if:

- the add-in doesn't start, or the button doesn't appear (step 1);
- **a backup starts that you didn't start with Back up now** (step 3);
- Fusion crashes or hangs for more than a minute or two;
- anything appears on GitHub that you didn't expect: a repository other than
  the test one receiving anything, a tag, a commit you didn't ask for;
- a token or password is visible anywhere (a message, the log, GitHub);
- a message says nothing reached GitHub when something did, or the opposite.

## Steps

### 1. It installs and starts (DEF-001 retest) [K1, A2, W1]

1. UTILITIES → ADD-INS → Scripts and Add-Ins → Add-Ins tab → **Push to
   GitHub** → **Run**.
2. Look for the **Push to GitHub** button (UTILITIES tab, ADD-INS panel).

Observe: no error message; exactly one button; the log
(`%USERPROFILE%\.PushToGitHub_AddIn_Data\PushToGitHub.log`) says
`Add-In Loaded and running. 0.9.4`.
Capture: a screenshot of the toolbar; the Fusion build.
A problem: any message on Run, no button, two buttons, a different version in
the log. **If it doesn't start, stop here.** 0.9.1 failed at exactly this
point (DEF-001), and nothing later in this list can be tried.

### 2. One ordinary backup [C5, C4, C1, U1]

1. Open the plain block design. Click **Push to GitHub**.
2. Set up test repository `-a` (paste its address, accept the suggested
   folder), tick Fusion design and STEP, type a note, **Back up now**.
3. Answer the publication notice and, if asked, the name and email question.

Observe: how long Fusion is unresponsive during setup, and whether a GitHub
sign-in window appears and where (it may be behind Fusion) [B1]. Then: the
dialog closes; a progress window appears; the messages change; a summary
names the branch and a commit.
Check on GitHub: the files and `HISTORY.md` are in `designs/<design name>/`.
Capture: the progress window, the summary.
A problem: no progress window; a summary that doesn't match GitHub; a long
freeze with no explanation.

### 3. Starting another command doesn't start a backup [H19; risk R-30]

Corrected in 0.9.4; this step checks the correction in Fusion. Do it right
after step 2, on repository `-a`: its publication notice has been answered,
so nothing would ask before a backup.

1. On GitHub, note the latest commit of repository `-a`.
2. Open the dialog. With repository `-a` selected, type a note, so that
   **Back up now** is enabled. **Don't click it.**
3. Click another Fusion tool, for example **Create Sketch**. Leave that tool
   with Esc.
4. Do 2 and 3 once more with a different tool, for example **Inspect →
   Measure**.

Expected: each time the dialog closes and nothing else happens: no notice, no
progress window, no summary. GitHub still shows the commit you noted. The
dialog opens again afterwards.
Capture: the repository's commit list after the step.
A problem: **a backup starts** (a progress window, a summary, or a new commit
on GitHub). That is a stop condition: press Cancel if you can, and report it.
Also say so if the dialog stays open, or if Fusion shows a message.

### 4. The Cancel button [C5, I2; audit IA-01]

Make the backup slow: tick all formats, STL with high refinement, on the
multi-body design.

1. **Back up now.** Look at the progress window: **does it have a Cancel
   button?**
2. Press **Cancel** early, while it says "Checking GitHub…" or "Preparing the
   commit…".
3. Back up again and press **Cancel** late, while it says "Pushing to
   GitHub…".

Observe: how long after Cancel the window closes; what the message says; and
whether GitHub agrees (a new commit, or none).
Capture: the progress window with its button; each final message.
A problem: no Cancel button; Cancel does nothing; a message that contradicts
GitHub.

### 5. Is Fusion usable while a backup is sent? [I1, I4; audit IA-09]

With the same slow backup:

1. **Back up now.** While the progress window is showing, try to orbit the
   model, open a menu, and click in the browser tree.
2. Start a second backup while the first runs.

Observe: can you use Fusion at all while the window is open, or does the
window block everything until the backup ends? Does the progress text keep
changing?
Capture: a screenshot during the backup.
A problem: Fusion hangs.
**Not a defect to fix on the spot, but the most important thing to report:**
if the window blocks Fusion for longer than the backup takes, say so plainly.
(Settled on 2026-12-25, DEF-010: the progress window is modal, so the design
can't be worked on while it is open; the guides now say so.)

### 6. The connection fails [F2, F4; audit IA-04]

1. Turn the network off (Wi-Fi off or cable out). **Back up now.**
2. Turn it on. Start a large backup, and turn the network off while it says
   "Pushing to GitHub…". Turn it on again and back up once more.

Observe: a readable message within a few minutes each time. In the second
case the message says either that GitHub didn't receive the backup, or that
it couldn't be confirmed.
Check on GitHub: the message must not contradict the repository, and the last
backup must appear once, not twice.
A problem: "nothing was changed" when a commit is there; a raw Git error with
no explanation; Fusion stuck.

### 7. Linked components [J1, J2; risk R-06]

1. In a new design, insert the plain block as a linked component (Insert into
   Current Design). Save it.
2. Back up with Fusion design ticked. Answer **No** to the question, then back
   up again and answer **Yes**.
3. On GitHub, download the `.f3z` (or `.f3d`). In Fusion, open it with **File →
   Open → Open from my computer**, if you can in a project that doesn't
   contain the block design.

Observe: the question names the linked component and says the archive can
include it. No sends nothing. Yes sends `<design>.f3z` (not `.f3z.f3d`). When
you open the download: is the block's geometry there? Did the linked design
come with it, or is the link broken?
Capture: the question, the file list on GitHub, what Fusion shows on opening.
A problem: anything other than a readable result. Whatever you see here
decides the warning's wording and risk R-06, so describe it carefully.

### 8. Where a backup may go, and the stored token [R1, R2, R2b, C10, D1, D3]

Use test repositories only. Commands run in the local folder of repository
`-a` (the dialog shows it), in a terminal.

1. **A second address.** `git config --local --add remote.origin.url https://github.com/<you>/ftg-live-20261128-b.git`
   Back up. Expected: refused, "more than one address to send to"; repository
   `-b` receives nothing. Then remove it:
   `git config --local --unset remote.origin.url ftg-live-20261128-b`
2. **A tag.** `git tag -a local-only -m test` and
   `git config --local push.followTags true`. Back up. Expected: success, and
   **no** `local-only` tag on GitHub. Then `git tag -d local-only` and
   `git config --local --unset push.followTags`.
3. **The token.** Advanced → Manage Token… → paste the fine-grained token →
   Save Token. The field shows dots. Back up with **Use stored token** on.
4. **A different push address, with the token.**
   `git config --local remote.origin.pushurl https://github.com/<you>/ftg-live-20261128-b.git`
   Back up. Expected: refused ("would send the push to …"), nothing in `-b`.
   Then `git config --local --unset remote.origin.pushurl`.
5. **Check My Setup…** once while one of these settings is in place, and once
   after removing it.

Observe: each refusal happens before anything is sent, names the address, and
leaves your Git settings as you set them. After removing a setting, a backup
works again.
Check: search the log for the first characters of your token. It must not be
there.
A problem: repository `-b` receives anything; a tag on GitHub; the token in a
message or the log; a refusal you can't understand from its text.

### 9. Offline design, STL and restarts [C9, J3, K4]

1. **Offline:** put Fusion in offline mode (the clock icon), open a design you
   have already backed up, and back up. Go online again.
   Observe: does it refuse, fail readably, or use the design's existing
   folder? A problem: a second folder, `Name (2)`, on GitHub [audit IA-08].
2. **STL:** back up the inch design (10 mm cube) as STL. Did any other program
   or window open? Open the STL in a slicer or viewer: is it 10 mm?
3. **Restarts:** in Scripts and Add-Ins, **Stop** and **Run** three times.
   Observe: exactly one button each time; a backup works afterwards.
4. Quit Fusion from Task Manager while the add-in runs, start Fusion, Run.
   Observe: exactly one button; no message.

### 10. Finish

1. Run `python scripts/live/collect_diagnostics.py "exploratory 0.9.4"` in the
   repository folder (it uploads nothing).
2. Delete the token on GitHub if you don't need it for the formal campaign.
3. Keep the folder from "Install" until you have decided what to run next.

## How to report

In the chat, in your own words, one thing at a time, with the step number:
what you did, what you saw, what you expected. Screenshots help. Include the
Fusion build once. You don't need to judge severity or write reproduction
steps; the assistant records each problem in the defect register and asks if
it needs one more check.

Also say what **worked**, briefly, for steps 1, 3, 4, 5 and 7: those answers
decide what the next candidate contains.
