# Live campaign fixtures

Helpers that reduce manual work in the live verification campaign
([`../MANUAL_CHECKLIST.md`](../MANUAL_CHECKLIST.md)). Neither has been run in
Fusion or against GitHub yet; check what they did the first time.

**State (2026-11-28):** `make_test_repos.py create` has been run. The private
repositories `ftg-live-20261128-a` and `-b` (empty) and `-protected` (README,
`main` protected with admins included) exist. `FTG_TestDesigns` hasn't been run
yet. Deleting the repositories needs the `delete_repo` scope
(`gh auth refresh -s delete_repo`).

| Helper | What it does |
|---|---|
| [`FTG_TestDesigns/`](FTG_TestDesigns/FTG_TestDesigns.py) | A Fusion script (UTILITIES → ADD-INS → Scripts → + → this folder → Run) that creates the test designs: an inch-unit design with a 10 mm cube (J3), a multi-body design with a hidden body and a component whose body has the same name as a root body (J4, J5), and a plain block to insert as a linked component (J1, J2). It never saves or changes existing documents; save the new ones into a test project yourself. |
| [`../../scripts/live/make_test_repos.py`](../../scripts/live/make_test_repos.py) | Creates disposable **private** repositories `ftg-live-<date>-a`, `-b`, and `-protected` (main protected, for U16) with the GitHub CLI, lists them, and deletes them after a typed confirmation. It never touches any other repository. |
| [`../../scripts/live/collect_diagnostics.py`](../../scripts/live/collect_diagnostics.py) | Snapshots the add-in's log (redacted again), saved repositories (no tokens) and versions into `%USERPROFILE%\FTG-Live-Evidence\` when something goes wrong. Uploads nothing. |
| [`RETEST_0_9_6.md`](RETEST_0_9_6.md) | **The next thing to run.** The focused retest of candidate 0.9.6 (about 20 minutes): DEF-005, and that every question and summary appears once. Records no Pass or Fail. |
| [`RETEST_0_9_5.md`](RETEST_0_9_5.md) | The focused retest of candidate 0.9.5, run by the maintainer on 2026-12-06: DEF-002 to DEF-004 were recorded as verified. Kept as it was used. |
| [`EXPLORATORY_CHECKLIST.md`](EXPLORATORY_CHECKLIST.md) | The exploratory session, run with 0.9.4 on 2026-12-06. Its steps 6, 8 and 9 (network loss, where a backup may go, offline design, STL size) weren't done then. Records no Pass or Fail. |
| [`DEFECT_WORKFLOW.md`](DEFECT_WORKFLOW.md) | How to report problems while testing: describe them in your own words. The assistant keeps the [defect register](../DEFECT_REGISTER.md). |

Use a test GitHub account if you can, and a fine-grained token limited to the
`ftg-live-…` repositories for step 10.
