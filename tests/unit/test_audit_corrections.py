"""Regressions for the independent v1.0 audit (0.9.3): IA-02, IA-03 and IA-04, with real Git.

Every repository here is a temporary local one ("GitHub" is a bare folder),
Git's system and global configuration are replaced (see GitSandbox), and the
only token is synthetic, on a host that doesn't exist. Nothing is sent
anywhere outside the temporary folder.

IA-02  A backup goes to one repository: the one saved for it. Any other or
       additional address in the folder's Git settings is refused before
       anything is sent, whatever the sign-in method.
IA-03  A backup never publishes tags, whatever push.followTags says.
IA-04  After a push that didn't end cleanly, the message says what is on
       GitHub: the backup arrived, it didn't, only the empty repository's
       first commit did, or it couldn't be confirmed.
"""

import os
import subprocess
import threading
import time
import unittest
from unittest import mock

import _paths  # noqa: F401
from test_core_identity_history import GitSandbox, _UI

import error_catalog
import fusion_bridge
import fusion_git_core as core
from credentials import MemoryCredentialStore
from push_controller import PushController, PushRefused, PushRequest
from settings_store import SettingsStore

FAKE_TOKEN = "ghp_" + "z" * 36
DROPPED = ("error: RPC failed; HTTP 504 curl 22 The requested URL returned error: 504\n"
           "send-pack: unexpected disconnect while reading sideband packet\n"
           "fatal: the remote end hung up unexpectedly\n")


def refs(repo):
    """Every reference in *repo* with what it points to (branches, tags, anything else)."""
    return core.git_run(repo, "for-each-ref", "--format=%(refname) %(objectname)").stdout.split("\n")[:-1]


def is_push(args):
    return bool(args) and args[0] == "push"


def same_folder(a, b):
    """True for one folder written two ways: the command-line harness resolves
    the path it is given, and a temporary folder can have a short Windows name
    or be reached through a link (macOS)."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return a == b


class Sandbox(GitSandbox):
    def bare(self, name, clone_of=None):
        path = os.path.join(self.base, name)
        if clone_of:
            core.git_run(self.base, "clone", "--bare", clone_of, path)
        else:
            core.git_run(self.base, "init", "--bare", "-b", "main", path)
        return path

    def backup(self, content="A", mode=core.MODE_SINGLE, ui=None, **kwargs):
        ui = ui or _UI()
        kwargs.setdefault("history_file", None)
        result = core.push_export(
            self.work, [(self.export("Bracket.step", content), "designs/Bracket/Bracket.step")], "note", "Bracket",
            ui, mode=mode, identity=self.identity, **kwargs,
        )
        return result, ui

    def local_state(self):
        config = os.path.join(self.work, ".git", "config")
        return (self.digest(config), self.digest(self.global_config), refs(self.work),
                core.git_run(self.work, "status", "--porcelain").stdout)


# ---------------------------------------------------------------------------
# IA-02: where a backup is sent
# ---------------------------------------------------------------------------


class DestinationTests(Sandbox):
    def assert_refused(self, result, ui, *words):
        self.assertIsNone(result)
        text = "\n".join(ui.errors)
        for word in words:
            self.assertIn(word, text)
        self.assertNotIn(FAKE_TOKEN, text)

    def test_one_destination_works_in_both_history_modes(self):
        for mode in (core.MODE_SINGLE, core.MODE_SNAPSHOT):
            result, ui = self.backup(mode, mode=mode, expected_url=self.address)
            self.assertTrue(result and not result.get("cancelled"), ui.errors)
            self.assertEqual(core.git_run(self.origin, "rev-parse", result["branch"]).stdout.strip(), result["commit"])

    def test_a_second_push_address_receives_nothing_not_even_the_first_commit(self):
        # Audit E2: with remote.origin.pushurl = [chosen, other], the backup
        # (and an empty repository's first commit) went to both.
        fork = self.bare("fork.git")
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", self.address)
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", fork)
        before = self.local_state()
        for mode in (core.MODE_SINGLE, core.MODE_SNAPSHOT):
            result, ui = self.backup(mode=mode)
            self.assert_refused(result, ui, "more than one address", "nothing was sent")
            self.assertEqual(refs(fork), [])
            self.assertEqual(refs(self.origin), [])  # refused before anything was sent anywhere
        self.assertEqual(self.local_state(), before)  # and the folder's Git settings weren't touched

    def test_several_fetch_addresses_are_several_push_addresses(self):
        # Audit E10b: remote.origin.url = [chosen, fork, chosen] and no
        # pushurl; Git pushes to every one, and the old check saw only the
        # first and the last.
        result, ui = self.backup("first")  # the repository already has backups
        self.assertTrue(result, ui.errors)
        fork = self.bare("fork.git", clone_of=self.origin)
        fork_before, origin_before = refs(fork), refs(self.origin)
        core.git_run(self.work, "config", "--add", "remote.origin.url", fork)
        core.git_run(self.work, "config", "--add", "remote.origin.url", self.address)
        for mode in (core.MODE_SINGLE, core.MODE_SNAPSHOT):
            result, ui = self.backup("second", mode=mode)
            self.assert_refused(result, ui, "more than one address")
        self.assertEqual(refs(fork), fork_before)
        self.assertEqual(refs(self.origin), origin_before)

    def test_a_push_address_that_differs_from_the_folders_address_is_refused(self):
        fork = self.bare("fork.git")
        core.git_run(self.work, "remote", "set-url", "--push", "origin", fork)
        result, ui = self.backup()
        self.assert_refused(result, ui, "fork.git", "nothing was sent")
        self.assertEqual(refs(fork), [])

    def test_url_rewriting_to_another_repository_is_refused_wherever_it_is_configured(self):
        fork = self.bare("fork.git")
        included = os.path.join(self.base, "included.gitconfig")
        core.git_run(self.base, "config", "--file", included, f"url.{fork}.pushInsteadOf", self.address)
        places = (
            lambda: core.git_run(self.work, "config", f"url.{fork}.pushInsteadOf", self.address),
            lambda: core.git_run(self.work, "config", f"url.{fork}.insteadOf", self.address),
            lambda: core.git_run(self.work, "config", "include.path", included.replace("\\", "/")),
            lambda: core.git_run(self.work, "config", "--global", f"url.{fork}.pushInsteadOf", self.address),
        )
        for place in places:
            saved = [open(p, encoding="utf-8").read() for p in (os.path.join(self.work, ".git", "config"),
                                                                self.global_config)]
            place()
            result, ui = self.backup(expected_url=self.address)
            self.assert_refused(result, ui, "fork.git")
            self.assertEqual(refs(fork), [], "the rewritten address received something")
            self.assertEqual(refs(self.origin), [])
            for path, text in zip((os.path.join(self.work, ".git", "config"), self.global_config), saved):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)

    def test_the_folder_and_the_saved_address_must_be_the_same_repository(self):
        other = self.bare("other.git")
        result, ui = self.backup(expected_url=other)
        self.assert_refused(result, ui, "other.git", "nothing was sent")
        self.assertEqual(refs(self.origin) + refs(other), [])
        result, ui = self.backup(expected_url=self.address)
        self.assertTrue(result, ui.errors)

    def test_the_same_repository_by_another_protocol_is_one_destination_without_a_token(self):
        core.git_run(self.work, "remote", "set-url", "origin", "git@github.com:Acme/Designs.git")
        for saved in ("https://github.com/acme/designs", "ssh://git@github.com/acme/designs.git", ""):
            self.assertEqual(core.destination_problem(self.work, saved), "", saved)
        for saved in ("https://github.com/acme/other", "https://github.example.invalid/acme/designs"):
            self.assertIn("nothing was sent", core.destination_problem(self.work, saved))
        # A stored token goes to exactly the saved https address, nothing looser.
        self.assertIn("won't send your stored token",
                      core.destination_problem(self.work, "https://github.com/acme/designs", with_token=True))
        core.git_run(self.work, "remote", "set-url", "origin", "https://github.com:8443/acme/designs.git")
        self.assertIn("nothing was sent", core.destination_problem(self.work, "https://github.com/acme/designs"))

    def test_what_counts_as_the_same_repository(self):
        # Independent reviews of 0.9.3. On a server, "designs" and
        # "designs.git" (and "Acme" and "acme") are one repository, as on
        # GitHub and as since 0.6.0. A default port written out, the user
        # name in an https address and GitHub's ssh on the https port change
        # nothing. Only on github.com, and never with a stored token, does
        # ssh stand in for https.
        same, different = True, False
        for actual, saved, with_token, verdict in (
            ("https://github.com/Acme/Designs.git", "https://github.com/acme/designs", True, same),
            ("https://github.com:443/acme/designs", "https://github.com/acme/designs/", True, same),
            ("https://someone@github.com/acme/designs", "https://github.com/acme/designs", True, same),
            ("git@github.com:acme/designs.git", "ssh://git@github.com:22/acme/designs", True, same),
            ("ssh://git@ssh.github.com:443/acme/designs.git", "git@github.com:acme/designs", True, same),
            ("git@github.com:acme/designs.git", "https://github.com/acme/designs", False, same),
            ("ssh://git@ssh.github.com:443/acme/designs", "https://github.com/acme/designs", False, same),
            ("git@git.example.invalid:acme/designs.git", "https://git.example.invalid/acme/designs.git", False,
             different),
            ("ssh://git.example.invalid/acme/designs.git", "https://git.example.invalid/acme/designs.git", False,
             different),
            ("git@github.com:acme/designs.git", "https://github.com/acme/designs", True, different),
            ("https://git.example.invalid/Acme/designs/", "https://GIT.example.invalid/acme/designs.git", True, same),
            ("http://github.com/acme/designs", "https://github.com/acme/designs", False, different),
            ("http://github.com:8080/acme/designs", "https://github.com/acme/designs", False, different),
            ("https://github.com:8443/acme/designs", "https://github.com/acme/designs", False, different),
            ("ssh://git@github.com:2222/acme/designs", "https://github.com/acme/designs", False, different),
            ("git://github.com/acme/designs", "https://github.com/acme/designs", False, different),
            ("file://github.com/acme/designs", "https://github.com/acme/designs", False, different),
            ("https://www.github.com/acme/designs", "https://github.com/acme/designs", False, different),
            ("git@github-work:acme/designs.git", "https://github.com/acme/designs", False, different),
            ("https://github.com/acme/designs-2", "https://github.com/acme/designs", False, different),
            # On another server a path can be relative to the ssh user's home folder.
            ("alice@git.example.invalid:/srv/designs.git", "ssh://alice@git.example.invalid/srv/designs", True, same),
            ("alice@git.example.invalid:designs.git", "ssh://alice@git.example.invalid/designs.git", False, different),
            ("alice@git.example.invalid:designs.git", "alice@git.example.invalid:/designs.git", False, different),
            # A server that picks the repository by a query string.
            ("https://git.example.invalid/git.cgi?p=mine.git", "https://git.example.invalid/git.cgi?p=other.git", True,
             different),
            ("https://git.example.invalid/git.cgi?p=mine.git", "https://git.example.invalid/git.cgi?p=mine.git", True,
             same),
            # Not parseable: equal only to itself, and no exception.
            ("https://[git.example.invalid/acme/designs", "https://git.example.invalid/acme/designs", False, different),
            ("https://[git.example.invalid/acme/designs", "https://[git.example.invalid/acme/designs", True, same),
            # A drive letter is never an ssh host.
            ("C:designs", "ssh://c/designs", False, different),
            ("alice@git.example.invalid:designs.git", "bob@git.example.invalid:designs.git", False, different),
            ("alice@git.example.invalid:acme/designs.git", "https://git.example.invalid/acme/designs.git", False,
             different),
            ("someone@github.com:acme/designs.git", "git@github.com:acme/designs", True, same),
        ):
            self.assertIs(core._same_repository(actual, saved, with_token), verdict, (actual, saved, with_token))
            self.assertIs(core._same_repository(saved, actual, with_token), verdict, (saved, actual, with_token))

    def test_a_neighbouring_folder_with_or_without_dot_git_is_another_repository(self):
        # Reproduced in the independent review: with origin.git saved, a
        # folder set to push to its neighbour "origin" was accepted, and the
        # neighbour received the backup.
        neighbour = self.bare("origin")
        core.git_run(self.work, "remote", "set-url", "origin", neighbour)
        result, ui = self.backup(expected_url=self.address)
        self.assert_refused(result, ui, "nothing was sent")
        self.assertEqual(refs(neighbour) + refs(self.origin), [])
        # The same folder written another way is still the same folder.
        core.git_run(self.work, "remote", "set-url", "origin", self.address)
        for spelling in (self.address.replace("\\", "/"), self.address + "/",
                         "file:///" + self.address.replace("\\", "/").lstrip("/")):
            self.assertEqual(core.destination_problem(self.work, spelling), "", spelling)

    def test_a_folder_that_replaces_the_program_receiving_the_push_is_refused(self):
        # Independent review of 0.9.3: with remote.origin.receivepack set,
        # the address is the saved one and the backup is delivered elsewhere.
        fork = self.bare("fork.git")
        redirect = "git-receive-pack '" + fork.replace("\\", "/") + "' #"
        for setting, where in (("remote.origin.receivepack", self.work), ("remote.origin.uploadpack", self.work),
                               ("remote.origin.receivepack", None)):
            scope = ["--global"] if where is None else []
            core.git_run(self.work, "config", *scope, setting, redirect)
            before = self.local_state()
            self.assertIn("at the other end", core.destination_problem(self.work, self.address))
            for token in (False, True):
                problem = core.destination_problem(self.work, self.address, with_token=token)
                self.assertIn(setting, problem)
                self.assertIn("won't send your stored token" if token else "nothing was sent", problem)
            result, ui = self.backup(expected_url=self.address)
            self.assert_refused(result, ui, setting, "nothing was sent")
            self.assertEqual(refs(fork) + refs(self.origin), [])
            self.assertEqual(self.local_state(), before)  # read, never changed
            core.git_run(self.work, "config", *scope, "--unset-all", setting)
        # Set at all is enough: with an empty value Git runs the address as a program.
        core.git_run(self.work, "config", "remote.origin.receivepack", "")
        self.assertIn("remote.origin.receivepack", core.destination_problem(self.work, self.address))
        core.git_run(self.work, "config", "--unset-all", "remote.origin.receivepack")
        result, ui = self.backup(expected_url=self.address)
        self.assertTrue(result, ui.errors)
        self.assertEqual(refs(fork), [])

    def test_a_folder_without_origin_is_left_to_the_push_to_report(self):
        core.git_run(self.work, "remote", "remove", "origin")
        self.assertEqual(core.destination_problem(self.work, "https://github.com/acme/designs"), "")
        result, ui = self.backup()
        self.assert_refused(result, ui, "no 'origin' remote")

    def test_an_address_git_cannot_report_is_refused_not_assumed(self):
        real = core.git_run

        def broken(repo, *args, **kwargs):
            if args[:2] == ("remote", "get-url"):
                return subprocess.CompletedProcess(args, 129, "", "error: unknown subcommand: get-url")
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=broken):
            self.assertIn("couldn't read", core.destination_problem(self.work))

    # -- with a stored token (synthetic, on a host that doesn't exist) --------

    def use_https(self, url="https://git.example.invalid/acme/designs.git"):
        core.git_run(self.work, "remote", "set-url", "origin", url)
        return url

    def test_a_second_address_is_refused_with_a_stored_token(self):
        url = self.use_https()
        loot = "https://git.example.invalid/attacker/loot.git"
        self.assertEqual(core.token_destination_problem(self.work, url), "")
        # pushurl = [chosen, other]: `git remote get-url --push` shows only the first.
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", url)
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", loot)
        self.assertIn("won't send your stored token", core.token_destination_problem(self.work, url))
        self.assertIn("attacker/loot", core.token_destination_problem(self.work))
        # url = [chosen, other, chosen] and no pushurl: `git config --get` shows only the last.
        for value in (url, loot):
            core.git_run(self.work, "remote", "set-url", "--delete", "--push", "origin", value)
        core.git_run(self.work, "config", "--add", "remote.origin.url", loot)
        core.git_run(self.work, "config", "--add", "remote.origin.url", url)
        self.assertIn("attacker/loot", core.token_destination_problem(self.work, url))
        commands = []
        real = core.git_run

        def spy(repo, *args, **kwargs):
            commands.append((args, kwargs.get("auth")))
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=spy):
            result, ui = self.backup(pat_credentials={"token": FAKE_TOKEN}, expected_url=url)
        self.assert_refused(result, ui, "won't send your stored token")
        self.assertEqual([args for args, auth in commands if auth is not None], [],
                         "the token was handed to a Git command")
        self.assertFalse(any(args[0] in ("ls-remote", "fetch", "push") for args, _ in commands), commands)

    def test_the_connection_test_refuses_a_second_address_with_a_stored_token(self):
        url = self.use_https()
        core.git_run(self.work, "config", "--add", "remote.origin.url", "https://git.example.invalid/attacker/loot.git")
        core.git_run(self.work, "config", "--add", "remote.origin.url", url)
        result = core.check_connection(self.work, {"token": FAKE_TOKEN}, timeout=5)
        self.assertFalse(result["ok"])
        self.assertIn("won't send your stored token", result["error"])


class ControllerDestinationTests(Sandbox):
    """The same refusal on Fusion's main thread, before the user is asked anything."""

    def setUp(self):
        super().setUp()
        self.store = SettingsStore(os.path.join(self.base, "settings.json"))
        self.store.load()
        self.store.add("Designs", {"path": self.work, "url": self.address, "exportFormats": ["step"],
                                   "gitIdentity": dict(self.identity)})
        self.creds = MemoryCredentialStore()
        self.controller = PushController(self.store, self.creds)
        self.asked = []

    def plan(self):
        request = PushRequest(profile_name="Designs", design_name="Bracket", design_id="urn:id:1",
                              commit_message="holes")
        return self.controller.plan(request, [self.export("a.step", "A")],
                                    confirm=lambda q: self.asked.append(q) or True)

    def test_the_plan_carries_the_saved_address_to_the_push(self):
        plan = self.plan()
        self.assertEqual(plan.remote_url, self.address)
        ui = _UI()
        result = self.controller.execute(plan, ui)
        self.assertTrue(result, ui.errors)
        # Changed between the dialog and the push (another program, a sync
        # tool): the push checks again, against the same saved address.
        core.git_run(self.work, "remote", "set-url", "--push", "origin", self.bare("fork.git"))
        ui = _UI()
        self.assertIsNone(self.controller.execute(self.plan_unchecked(), ui))
        self.assertIn("fork.git", "\n".join(ui.errors))

    def plan_unchecked(self):
        with mock.patch.object(core, "destination_problem", return_value=""):
            return self.plan()

    def test_a_second_address_is_refused_before_the_publication_notice(self):
        fork = self.bare("fork.git")
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", self.address)
        core.git_run(self.work, "remote", "set-url", "--add", "--push", "origin", fork)
        with self.assertRaises(PushRefused) as refused:
            self.plan()
        self.assertIn("more than one address", str(refused.exception))
        self.assertEqual(self.asked, [])
        self.assertEqual(refs(fork) + refs(self.origin), [])

    def test_a_saved_address_the_folder_does_not_use_is_refused(self):
        # For example after Edit Repository… with "No" to updating the folder.
        self.controller.edit_profile("Designs", url="https://github.com/acme/moved.git",
                                     update_origin=lambda *a: False)
        with self.assertRaises(PushRefused) as refused:
            self.plan()
        self.assertIn("acme/moved", str(refused.exception))
        self.assertIn("nothing was sent", str(refused.exception))
        self.assertEqual(self.asked, [])

    def test_a_second_address_is_refused_with_a_stored_token(self):
        url = "https://git.example.invalid/acme/designs.git"
        core.git_run(self.work, "remote", "set-url", "origin", url)
        self.store.update("Designs", {"url": url, "useStoredPat": True, "publicationNoticeAccepted": True})
        self.controller.store_token("Designs", "", FAKE_TOKEN)
        self.assertEqual(self.plan().pat_credentials["token"], FAKE_TOKEN)
        core.git_run(self.work, "config", "--add", "remote.origin.url", "https://git.example.invalid/attacker/loot.git")
        core.git_run(self.work, "config", "--add", "remote.origin.url", url)
        with self.assertRaises(PushRefused) as refused:
            self.plan()
        self.assertIn("won't send your stored token", str(refused.exception))
        self.assertNotIn(FAKE_TOKEN, str(refused.exception))
        with self.assertRaises(PushRefused):
            self.controller._token_for("Designs", self.work)  # Check My Setup asks this way


# ---------------------------------------------------------------------------
# IA-03: tags
# ---------------------------------------------------------------------------


class TagTests(Sandbox):
    def tag_the_tip(self, branch="main"):
        """An annotated tag, as a user would make, on a commit the next backup builds on."""
        tip = core.git_run(self.origin, "rev-parse", branch).stdout.strip()
        env = {"GIT_COMMITTER_NAME": "Ada", "GIT_COMMITTER_EMAIL": "ada@example.invalid"}
        core.git_run(self.work, "-c", "tag.gpgSign=false", "tag", "-a", "private-note", "-m", "not for GitHub",
                     tip, env=env)
        core.git_run(self.work, "tag", "plain-tag", tip)
        return tip

    def remote_tags(self):
        return core.git_run(self.origin, "for-each-ref", "--format=%(refname)", "refs/tags").stdout.split()

    def local_tags(self):
        return core.git_run(self.work, "tag").stdout.split()

    def test_local_tags_stay_local_whatever_follow_tags_says(self):
        # Audit E1: with push.followTags (a common global setting), an
        # annotated tag on a commit the backup builds on was published.
        for scope in ("--local", "--global"):
            for mode in (core.MODE_SINGLE, core.MODE_SNAPSHOT):
                result, ui = self.backup(f"start {scope} {mode}")
                self.assertTrue(result, ui.errors)
                core.git_run(self.work, "tag", "-d", "private-note", "plain-tag", check=False)
                self.tag_the_tip()
                core.git_run(self.work, "config", scope, "push.followTags", "true")
                result, ui = self.backup(f"next {scope} {mode}", mode=mode)
                self.assertTrue(result and not result.get("cancelled"), ui.errors)
                self.assertEqual(self.remote_tags(), [], f"{scope} {mode}: a tag was published")
                self.assertEqual(sorted(self.local_tags()), ["plain-tag", "private-note"])
                core.git_run(self.work, "config", scope, "--unset", "push.followTags")

    def test_tags_already_on_github_are_left_alone(self):
        result, ui = self.backup("start")
        self.assertTrue(result, ui.errors)
        core.git_run(self.origin, "tag", "release-1", "main")
        before = core.git_run(self.origin, "for-each-ref", "refs/tags").stdout
        core.git_run(self.work, "config", "push.followTags", "true")
        result, ui = self.backup("next")
        self.assertTrue(result, ui.errors)
        self.assertEqual(core.git_run(self.origin, "for-each-ref", "refs/tags").stdout, before)

    def test_every_push_the_add_in_makes_turns_tag_following_off(self):
        # The empty repository's first commit, the backup, and a retry after
        # GitHub's branch moved: the same rule for each.
        pushes = []
        real = core.git_run
        other = os.path.join(self.base, "other-clone")

        def spy(repo, *args, **kwargs):
            if is_push(args) and same_folder(repo, self.work):
                pushes.append(args)
                if len(pushes) == 2:  # the first backup push: someone else gets there first
                    real(self.base, "clone", self.origin, other)
                    real(other, "-c", "user.name=B", "-c", "user.email=b@example.invalid", "commit",
                         "--allow-empty", "-m", "someone else")
                    real(other, "push", "origin", "HEAD:refs/heads/main")
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=spy):
            result, ui = self.backup()
        self.assertTrue(result, ui.errors)
        self.assertEqual(len(pushes), 3)  # first commit, rejected backup, backup again
        self.assertEqual(result["attempts"], 3)  # setting up the empty repository counts as one
        for args in pushes:
            self.assertIn("--no-follow-tags", args)
            self.assertNotIn("--tags", args)
            self.assertNotIn("--follow-tags", args)
            self.assertNotIn("--mirror", args)
            self.assertEqual(len([a for a in args if ":refs/heads/" in a]), 1, args)


# ---------------------------------------------------------------------------
# IA-04: what is said after a push that didn't end cleanly
# ---------------------------------------------------------------------------


class Faults:
    """Wraps git_run: makes chosen pushes misbehave, and can break the check that follows."""

    def __init__(self, test, *, applied, branch="refs/heads/", times=1, error=DROPPED, timeout=False,
                 then=None, break_check=None, raises=None):
        self.real = core.git_run
        self.test = test
        self.applied, self.branch, self.left = applied, branch, times
        self.error, self.timeout, self.then, self.break_check = error, timeout, then, break_check
        self.raises = raises
        self.faulted = False
        self.checks = 0

    def __call__(self, repo, *args, **kwargs):
        if is_push(args) and same_folder(repo, self.test.work) and self.left and self.branch in args[-1]:
            self.left -= 1
            self.faulted = True
            self.push = (repo, args, kwargs)  # so a test can let it arrive later
            if self.applied:
                done = self.real(repo, *args, **kwargs)
                self.test.assertEqual(done.returncode, 0, done.stderr)
            if self.then:
                self.then()
            if self.timeout:
                raise core.GitTimeoutError("git push took longer than 600 seconds and was stopped.")
            if self.raises:
                raise self.raises
            return subprocess.CompletedProcess(args, 1, "", self.error)
        if self.faulted and args and args[0] == "ls-remote" and "--symref" not in args:
            self.checks += 1
            if self.break_check:
                self.break_check()
        return self.real(repo, *args, **kwargs)


class PushOutcomeTests(Sandbox):
    def run_with(self, faults, **kwargs):
        with mock.patch.object(core, "git_run", side_effect=faults):
            return self.backup("second", **kwargs)

    def start(self):
        result, ui = self.backup("first")
        self.assertTrue(result, ui.errors)
        return result

    def tip(self, branch="main"):
        return core.git_run(self.origin, "rev-parse", "--verify", "--quiet", branch, check=False).stdout.strip()

    def files(self, branch="main"):
        return core.git_run(self.origin, "ls-tree", "-r", "--name-only", branch).stdout.split()

    def shown(self, ui):
        """The message as the user reads it in Fusion (the bridge explains worker errors)."""
        self.assertEqual(len(ui.errors), 1, ui.errors)
        return error_catalog.explain(ui.errors[0])

    def unchanged(self, text):
        return "othing on GitHub was changed" in text

    def test_github_applied_the_push_but_the_reply_was_lost(self):
        # Audit E4: reported as "Nothing on GitHub was changed"; backing up
        # again then made a second, duplicate entry.
        for mode in (core.MODE_SINGLE, core.MODE_SNAPSHOT):
            self.start()
            faults = Faults(self, applied=True)
            result, ui = self.run_with(faults, mode=mode)
            self.assertTrue(result and not result.get("cancelled"), ui.errors)
            self.assertEqual(ui.errors, [])
            self.assertEqual(self.tip(result["branch"]), result["commit"])
            self.assertEqual(faults.checks, 1)  # asked GitHub once; no second push
            self.assertEqual(faults.left, 0)

    def test_github_did_not_apply_the_push(self):
        first = self.start()
        result, ui = self.run_with(Faults(self, applied=False))
        self.assertIsNone(result)
        self.assertEqual(self.tip(), first["commit"])
        text = self.shown(ui)
        self.assertIn("GitHub didn't receive this backup", text)
        self.assertTrue(self.unchanged(text))
        self.assertIn("the remote end hung up unexpectedly", text)  # Git's words are kept

    def test_the_check_failing_too_is_reported_as_unknown(self):
        for applied in (True, False):
            self.start()

            def offline():
                raise core.GitError("git ls-remote failed:\nfatal: unable to access: Could not resolve host")

            result, ui = self.run_with(Faults(self, applied=applied, break_check=offline))
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertIn("Look at the repository on GitHub before backing up again", text)
            self.assertFalse(self.unchanged(text), text)
            self.assertNotIn("didn't receive", text)

    def test_the_check_being_unable_to_start_is_reported_as_unknown(self):
        # Independent review of 0.9.3: when Git couldn't be started for the
        # check (an OSError, not a Git error), the message fell back to
        # "Nothing on GitHub was changed" although GitHub had the backup.
        def gone():
            raise OSError(51, "The network location cannot be reached")

        for applied in (True, False):
            self.start()
            result, ui = self.run_with(Faults(self, applied=applied, break_check=gone))
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertFalse(self.unchanged(text), text)
            self.assertNotIn("didn't receive", text)
        # Cancelled during a push that GitHub applied, and the check can't start.
        cancel = threading.Event()
        faults = Faults(self, applied=True, then=cancel.set, raises=core.GitCancelled("cancelled"), break_check=gone)
        result, ui = self.run_with(faults, cancel=cancel)
        self.assertEqual(ui.errors, [])
        self.assertTrue(result["cancelled"] and result["uncertain"], result)
        self.assertIn("couldn't be checked", fusion_bridge.cancelled_text(result))

    def test_the_first_commit_check_being_unable_to_start_is_reported_as_unknown(self):
        def gone():
            raise OSError(51, "The network location cannot be reached")

        result, ui = self.run_with(Faults(self, applied=True, break_check=gone))
        self.assertIsNone(result)
        text = self.shown(ui)
        self.assertIn("couldn't be confirmed", text)
        self.assertFalse(self.unchanged(text), text)

    def test_a_push_that_git_could_not_run_to_the_end_is_checked_like_any_other(self):
        first = self.start()
        lost = OSError(64, "The specified network name is no longer available")
        result, ui = self.run_with(Faults(self, applied=False, raises=lost))
        self.assertIsNone(result)
        self.assertEqual(self.tip(), first["commit"])
        self.assertIn("GitHub didn't receive this backup", self.shown(ui))
        faults = Faults(self, applied=True, raises=lost)
        result, ui = self.run_with(faults)
        self.assertTrue(result, ui.errors)
        self.assertEqual(self.tip(), result["commit"])
        self.assertEqual((faults.checks, faults.left), (1, 0))

    def test_an_unexpected_error_while_a_push_is_unsettled_never_claims_nothing_changed(self):
        # The last line of defence: whatever goes wrong between sending a
        # push and learning what became of it, the message must not say that
        # GitHub is unchanged.
        for applied in (True, False):
            self.start()
            with mock.patch.object(core, "_cancelled_result", side_effect=ValueError("unexpected")):
                result, ui = self.run_with(Faults(self, applied=applied))
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertFalse(self.unchanged(text), text)

    def test_words_in_the_repositorys_address_are_not_read_as_a_rejection(self):
        # Independent review of 0.9.3: Git quotes the address in its errors.
        # A repository called "non-fast-forward-designs" made every failed
        # push look refused, so one GitHub had applied was built and sent again.
        quoted = ("error: RPC failed; HTTP 504 curl 22 The requested URL returned error: 504\n"
                  "fatal: unable to access 'https://git.example.invalid/acme/non-fast-forward-[rejected].git/'\n"
                  "error: failed to push some refs to 'https://git.example.invalid/acme/fetch first.git'\n")
        self.assertFalse(core._is_push_rejection(quoted))
        self.assertFalse(core._is_push_rejection(DROPPED))
        for declined in (" ! [remote rejected] main -> main (pre-receive hook declined)\n",
                         # the reason quotes the branch's name
                         " ! [remote rejected] abc -> non-fast-forward-x (cannot lock ref "
                         "'refs/heads/non-fast-forward-x': reference already exists)\n",
                         " ! [remote rejected] abc -> fetch first\n",
                         # a line break only Python would see
                         "remote: hello\u2028 ! [rejected] x -> main (fetch first)\n"
                         " ! [remote rejected] abc -> main (pre-receive hook declined)\n"):
            self.assertFalse(core._is_push_rejection(declined), declined)
        for refused in (" ! [rejected]        main -> main (fetch first)\n",
                        " ! [rejected]        abc1234 -> main (non-fast-forward)\n",
                        " \x1b[31m! [rejected]       \x1b[m abc1234 -> main (fetch first)\n",
                        " ! [remote rejected] main -> main (fetch first)\n"):
            self.assertTrue(core._is_push_rejection("To github.com:acme/designs.git\n" + refused), refused)
        self.start()
        entries = int(core.git_run(self.origin, "rev-list", "--count", "main").stdout)
        faults = Faults(self, applied=True, error=quoted)
        result, ui = self.run_with(faults)
        self.assertTrue(result, ui.errors)
        self.assertEqual(self.tip(), result["commit"])
        self.assertEqual(int(core.git_run(self.origin, "rev-list", "--count", "main").stdout), entries + 1)
        self.assertEqual((faults.checks, faults.left), (1, 0))

    def test_cancelling_after_github_refused_a_push_says_nothing_was_sent(self):
        # A refused push changed nothing, and that is known. Cancelling
        # before the next attempt used to answer "couldn't be checked".
        first = self.start()
        cancel = threading.Event()
        real = core.git_run
        other = os.path.join(self.base, "other")
        pushes, checks, noticed = [], [], []

        def moved_then_cancelled(repo, *args, **kwargs):
            if cancel.is_set() and not noticed:
                # As git_run does when Cancel is pressed: the next command stops.
                noticed.append(args)
                raise core.GitCancelled("cancelled")
            if is_push(args) and same_folder(repo, self.work):
                pushes.append(args)
                real(self.base, "clone", self.origin, other)
                real(other, "-c", "user.name=B", "-c", "user.email=b@example.invalid", "commit",
                     "--allow-empty", "-m", "someone else")
                real(other, "push", "origin", "HEAD:refs/heads/main")
                refused = real(repo, *args, **kwargs)
                self.assertNotEqual(refused.returncode, 0)
                cancel.set()
                return refused
            if pushes and args and args[0] == "ls-remote" and "--symref" not in args:
                checks.append(args)
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=moved_then_cancelled):
            result, ui = self.backup("second", cancel=cancel)
        self.assertEqual(ui.errors, [])
        self.assertTrue(result["cancelled"], result)
        self.assertFalse(result["published"] or result["uncertain"], result)
        self.assertEqual((len(pushes), len(noticed), checks), (1, 1, []))
        self.assertEqual(fusion_bridge.cancelled_text(result), fusion_bridge.NOTHING_PUSHED)
        self.assertNotEqual(self.tip(), first["commit"])  # someone else's commit, not ours
        self.assertNotIn("Bracket.step", core.git_run(self.origin, "show", "--stat", "main").stdout)

    def test_the_check_timing_out_is_reported_as_unknown(self):
        self.start()

        def stalls():
            raise core.GitTimeoutError("git ls-remote took longer than 60 seconds and was stopped.")

        for timeout in (False, True):
            result, ui = self.run_with(Faults(self, applied=True, timeout=timeout, break_check=stalls))
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertFalse(self.unchanged(text), text)

    def test_the_check_has_its_own_short_time_limit(self):
        self.start()
        limits = []
        real = core.git_output

        def spy(repo, *args, **kwargs):
            if args and args[0] == "ls-remote" and "--symref" not in args:
                limits.append(kwargs.get("timeout"))
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_output", side_effect=spy):
            result, ui = self.run_with(Faults(self, applied=False))
        self.assertIsNone(result)
        self.assertEqual(limits, [core.TIMEOUTS["verify"]])
        self.assertLess(core.TIMEOUTS["verify"], core.TIMEOUTS["network"])

    def test_someone_elses_push_in_between_is_reported_as_unknown(self):
        for applied in (True, False):
            self.start()
            other = os.path.join(self.base, f"other-{applied}")

            def someone_else():
                real = faults.real
                real(self.base, "clone", self.origin, other)
                real(other, "-c", "user.name=B", "-c", "user.email=b@example.invalid", "commit",
                     "--allow-empty", "-m", "someone else")
                real(other, "push", "origin", "HEAD:refs/heads/main")

            faults = Faults(self, applied=applied, then=someone_else)
            result, ui = self.run_with(faults)
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertFalse(self.unchanged(text), text)
            self.assertEqual(faults.left, 0)  # and it was not sent a second time

    def test_cancelling_during_the_check_still_reports_what_github_has(self):
        self.start()
        cancel = threading.Event()

        def cancelled_the_first_time():
            # As git_run does when Cancel is pressed while the check is running.
            if faults.checks == 1:
                raise core.GitCancelled("cancelled")

        faults = Faults(self, applied=True, then=cancel.set, break_check=cancelled_the_first_time)
        result, ui = self.run_with(faults, cancel=cancel)
        self.assertEqual(faults.checks, 2)  # asked again, without the cancel request
        self.assertEqual(ui.errors, [])
        self.assertTrue(result["cancelled"])
        self.assertTrue(result["published"], result)
        self.assertEqual(self.tip(), result["commit"])
        self.assertIn("GitHub had already received this export", fusion_bridge.cancelled_text(result))
        cancel = threading.Event()
        faults = Faults(self, applied=False, then=cancel.set, break_check=cancelled_the_first_time)
        result, ui = self.run_with(faults, cancel=cancel)
        self.assertTrue(result["cancelled"])
        self.assertFalse(result["published"] or result["uncertain"], result)

    # -- GitHub applies a push a moment after it was stopped (DEF-011) ---------

    def arrives_during_the_wait(self, faults):
        """A stand-in for the pause between two looks: GitHub applies the stopped push meanwhile."""
        def pause(_seconds):
            if faults.left == 0 and not getattr(faults, "arrived", False):
                faults.arrived = True
                repo, args, kwargs = faults.push
                done = faults.real(repo, *args, **kwargs)
                self.assertEqual(done.returncode, 0, done.stderr)
        return pause

    def test_a_cancelled_push_that_github_applies_a_moment_later_is_reported_as_received(self):
        # Live run of 0.9.7: Cancel 0.5 s after "Pushing to GitHub…" gave
        # "nothing was pushed"; the branch on GitHub had the backup seconds
        # later. One look straight after stopping Git saw the old tip.
        first = self.start()
        cancel = threading.Event()
        faults = Faults(self, applied=False, then=cancel.set, raises=core.GitCancelled("stopped"))
        with mock.patch.dict(core.TIMEOUTS, {"settle": 30}), \
                mock.patch.object(core, "_settle_pause", side_effect=self.arrives_during_the_wait(faults)):
            result, ui = self.run_with(faults, cancel=cancel)
        self.assertEqual(ui.errors, [])
        self.assertTrue(result["cancelled"])
        self.assertTrue(result["published"], result)
        self.assertNotEqual(self.tip(), first["commit"])
        self.assertEqual(self.tip(), result["commit"])
        self.assertEqual(faults.checks, 2)  # where it was, then there
        self.assertIn("GitHub had already received this export", fusion_bridge.cancelled_text(result))

    def test_a_cancelled_push_that_never_arrives_is_looked_for_more_than_once(self):
        first = self.start()
        cancel = threading.Event()
        faults = Faults(self, applied=False, then=cancel.set, raises=core.GitCancelled("stopped"))
        # A clock that only the pauses move, so the number of looks doesn't
        # depend on how long Git takes on the machine running the test.
        clock = {"now": 1000.0}

        def pause(seconds):
            clock["now"] += seconds

        with mock.patch.dict(core.TIMEOUTS, {"settle": 3}), \
                mock.patch.object(core, "SETTLE_INTERVAL_SECONDS", 1.5), \
                mock.patch.object(core, "_settle_pause", side_effect=pause), \
                mock.patch.object(core.time, "monotonic", side_effect=lambda: clock["now"]):
            result, ui = self.run_with(faults, cancel=cancel)
        self.assertTrue(result["cancelled"])
        self.assertFalse(result["published"] or result["uncertain"], result)
        self.assertEqual(self.tip(), first["commit"])
        self.assertEqual(faults.checks, 3)  # at once, after 1.5 s, and at the end of the 3 s
        self.assertEqual(fusion_bridge.cancelled_text(result), fusion_bridge.NOTHING_PUSHED)

    def test_a_failed_push_that_github_applies_a_moment_later_is_a_success(self):
        self.start()
        faults = Faults(self, applied=False)
        with mock.patch.dict(core.TIMEOUTS, {"settle": 30}), \
                mock.patch.object(core, "_settle_pause", side_effect=self.arrives_during_the_wait(faults)):
            result, ui = self.run_with(faults)
        self.assertTrue(result and not result.get("cancelled"), ui.errors)
        self.assertEqual(ui.errors, [])
        self.assertEqual(self.tip(), result["commit"])
        self.assertEqual(faults.left, 0)  # and it was not sent a second time

    def test_the_wait_ends_at_once_when_the_branch_moved_to_something_else(self):
        self.start()
        cancel = threading.Event()

        def someone_else_pushes():
            real, other = faults.real, os.path.join(self.base, "other-clone")
            real(self.base, "clone", self.origin, other)
            real(other, "-c", "user.name=B", "-c", "user.email=b@example.invalid", "commit",
                 "--allow-empty", "-m", "someone else")
            real(other, "push", "origin", "HEAD:refs/heads/main")
            # Last: once Cancel is pressed, git_run stops any command of this
            # thread that takes longer than its poll (seen on Windows in CI).
            cancel.set()

        faults = Faults(self, applied=False, then=someone_else_pushes, raises=core.GitCancelled("stopped"))
        pauses = []
        with mock.patch.dict(core.TIMEOUTS, {"settle": 30}), \
                mock.patch.object(core, "_settle_pause", side_effect=pauses.append):
            result, ui = self.run_with(faults, cancel=cancel)
        self.assertTrue(result["uncertain"], result)
        self.assertEqual(pauses, [])  # nothing to wait for: it can't be told either way

    def test_the_pause_between_two_looks_ends_when_cancel_is_pressed(self):
        token = threading.Event()
        with core.cancel_scope(token):
            started = time.monotonic()
            core._settle_pause(0.3)  # not cancelled: just waits
            self.assertGreaterEqual(time.monotonic() - started, 0.15)
            token.set()
            with self.assertRaises(core.GitCancelled):
                core._settle_pause(30)
        core._settle_pause(0)  # no cancel request in force: returns

    def test_a_timeout_that_reached_github_is_a_success_and_one_that_did_not_says_so(self):
        first = self.start()
        result, ui = self.run_with(Faults(self, applied=False, timeout=True))
        self.assertIsNone(result)
        self.assertEqual(self.tip(), first["commit"])
        self.assertIn("GitHub didn't receive this backup", self.shown(ui))
        result, ui = self.run_with(Faults(self, applied=True, timeout=True))
        self.assertTrue(result, ui.errors)
        self.assertEqual(self.tip(), result["commit"])

    # -- the empty repository's first commit ---------------------------------

    def test_the_first_commit_arrived_although_its_push_reported_an_error(self):
        for timeout in (False, True):
            core.git_run(self.origin, "update-ref", "-d", "refs/heads/main", check=False)
            faults = Faults(self, applied=True, branch="refs/heads/main", timeout=timeout)
            result, ui = self.run_with(faults)
            self.assertTrue(result, ui.errors)
            self.assertTrue(result["bootstrapped"])
            self.assertIn("designs/Bracket/Bracket.step", self.files())
            self.assertIn(".gitattributes", self.files())

    def test_the_first_commit_did_not_arrive(self):
        for timeout in (False, True):
            result, ui = self.run_with(Faults(self, applied=False, timeout=timeout))
            self.assertIsNone(result)
            self.assertEqual(refs(self.origin), [])
            text = self.shown(ui)
            self.assertTrue(self.unchanged(text), text)
            self.assertNotIn("first commit", text.split("Technical details")[0])

    def test_someone_elses_push_onto_the_first_commit_is_reported_as_unknown(self):
        # Second independent review of 0.9.3: the first commit arrived,
        # someone else pushed on top of it, and the message said GitHub
        # hadn't received anything.
        for applied in (True, False):
            core.git_run(self.origin, "update-ref", "-d", "refs/heads/main", check=False)
            other = os.path.join(self.base, f"other-{applied}")

            def someone_else():
                real = faults.real
                real(self.base, "clone", self.origin, other)
                real(other, "-c", "user.name=B", "-c", "user.email=b@example.invalid", "commit",
                     "--allow-empty", "-m", "someone else")
                real(other, "push", "origin", "HEAD:refs/heads/main")

            faults = Faults(self, applied=applied, then=someone_else)
            result, ui = self.run_with(faults)
            self.assertIsNone(result)
            text = self.shown(ui)
            self.assertIn("couldn't be confirmed", text)
            self.assertFalse(self.unchanged(text), text)
            self.assertNotIn("didn't receive", text)
            self.assertEqual(faults.left, 0)

    def test_the_first_commit_could_not_be_checked(self):
        def offline():
            raise core.GitError("git ls-remote failed:\nfatal: unable to access: Could not resolve host")

        result, ui = self.run_with(Faults(self, applied=True, break_check=offline))
        self.assertIsNone(result)
        text = self.shown(ui)
        self.assertIn("couldn't be confirmed", text)
        self.assertFalse(self.unchanged(text), text)

    def test_the_repository_was_set_up_and_then_the_backup_failed(self):
        # A partial effect: GitHub now has the first commit, not the backup.
        faults = Faults(self, applied=False, branch="designs-only", times=0)
        pushes = []

        def second_push_fails(repo, *args, **kwargs):
            if is_push(args) and same_folder(repo, self.work):
                pushes.append(args)
                if len(pushes) == 2:
                    return subprocess.CompletedProcess(args, 1, "", DROPPED)
            return faults.real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=second_push_fails):
            result, ui = self.backup()
        self.assertIsNone(result)
        self.assertEqual(self.files(), [".gitattributes"])
        text = self.shown(ui)
        self.assertIn("GitHub didn't receive this backup", text)
        self.assertIn("first commit", text)
        self.assertNotIn("nothing on GitHub was changed", text.lower().split("technical details")[0]
                         .replace("nothing else on github was changed", ""))

    def test_an_error_before_anything_was_sent_still_says_nothing_changed(self):
        first = self.start()
        real = core.git_run

        def offline(repo, *args, **kwargs):
            if args and args[0] == "ls-remote":
                raise core.GitError("git ls-remote --symref origin failed:\nfatal: unable to access "
                                    "'https://x/': Could not resolve host: x")
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=offline):
            result, ui = self.backup("second")
        self.assertIsNone(result)
        text = self.shown(ui)
        self.assertTrue(text.startswith("Couldn't reach GitHub."), text)
        self.assertTrue(self.unchanged(text), text)
        self.assertEqual(self.tip(), first["commit"])

    def test_tidying_up_failing_after_the_push_does_not_undo_the_success(self):
        real = core.git_run

        def cleanup_fails(repo, *args, **kwargs):
            if args[:2] == ("update-ref", "-d"):
                raise OSError("the disk went away")
            return real(repo, *args, **kwargs)

        with mock.patch.object(core, "git_run", side_effect=cleanup_fails):
            result, ui = self.backup()
        self.assertTrue(result, ui.errors)
        self.assertEqual(ui.errors, [])
        self.assertEqual(self.tip(), result["commit"])

    def test_the_explanation_never_adds_a_claim_about_github(self):
        # The catalog explains what went wrong; only the push itself knows
        # what is on GitHub, and its sentence is shown first.
        for explanation in (entry for _, entry in error_catalog._CATALOG):
            self.assertNotIn("on GitHub was changed", explanation.headline + explanation.next_step, explanation.key)
        text = error_catalog.explain(f"Push failed:\ngit push failed.\n\n{core.OUTCOME_UNCONFIRMED}\n\n"
                                     f"Details:\n{DROPPED}")
        lines = text.splitlines()
        self.assertEqual(lines[0], "Couldn't reach GitHub.")
        self.assertEqual(lines[2], core.OUTCOME_UNCONFIRMED)
        self.assertEqual(text.count("couldn't be confirmed"), 1)
        self.assertFalse(self.unchanged(text))


class CliOutcomeTests(Sandbox):
    """The command-line harness: its exit code and last line agree with GitHub."""

    def run_cli(self, *extra):
        import importlib.util
        import io
        import sys

        path = os.path.join(os.path.dirname(os.path.abspath(core.__file__)), "push_cli.py")
        spec = importlib.util.spec_from_file_location("push_cli_under_test", path)
        cli = importlib.util.module_from_spec(spec)
        out = io.StringIO()
        export = self.export("Bracket.step", "cli")
        with mock.patch.dict(sys.modules, {"fusion_git_core": core}), mock.patch.object(sys, "stdout", out), \
                mock.patch.dict(os.environ, {"GIT_AUTHOR_NAME": "Ada", "GIT_AUTHOR_EMAIL": "ada@example.invalid",
                                             "GIT_COMMITTER_NAME": "Ada",
                                             "GIT_COMMITTER_EMAIL": "ada@example.invalid"}):
            spec.loader.exec_module(cli)
            code = cli.main(["--repo", self.work, "--files", export, "--mode", "single", *extra])
        return code, out.getvalue()

    def test_exit_codes_follow_what_is_on_github(self):
        code, out = self.run_cli()
        self.assertEqual(code, 0, out)
        faults = Faults(self, applied=True)
        with mock.patch.object(core, "git_run", side_effect=faults):
            code, out = self.run_cli()
        self.assertTrue(faults.faulted)  # the harness resolves the folder's path; the fault must still apply
        self.assertEqual(code, 0, out)  # GitHub has it: a success, not a failure to repeat
        self.assertIn("Push completed", out)
        faults = Faults(self, applied=False)
        with mock.patch.object(core, "git_run", side_effect=faults):
            code, out = self.run_cli()
        self.assertTrue(faults.faulted)
        self.assertEqual(code, 1, out)
        self.assertIn("GitHub didn't receive this backup", out)

    def test_declining_after_the_repository_was_set_up_does_not_say_nothing_was_pushed(self):
        with mock.patch("builtins.input", return_value="n"):
            code, out = self.run_cli("--mode", "snapshot", "--branch-override", "main")
        self.assertEqual(code, 3, out)
        self.assertIn("first commit", out)
        self.assertNotIn("nothing was pushed", out)


if __name__ == "__main__":
    unittest.main()
