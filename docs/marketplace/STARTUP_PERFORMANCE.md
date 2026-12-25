# Startup performance

Autodesk's Fusion publishing guidelines (read 2026-12-06) say: "Fusion loads
all add-ins at startup, so slow add-ins delay the entire application. Keep
your load time under 0.005 seconds." If an add-in is slower: "optimize it.
Your `run()` function should only connect command events — defer loading
libraries until the command is executed."

**The add-in has not been measured the way Autodesk measures.** What exists
suggests it is above the target. Measure first; nothing was changed to chase
a number nobody has read yet.

## What is known

| | |
|---|---|
| Autodesk's figure for this add-in | Not measured |
| From the add-in's own log, in Fusion, 0.9.4, 2026-12-06 | 0.027 s from "Logger initialized" to "Add-In Loaded and running": 0.019 s to the point where the toolbar panel is looked up, 0.008 s from there to the end |
| The same from the log of 0.3.3, 2026-11-28 | 0.009 s |
| Timing outside Fusion | Not used. Importing the modules in ordinary Python says nothing about Fusion's start-up, where the API calls dominate |

Limits of that evidence: one start each; started by hand with **Run**, not at
Fusion's start-up; the time to load the entry module and create the log file
is before the first line and not included; and the add-in's log is not the
figure Autodesk's reviewers read. It is enough to expect a result above
0.005 s, and not enough to say by how much.

## What the add-in does when it starts

In order, from `src/Push_To_GitHub.py`:

1. Loads its entry module, which loads the logging module, the error
   catalog and the Git module (the last for the version number and for
   removing secrets from log lines). The dialog, the export code, the
   settings store and the credential store are **not** loaded until the
   button is clicked.
2. Creates the log file handler.
3. Looks for a command definition left by an earlier load, and removes it and
   its buttons if there is one.
4. Creates the command definition with its icons.
5. Loads the bridge for background backups (with the worker, the setup check
   and the link helpers) and registers its custom event.
6. Connects the command-created handler.
7. Finds the Add-Ins panel, removes any leftover button from every toolbar
   panel, and adds the button.

Autodesk's advice covers step 6 and, unavoidably, steps 4 and 7. Steps 1, 2,
3 and 5 are what "defer loading libraries" is about.

## Measuring it in Fusion

About 15 minutes. Windows. Use the candidate that is being qualified, with
**Run on Startup** selected for the add-in.

1. **Set the variable.** Press the Windows key, type *environment*, and open
   **Edit environment variables for your account**. Under *User variables*
   click **New…**, name `APPLOG_FOR_PERFORMANCE`, value `yes`. OK.
2. **Start Fusion** from the Start menu (not from a window that was already
   open before step 1) and wait until the toolbar is complete. Quit Fusion.
3. **Repeat step 2 twice**, so there are three starts.
4. **Open the log folder:** press Windows key + R and paste
   `%localappdata%\Autodesk\Autodesk Fusion 360\<ID>\logs`, with `<ID>`
   replaced by the name of the folder you find one level above `logs` (open
   the path without its last two parts to see it). If there are several, use
   the one whose `logs` folder changed today.
5. **Open the three newest `AppLogFile<timestamp>.log` files** and search each
   for `ran script`. Copy every line that names `Push_To_GitHub`, whole. For
   comparison, also copy the same line for two other add-ins, preferably
   Autodesk's own, if the log lists them.
6. **Open the add-in's log** (Help & Privacy → Open Log File…) and copy the
   lines from "Logger initialized" to "Add-In Loaded and running" for the
   same three starts.
7. **Remove the variable** again (step 1's window, **Delete**).
8. **Record:** the Fusion version (Help → About), the candidate's version, and
   the lines. Paste them in the chat or attach them to criterion P3.

Check the lines for anything private before sharing them: they can contain
folder paths with your user name.

**Stop and report** if no `ran script` line appears for any add-in: the
variable was not seen by Fusion, or Autodesk changed the log.

## Reading the result

- **Under 0.005 s on all three starts:** the requirement is met; record it in
  the [compliance matrix](COMPLIANCE_MATRIX.md) (MP-07).
- **Above it:** a finding for the maintainer, before submission. The
  comparison lines matter here: they show whether other add-ins, Autodesk's
  included, meet the figure on the same computer. The options are below.

## If it is above the target

Not done, and not to be done without the maintainer's decision: each changes
how the add-in starts and stops, which is where DEF-001 was, so each needs a
new candidate and the lifecycle criteria again.

| Candidate change | Moves out of start-up | Cost and risk |
|---|---|---|
| Register the custom event and load the bridge when the dialog first opens | Step 5 | Small. A backup can only start from the dialog, so nothing needs the bridge earlier. Stop must cope with a bridge that was never made (it already does) |
| Clean leftover buttons only when a leftover command definition was found | Most of step 7 | Small. Today the sweep over every toolbar panel runs on every start; it is needed only after an unclean stop or a duplicate |
| Create the log file when the first line is written | Step 2 | Small to medium. An error creating the file would then appear later than at start |
| Take the version number and the secret filter out of the Git module, so that start-up does not load it | Part of step 1 | Medium. Touches every module that imports them; the package's isolation tests must be rerun |

Whether a Python add-in that adds a toolbar button can get under 0.005 s at
all is not known to this project. If the measurement shows that Autodesk's
own add-ins do not, the first step is to ask Autodesk
(appsubmissions@autodesk.com) how the figure is applied in review, with the
measured lines, before changing code.
