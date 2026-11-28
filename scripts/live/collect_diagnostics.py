#!/usr/bin/env python3
"""Snapshot what's needed to investigate a problem found while live testing.

    python scripts/live/collect_diagnostics.py "summary link opened the wrong folder"

Writes a new folder under ``%USERPROFILE%\\FTG-Live-Evidence`` (``~/FTG-Live-Evidence``
on macOS) named after the time and the note, containing:

- ``note.txt``: the note, the time, the OS, the Git version and the installed
  add-in's version (read from its manifest);
- ``PushToGitHub.log``: the add-in's log (the last 2 MB), passed through the
  add-in's own redaction again;
- ``settings.json``: the saved repositories (``~/.fusion_git_repos.json``).
  It holds names, addresses and folder paths, never tokens, which are kept in
  the operating system's credential store.

Nothing is uploaded, and nothing is written into this repository. Read-only
otherwise: it never changes the add-in, its settings or any Git repository,
and it never reads the credential store. Add screenshots to the same folder if
you like (or paste them into the chat).

Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
try:
    from fusion_git_core import redact_secrets  # the add-in's own redaction
except Exception:  # pragma: no cover - the snapshot still works without it
    redact_secrets = None
finally:
    sys.path.pop(0)

HOME = Path.home()
EVIDENCE_ROOT = HOME / "FTG-Live-Evidence"
LOG_FILE = HOME / ".PushToGitHub_AddIn_Data" / "PushToGitHub.log"
SETTINGS_FILE = HOME / ".fusion_git_repos.json"
LOG_LIMIT = 2 * 1024 * 1024
# Anything that still looks like a credential after redaction is masked too.
_LEFTOVER = [
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"(?i)(authorization:\s*\w+\s+)\S+"),
    re.compile(r"(?i)(https?://)[^/\s:@]+:[^/\s@]+@"),
]


def _mask(text: str) -> str:
    if redact_secrets is not None:
        text = redact_secrets(text)
    text = _LEFTOVER[0].sub("***", text)
    text = _LEFTOVER[1].sub(r"\1***", text)
    return _LEFTOVER[2].sub(r"\1***@", text)


def _add_in_manifests() -> List[str]:
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", "")
        roots = [os.path.join(base, "Autodesk", name, "API", "AddIns")
                 for name in ("Autodesk Fusion 360", "Autodesk Fusion")]
    else:
        roots = [str(HOME / "Library" / "Application Support" / "Autodesk" / name / "API" / "AddIns")
                 for name in ("Autodesk Fusion 360", "Autodesk Fusion")]
    found = []
    for root in roots:
        for manifest in sorted(glob.glob(os.path.join(root, "*", "Push_To_GitHub.manifest"))):
            try:
                with open(manifest, encoding="utf-8") as fh:
                    version = json.load(fh).get("version", "?")
            except (OSError, ValueError):
                version = "unreadable"
            found.append(f"{manifest}: version {version}")
    return found or ["(no installed Push_To_GitHub.manifest found)"]


def _git_version() -> str:
    try:
        done = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=10, check=False)
        return done.stdout.strip() or done.stderr.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return f"git not run: {exc}"


def _slug(note: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", note).strip("-")[:40].lower() or "snapshot"


def snapshot(note: str, out_root: Path = EVIDENCE_ROOT, now: Optional[dt.datetime] = None) -> Path:
    now = now or dt.datetime.now()
    folder = out_root / f"{now:%Y%m%d-%H%M%S}-{_slug(note)}"
    folder.mkdir(parents=True, exist_ok=False)
    lines = [
        f"Note: {note}",
        f"Time: {now.isoformat(timespec='seconds')}",
        f"OS: {platform.platform()}",
        f"Git: {_git_version()}",
        "Installed add-in:",
        *(f"  {m}" for m in _add_in_manifests()),
    ]
    if LOG_FILE.is_file():
        with open(LOG_FILE, "rb") as fh:
            size = fh.seek(0, os.SEEK_END)
            fh.seek(max(0, size - LOG_LIMIT))
            text = fh.read().decode("utf-8", errors="replace")
        (folder / "PushToGitHub.log").write_text(_mask(text), encoding="utf-8")
        lines.append(f"Log: copied (last {min(size, LOG_LIMIT)} of {size} bytes, redacted)")
    else:
        lines.append(f"Log: not found at {LOG_FILE}")
    if SETTINGS_FILE.is_file():
        (folder / "settings.json").write_text(_mask(SETTINGS_FILE.read_text(encoding="utf-8", errors="replace")),
                                              encoding="utf-8")
        lines.append("Settings: copied")
    else:
        lines.append(f"Settings: not found at {SETTINGS_FILE}")
    (folder / "note.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return folder


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("note", nargs="*", help="a few words about what happened")
    parser.add_argument("--out", type=Path, default=EVIDENCE_ROOT, help=f"folder to write into (default {EVIDENCE_ROOT})")
    args = parser.parse_args(argv)
    folder = snapshot(" ".join(args.note) or "snapshot", args.out)
    print(f"Saved to {folder}")
    print("Nothing was uploaded. Mention this folder (and any screenshots) when you describe the problem.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
