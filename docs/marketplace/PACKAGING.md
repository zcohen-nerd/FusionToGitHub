# Packaging and installation for the Marketplace

As of candidate 0.9.6. Source keys are in the [folder's README](README.md#sources).

**Conclusion:** the packaging is sufficient to submit. The Marketplace
package is the same add-in folder as the GitHub release ZIP, with a help file
beside it; Autodesk builds the installer from it. No installer of our own is
needed, and none was written. Two points are open with Autodesk: who writes
the bundle's `PackageContents.xml`, and how its installer upgrades and
uninstalls. Both can only be settled at submission.

## What Autodesk asks for

| Question | Answer | Source |
|---|---|---|
| What is uploaded? | One ZIP, at most 600 MB, not a self-extracting executable. "Your App File is your installer, your zipped app files, or PDF files." Autodesk asks for the application and a help file (txt, doc, html or pdf) in the archive. | SO |
| Source or binary? | Not stated. A Python add-in is its source files. | — |
| Who builds the installer? | Autodesk: "If your product follows our guidelines for content and plug-ins, we will create the installer for you." It then sends the final package to the publisher to review. | FAQ, SO, GS |
| Which layout does the installed add-in have? | A `.bundle` folder with `PackageContents.xml` and a `Contents` subfolder. | FG |
| Where is it installed? | Per user: `%APPDATA%\Autodesk\ApplicationPlugins` on Windows (FG also writes `Application Plugins`, with a space), `~/Library/Application Support/Autodesk/Application Plugins` on a Mac. | FG |
| Who writes `PackageContents.xml`? | Not stated. FAQ says of the bundle format: "We can help you create that." | FAQ |
| Where does the `.manifest` go in a bundle? | FG says the bundle's root. Its Japanese page says `Contents`, beside the `.py` file. | FG, FG-ja |
| Is there a sample `PackageContents.xml` for Fusion? | None in any source read. The published element references are for AutoCAD and 3ds Max and were not assumed to apply. | — |
| How are upgrades and uninstalling handled? | Not described. Every submission needs a new version number. | FG |
| Windows installer expectations? | Autodesk's standard installer is "strongly recommended". FG says the install needs administrator rights; its Japanese page says it does not. | FG, FG-ja |

Because the bundle's contents are not specified anywhere we could read, we
did not write a `PackageContents.xml`. A guessed one could not be tested: the
only test is Autodesk's installer and Fusion's loader. Ask Autodesk at
submission ([maintainer actions](MAINTAINER_ACTIONS.md)); if Autodesk wants a
bundle from the publisher, building one from its template is a change to
packaging only.

## The five packages, kept apart

| | Package | Built by | For | State |
|---|---|---|---|---|
| 1 | Local exploratory candidate: `dist/candidate-0.9.6/Push_To_GitHub-0.9.6.zip` | `scripts/package.py build`, on the maintainer's computer | The focused retest of 0.9.6 | Built; not published |
| 2 | CI candidate: the same file, built by the CI's package job from the same commit | GitHub Actions | Checking that the build is reproducible | Built on every push; an artifact, not a release |
| 3 | Proposed Marketplace submission package: `Push_To_GitHub-<version>-marketplace-staging.zip` | `scripts/package.py stage-marketplace` | Upload to Autodesk's submission form | Built for 0.9.6 to show its form. The one to submit is built from the commit that passes acceptance |
| 4 | GitHub v1.0.0 release asset: `Push_To_GitHub-1.0.0.zip` | The release workflow, from the tag | GitHub users and the Community Store | Does not exist |
| 5 | Autodesk's installer | Autodesk, from package 3 | Marketplace customers | Does not exist. Nothing is known about it until Autodesk sends it |

Generated archives are not committed (`dist/` is ignored).

## The submission package

```
Push_To_GitHub-<version>-marketplace-staging.zip
├── Push_To_GitHub/                  the add-in, exactly as in the release ZIP
│   ├── Push_To_GitHub.manifest
│   ├── Push_To_GitHub.py
│   ├── … the other modules, AddInIcon.svg, LICENSE
│   └── resources/                   the button's icons
└── Push_To_GitHub-QuickStart.txt    the help file (docs/marketplace/QUICK_START.md)
```

Build and check it from the repository folder:

```
python scripts/package.py stage-marketplace --out dist/candidate-<version> --expect-version <version>
```

It is built from the committed files of one commit, like the release ZIP,
and building it twice gives the same file. The tool refuses an archive with
anything else beside the add-in folder, an empty help file, or an add-in
folder that would not pass as a release package. The integration suite
(`T_PACKAGE`) checks that the add-in files in both archives are identical.

**The GitHub and Marketplace distributions share the same application
files.** Nothing in the add-in is specific to a channel.

## Does the add-in work from a bundle folder?

By its code, yes; it has not been tried in Fusion from that location.

- It finds its modules and its icons relative to its own file. The tests load
  it under a package name that is not its folder's name, to prove that no
  code depends on the name.
- It writes nothing into its own folder. Settings, the log and stored tokens
  are elsewhere (below).
- Fusion's loader for the `ApplicationPlugins` folder is Autodesk's; whether
  it starts the add-in the same way as from the `AddIns` folder is checked
  with Autodesk's package (criterion Z1).

## Installing, upgrading and uninstalling

What belongs to the user is never inside the add-in's folder:

| Kept where | What |
|---|---|
| `.fusion_git_repos.json` in the home folder | Saved repositories and settings |
| `.PushToGitHub_AddIn_Data/` in the home folder | The log |
| Windows Credential Manager, entries `FusionToGitHub::<repository name>` | Stored tokens, if used |
| The folders the user chose (by default `FusionGitRepos/` in the home folder) | The local repository folders |
| GitHub | Every backup |

So replacing or removing the add-in's folder, by hand or by an installer,
keeps all of it, and an uninstall removes no repository and nothing on
GitHub. [`docs/INSTALL.md`](../INSTALL.md#uninstall) lists what a user may
want to delete afterwards.

| Path | Expected | Checked |
|---|---|---|
| 0.4.0 → 1.0.0, by release ZIP | Settings are migrated; a copy of the old file is kept | Automated; live criteria K1, A1 to A5, P4 (not run) |
| A hand-installed candidate (0.9.x) → 1.0.0, by release ZIP | Files replaced; settings kept | Done informally at each retest; K1 (not run) |
| Hand-installed copy → Autodesk's package | Remove the hand-installed copy first; settings and tokens kept | Criterion Z3 (not run) |
| Autodesk's package → a later Autodesk package | Autodesk's installer; settings kept, since they are outside the folder | Not testable before a second submission |
| Autodesk's package → uninstall | The add-in is gone; user data stays | Criterion Z4 (not run) |

**Not claimed:** nothing here has been tested with Autodesk's installer,
because it does not exist yet.

## Two copies installed

Installing from the Marketplace while a hand-installed or Community Store
copy is still in the `AddIns` folder gives Fusion two copies in two places.

- **What protects the user:** since 0.6.0 the second copy to start finds the
  first one's command, adds no second button, and shows a warning that names
  both folders. Automated tests cover it; live criterion K6 has not been
  run, and Z2 repeats it with Autodesk's package.
- **What it relies on:** both copies running in the same Fusion session, and
  the command's identifier, which is frozen.
- **Which copy wins** depends on the order in which Fusion starts them,
  which is not documented. The user could be running the older copy.
- **A wording gap:** the warning says to remove one copy in *Utilities >
  Add-Ins > Scripts and Add-Ins*. A Marketplace copy is removed by Autodesk's
  uninstaller. Until the installer has been seen, the text was left alone;
  it is a small change for the version that is submitted, if the maintainer
  wants it.
- **Advice for the listing and the install guide:** install from one channel
  only, and remove the other copy first. The [listing](LISTING.md#known-limitations)
  says so. `docs/INSTALL.md` gets a Marketplace section once the installer's
  behavior is known; describing it now would be guessing.

## Prerequisites and first run

| Needed | Supplied by | If it is missing |
|---|---|---|
| Git | The user installs it from git-scm.com | When the dialog first opens with no saved repository, the add-in says that Git was not found and gives the download link, before anything else. **Check My Setup…** reports it too. Covered by automated tests; live criterion U15, where an account without Git is available |
| Git Credential Manager | Installed with Git for Windows by default | **Check My Setup…** says which sign-in helper Git has and what to do |
| A GitHub account and a repository | The user creates them | The first-backup steps in the dialog and the quick start say how |
| Network access to github.com | The user | The backup fails with a message that says nothing was sent, and the troubleshooting guide's entry |

The add-in installs nothing, changes no system-wide Git setting, and bundles
no executable or third-party code. The Marketplace listing states the
prerequisites before anything else, because a customer who expects a
self-contained app would otherwise meet "Git was not found" first.

**No change to the add-in was needed for a packaging requirement.** The one
tool change is the `stage-marketplace` command.
