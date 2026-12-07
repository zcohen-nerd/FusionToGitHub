#!/usr/bin/env python3
"""The consolidated live acceptance matrix and defect register: check, render, summarise.

    python scripts/acceptance.py check     # validate the CSVs; fail if renders are stale
    python scripts/acceptance.py render    # write ACCEPTANCE_MATRIX.md, MANUAL_CHECKLIST.md, DEFECT_REGISTER.md
    python scripts/acceptance.py summary   # counts by status, and open defects

``tests/acceptance/criteria.csv`` is the single record of every live
acceptance criterion: what it checks, how, what should happen, and (filled in
during the campaign) what happened, the evidence, the status and any defect.
It opens in a spreadsheet; edit it there or in a text editor, then render.

``tests/acceptance/steps.csv`` orders the criteria into an efficient session
(each step leaves Fusion in the state the next one needs).

``tests/acceptance/defects.csv`` is the formal defect register for live
testing (``tests/live/DEFECT_WORKFLOW.md``): every problem found, its
reproduction, severity, affected requirements and criteria, fix, regression
test and retest. The renders are generated: never edit them by hand.

Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import io
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path
from typing import Dict, List, Sequence

ROOT = Path(__file__).resolve().parent.parent
CRITERIA = ROOT / "tests" / "acceptance" / "criteria.csv"
STEPS = ROOT / "tests" / "acceptance" / "steps.csv"
MATRIX_MD = ROOT / "tests" / "ACCEPTANCE_MATRIX.md"
CAMPAIGN_MD = ROOT / "tests" / "MANUAL_CHECKLIST.md"
DEFECTS = ROOT / "tests" / "acceptance" / "defects.csv"
DEFECTS_MD = ROOT / "tests" / "DEFECT_REGISTER.md"

DEFECT_FIELDS = ["id", "title", "reported", "stage", "candidate", "environment", "report", "evidence",
                 "steps", "expected", "actual", "severity", "impact", "category", "requirements",
                 "criteria", "status", "cause", "fix", "regression_test", "fixed_in", "retest", "notes"]
DEFECT_ID = re.compile(r"DEF-\d{3}")
STAGES = ("Exploratory", "Acceptance")
# Severity: how bad the problem is for the person using the add-in.
SEVERITIES = OrderedDict([
    ("Critical", "Data loss or corruption, a credential exposed, work on GitHub overwritten, something "
                 "published that the user didn't choose to publish, a false success, or Fusion crashing or hanging."),
    ("Major", "A main workflow fails or gives a wrong or misleading result, with no reasonable workaround."),
    ("Minor", "Something is wrong or unclear but has a workaround, or a message could mislead."),
    ("Cosmetic", "Appearance or wording only; nothing is wrong."),
])
# Release impact: what it means for the candidate.
IMPACTS = OrderedDict([
    ("Blocker", "Stops testing or makes the candidate unusable; fix in a new candidate before going on."),
    ("Fix before 1.0", "Must be fixed, in a new candidate, before 1.0."),
    ("After 1.0", "Recorded; fixed after 1.0 (or accepted with a recorded maintainer decision)."),
    ("None", "No release impact (not a defect, duplicate, or documentation outside the package)."),
])
CATEGORIES = ("Defect", "Usability", "Documentation", "Enhancement", "Not a defect")
DEFECT_STATUSES = OrderedDict([
    ("New", "Reported; not yet reproduced or analysed."),
    ("Confirmed", "Reproduced or understood; reproduction steps recorded."),
    ("Fixed", "Fixed on main with a regression test, in the candidate named in fixed_in."),
    ("Verified", "The fix was retested in real Fusion on that candidate."),
    ("Deferred", "Not fixed in 1.0, with the reason (enhancements always: feature freeze)."),
    ("Closed", "Not a defect, duplicate, or can't be reproduced; the reason is in notes."),
])
OPEN_DEFECT_STATUSES = ("New", "Confirmed", "Fixed")

FIELDS = ["id", "workflow", "requirement", "mandatory", "step", "prerequisites", "procedure", "expected",
          "actual", "evidence", "status", "defect"]
STATUSES = ("Not Run", "Pass", "Fail", "Blocked")
MANDATORY = ("yes", "if available")
WORKFLOWS = OrderedDict([
    ("01", "Clean installation and startup"),
    ("02", "Upgrade from the latest public release (0.4.0)"),
    ("03", "Same-process update, rollback and Run on Startup"),
    ("04", "First-time setup and Git authentication"),
    ("05", "Repository and profile management"),
    ("06", "Continuous revision history and snapshot modes"),
    ("07", "CAD export formats"),
    ("08", "Linked-component recovery"),
    ("09", "STL units and per-body exports"),
    ("10", "Background execution, cancellation and responsiveness"),
    ("11", "Data integrity and failure recovery"),
    ("12", "Credential security and privacy"),
    ("13", "Restoring an earlier design version"),
    ("14", "Duplicate installation and add-in lifecycle"),
    ("15", "User interface and branding"),
    ("16", "Network interruption"),
    ("17", "Community Store compatibility"),
    ("18", "macOS"),
    ("19", "Usability with people new to Git"),
    ("20", "Final release packaging and documentation accuracy"),
    ("21", "Autodesk Marketplace package (after Autodesk's review)"),
])


def read_csv(path: Path) -> List[Dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def problems(criteria: Sequence[Dict[str, str]], steps: Sequence[Dict[str, str]]) -> List[str]:
    found: List[str] = []
    step_ids = [s["step"] for s in steps]
    if len(set(step_ids)) != len(step_ids):
        found.append("steps.csv: duplicate step numbers")
    seen = set()
    for row in criteria:
        cid = row.get("id", "")
        where = f"criteria.csv {cid or '(no id)'}"
        if set(row) != set(FIELDS):
            found.append(f"{where}: columns must be exactly {FIELDS}")
            continue
        if not cid or cid in seen:
            found.append(f"{where}: missing or duplicate id")
        seen.add(cid)
        if row["workflow"] not in WORKFLOWS:
            found.append(f"{where}: unknown workflow {row['workflow']!r}")
        if row["mandatory"] not in MANDATORY:
            found.append(f"{where}: mandatory must be one of {MANDATORY}")
        if row["status"] not in STATUSES:
            found.append(f"{where}: status must be one of {STATUSES}")
        if row["step"] not in step_ids:
            found.append(f"{where}: unknown step {row['step']!r}")
        for key in ("requirement", "procedure", "expected"):
            if not row[key]:
                found.append(f"{where}: {key} is empty")
        if row["status"] in ("Pass", "Fail") and not row["evidence"]:
            found.append(f"{where}: a {row['status']} result needs evidence")
        if row["status"] == "Fail" and not row["defect"]:
            found.append(f"{where}: a failure needs a defect id")
    covered = {row["workflow"] for row in criteria}
    for code, name in WORKFLOWS.items():
        if code not in covered:
            found.append(f"workflow {code} ({name}) has no criteria")
    return found


def _ids(text: str) -> List[str]:
    """IDs listed in a cell, separated by commas, semicolons or spaces."""
    return [part for part in re.split(r"[,;\s]+", text or "") if part]


def defect_problems(defects: Sequence[Dict[str, str]], criteria: Sequence[Dict[str, str]]) -> List[str]:
    """Rules for the defect register, and for the criteria's references to it."""
    found: List[str] = []
    criteria_ids = {row["id"] for row in criteria}
    seen = set()
    for row in defects:
        did = row.get("id", "")
        where = f"defects.csv {did or '(no id)'}"
        if set(row) != set(DEFECT_FIELDS):
            found.append(f"{where}: columns must be exactly {DEFECT_FIELDS}")
            continue
        if not DEFECT_ID.fullmatch(did) or did in seen:
            found.append(f"{where}: id must be a new DEF-nnn")
        seen.add(did)
        for key in ("title", "reported", "report", "candidate"):
            if not row[key]:
                found.append(f"{where}: {key} is empty")
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["reported"]):
                raise ValueError(row["reported"])
            datetime.date.fromisoformat(row["reported"])  # also rejects 2026-13-45
        except ValueError:
            found.append(f"{where}: reported must be a date (YYYY-MM-DD)")
        for key, allowed in (("stage", STAGES), ("severity", SEVERITIES), ("impact", IMPACTS),
                             ("category", CATEGORIES), ("status", DEFECT_STATUSES)):
            if row[key] not in allowed:
                found.append(f"{where}: {key} must be one of {tuple(allowed)}")
        for cid in _ids(row["criteria"]):
            if cid not in criteria_ids:
                found.append(f"{where}: unknown criterion {cid}")
        status = row["status"]
        if status in ("Confirmed", "Fixed", "Verified") and not row["steps"]:
            found.append(f"{where}: a {status} defect needs reproduction steps")
        if status in ("Fixed", "Verified"):
            for key in ("fix", "regression_test", "fixed_in"):
                if not row[key]:
                    found.append(f"{where}: a {status} defect needs {key}")
            if row["category"] == "Enhancement":
                found.append(f"{where}: enhancements are Deferred during the feature freeze")
        if status == "Verified" and not row["retest"]:
            found.append(f"{where}: a Verified defect needs the retest result")
        if status in ("Deferred", "Closed") and not row["notes"]:
            found.append(f"{where}: a {status} defect needs the reason in notes")
    for row in criteria:
        for ref in _ids(row.get("defect", "")):
            if ref not in seen:
                found.append(f"criteria.csv {row['id']}: defect {ref} is not in defects.csv")
    return found


def _slug(heading: str) -> str:
    """GitHub's anchor for a heading."""
    keep = "".join(c for c in heading.lower() if c.isalnum() or c in " -_")
    return keep.replace(" ", "-")


def _cell(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", "<br>")


def render_matrix(criteria: Sequence[Dict[str, str]]) -> str:
    out = io.StringIO()
    counts = Counter(row["status"] for row in criteria)
    mandatory = [r for r in criteria if r["mandatory"] == "yes"]
    out.write("# Consolidated acceptance matrix\n\n")
    out.write("<!-- Generated by scripts/acceptance.py from tests/acceptance/criteria.csv. Don't edit. -->\n\n")
    out.write("Every live acceptance criterion for 1.0, organised by user workflow. The record is\n")
    out.write("[`acceptance/criteria.csv`](acceptance/criteria.csv) (open it in a spreadsheet); the\n")
    out.write("order to run them in is [`MANUAL_CHECKLIST.md`](MANUAL_CHECKLIST.md). A criterion is\n")
    out.write("only *Pass* when it was seen in real Fusion (or on GitHub) and the evidence is recorded:\n")
    out.write("simulated tests never count.\n\n")
    out.write(f"**Status:** {len(criteria)} criteria ({len(mandatory)} mandatory) — ")
    out.write(", ".join(f"{s}: {counts.get(s, 0)}" for s in STATUSES) + ".\n\n")
    out.write("| Workflow | Criteria | Mandatory | Pass | Fail | Blocked | Not Run |\n|---|---|---|---|---|---|---|\n")
    for code, name in WORKFLOWS.items():
        rows = [r for r in criteria if r["workflow"] == code]
        c = Counter(r["status"] for r in rows)
        out.write(f"| [{code}. {name}](#{_slug(code + '. ' + name)}) | {len(rows)} | {sum(r['mandatory'] == 'yes' for r in rows)} | "
                  f"{c.get('Pass', 0)} | {c.get('Fail', 0)} | {c.get('Blocked', 0)} | {c.get('Not Run', 0)} |\n")
    for code, name in WORKFLOWS.items():
        out.write(f"\n<a id=\"{code}\"></a>\n\n## {code}. {name}\n\n")
        for row in (r for r in criteria if r["workflow"] == code):
            flag = "" if row["mandatory"] == "yes" else " *(if available)*"
            out.write(f"### {row['id']}{flag} — {row['status']}\n\n")
            out.write(f"- **Requirement / risk:** {row['requirement']}\n")
            out.write(f"- **Prerequisites:** {row['prerequisites'] or '—'} (run in campaign step {row['step']})\n")
            out.write(f"- **Procedure:** {row['procedure']}\n")
            out.write(f"- **Expected:** {row['expected']}\n")
            out.write(f"- **Actual:** {row['actual'] or '—'}\n")
            out.write(f"- **Evidence:** {row['evidence'] or '—'}\n")
            out.write(f"- **Defect:** {row['defect'] or '—'}\n\n")
    return out.getvalue()


def render_campaign(criteria: Sequence[Dict[str, str]], steps: Sequence[Dict[str, str]]) -> str:
    out = io.StringIO()
    out.write("# Live verification campaign (manual Fusion checklist)\n\n")
    out.write("<!-- Generated by scripts/acceptance.py from tests/acceptance/. Don't edit. -->\n\n")
    out.write("Run this in **real Fusion on Windows** before releasing (CONTRIBUTING → Releasing). The\n")
    out.write("automated tests run the dialog against *simulated* Fusion objects (`tests/fakes/adsk`);\n")
    out.write("this list covers what only real Fusion, GitHub and people can show.\n\n")
    out.write("**A release is not published until every mandatory criterion passes**, or its failure is\n")
    out.write("recorded with a maintainer decision. Criteria marked *(if available)* need something you may\n")
    out.write("not have (the Community Store, a Mac, a second computer). macOS is Experimental.\n\n")
    out.write("The steps form one campaign, in this order: each leaves Fusion in the state the next one\n")
    out.write("needs. It starts from the previous public release (0.4.0), so the upgrade, migration and\n")
    out.write("same-session update checks happen naturally. Expect about three hours for steps 0–16;\n")
    out.write("usability sessions (step 18) are separate.\n\n")
    out.write("**Record results** in [`acceptance/criteria.csv`](acceptance/criteria.csv): *actual*,\n")
    out.write("*evidence* (screenshot or log file name, commit link), *status* (Pass, Fail, Blocked,\n")
    out.write("Not Run) and *defect* (a `DEF-nnn` from the [defect register](DEFECT_REGISTER.md) for\n")
    out.write("every failure). Then run `python scripts/acceptance.py render`. The\n")
    out.write("[matrix](ACCEPTANCE_MATRIX.md) shows the same criteria by workflow, with the totals.\n\n")
    out.write("Live testing has two stages ([defect workflow](live/DEFECT_WORKFLOW.md)): exploratory\n")
    out.write("testing first, with defects fixed in new candidates, then this checklist run formally\n")
    out.write("against the corrected candidate. Only the formal run records Pass or Fail here.\n\n")
    out.write("| Item | Value |\n|---|---|\n| Add-in version (candidate ZIP name and SHA-256) | |\n")
    out.write("| Previous version installed for the upgrade test | |\n| Fusion build (Help → About) | |\n")
    out.write("| Windows version | |\n| Date, tester | |\n")
    for step in steps:
        out.write(f"\n## {step['step']}. {step['title']}\n\n")
        if step.get("setup"):
            out.write(step["setup"].replace("\\n", "\n") + "\n\n")
        for row in (r for r in criteria if r["step"] == step["step"]):
            flag = "" if row["mandatory"] == "yes" else " *(if available)*"
            out.write(f"- [ ] **{row['id']}**{flag} {row['procedure']} **Expected:** {row['expected']}\n")
    return out.getvalue()


def render_defects(defects: Sequence[Dict[str, str]]) -> str:
    out = io.StringIO()
    out.write("# Live-testing defect register\n\n")
    out.write("<!-- Generated by scripts/acceptance.py from tests/acceptance/defects.csv. Don't edit. -->\n\n")
    out.write("Every problem found while testing a release candidate in real Fusion, kept by the\n")
    out.write("maintainer's assistant from the tester's reports ([how it works](live/DEFECT_WORKFLOW.md)).\n")
    out.write("The record is [`acceptance/defects.csv`](acceptance/defects.csv).\n\n")
    open_rows = [r for r in defects if r["status"] in OPEN_DEFECT_STATUSES]
    blockers = [r for r in open_rows if r["impact"] in ("Blocker", "Fix before 1.0")]
    out.write(f"**{len(defects)} recorded, {len(open_rows)} open, {len(blockers)} open that block a "
              "candidate or 1.0.**\n\n")
    if defects:
        out.write("| ID | Title | Severity | Impact | Status | Criteria | Fixed in |\n|---|---|---|---|---|---|---|\n")
        for r in defects:
            out.write(f"| [{r['id']}](#{_slug(r['id'] + ' ' + r['title'])}) | {_cell(r['title'])} | {r['severity']} | "
                      f"{r['impact']} | {r['status']} | {_cell(r['criteria']) or '—'} | {_cell(r['fixed_in']) or '—'} |\n")
    else:
        out.write("No defects recorded yet.\n")
    for r in defects:
        out.write(f"\n## {r['id']} {r['title']}\n\n")
        for label, key in (("Reported", "reported"), ("Stage", "stage"), ("Candidate", "candidate"),
                           ("Environment", "environment"), ("What the tester saw", "report"),
                           ("Evidence", "evidence"), ("Steps to reproduce", "steps"), ("Expected", "expected"),
                           ("Actual", "actual"), ("Severity", "severity"), ("Release impact", "impact"),
                           ("Category", "category"), ("Requirements", "requirements"), ("Criteria", "criteria"),
                           ("Status", "status"), ("Cause", "cause"), ("Fix", "fix"),
                           ("Regression test", "regression_test"), ("Fixed in", "fixed_in"),
                           ("Retest", "retest"), ("Notes", "notes")):
            out.write(f"- **{label}:** {_cell(r[key]) or '—'}\n")
    out.write("\n## Classification\n\n**Severity** (how bad it is for the user)\n\n")
    for name, meaning in SEVERITIES.items():
        out.write(f"- **{name}:** {meaning}\n")
    out.write("\n**Release impact** (what it means for the candidate)\n\n")
    for name, meaning in IMPACTS.items():
        out.write(f"- **{name}:** {meaning}\n")
    out.write("\n**Status**\n\n")
    for name, meaning in DEFECT_STATUSES.items():
        out.write(f"- **{name}:** {meaning}\n")
    return out.getvalue()


def main(argv: Sequence[str] = ()) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("check", "render", "summary"))
    args = parser.parse_args(list(argv))
    criteria, steps, defects = read_csv(CRITERIA), read_csv(STEPS), read_csv(DEFECTS)
    found = problems(criteria, steps) + defect_problems(defects, criteria)
    if args.command == "summary":
        counts = Counter(row["status"] for row in criteria)
        print(f"{len(criteria)} criteria: " + ", ".join(f"{s} {counts.get(s, 0)}" for s in STATUSES))
        mandatory_open = [r["id"] for r in criteria if r["mandatory"] == "yes" and r["status"] != "Pass"]
        print(f"Mandatory not yet passed: {len(mandatory_open)}")
        open_rows = [r for r in defects if r["status"] in OPEN_DEFECT_STATUSES]
        print(f"{len(defects)} defects, {len(open_rows)} open: "
              + (", ".join(f"{r['id']} ({r['severity']}, {r['impact']}, {r['status']})" for r in open_rows)
                 or "none"))
        return 0
    if found:
        print("\n".join(found))
        return 1
    renders = {MATRIX_MD: render_matrix(criteria), CAMPAIGN_MD: render_campaign(criteria, steps),
               DEFECTS_MD: render_defects(defects)}
    if args.command == "render":
        for path, text in renders.items():
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT)}")
        return 0
    stale = [p for p, text in renders.items()
             if not p.exists() or p.read_text(encoding="utf-8").replace("\r\n", "\n") != text]
    if stale:
        print("Out of date (run python scripts/acceptance.py render): "
              + ", ".join(str(p.relative_to(ROOT)) for p in stale))
        return 1
    print(f"Acceptance matrix OK: {len(criteria)} criteria in {len(steps)} steps.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
