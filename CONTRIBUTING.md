# Contributing to FusionToGitHub

Bug reports and pull requests are welcome. For a large change, please open an
issue first so we can agree on the approach.

## Development setup

You need Python 3.10+ and Git. No third-party Python packages are required to
run the add-in or its tests (`coverage` is optional, for the coverage gate).

| Check | Command |
|---|---|
| Git regression tests | `python tests/test_runner.py` |
| Unit tests (incl. the dialog against simulated Fusion) | `python -m unittest discover -s tests/unit` |
| Unusual Git config | set `GIT_CONFIG_GLOBAL` to `tests/hostile.gitconfig`, then run both suites |
| Coverage gate | see the Coverage job in `.github/workflows/ci.yml`; thresholds in `scripts/coverage_gate.py` |
| Lint | `pip install ruff==0.16.5`, then `ruff check src/ tests/ scripts/` |
| Docs links | `node .github/scripts/check-docs.mjs` |
| Release consistency | `python scripts/check_release.py` |
| Build the add-in ZIP | `python scripts/package.py build` (writes `dist/`) |
| Build the package for Autodesk's submission form | `python scripts/package.py stage-marketplace` (the same add-in files plus the quick start; not for installing) |

CI runs all of these on every pull request and uploads the built ZIP as a
`Push_To_GitHub-test-build` artifact you can install in Fusion.

### How the code is organised

| Module | Role | Fusion? |
|---|---|---|
| `Push_To_GitHub.py` | Entry point: `run`/`stop`, toolbar button | yes |
| `push_dialog.py` | The dialog: inputs, validation, events | yes |
| `fusion_export.py` | Exports the design; its name and stable id | yes |
| `addin_logging.py` | Log file, redaction, Clear Log | palette only |
| `fusion_bridge.py` | Main-thread side of a background push: progress, questions, summary, links | yes |
| `push_worker.py` | Runs a push (or Check My Setup's connection test) on a background thread | no |
| `push_controller.py` | The push workflow and repository Edit/Remove | no |
| `settings_store.py` | Versioned, atomic settings | no |
| `credentials.py` | Stored tokens (Windows Credential Manager) | no |
| `fusion_git_core.py` | Git: isolated commits, timeouts, credentials, design folders | no |
| `setup_check.py` | Check My Setup: local checks and the connection test | no |
| `error_catalog.py` | Plain-language explanations of errors | no |
| `github_links.py` | Links to a backup on GitHub; copying to the clipboard | no |
| `export_checks.py`, `portable_names.py` | Export file checks; portable file names | no |
| `dialog_helpers.py` | Small pure helpers | no |

Keep Fusion API calls in the first five. A push is planned on Fusion's main
thread (`PushController.plan`) and executed with Git only on a background
thread (`PushController.execute`, run by `push_worker`); keep `execute` and
everything it calls free of Fusion calls. Shipped modules import each other
relatively (`from . import x`); `fusion_git_core.py` imports nothing from the
package, because `push_cli.py` and `diagnostic.py` load it as a plain module.

Every message the user sees goes through `error_catalog` when it can contain
Git's or Python's own text, and no message box may show a traceback (the
dialog tests check this). The icons are generated: edit
`scripts/make_icons.py` and run it, never the PNGs (see `branding/README.md`).

### Testing rules

- Tests that need Fusion use the stand-ins in `tests/fakes/adsk`. They
  simulate Fusion, they don't prove it: anything that depends on how real
  Fusion behaves goes in [`tests/MANUAL_CHECKLIST.md`](tests/MANUAL_CHECKLIST.md).
- Tests never touch your real settings, logs, Credential Manager or global Git
  config. Use temp folders, `MemoryCredentialStore`, and
  `GIT_CONFIG_NOSYSTEM=1` plus an empty `GIT_CONFIG_GLOBAL` (see `GitSandbox`
  in `tests/unit/test_core_identity_history.py`). Never use a real host such
  as github.com in credential tests.
- Every test must assert something; the coverage gate fails tests that
  don't. Coverage minimums are per module and only go up.
- New risks go in [docs/RISK_REGISTER.md](docs/RISK_REGISTER.md); none is
  accepted without the maintainer's explicit agreement.

## Pull requests

- Add or update tests for behaviour you change. The Git pipeline tests run
  against local repositories and never touch GitHub.
- For changes to the Fusion dialog, add tests against the simulated Fusion
  objects, and say in the PR what you checked by hand in real Fusion (see
  [`tests/MANUAL_CHECKLIST.md`](tests/MANUAL_CHECKLIST.md)).
- Update the docs in the same PR. Each procedure lives in exactly one
  document ([docs/README.md](docs/README.md) lists them); link to it rather
  than repeating it. The docs check (`.github/scripts/check-docs.mjs`) also
  fails on destructive Git commands, the old `FusionToGitHub` install folder,
  the product's former name outside a file path (it is *Autodesk Fusion*),
  and hard-coded test counts.
- Screenshots come from real Fusion only, never from mock-ups or the
  simulated Fusion ([docs/SCREENSHOTS.md](docs/SCREENSHOTS.md)).
- Never include tokens, private designs or unredacted logs.
- The add-in must never force-push or rewrite history on GitHub; a test
  (`T_NOFORCE`) enforces this.
- External contributions are credited in the CHANGELOG with the contributor's
  GitHub handle and the PR number.
- AI-assisted contributions are welcome when you have reviewed and tested
  them yourself and can explain them; say so in the PR.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Releasing

The version is set **once**, in `src/Push_To_GitHub.manifest`. Releases are
cut only from commits on `main`, and nothing is published automatically.

1. **Prepare the release in a pull request.**
   - Set `"version"` in `src/Push_To_GitHub.manifest`.
   - Set `VERSION` in `src/fusion_git_core.py` and the **Version** line in
     `README.md` to match.
   - Add `## X.Y.Z — YYYY-MM-DD` at the top of `CHANGELOG.md`, with credits.
   - `python scripts/check_release.py --tag X.Y.Z` must pass.
2. **Merge it** once CI is green.
3. **Tag the merged commit** with the bare version (no `v` prefix), which is
   what Fusion and the Community Store expect:
   ```sh
   git switch main && git pull
   git tag X.Y.Z && git push origin X.Y.Z
   ```
4. **The Release workflow** runs CI on the tag, checks that the tag matches
   the manifest and is on `main`, builds and validates the ZIP, attests it,
   and creates a **draft** release with the ZIP, its `.sha256` file and notes
   from the CHANGELOG. If any step fails, no release is created.
5. **Test the drafted ZIP.** Download it from the draft, install it in Fusion
   on Windows following the README, and work through
   [`tests/MANUAL_CHECKLIST.md`](tests/MANUAL_CHECKLIST.md). Review
   [docs/RISK_REGISTER.md](docs/RISK_REGISTER.md) for the release.
6. **Publish the draft** on GitHub. Check that the asset shows a SHA-256
   digest (`gh release view X.Y.Z --json assets`).

**If something is wrong**, delete the draft, fix it on `main`, and release the
next patch version. Never move or re-push a tag that has been pushed.

**Dry run:** *Actions → Release → Run workflow* on any branch builds and
uploads the ZIP as an artifact without creating a release. To rehearse the
whole flow, push a test tag to a fork.

**Community Store.** The [Fusion Community Store](https://github.com/4FusionLab/CommunityStore)
installs published releases from this repository. What it needs is already in
place:
- a numeric tag equal to the manifest version;
- the ZIP as a release asset, with GitHub's SHA-256 digest;
- the stable add-in ID;
- `community-store.json` at the repository root, naming the icon (and later
  the screenshots; PNG, JPEG or WebP, at most 1 MiB each, no SVG);
- the `fusion360-addin` topic.

Tags with a suffix (`1.0.0-rc.1`) can't be installed through the Store, so
release candidates use a numeric version and are marked *pre-release* if they
are ever published. The Store shows the repository description on its card,
the release notes (up to 16,000 characters), and the README at the tag.

**Autodesk Marketplace.** Publication on the Autodesk Design and Make
Marketplace is the goal of 1.0 (maintainer decision, 2026-12-06). It is a
second channel for the same files: the submission package is built from the
release commit with `python scripts/package.py stage-marketplace`, and
Autodesk builds the installer. Submitting, and approving what Autodesk
builds, are the maintainer's steps. The order of work and what is checked
when are in the
[qualification plan](docs/marketplace/QUALIFICATION_PLAN.md); everything else
is in [`docs/marketplace/`](docs/marketplace/README.md).

**Release candidates for 1.0** (maintainer decision, 2026-11-28):
- 0.9.0 is 1.0.0 release candidate 1.
- Each defect-resolution candidate increments the patch version: 0.9.1 is
  candidate 2, 0.9.2 is candidate 3, 0.9.3 is candidate 4, 0.9.4 is candidate 5, 0.9.5 is candidate 6, 0.9.6 is candidate 7, 0.9.7 is candidate 8, 0.9.8 is candidate 9, and so on.
- Features are frozen: a candidate contains only fixes for defects found in
  verification. Enhancement requests are recorded as *Deferred* in the
  [defect register](tests/DEFECT_REGISTER.md).
- Candidates are tested from the Release workflow's dry-run artifact. They
  aren't tagged or published unless the maintainer decides to.
- 0.4.0 stays the public release, and the intermediate development versions
  (0.6.0 to 0.9.x) are skipped.

### GitHub Actions pinning

Every third-party action is pinned to a full 40-character commit SHA, with
its version in a trailing comment (`uses: actions/checkout@<sha> # v7.0.1`).
Dependabot updates the two together. The only other `uses:` is the release
workflow's call to this repository's own `./.github/workflows/ci.yml`.

`tests/unit/test_workflow_pins.py` fails CI if a workflow uses an unpinned
action or one without its version comment. On 2026-11-28 each pinned SHA was
also checked against GitHub, and is exactly the commit its commented tag
points to:

| Action | Version |
|---|---|
| `actions/checkout` | v7.0.1 |
| `actions/setup-python` | v7.1.0 |
| `actions/setup-node` | v7.1.0 |
| `actions/upload-artifact` | v7.0.2 |
| `actions/download-artifact` | v8.0.2 |
| `actions/attest-build-provenance` | v4.2.2 |

To repeat that check, run this for each `uses:` line:

```sh
gh api repos/<owner>/<repo>/git/ref/tags/<version> --jq '.object.sha + " " + .object.type'
```

For an annotated tag (`type` is `tag`), follow it once with
`gh api repos/<owner>/<repo>/git/tags/<sha> --jq .object.sha`.

The repository is therefore ready for **SHA-pinning enforcement**:
1. Turn it on in *Settings → Actions → General → Actions permissions → Require
   actions to be pinned to a full-length commit SHA*.
2. Run *Actions → Release → Run workflow* once (a dry run) to confirm that the
   local reusable workflow is still accepted.

### Recommended tag ruleset

Add it in *Settings → Rules → Rulesets → New ruleset → New tag ruleset*. The
version tags (0.3 to 0.4.0) are the repository's only tags, so it targets all
of them.

| Setting | Value |
|---|---|
| Name | `Version tags are permanent` |
| Enforcement status | Active |
| Bypass list | Empty, so the rules apply to everyone, including admins and automation |
| Target tags | *Include all tags* (or the pattern `*`) |
| Rules | **Restrict updates** and **Restrict deletions** |

Optionally, add a second tag ruleset, *Only the maintainer creates tags*:
- target `*`;
- rule **Restrict creations**;
- bypass list: *Repository admin*.

It is separate because a bypass applies to every rule in its ruleset, and
the permanence rules must have no bypass.

**Compatibility with release automation.**
- `release.yml` is *started by* a tag push. It only reads the tag:
  `check_release.py` checks it against the manifest and `main`, and
  `gh release create "$TAG" … --draft --verify-tag` requires the tag to exist
  already. Nothing in it creates, moves or deletes a tag, and
  `test_workflow_pins.py` checks that it stays that way.
- Creating a draft and publishing it don't change the tag. Deleting a bad
  draft leaves its tag in place. That matches the rule above: fix it on
  `main` and release the next patch version, never re-tag.
- Immutable releases (already on) additionally lock a published release's
  tag and assets.
- Dependabot and CI don't touch tags.
- If the optional creation rule is on, only a repository admin can push a
  version tag (step 3 above). Workflows can't, as long as only the admin
  role is on that ruleset's bypass list.

**Other one-time repository settings** (maintainer):
- *Immutable releases*: on.
- *Private vulnerability reporting*: currently off; turn it on.
