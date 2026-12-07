# Focused retest of 0.9.6 in Fusion

For the maintainer. About 20 minutes in real Fusion on Windows. It checks one
thing, DEF-005, and that what worked in 0.9.5 still works.

**What DEF-005 was.** On 2026-12-06 the log of 0.9.4 had one ERROR line
saying that a backup's result couldn't be passed to Fusion. Eight
milliseconds later the result arrived and its summary was shown. Fusion had
answered "not sent" for a message that it then delivered. The add-in took
that answer as final. That time only the log was wrong, but for a question
the same answer would have counted as **No**, and for a result that really
was lost there would have been no summary at all.

**What 0.9.6 does.** It no longer takes that answer as proof. It sends a
question or a result again until Fusion's side has it, shows each one once
however many copies arrive, and keeps a result that never arrives so that it
is shown the next time the dialog is opened.

**What this retest can and can't show.** Nobody knows why Fusion gave that
answer or how often it does: it was seen once. So this session may never
meet it. What it shows either way is that every question and every summary
appears exactly once. The log shows whether Fusion gave that answer again,
and if it did, what the add-in made of it.

**Nothing here records a Pass or Fail.** The formal criteria stay *Not Run*
(the one for this defect is I8). Do only these steps; this is not the retest
of 0.9.5 again.

## What you need

- `Push_To_GitHub-0.9.6.zip` and its `.sha256`, in `dist/candidate-0.9.6/` of
  the repository folder.
- The private test repository **`ftg-live-20261128-a`**. Don't use a
  repository that holds real work.
- The two test designs of the last retest, no real ones: the plain block,
  and the design with a linked component.

## Steps

**1. Install, keeping 0.9.5.** Quit Fusion. Move the folder
`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Push_To_GitHub` to
`%USERPROFILE%\FTG-Rollback\Push_To_GitHub-0.9.5` (move it, don't copy it).
Check the ZIP: `certutil -hashfile Push_To_GitHub-0.9.6.zip SHA256` prints
the value in the `.sha256` file. Unzip it so that
`AddIns\Push_To_GitHub\Push_To_GitHub.py` exists. Start Fusion and run the
add-in if it doesn't start by itself.
Look for: no message; exactly one **Push to GitHub** button.

**2. Three ordinary backups, one after another.** Open the plain block.
Back up to `ftg-live-20261128-a` three times, with a different note each
time. Start each one as soon as you have closed the summary of the one
before.
Look for, each time: **one** summary, naming a commit; the progress window
gone once the summary is up; nothing left on screen afterwards; the next
backup starts as usual. If a message says that a backup is still running,
report it.

**3. A question answered Yes.** Open the design with the linked component
and back it up with **Fusion design** selected.
Look for: the question about linked components appears **once**; **Yes**
starts the backup; **one** summary.

**4. The same question answered No.** Click **Back up now** again and answer
**No**.
Look for: "Push cancelled — nothing was pushed."; no summary of a backup; no
second question.

**5. Cancel.** Make a backup slow (select every file type, STL with high
refinement). **Back up now**, then **Cancel** in the progress window.
Look for: the window closes within a few seconds; **one** message says what
happened; no second message later.

**6. GitHub.** Open `ftg-live-20261128-a` on GitHub.
Look for: one commit for each backup whose summary reported success (four in
all), none for the declined one, and none for the cancelled one unless its
message said GitHub already had it. (A repository that was empty before
this session also has one starting commit.)

**7. The log.** In the repository folder:
`python scripts/live/collect_diagnostics.py "retest 0.9.6"` (it uploads
nothing). The assistant reads the log from that snapshot. If you want to look
yourself: **Help & Privacy → Open Log File…** and search for `not sent` and
`No sign that`.

| In the log | Meaning |
|---|---|
| Neither phrase | Fusion took every message this time. The correction did no harm; it wasn't put to the test |
| "… sends to Fusion were reported as not sent", and every summary appeared once | Fusion gave the answer again, and 0.9.6 handled it. This is what 0.9.5 logged as an error |
| "No sign that the push's result … reached Fusion" | A result really didn't arrive. Say whether its summary appeared when you next opened the dialog |
| "couldn't be passed to Fusion" | The old error line. It shouldn't exist in 0.9.6: report it |

## Stop and report straight away if

- a backup finishes on GitHub but **no summary ever appears**, or the
  progress window stays on screen with nothing happening (open the dialog
  once more: the summary should then appear; say whether it did);
- a summary or a question appears **twice**;
- a backup goes ahead after you answered **No**, or without the question
  being asked;
- a question can't be clicked, or Fusion hangs for more than a minute or two;
- anything reaches a repository other than the test one.

## Going back to 0.9.5

Quit Fusion, delete `AddIns\Push_To_GitHub`, move
`%USERPROFILE%\FTG-Rollback\Push_To_GitHub-0.9.5` back into `AddIns` as
`Push_To_GitHub`, start Fusion.

## While Fusion is open

The start-up measurement for the Marketplace takes another ten minutes and
needs three starts of Fusion:
[`docs/marketplace/STARTUP_PERFORMANCE.md`](../../docs/marketplace/STARTUP_PERFORMANCE.md).
It is separate from this retest; do it in the same sitting if you can.

## How to report

In the chat, by step number, in your own words. For the steps where nothing
was wrong, "worked" is enough. Say so plainly if something happened only
once. Whether DEF-005 is then recorded as *Verified* is your decision.
