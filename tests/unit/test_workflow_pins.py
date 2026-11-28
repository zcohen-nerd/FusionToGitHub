"""Every GitHub Action is pinned to a full commit SHA (ready for GitHub's SHA-pinning enforcement)."""

import glob
import os
import re
import unittest

import _paths  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*(\S+)(.*)$")
PINNED = re.compile(r"\A[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}\Z")
VERSION_COMMENT = re.compile(r"\s+#\s*v\d+(?:\.\d+){0,2}\s*$")


class WorkflowPinTests(unittest.TestCase):
    def test_every_action_is_pinned_to_a_commit_sha_with_its_version(self):
        workflows = os.path.join(ROOT, ".github", "workflows")
        files = sorted(glob.glob(os.path.join(workflows, "*.yml")) + glob.glob(os.path.join(workflows, "*.yaml")))
        self.assertTrue(files)
        seen = 0
        for path in files:
            with open(path, encoding="utf-8") as fh:
                for number, line in enumerate(fh, 1):
                    match = USES.match(line)
                    if not match:
                        continue
                    seen += 1
                    ref, rest = match.groups()
                    where = f"{os.path.basename(path)}:{number}: {line.strip()}"
                    if ref.startswith("./"):
                        continue  # a workflow in this repository
                    self.assertRegex(ref, PINNED, where)
                    self.assertRegex(rest, VERSION_COMMENT, where + " (needs '# vX.Y.Z' for Dependabot)")
        self.assertGreater(seen, 0)

    def test_the_release_workflow_never_creates_moves_or_deletes_tags(self):
        # The recommended tag ruleset (CONTRIBUTING → Releasing) blocks updating and deleting
        # version tags; the workflow only reads the tag it was started for.
        with open(os.path.join(ROOT, ".github", "workflows", "release.yml"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("--verify-tag", text)
        self.assertIn("--draft", text)
        for forbidden in ("git tag", "git push", "refs/tags", "--target", "gh api"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
