# Focused retest of 0.9.5 in Fusion

For the maintainer. About 20 to 30 minutes in real Fusion on Windows. It
checks the three things found on 2026-12-06 with 0.9.4, and that what worked
then still works:

| | Found with 0.9.4 | Steps |
|---|---|---|
| DEF-004 | The dialog was cramped and its labels were cut off | 3 |
| DEF-002 | A progress window lay over a question, which couldn't be answered | 5, 6 |
| DEF-003 | The progress window had no background | 7 |

**Nothing here records a Pass or Fail.** The formal criteria stay *Not Run*;
formal acceptance is a separate activity. This is not the exploratory
campaign again: do only these ten steps.

## What you need

- `Push_To_GitHub-0.9.5.zip` and its `.sha256`, in `dist/candidate-0.9.5/` of
  the repository folder.
- The private test repository **`ftg-live-20261128-a`** on GitHub. Don't use a
  repository that holds real work.
- Two test designs, no real ones: the plain block from `FTG_TestDesigns`, and
  a design with a linked component (in a new design, **Insert into Current
  Design** the plain block, then save).
- Screenshots: Win+Shift+S, pasted into the chat.

## Steps

**1. Install, keeping 0.9.4.** Quit Fusion. Move the folder
`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Push_To_GitHub` to
`%USERPROFILE%\FTG-Rollback\Push_To_GitHub-0.9.4` (move it, don't copy it, and
leave nothing of it inside `AddIns`). Check the ZIP:
`certutil -hashfile Push_To_GitHub-0.9.5.zip SHA256` prints the value in the
`.sha256` file. Unzip it so that `AddIns\Push_To_GitHub\Push_To_GitHub.py`
exists.

**2. Start.** Start Fusion. UTILITIES → ADD-INS → Scripts and Add-Ins →
Add-Ins → **Push to GitHub** → **Run**.
Look for: no message; exactly one **Push to GitHub** button.

**3. The dialog (DEF-004).** Open the plain block and click **Push to
GitHub**. Don't resize the dialog. Look at it with your saved repository
selected, then choose **Set up a new GitHub repository…** in the list, then
open **Manage repository** and **Advanced**.
Look for: is any label or value cut off? Are the first-backup steps one to a
line and readable? Is there room for the repository's address? Are **Check My
Setup…**, **Edit Repository…** and **Remove Repository…** where you would look
for them (under **Manage repository**)?
Screenshot: the dialog as it opens, and once with **Set up a new GitHub
repository…** chosen.

**4. An ordinary backup.** Set up `ftg-live-20261128-a` if it isn't in the
list (paste its address, keep the suggested folder). Type a note and click
**Back up now**. Answer the questions that come.
Look for: every question can be clicked, with nothing over it; a summary
naming the branch and a commit.

**5. A linked design, answering Yes (DEF-002).** Open the design with the
linked component. Back up to the same repository with **Fusion design**
ticked.
Look for: the question about linked components appears **on top, with no
progress window over it**, and **Yes** can be clicked. Then the backup runs
and a summary appears.
Screenshot: the question as it appears.

**6. The same, answering No, then Yes.** Open the dialog again, type a note,
click **Back up now** and answer **No**.
Look for: "Push cancelled — nothing was pushed."; the dialog is still open;
no progress window is left on screen. Then click **Back up now** once more,
answer **Yes**, and it backs up as in step 5.

**7. The progress window (DEF-003).** During steps 4 to 6, look at the
progress window while it says *Exporting the design…* (it may be very brief)
and while it says *Checking GitHub…* or *Pushing to GitHub…*.
Look for: an ordinary window **with a background**, readable over the model,
with a **Cancel** button during the push.
Screenshot: the progress window during the push.

**8. Cancel.** Make a backup slow (tick every file type, STL with high
refinement). **Back up now**, then press **Cancel** in the progress window.
Look for: the window closes within a few seconds; the message says what
happened; GitHub agrees with it.

**9. Fusion during a backup.** Start the slow backup again. While the
progress window is showing, orbit the model and open a menu.
Look for: Fusion responds; the progress text keeps changing.

**10. GitHub.** Open `ftg-live-20261128-a` on GitHub.
Look for: one commit for each backup that reported success, none for the
cancelled or declined ones, and the `.f3z` in the linked design's folder.

Afterwards, in the repository folder:
`python scripts/live/collect_diagnostics.py "retest 0.9.5"` (it uploads
nothing). The assistant reads the log from that snapshot, also for DEF-005.

## Stop and report straight away if

- a question or message can't be clicked, or a progress window is over it
  (Esc or Alt+Tab may get you out; say what did);
- the progress window still has no background, or can't be read;
- Fusion hangs for more than a minute or two;
- a backup starts that you didn't start, or anything reaches a repository
  other than the test one.

## Going back to 0.9.4

Quit Fusion, delete `AddIns\Push_To_GitHub`, move
`%USERPROFILE%\FTG-Rollback\Push_To_GitHub-0.9.4` back into `AddIns` as
`Push_To_GitHub`, start Fusion.

## How to report

In the chat, by step number, in your own words: what you saw, with the
screenshots of steps 3, 5 and 7. For the steps where nothing was wrong,
"worked" is enough. Say so plainly if something only happened once.
