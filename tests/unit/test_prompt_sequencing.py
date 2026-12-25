"""A prompt has the screen to itself: no progress window with a question (DEF-002, DEF-003).

Found in Fusion with 0.9.4: during a first backup of a design with linked
components, a progress window lay over the question and its buttons couldn't
be reached; and the progress window had no background. These tests hold the
add-in to the order that prevents it, through the SIMULATED Fusion API: when
anything that waits for the user opens, no progress window is on screen and
none has been left hidden part-way; afterwards the progress comes back only
if a backup is still running.

They can't show what Fusion draws. Whether the windows look and behave right
is a live check: tests/live/RETEST_0_9_5.md.
"""

import json
import os
import unittest
from collections import namedtuple
from unittest import mock

import _paths  # noqa: F401
import adsk.core
import adsk.fusion
from addin_harness import AddinTestCase, DialogResults
from adsk.core import click, select_item
from test_worker_bridge import BridgeTestCase

import fusion_bridge
import push_dialog
import Push_To_GitHub as addin

YES, NO = DialogResults.DialogYes, DialogResults.DialogNo

# What was on screen when a prompt opened.
Prompt = namedtuple("Prompt", "text showing unfinished windows")


class PromptWatch:
    """Mixin: record, for every prompt, the progress windows at the moment it opened."""

    def watch_prompts(self):
        self.prompts = []
        real = self.ui.prompt_opened

        def opened(what):
            dialogs = self.ui.progress_dialogs
            self.prompts.append(Prompt(
                text=str(what),
                showing=[d.message for d in dialogs if d.isShowing],
                unfinished=[d.shown[-1] for d in dialogs if d.shown and d.progressValue < d.maximumValue],
                windows=len(dialogs),
            ))
            real(what)

        self.ui.prompt_opened = opened

    def prompt(self, fragment):
        found = [p for p in self.prompts if fragment in p.text]
        self.assertTrue(found, f"no prompt containing {fragment!r} in {[p.text[:60] for p in self.prompts]}")
        return found[0]

    def assert_every_prompt_had_the_screen(self):
        self.assertTrue(self.prompts, "no prompt was shown")
        for prompt in self.prompts:
            self.assertEqual(prompt.showing, [], f"a progress window was showing behind: {prompt.text[:80]}")
            self.assertEqual(prompt.unfinished, [], f"a progress window was left part-way before: {prompt.text[:80]}")

    def windows(self, text):
        return [d for d in self.ui.progress_dialogs if text in d.shown]

    def assert_nothing_left_on_screen(self):
        self.assertEqual([d.message for d in self.ui.progress_dialogs if d.isShowing], [])


class LinkedComponentQuestionTests(PromptWatch, AddinTestCase):
    """The reported case: export, then the linked-components question."""

    def setUp(self):
        super().setUp()
        self.seed({"Designs": self.work_profile(exportFormats=["f3d", "step"])},
                  meta={"lastSelectedRepo": "Designs"})
        self.design().rootComponent.add_occurrence(adsk.fusion.Component("Bolt M5"), linked=True)
        self.watch_prompts()

    def test_the_question_opens_with_the_export_window_closed_and_yes_backs_up(self):
        command = self.open_dialog()
        self.answer(YES, YES)  # linked components, then the publication notice
        args = self.push(command)
        self.assertFalse(args.executeFailed, self.ui.texts())
        question = self.prompt("uses 1 linked component (Bolt M5)")
        self.assertEqual(question.showing, [])
        self.assertEqual(question.unfinished, [])
        self.assertEqual(question.windows, 1)  # the export's; the backup's doesn't exist yet
        self.assert_every_prompt_had_the_screen()
        export_window, = self.windows("Exporting the design…")
        self.assertEqual(export_window.shown, ["Exporting the design…"])  # shown once, never brought back
        self.assertEqual(export_window.progressValue, export_window.maximumValue)
        self.assertFalse(export_window.isShowing)
        # The backup's own progress came after the questions, and the backup arrived.
        self.assertTrue(self.windows("Pushing to GitHub…"))
        self.assertIn("Backed up \"Bracket\" to GitHub.", self.last_message())
        branch = sorted(b for b in self.remote_branches() if b.startswith("fusion-export/"))[-1]
        self.assertIn("Bracket/Bracket.f3z", self.remote_files(branch))
        self.assert_nothing_left_on_screen()

    def test_no_backs_up_nothing_and_the_dialog_works_again(self):
        command = self.open_dialog()
        self.answer(NO)
        args = self.press_ok(command, message="holes widened")
        self.assertTrue(args.executeFailed)
        # Fusion closes the dialog all the same (DEF-006); the add-in brings
        # it back with the note that was typed.
        self.assertTrue(command.isTerminated)
        again = args.reopened
        self.assertIsNotNone(again)
        self.assertFalse(again.isTerminated)
        self.assertEqual(again.commandInputs.itemById("commitMsgPush").value, "holes widened")
        self.assertTrue(adsk.core.ok_enabled(again))
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.remote_branches(), [])
        self.assertFalse(addin.bridge.busy)
        self.assertEqual(self.windows("Pushing to GitHub…"), [])  # no backup was started
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()
        # The dialog that came back, answered Yes this time.
        self.answer(YES, YES)
        self.assertFalse(self.push(again).executeFailed, self.ui.texts())
        self.assertIn("Backed up \"Bracket\" to GitHub.", self.last_message())
        self.assert_every_prompt_had_the_screen()

    def test_the_note_is_carried_once_and_only_to_the_dialog_that_reopens(self):
        # DEF-006: "What changed?" is empty whenever the user opens the dialog (UX-10).
        self.answer(NO)
        args = self.press_ok(self.open_dialog(), message="first try")
        adsk.core.press_cancel(args.reopened)
        self.assertEqual(self.open_dialog().commandInputs.itemById("commitMsgPush").value, "")
        # A note that the reopening never used doesn't turn up later either.
        addin.dialog_carry.update({"at": 0.0, "note": "stale"})
        with mock.patch.object(push_dialog.time, "monotonic", return_value=push_dialog.CARRY_SECONDS + 1):
            later = self.open_dialog()
        self.assertEqual(later.commandInputs.itemById("commitMsgPush").value, "")
        self.assertEqual(addin.dialog_carry, {})

    def test_the_export_window_is_given_time_to_be_drawn_before_the_export(self):
        # DEF-007: the export blocks Fusion's main thread, and the window
        # shown just before it had not been drawn yet.
        seen = []

        def do_events():
            seen.append(([d.message for d in self.ui.progress_dialogs if d.isShowing],
                         len(adsk.core.Application.get().activeProduct.exportManager.executed)))

        command = self.open_dialog()
        self.answer(NO)
        with mock.patch.object(adsk, "doEvents", side_effect=do_events):
            self.press_ok(command)
        self.assertEqual(seen, [(["Exporting the design…"], 0)])

    def test_an_error_while_the_question_is_open_leaves_nothing_on_screen(self):
        command = self.open_dialog()
        real = self.ui.messageBox
        failed = []

        def message_box(text, *args, **kwargs):
            if "linked component" in text and not failed:
                failed.append(text)
                raise RuntimeError("Fusion failed to show the question")
            return real(text, *args, **kwargs)

        with mock.patch.object(self.ui, "messageBox", side_effect=message_box):
            args = self.press_ok(command)
        self.assertEqual(len(failed), 1)
        self.assertTrue(args.executeFailed)
        self.assertIn("Something went wrong while starting the backup. Nothing was pushed.", self.last_message())
        self.assertEqual(self.remote_branches(), [])
        self.assertFalse(addin.bridge.busy)
        self.assertFalse(addin.bridge.window.prompt_open)  # the failed prompt didn't leave the window barred
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()
        # A backup afterwards, from the dialog that came back, has its progress window and arrives.
        self.answer(YES, YES)
        self.assertFalse(self.push(args.reopened).executeFailed, self.ui.texts())
        self.assertTrue(self.windows("Pushing to GitHub…"))
        self.assertIn("Backed up \"Bracket\" to GitHub.", self.last_message())

    def test_an_error_during_the_export_is_reported_with_the_window_closed(self):
        command = self.open_dialog()
        with mock.patch.object(push_dialog, "export_design", side_effect=RuntimeError("export blew up")):
            args = self.press_ok(command)
        self.assertTrue(args.executeFailed)
        report = self.prompt("Something went wrong while starting the backup.")
        self.assertEqual(report.showing, [])
        self.assertEqual(report.unfinished, [])
        self.assertEqual(report.windows, 1)  # the export's window existed, and was closed first
        self.assertEqual(self.remote_branches(), [])
        self.assert_nothing_left_on_screen()

    def test_a_refused_file_type_is_reported_with_the_window_closed(self):
        command = self.open_dialog()
        with mock.patch.object(push_dialog, "determine_valid_export_formats", return_value=([], [])):
            args = self.press_ok(command)
        self.assertTrue(args.executeFailed)
        report = self.prompt("None of the chosen file types can be exported")
        self.assertEqual((report.showing, report.unfinished, report.windows), ([], [], 1))
        self.assert_nothing_left_on_screen()


class ConsentQuestionTests(PromptWatch, AddinTestCase):
    """Every question before a first backup: linked components, publication, name and email."""

    def setUp(self):
        super().setUp()
        profile = self.work_profile(exportFormats=["f3d"])
        del profile["gitIdentity"]
        self.seed({"Designs": profile}, meta={"lastSelectedRepo": "Designs"})
        self.design().rootComponent.add_occurrence(adsk.fusion.Component("Bolt M5"), linked=True)
        self.watch_prompts()

    def test_each_question_has_the_screen_and_all_are_still_asked(self):
        command = self.open_dialog()
        self.ui.input_answers.extend([("Ada Lovelace", False), ("ada@example.invalid", False)])
        self.answer(YES, YES, NO)  # linked components; publication notice; use the name everywhere: no
        args = self.push(command)
        self.assertFalse(args.executeFailed, self.ui.texts())
        asked = [p.text for p in self.prompts]
        order = [next(i for i, text in enumerate(asked) if fragment in text) for fragment in (
            "uses 1 linked component", "This pushes your design to", "Enter your name",
            "Enter your email address", "Also use this name and email", "Backed up \"Bracket\" to GitHub.")]
        self.assertEqual(order, sorted(order), asked)
        self.assertEqual(len(self.ui.questions), 3, self.ui.questions)
        self.assert_every_prompt_had_the_screen()
        self.assertTrue(self.profile("Designs")["publicationNoticeAccepted"])
        self.assertEqual(self.profile("Designs")["gitIdentity"],
                         {"name": "Ada Lovelace", "email": "ada@example.invalid"})
        self.assert_nothing_left_on_screen()

    def test_declining_the_publication_notice_still_backs_up_nothing(self):
        command = self.open_dialog()
        self.answer(YES, NO)  # linked components: yes; publication notice: no
        args = self.press_ok(command)
        self.assertTrue(args.executeFailed)
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.remote_branches(), [])
        self.assertFalse(self.profile("Designs").get("publicationNoticeAccepted"))
        self.assertEqual(self.windows("Pushing to GitHub…"), [])
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()


class PromptsDuringABackupTests(PromptWatch, BridgeTestCase):
    """Messages and questions while the backup runs in the background."""

    def held_push(self):
        self.first_push()
        self.start_push_held_by_hook("pre-receive", "sleep 30\nexit 1")
        self.watch_prompts()
        return addin.bridge

    def send(self, bridge, **message):
        bridge.handle(json.dumps(dict(message, job=bridge.worker.job)))

    def finish_by_cancelling(self):
        self.press_progress_cancel()
        self.wait_for_push(timeout=30)
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assert_nothing_left_on_screen()

    def test_a_message_closes_the_progress_and_brings_back_a_new_window(self):
        bridge = self.held_push()
        before = bridge.progress
        self.assertTrue(before.isShowing)
        self.send(bridge, type="warn", text="A note from the backup")
        note = self.prompt("A note from the backup")
        self.assertEqual((note.showing, note.unfinished), ([], []))
        after = bridge.progress
        self.assertIsNot(after, before)  # a new window, not the hidden one shown again
        self.assertFalse(before.isShowing)
        self.assertEqual(len(before.shown), 1)
        self.assertEqual(before.progressValue, before.maximumValue)
        self.assertTrue(after.isShowing)
        self.assertIs(after.isCancelButtonShown, True)
        self.assertEqual(after.shown, ["Pushing to GitHub…"])
        # Progress reporting goes on in the new window, and Cancel still works.
        self.send(bridge, type="step", text="Still pushing…")
        self.assertEqual(after.message, "Still pushing…")
        self.finish_by_cancelling()

    def test_a_question_is_answered_with_the_progress_closed(self):
        bridge = self.held_push()
        for scripted, expected in ((YES, True), (NO, False)):
            with self.subTest(answer=expected):
                self.prompts.clear()
                self.answer(scripted)
                # The question is made up here, so the worker isn't waiting
                # for it. Since 0.9.6 the bridge asks only a question that
                # is still wanted (DEF-005): say that this one is.
                with mock.patch.object(bridge.worker, "answer") as answered, \
                        mock.patch.object(bridge.worker, "question_shown", return_value=True) as shown:
                    self.send(bridge, type="confirm", id=7, text="Add this export to the branch?")
                shown.assert_called_once_with(7)
                answered.assert_called_once_with(7, expected)
                question = self.prompt("Add this export to the branch?")
                self.assertEqual((question.showing, question.unfinished), ([], []))
                self.assertTrue(bridge.progress.isShowing)  # back once the question was answered
        self.finish_by_cancelling()

    def test_an_error_message_from_the_backup_has_the_screen_too(self):
        bridge = self.held_push()
        self.send(bridge, type="error", text="fatal: something Git said")
        self.assert_every_prompt_had_the_screen()
        self.assertTrue(bridge.progress.isShowing)
        self.finish_by_cancelling()

    def test_cancel_pressed_just_before_a_message_is_not_lost(self):
        bridge = self.held_push()
        bridge.progress.press_cancel()  # no tick has been handled since
        self.send(bridge, type="warn", text="A note from the backup")
        self.assertTrue(bridge.worker.cancel_requested)
        self.assertEqual(bridge.progress.shown, [fusion_bridge.CANCELLING_TEXT])  # the new window says so
        self.wait_for_push(timeout=30)
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()

    def test_after_cancel_a_window_without_a_cancel_button_says_what_is_happening(self):
        # Fusion's own window goes when Cancel is pressed, and stopping can
        # take a while: GitHub is asked whether the backup arrived (DEF-011).
        bridge = self.held_push()
        first = bridge.progress
        self.press_progress_cancel()
        self.assertFalse(first.isShowing)
        self.send(bridge, type="tick")
        now = bridge.progress
        self.assertIsNot(now, first)
        self.assertTrue(now.isShowing)
        self.assertEqual(now.message, fusion_bridge.CANCELLING_TEXT)
        self.assertFalse(now.isCancelButtonShown)
        self.send(bridge, type="step", text="Pushing to GitHub…")  # a step that was on its way
        self.assertEqual(now.message, fusion_bridge.CANCELLING_TEXT)
        self.wait_for_push(timeout=30)
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assert_nothing_left_on_screen()

    def test_a_message_from_the_dialog_during_a_backup(self):
        # A second Back up now while one runs: the refusal is a prompt too.
        bridge = self.held_push()
        second = self.open_dialog()
        args = self.press_ok(second)
        self.assertTrue(args.executeFailed)
        refusal = self.prompt(fusion_bridge.BUSY_TEXT)
        self.assertEqual((refusal.showing, refusal.unfinished), ([], []))
        self.assertTrue(bridge.progress.isShowing)
        self.finish_by_cancelling()

    def test_the_folder_dialog_during_a_backup(self):
        bridge = self.held_push()
        second = self.open_dialog()
        select_item(second, "repoSelector", push_dialog.ADD_NEW_OPTION)
        self.ui.folder_answers.append(os.path.join(self.base, "elsewhere"))
        click(second, "browseRepoPath")
        chooser = self.prompt("the folder dialog")
        self.assertEqual((chooser.showing, chooser.unfinished), ([], []))
        self.assertEqual(second.commandInputs.itemById("repoPath").value, os.path.join(self.base, "elsewhere"))
        self.assertTrue(bridge.progress.isShowing)
        self.finish_by_cancelling()

    def test_a_backup_that_ends_while_a_message_is_open_brings_no_window_back(self):
        bridge = self.held_push()
        worker = bridge.worker

        def end_the_backup():
            bridge.handle(json.dumps({"type": "done", "job": worker.job, "result": {"cancelled": True}}))

        self.ui.while_message_box_open = end_the_backup
        self.send(bridge, type="warn", text="A note from the backup")
        self.assertFalse(bridge.busy)
        self.assertIsNone(bridge.progress)
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()
        self.assertFalse(bridge.window.prompt_open)
        worker.shutdown(30)  # the real push is still held by the hook: stop it

    def test_the_summary_comes_after_the_progress_window_and_nothing_brings_it_back(self):
        self.watch_prompts()
        self.first_push()
        summary = self.prompt("Backed up \"Bracket\" to GitHub.")
        self.assertEqual((summary.showing, summary.unfinished), ([], []))
        self.assertIsNone(addin.bridge.progress)
        self.assert_every_prompt_had_the_screen()
        self.assert_nothing_left_on_screen()


class EveryWindowTests(BridgeTestCase):
    def test_no_window_is_translucent_shown_twice_or_left_part_way(self):
        # DEF-003: 0.9.4 asked Fusion for a translucent background.
        self.first_push()
        command = self.open_dialog()
        click(command, "checkSetup")  # Check My Setup has a progress window too
        self.wait_for_push(timeout=60)
        windows = self.ui.progress_dialogs
        self.assertEqual({d.shown[0] for d in windows},
                         {"Exporting the design…", "Pushing to GitHub…", "Checking your setup…"})
        for window in windows:
            with self.subTest(window=window.shown[0]):
                self.assertIs(window.isBackgroundTranslucent, False)
                self.assertEqual(len(window.shown), 1)
                self.assertEqual(window.progressValue, window.maximumValue)
                self.assertFalse(window.isShowing)
                self.assertEqual(window.title, fusion_bridge.PROGRESS_TITLE)
        cancellable = {d.shown[0]: d.isCancelButtonShown for d in windows}
        self.assertEqual(cancellable, {"Exporting the design…": False, "Pushing to GitHub…": True,
                                       "Checking your setup…": True})


class ProgressWindowTests(unittest.TestCase):
    """fusion_bridge.ProgressWindow on its own."""

    def setUp(self):
        self.ui = adsk.core.Application.reset().userInterface
        self.window = fusion_bridge.ProgressWindow(self.ui)

    def test_showing_then_closing(self):
        self.assertTrue(self.window.show("Working…", cancellable=True))
        dialog = self.window.dialog
        self.assertTrue(dialog.isShowing)
        self.assertIs(dialog.isBackgroundTranslucent, False)
        self.assertIs(dialog.isCancelButtonShown, True)
        self.window.set_message("Nearly there…")
        self.assertEqual(dialog.message, "Nearly there…")
        self.window.close()
        self.assertIsNone(self.window.dialog)  # let go of
        self.assertFalse(dialog.isShowing)
        self.assertEqual(dialog.progressValue, dialog.maximumValue)
        self.window.close()  # nothing to close: no error
        self.window.set_message("ignored")
        self.assertEqual(dialog.message, "Nearly there…")

    def test_each_showing_is_a_new_fusion_dialog(self):
        self.window.show("One")
        first = self.window.dialog
        self.window.show("Two")
        second = self.window.dialog
        self.assertIsNot(first, second)
        self.assertFalse(first.isShowing)
        self.assertEqual(first.progressValue, first.maximumValue)
        self.assertEqual((first.shown, second.shown), (["One"], ["Two"]))
        self.assertIs(second.isCancelButtonShown, False)

    def test_nothing_shows_the_window_while_a_prompt_is_open(self):
        calls = []
        self.window.before_prompt = lambda: calls.append("before")
        self.window.after_prompt = lambda: calls.append("after")
        self.window.show("Working…")
        dialog = self.window.dialog
        with self.window.prompt():
            self.assertTrue(self.window.prompt_open)
            self.assertFalse(dialog.isShowing)
            self.assertFalse(self.window.show("Not now"))
            with self.window.prompt():  # a prompt opened while another is open
                self.assertFalse(self.window.show("Nor now"))
            self.assertEqual(calls, ["before"])  # the owner is told once, when the last one closes
            self.assertFalse(self.window.show("Still not"))
        self.assertEqual(calls, ["before", "after"])
        self.assertFalse(self.window.prompt_open)
        self.assertEqual(len(self.ui.progress_dialogs), 1)
        self.assertTrue(self.window.show("Now"))

    def test_the_ui_wraps_fusions_prompts_and_passes_the_rest_through(self):
        ui = self.window.ui
        self.assertTrue(ui)
        self.assertIs(ui.commandDefinitions, self.ui.commandDefinitions)
        self.window.show("Working…")
        self.ui.input_answers.append(("typed", False))
        self.assertEqual(ui.inputBox("Name?", "Title", ""), ("typed", False))
        self.window.show("Working…")
        self.assertEqual(ui.messageBox("Done", "Title"), DialogResults.DialogOK)
        self.assertEqual(self.ui.prompt_overlaps, [])
        self.assertEqual([d.isShowing for d in self.ui.progress_dialogs], [False, False])
        self.assertFalse(fusion_bridge.PromptUI(None, self.window))

    def test_a_prompt_that_raises_does_not_leave_the_window_barred(self):
        resumed = []
        self.window.after_prompt = lambda: resumed.append(True)
        with mock.patch.object(self.ui, "messageBox", side_effect=RuntimeError("no message box")):
            with self.assertRaises(RuntimeError):
                self.window.ui.messageBox("Question?", "Title")
        self.assertFalse(self.window.prompt_open)
        self.assertEqual(resumed, [True])
        self.assertTrue(self.window.show("Working…"))

    def test_a_hook_or_a_fusion_call_that_fails_is_contained(self):
        def broken():
            raise RuntimeError("hook failed")

        self.window.before_prompt = self.window.after_prompt = broken
        with self.window.prompt():
            pass  # neither hook's failure reaches the prompt
        self.assertFalse(self.window.prompt_open)
        with mock.patch.object(self.ui, "createProgressDialog", side_effect=RuntimeError("no dialog")):
            self.assertFalse(self.window.show("Working…"))
        self.assertIsNone(self.window.dialog)
        self.window.show("Working…")
        dialog = self.window.dialog
        with mock.patch.object(dialog, "hide", side_effect=RuntimeError("can't hide")):
            self.window.close()
        self.assertIsNone(self.window.dialog)  # let go of even so


class HarnessRuleTests(unittest.TestCase):
    """The simulated Fusion notes the two things the add-in must never do (see prompt_opened)."""

    def setUp(self):
        self.ui = adsk.core.Application.reset().userInterface

    def test_a_prompt_over_a_showing_window_is_noted(self):
        dialog = self.ui.createProgressDialog()
        dialog.show("Title", "Working…", 0, 1, 0)
        self.ui.messageBox("Question?", "Title")
        self.assertEqual(len(self.ui.prompt_overlaps), 1)
        self.assertIn("was on screen", self.ui.prompt_overlaps[0])

    def test_a_window_hidden_part_way_is_noted_and_a_finished_one_is_not(self):
        dialog = self.ui.createProgressDialog()
        dialog.show("Title", "Working…", 0, 2, 0)
        dialog.hide()
        self.ui.inputBox("Name?", "Title", "")
        self.assertEqual(len(self.ui.prompt_overlaps), 1)
        self.assertIn("hidden part-way (0 of 2)", self.ui.prompt_overlaps[0])
        dialog.progressValue = 2
        self.ui.messageBox("Done", "Title")
        self.ui.createFolderDialog().showDialog()
        self.assertEqual(len(self.ui.prompt_overlaps), 1)

    def test_a_dialog_that_was_never_shown_is_not_noted(self):
        self.ui.createProgressDialog()
        self.ui.messageBox("Done", "Title")
        self.assertEqual(self.ui.prompt_overlaps, [])


if __name__ == "__main__":
    unittest.main()
