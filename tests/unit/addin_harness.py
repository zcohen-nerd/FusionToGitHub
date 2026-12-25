"""Shared set-up for tests that drive the add-in through the simulated Fusion API.

Everything is isolated: settings, logs and repositories live in a temporary
folder; Git's system and global configuration are replaced by empty files
(see GitSandbox); tokens go to an in-memory store. Nothing here can touch the
developer's real settings, logs, credential vault or Git configuration.

Pushes run on a background thread (push_worker); ``push()`` presses OK and
then delivers the worker's messages on this thread, as Fusion's message loop
would, until the push has finished and its summary was shown. Every test
ends with no push running, no worker thread left, and no Fusion UI call made
from another thread.
"""

import json
import os
import threading
from unittest import mock

import _paths  # noqa: F401
import adsk
import adsk.core
import adsk.fusion
from test_core_identity_history import GitSandbox

import addin_logging
import fusion_bridge
import Push_To_GitHub as addin
import push_worker
from credentials import MemoryCredentialStore
from settings_store import SettingsStore

DialogResults = adsk.core.DialogResults
PUSH_TIMEOUT = 60


def worker_threads():
    return [t for t in threading.enumerate() if t.name.startswith("PushToGitHub-") and t.is_alive()]


class AddinTestCase(GitSandbox):
    def setUp(self):
        super().setUp()
        self.app = adsk.core.Application.reset()
        self.ui = self.app.userInterface
        self.settings_path = os.path.join(self.base, "settings.json")
        self.repos_dir = os.path.join(self.base, "FusionGitRepos")
        self.creds = MemoryCredentialStore()
        for target, value in [
            ("app", self.app),
            ("ui", self.ui),
            ("CONFIG_PATH", self.settings_path),
            ("REPO_BASE_DIR", self.repos_dir),
            ("credential_store", self.creds),
            ("is_initialized", False),
            ("push_cmd_def", None),
            ("git_push_control", None),
            ("logger", None),
            ("bridge", None),
            ("owns_command", False),
            ("dialog_carry", {}),
        ]:
            patcher = mock.patch.object(addin, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        log_patch = mock.patch.object(addin_logging, "LOG_DIR", os.path.join(self.base, "logs"))
        log_patch.start()
        self.addCleanup(log_patch.stop)
        self.addCleanup(addin_logging.shutdown_logger)
        self.addCleanup(addin.handlers.clear)
        self.addCleanup(addin.dialog_handlers.clear)
        browser = mock.patch("webbrowser.open")
        self.opened_urls = browser.start()
        self.addCleanup(browser.stop)
        # Never the real clipboard; tests read self.copied instead.
        self.copied = []
        clipboard = mock.patch("github_links.copy_to_clipboard",
                               side_effect=lambda text: self.copied.append(text) or True)
        clipboard.start()
        self.addCleanup(clipboard.stop)
        # "Open it on GitHub?" after a successful push: Cancel (close) unless
        # a test scripts an answer.
        self.ui.auto_answers.append((fusion_bridge.LINK_QUESTION, DialogResults.DialogCancel))
        warned = mock.patch.object(addin, "_duplicate_warned", False)
        warned.start()
        self.addCleanup(warned.stop)
        self.addCleanup(self._check_background_work_ended)
        self.addCleanup(self._check_no_traceback_was_shown)
        self.addCleanup(self._check_prompts_had_the_screen)
        # Registered last, so it runs first: every question must have been
        # expected (scripted) and every scripted answer used.
        self.addCleanup(self._check_questions_were_scripted)

    def _check_background_work_ended(self):
        running = push_worker.is_busy()
        if addin.bridge is not None:
            addin.bridge.close(timeout=10)
        push_worker.shutdown_active(10)
        leftover = worker_threads()
        violations = self.app.thread_violations
        if running or leftover or violations:
            self.fail(f"push still running: {running}; worker threads left: {leftover}; "
                      f"Fusion UI used off the main thread: {violations}")

    def _check_no_traceback_was_shown(self):
        shown = [text for text in self.ui.texts() if "Traceback (most recent call last)" in text]
        if shown:
            self.fail("A Python traceback reached a message box (audit UX-04): " + shown[0][:500])

    def _check_prompts_had_the_screen(self):
        """No message, question or input box opened with a progress window in its way (DEF-002)."""
        overlaps = list(self.ui.prompt_overlaps)
        if overlaps:
            self.fail(f"{len(overlaps)} prompt(s) opened with a progress window in the way; the first: {overlaps[0]}")

    def _check_questions_were_scripted(self):
        unscripted = list(self.ui.unscripted)
        unused = list(self.ui.answers)
        if unscripted or unused:
            self.fail(
                "Questions without a scripted answer: "
                + repr([q.splitlines()[0][:80] for q in unscripted])
                + f"; scripted answers never used: {unused}"
            )

    # -- helpers ---------------------------------------------------------------

    def seed(self, repositories, meta=None):
        store = SettingsStore(self.settings_path)
        store.load()
        for name, profile in repositories.items():
            store.add(name, profile)
        store.meta.update(meta or {})
        store.save()

    def settings(self):
        with open(self.settings_path, encoding="utf-8") as fh:
            return json.load(fh)

    def profile(self, name):
        return self.settings()["repositories"].get(name)

    def open_dialog(self):
        if not addin.is_initialized:
            addin.run(None)
        self.ui.messages.clear()
        self.ui.questions.clear()
        return self.ui.open_command(addin.CMD_ID)

    def answer(self, *results):
        self.ui.answers.extend(results)

    def describe(self, command, message="Test backup"):
        """Type into "What changed?" (required before OK is enabled), unless something is there."""
        field = command.commandInputs.itemById("commitMsgPush")
        if message and not field.value.strip():
            adsk.core.change_input(command, "commitMsgPush", value=message)

    def press_ok(self, command, message="Test backup"):
        """Describe the change (unless already done), then click OK."""
        self.describe(command, message)
        return adsk.core.press_ok(command)

    def push(self, command, timeout=PUSH_TIMEOUT, message="Test backup"):
        """Press OK, then run Fusion's "message loop" until the background push has finished."""
        args = self.press_ok(command, message)
        self.wait_for_push(timeout)
        return args

    def wait_for_push(self, timeout=PUSH_TIMEOUT):
        bridge = addin.bridge
        if bridge is None:
            return
        self.app.process_events(timeout=timeout, until=lambda: not bridge.busy)

    def design(self, name="Bracket", file_id="urn:adsk:bracket"):
        self.app.activeProduct = adsk.fusion.Design(name, file_id)
        return self.app.activeProduct

    def last_message(self):
        return self.ui.texts()[-1] if self.ui.messages else ""

    def remote_files(self, ref):
        proc = __import__("fusion_git_core").git_run(self.origin, "ls-tree", "-r", "--name-only", ref, check=False)
        return sorted(proc.stdout.splitlines())

    def remote_branches(self):
        proc = __import__("fusion_git_core").git_run(self.origin, "branch", "--format", "%(refname:short)")
        return proc.stdout.split()

    GITHUB_ADDRESS = "https://github.com/acme/designs.git"

    def pretend_the_folder_is_on_github(self):
        """For tests of what is *shown* for a GitHub address (links, the repository's name).

        A test can't push to github.com, and a backup is refused when the
        saved address isn't where the folder's Git settings send it (audit
        IA-02; tested in test_audit_corrections.py). These tests alone switch
        that check off and save a GitHub address for the sandbox folder.
        Returns the address to seed the profile with.
        """
        patcher = mock.patch("fusion_git_core.destination_problem", return_value="")
        patcher.start()
        self.addCleanup(patcher.stop)
        return self.GITHUB_ADDRESS

    def set_address(self, name, url):
        """Change the address saved for a repository (the settings file, as Edit Repository… writes it)."""
        store = SettingsStore(self.settings_path)
        store.load()
        store.update(name, {"url": url})
        store.save()

    def work_profile(self, **extra):
        profile = {
            "path": self.work,
            # The address the folder was cloned from, as after a real setup.
            "url": self.address,
            "exportFormats": ["step"],
            "gitIdentity": {"name": "Ada Lovelace", "email": "ada@example.invalid"},
        }
        profile.update(extra)
        return profile
