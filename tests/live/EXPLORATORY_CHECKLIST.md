# Exploratory testing of 0.9.3 in Fusion

For the maintainer. About 1.5 to 2 hours in real Fusion on Windows. This is
the first time anything since 0.4.0 runs in Fusion, so its purpose is to find
out what only Fusion can show, before the long formal campaign
([`../MANUAL_CHECKLIST.md`](../MANUAL_CHECKLIST.md)).

**Nothing here records a Pass or Fail.** Say what you see, in your own words
([how to report](DEFECT_WORKFLOW.md)). The formal criteria stay *Not Run*.

The steps are in order of how much they could change the plan. Each names the
formal criteria it previews, in brackets.

## Before you start

| You need | Notes |
|---|---|
| The candidate ZIP | `Push_To_GitHub-0.9.3.zip` in `dist/candidate-0.9.3/` of the repository folder, with its `.sha256` |
| Two **private** test repositories on GitHub | `ftg-live-20261128-a` and `-b` exist and are empty. Use nothing that holds real work |
| Test designs | Run the `FTG_TestDesigns` script once ([`README.md`](README.md)) and save the three designs into a test project. **No real designs** |
| A fine-grained token | Limited to the two test repositories, Contents: Read and write. Only for step 7 |
| Screenshots | Win+Shift+S; paste into the chat or save to `%USERPROFILE%\FTG-Live-Evidence\` |
| The Fusion build number | Help (?) → About. Write it down first |

Install: quit Fusion; delete the old `Push_To_GitHub` folder in
`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns` (if there is one); unzip
the candidate so that `AddIns\Push_To_GitHub\Push_To_GitHub.py` exists; start
Fusion.

## Stop conditions

Stop and report straight away, without going on, if:

- the add-in doesn't start, or the button doesn't appear (step 1);
- Fusion crashes or hangs for more than a minute or two;
- anything appears on GitHub that you didn't expect: a repository other than
  the test one receiving anything, a tag, a commit you didn't ask for;
- a token or password is visible anywhere (a message, the log, GitHub);
- a message says nothing reached GitHub when something did, or the opposite.

## Steps

### 1. It starts (DEF-001 retest) [K1, A2, W1]

1. UTILITIES → ADD-INS → Scripts and Add-Ins → Add-Ins tab → **Push to
   GitHub** → **Run**.
2. Look for the **Push to GitHub** button (UTILITIES tab, ADD-INS panel).

Observe: no error message; exactly one button; the log
(`%USERPROFILE%\.PushToGitHub_AddIn_Data\PushToGitHub.log`) says
`Add-In Loaded and running. 0.9.3`.
Capture: a screenshot of the toolbar; the Fusion build.
A problem: any message on Run, no button, two buttons, a different version in
the log. **If it doesn't start, stop here.** 0.9.1 failed at exactly this
point (DEF-001), and nothing later in this list can be tried.

### 2. The dialog and one ordinary backup [C5, C4, C1, U1]

1. Open the plain block design. Click **Push to GitHub**.
2. Set up test repository `-a` (paste its address, accept the suggested
   folder), tick Fusion design and STEP, type a note, **Back up now**.
3. Answer the publication notice and, if asked, the name and email question.

Observe: how long Fusion is unresponsive during setup, and whether a GitHub
sign-in window appears and where (it may be behind Fusion) [B1]. Then: the
dialog closes; **a progress window appears; does it have a Cancel button?**;
the messages change; a summary names the branch and a commit.
Check on GitHub: the files and `HISTORY.md` are in `designs/<design name>/`.
Capture: the progress window, the summary.
A problem: no Cancel button; no progress window; a summary that doesn't match
GitHub; a long freeze with no explanation.

### 3. Does the dialog start a backup by itself? [new: risk R-30]

1. Open the dialog, with the repository selected and a note typed, so that
   **Back up now** is enabled. **Don't click it.**
2. Click another Fusion tool, for example **Create Sketch** or **Extrude**.

Observe: what happens to the dialog. Autodesk's documentation suggests Fusion
may run the backup as if you had clicked **Back up now**.
A problem: a backup starts (the notice, a progress window, or a new commit on
GitHub). Cancel it if you can, and report it. If the dialog simply closes,
that is the good result; say so.

### 4. Is Fusion usable while a backup is sent? [I1, I2, I4; audit IA-09]

Make the backup slow: tick all formats, STL with high refinement, on the
multi-body design.

1. **Back up now.** While the progress window is showing, try to orbit the
   model, open a menu, and click in the browser tree.
2. Start a second backup while the first runs.
3. Do it again and press **Cancel** early, while it says "Checking GitHub…"
   or "Preparing the commit…".
4. Do it again and press **Cancel** late, while it says "Pushing to GitHub…".

Observe: can you use Fusion at all while the window is open, or does the
window block everything until the backup ends? Does the progress text keep
changing? How long after Cancel does the window close? What does the message
say, and does GitHub agree (a new commit, or none)?
Capture: a screenshot during the backup; each final message.
A problem: Cancel does nothing; the message contradicts GitHub; Fusion hangs.
**Not a defect to fix on the spot, but the most important thing to report:**
if the window blocks Fusion, say so plainly. The documentation says Fusion
stays usable, and that claim has never been observed.

### 5. The connection fails [F2, F4]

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

### 6. Linked components [J1, J2; risk R-06]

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

### 7. Where a backup may go, and the stored token [R1, R2, R2b, C10, D1, D3]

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

### 8. Offline design, STL and restarts [C9, J3, K4]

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

### 9. Finish

1. Run `python scripts/live/collect_diagnostics.py "exploratory 0.9.3"` in the
   repository folder (it uploads nothing).
2. Delete the token on GitHub if you don't need it for the formal campaign.

## How to report

In the chat, in your own words, one thing at a time, with the step number:
what you did, what you saw, what you expected. Screenshots help. Include the
Fusion build once. You don't need to judge severity or write reproduction
steps; the assistant records each problem in the defect register and asks if
it needs one more check.

Also say what **worked**, briefly, for steps 1, 3, 4 and 6: those four answers
decide what the next candidate contains.
