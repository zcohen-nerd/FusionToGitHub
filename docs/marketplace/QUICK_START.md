# Push to GitHub: quick start

Push to GitHub is an add-in for Autodesk Fusion. Each time you click its
button, it exports the open design and adds it, with your note about what
changed, to a GitHub repository you own. Every earlier backup stays available
on GitHub.

It backs up when you click, not on its own, and it is an independent copy:
it does not replace Fusion's own version history.

## Before you start

You need three things besides Fusion on Windows:

1. Git, the free program the add-in uses to talk to GitHub. Download it from
   https://git-scm.com/downloads and install it with the default options.
   On Windows those include Git Credential Manager, which handles signing in
   to GitHub. The add-in does not install Git for you; if Git is missing, the
   add-in says so when you open it, with the download link.
2. A GitHub account. The free plan is enough: https://github.com/signup
3. A repository on GitHub for your designs. Create it at
   https://github.com/new and choose Private unless you mean to publish your
   designs. In a public repository, anyone can see and download every version
   you back up.

## Your first backup

1. In Fusion, open the design you want to back up.
2. In the Design workspace, open the ADD-INS panel of the toolbar and click
   Push to GitHub (a blue cube with an orange branch).
3. The Repository list shows "Set up a new GitHub repository…". Paste your
   repository's address into GitHub address, for example
   https://github.com/you/my-designs. Leave the suggested local folder as it
   is.
4. Type a short note in "What changed?", for example: first version.
5. Under "Files to include", select the file types you want. The Fusion file
   (F3D) is the one that restores the complete design.
6. Click Back up now. It stays unavailable until everything a backup needs is
   filled in; the line under "Files to include" says what is missing.

The first time, the add-in explains that the backup is published to that
repository and asks you to confirm. It may ask for your name and email (Git
labels every backup with them), and a GitHub sign-in window may open in your
browser. Each of these happens once.

Fusion stays usable while the backup is sent. Cancel in the progress window
stops it. The message at the end says where the backup went and offers to
open it on GitHub or copy its link.

Not sure everything is installed? In the dialog, open Manage repository and
click Check My Setup…. It checks Git, your GitHub sign-in and the repository,
changes nothing, and says what to fix.

## Every backup after that

1. Click Push to GitHub.
2. Type what changed, for example: holes widened to 5 mm.
3. Click Back up now.

## Getting an earlier version back

1. On GitHub, open your repository, then the folder designs/<your design>/.
2. HISTORY.md lists every backup with its date, your note and the Fusion
   version of the design.
3. Click the design's file, then History, and click the backup you want.
   In that backup, open the file's menu (the three dots), choose View file,
   and then Download raw file.
4. In Fusion, choose File > Open, then Open from my computer, and select the
   file you downloaded. Fusion opens it as a new design; your current design
   is not changed.

The backup and restore guide has every step in detail:
https://github.com/zcohen-nerd/FusionToGitHub/blob/main/docs/RESTORE.md

## Good to know

- File formats: Fusion archive (F3D; F3Z for a design with linked
  components), STEP, STL, IGES and SAT.
- The add-in never deletes or overwrites a backup, and never changes your
  design.
- GitHub refuses files of 100 MB or more, so the add-in refuses them too,
  and asks before sending a file over 50 MB.
- A design with components linked from other designs is backed up as an F3Z
  archive that can contain those other designs too. The add-in asks before
  every such backup. Restoring one on its own has not been verified.
- Your settings, the log and an optional stored token are kept outside the
  add-in's folder, so updating or removing the add-in does not delete them.
  Removing the add-in never deletes your repositories or your backups.

## Help and privacy

- User guide, troubleshooting and all other documentation:
  https://github.com/zcohen-nerd/FusionToGitHub#readme
- Questions and problem reports:
  https://github.com/zcohen-nerd/FusionToGitHub/issues
- Privacy policy (also under Help & Privacy > Privacy Policy… in the dialog):
  https://github.com/zcohen-nerd/FusionToGitHub/blob/main/PRIVACY.md
  In short: the add-in has no server and no telemetry. It sends your exported
  files, your note and your Git name and email to the repository you
  configured, and nowhere else.

Push to GitHub is an independent open-source project. It is not affiliated
with, endorsed by or sponsored by Autodesk or GitHub. Autodesk and Fusion are
registered trademarks or trademarks of Autodesk, Inc., and/or its
subsidiaries and/or affiliates in the USA and/or other countries. GitHub is
a trademark of GitHub, Inc.
