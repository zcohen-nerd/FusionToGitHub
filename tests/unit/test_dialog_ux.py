"""S5 dialog behaviour through the SIMULATED Fusion API: validation, history modes, links, setup check.

What real Fusion shows (layout, OK button state, icons) is checked by the
consolidated acceptance matrix; see tests/fakes/README.md assumptions 27-32.
"""

import os
import unittest
from unittest import mock

import _paths  # noqa: F401
import adsk.core
from addin_harness import AddinTestCase, DialogResults
from adsk.core import change_input, click, ok_enabled, select_item

import fusion_git_core as core
import push_dialog
import setup_check
from fusion_bridge import LINK_QUESTION

YES, NO, CANCEL = DialogResults.DialogYes, DialogResults.DialogNo, DialogResults.DialogCancel


def item(command, input_id):
    return command.commandInputs.itemById(input_id)


class Base(AddinTestCase):
    def single_profile(self, **extra):
        profile = self.work_profile(historyMode="single", exportSubfolder="designs",
                                    defaultMessage="{filename}: {message}", publicationNoticeAccepted=True)
        profile.update(extra)
        return profile

    def history(self, ref, path):
        return core.git_run(self.origin, "show", f"{ref}:{path}").stdout


class ValidationTests(Base):
    def test_ok_is_disabled_until_what_changed_is_filled_in(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        self.assertEqual(item(command, "commitMsgPush").value, "")
        self.assertFalse(ok_enabled(command))
        self.assertIn("Describe what changed", item(command, "validationSummary").text)
        change_input(command, "commitMsgPush", value="holes 5 mm")
        self.assertTrue(ok_enabled(command))
        self.assertEqual(item(command, "validationSummary").text, "")
        change_input(command, "commitMsgPush", value="   ")
        self.assertFalse(ok_enabled(command))

    def test_no_file_type_and_bad_branch_names_disable_ok(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        change_input(command, "commitMsgPush", value="x")
        for fmt_item in item(command, "exportFormatsConfig").listItems:
            fmt_item.isSelected = False
        change_input(command, "exportFormatsConfig")
        self.assertFalse(ok_enabled(command))
        self.assertIn("at least one file", item(command, "validationSummary").text)
        list(item(command, "exportFormatsConfig").listItems)[0].isSelected = True
        change_input(command, "exportFormatsConfig")
        change_input(command, "targetBranch", value="my backups")
        self.assertFalse(ok_enabled(command))
        self.assertIn("Backup branch", item(command, "validationSummary").text)
        change_input(command, "targetBranch", value="fusion-backups")
        self.assertTrue(ok_enabled(command))

    def test_setup_needs_an_address(self):
        self.design()
        command = self.open_dialog()
        change_input(command, "commitMsgPush", value="first")
        self.assertFalse(ok_enabled(command))
        self.assertIn("Paste the GitHub address", item(command, "validationSummary").text)

    def test_the_message_is_never_prefilled(self):
        self.seed({"Designs": self.single_profile()},
                  meta={"lastSelectedRepo": "Designs", "lastCommitMessage": "old note"})
        command = self.open_dialog()
        self.assertEqual(item(command, "commitMsgPush").value, "")


class HistoryModeTests(Base):
    def test_one_running_history_on_main_for_new_style_profiles(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design("Bracket")
        for note in ("first version", "holes widened at {timestamp}"):
            command = self.open_dialog()
            self.assertFalse(item(command, "snapshotMode").value)
            self.assertFalse(item(command, "branchPreview").isVisible)
            self.assertIn("the repository's main branch › designs/Bracket/", item(command, "destinationText").text)
            self.assertFalse(self.push(command, message=note).executeFailed, self.ui.texts())
        self.assertEqual(self.remote_branches(), ["main"])
        self.assertEqual(self.remote_files("main"),
                         [".gitattributes", "designs/Bracket/Bracket.step", "designs/Bracket/HISTORY.md"])
        log = core.git_run(self.origin, "log", "--format=%s", "main").stdout.splitlines()
        self.assertEqual(log[:2], ["Bracket: holes widened at {timestamp}", "Bracket: first version"])
        history = self.history("main", "designs/Bracket/HISTORY.md")
        self.assertEqual(history.count("## "), 2)
        self.assertIn("- **Fusion version:** v1", history)
        self.assertIn("<!-- fusion-to-github design: ", history)
        self.assertNotIn("urn:adsk", history)  # only a hash of the design's id is published
        self.assertIn("Saved to: main › designs/Bracket/", self.last_message())

    def test_a_backup_branch_of_its_own(self):
        self.seed({"Designs": self.single_profile(targetBranch="fusion-backups")}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        self.assertEqual(item(command, "targetBranch").value, "fusion-backups")
        self.assertIn("fusion-backups › designs/Bracket/", item(command, "destinationText").text)
        self.assertFalse(self.push(command).executeFailed, self.ui.texts())
        self.assertEqual(sorted(self.remote_branches()), ["fusion-backups", "main"])
        self.assertIn("designs/Bracket/Bracket.step", self.remote_files("fusion-backups"))
        self.assertNotIn("designs/Bracket/Bracket.step", self.remote_files("main"))

    def test_profiles_from_before_0_7_keep_their_snapshot_branches(self):
        self.seed({"Designs": self.work_profile(publicationNoticeAccepted=True)}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        self.assertTrue(item(command, "snapshotMode").value)
        self.assertTrue(item(command, "branchPreview").isVisible)
        self.assertFalse(item(command, "targetBranch").isVisible)
        self.assertIn("a new branch for each backup", item(command, "destinationText").text)
        self.assertFalse(self.push(command).executeFailed)
        self.assertTrue(any(b.startswith("fusion-export/") for b in self.remote_branches()))
        self.assertNotIn("historyMode", {k for k, v in self.profile("Designs").items() if v == "single"})
        self.assertEqual(self.profile("Designs")["historyMode"], "snapshot")

    def test_switching_to_separate_branches_is_saved(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        change_input(command, "snapshotMode", value=True)
        self.assertTrue(item(command, "branchFormatConfig").isVisible)
        self.assertFalse(item(command, "targetBranch").isVisible)
        self.assertFalse(self.push(command).executeFailed)
        self.assertEqual(self.profile("Designs")["historyMode"], "snapshot")
        self.assertTrue(any(b.startswith("fusion-export/") for b in self.remote_branches()))

    def test_unsaved_changes_are_shown_and_recorded(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design().parentDocument.isModified = True
        command = self.open_dialog()
        self.assertIn("v1 with unsaved changes", item(command, "designStatus").text)
        self.assertIn("doesn't until you save", item(command, "designStatus").text)
        self.push(command)
        self.assertIn("- **Fusion version:** v1 with unsaved changes",
                      self.history("main", "designs/Bracket/HISTORY.md"))


class LinkTests(Base):
    LINK = "https://github.com/acme/designs/tree/main/designs/Bracket"

    def setUp(self):
        super().setUp()
        self.seed({"Designs": self.single_profile(url=self.pretend_the_folder_is_on_github())},
                  meta={"lastSelectedRepo": "Designs"})
        self.design()

    def test_yes_opens_the_design_folder_on_github(self):
        command = self.open_dialog()
        self.answer(YES)
        self.push(command)
        self.assertIn(LINK_QUESTION, self.ui.questions[-1])
        self.opened_urls.assert_called_once_with(self.LINK)

    def test_no_copies_the_link(self):
        command = self.open_dialog()
        self.answer(NO)
        self.push(command)
        self.assertEqual(self.copied, [self.LINK])
        self.assertIn("The link is on the clipboard", self.last_message())
        self.opened_urls.assert_not_called()

    def test_a_failed_copy_shows_the_link_to_copy_by_hand(self):
        command = self.open_dialog()
        self.answer(NO)
        with mock.patch("github_links.copy_to_clipboard", return_value=False):
            self.push(command)
        self.assertEqual(self.ui.input_prompts[-1].split(" (")[0], "Copy this link")

    def test_no_link_question_without_a_web_address(self):
        self.seed({"Local": self.single_profile(url="")}, meta={"lastSelectedRepo": "Local"})
        command = self.open_dialog()
        self.push(command)
        self.assertNotIn(LINK_QUESTION, self.last_message())
        self.assertIn("Backed up", self.last_message())


class CheckMySetupTests(Base):
    def test_a_saved_repository_is_checked_including_the_connection(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        command = self.open_dialog()
        click(command, "checkSetup")
        # The connection test can be cancelled too (audit IA-01).
        checking = [p for p in self.ui.progress_dialogs if "Checking your setup…" in p.shown]
        self.assertEqual([p.isCancelButtonShown for p in checking], [True])
        self.wait_for_push()
        report = self.last_message()
        self.assertTrue(report.startswith("Check My Setup"), report)
        self.assertIn("[OK] Git ", report)
        self.assertIn("[OK] The local folder for 'Designs' is ready.", report)
        self.assertIn("GitHub accepted the sign-in. The repository is empty.", report)
        self.assertEqual(self.remote_branches(), [])  # nothing was pushed or changed

    def test_a_connection_failure_is_explained(self):
        core.git_run(self.work, "remote", "set-url", "origin", self.base + "/missing.git")
        self.seed({"Designs": self.single_profile(url="")}, meta={"lastSelectedRepo": "Designs"})
        command = self.open_dialog()
        click(command, "checkSetup")
        self.wait_for_push()
        self.assertIn("[Problem] GitHub couldn't find the repository", self.last_message())

    def test_setup_is_checked_locally_before_a_repository_exists(self):
        command = self.open_dialog()
        click(command, "checkSetup")
        report = self.last_message()
        self.assertIn("[OK] Git ", report)
        self.assertIn("The connection to GitHub wasn't tested.", report)

    def test_first_run_reports_a_missing_git_at_once(self):
        missing = setup_check.Check(setup_check.PROBLEM, "Git was not found on this computer.")
        with mock.patch.object(setup_check, "check_git", return_value=missing):
            self.open_dialog()
        self.assertIn("Before your first backup", self.last_message())
        self.assertIn("[Problem] Git was not found", self.last_message())

    def test_no_first_run_report_for_returning_users(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        missing = setup_check.Check(setup_check.PROBLEM, "Git was not found on this computer.")
        with mock.patch.object(setup_check, "check_git", return_value=missing):
            self.open_dialog()
        self.assertEqual(self.ui.messages, [])


class DesignFolderOwnershipTests(Base):
    """Risk R-24: two saved repositories for one GitHub repository."""

    def test_two_profiles_never_share_a_folder_between_different_designs(self):
        self.seed({"A": self.single_profile(), "B": self.single_profile()}, meta={"lastSelectedRepo": "A"})
        self.design("Bracket", "urn:adsk:first-bracket")
        self.push(self.open_dialog())
        # Through B, a *different* design that is also called Bracket.
        self.seed({}, meta={"lastSelectedRepo": "B"})
        self.design("Bracket", "urn:adsk:second-bracket")
        self.push(self.open_dialog())
        files = self.remote_files("main")
        self.assertIn("designs/Bracket/Bracket.step", files)
        self.assertIn("designs/Bracket (2)/Bracket.step", files)
        self.assertEqual(self.profile("B")["designs"]["urn:adsk:second-bracket"]["folder"], "Bracket (2)")
        self.assertIn("this design's folder is 'Bracket (2)'", self.last_message())
        first = self.history("main", "designs/Bracket/HISTORY.md")
        second = self.history("main", "designs/Bracket (2)/HISTORY.md")
        self.assertEqual(first.count("## "), 1)
        self.assertEqual(second.count("## "), 1)
        # The first design pushed through B finds its own folder again.
        self.design("Bracket", "urn:adsk:first-bracket")
        self.push(self.open_dialog())
        self.assertEqual(self.history("main", "designs/Bracket/HISTORY.md").count("## "), 2)
        self.assertEqual(self.profile("B")["designs"]["urn:adsk:first-bracket"]["folder"], "Bracket")

    def seed(self, repositories, meta=None):
        if repositories:
            return super().seed(repositories, meta)
        # Only change the last selected repository.
        from settings_store import SettingsStore

        store = SettingsStore(self.settings_path)
        store.load()
        store.meta.update(meta or {})
        store.save()


class LiveRunOf097Tests(Base):
    """Found in the formal run of 0.9.7 in real Fusion (DEF-009, DEF-012, DEF-013)."""

    def backed_up_once(self, **profile):
        self.seed({"Designs": self.single_profile(**profile)}, meta={"lastSelectedRepo": "Designs"})
        self.design("Bracket", "urn:adsk:first-bracket")
        self.assertFalse(self.push(self.open_dialog()).executeFailed, self.ui.texts())

    def test_saves_to_names_the_folder_a_renamed_design_keeps(self):
        self.backed_up_once()
        self.design("Clamp", "urn:adsk:first-bracket")  # renamed in Fusion
        command = self.open_dialog()
        shown = item(command, "destinationText").text
        self.assertIn("the repository's main branch › designs/Bracket/", shown)
        self.assertNotIn("Clamp", shown)
        self.assertFalse(self.push(command).executeFailed, self.ui.texts())
        self.assertIn("Saved to: main › designs/Bracket/", self.last_message())

    def test_saves_to_names_the_numbered_folder_of_another_design_with_the_same_name(self):
        self.backed_up_once()
        self.design("Bracket", "urn:adsk:second-bracket")
        command = self.open_dialog()
        self.assertIn("the repository's main branch › designs/Bracket (2)/", item(command, "destinationText").text)
        # Saying where it will go records nothing.
        self.assertNotIn("urn:adsk:second-bracket", self.profile("Designs")["designs"])
        self.assertFalse(self.push(command).executeFailed, self.ui.texts())
        self.assertIn("Saved to: main › designs/Bracket (2)/", self.last_message())

    def test_saves_to_follows_the_selected_repository(self):
        self.backed_up_once()
        self.seed({"Other": self.single_profile()})
        self.design("Clamp", "urn:adsk:first-bracket")
        command = self.open_dialog()
        self.assertIn("designs/Bracket/", item(command, "destinationText").text)
        select_item(command, "repoSelector", "Other")  # never backed up there: named as it is now
        self.assertIn("designs/Clamp/", item(command, "destinationText").text)

    def test_saves_to_names_the_branch_typed_in_use_this_branch_instead(self):
        self.seed({"Designs": self.work_profile(publicationNoticeAccepted=True)}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        self.assertIn("a new branch for each backup › ", item(command, "destinationText").text)
        change_input(command, "branchPreview", value="fusion-backups")
        shown = item(command, "destinationText").text
        self.assertIn("fusion-backups › ", shown)
        self.assertNotIn("a new branch for each backup", shown)
        change_input(command, "branchPreview", value="")
        self.assertIn("a new branch for each backup › ", item(command, "destinationText").text)

    def test_a_new_repository_starts_with_empty_address_name_and_its_own_folder(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        command = self.open_dialog()
        self.assertEqual(item(command, "repoPath").value, self.work)  # the saved repository's, for Edit
        select_item(command, "repoSelector", push_dialog.ADD_NEW_OPTION)
        self.assertEqual(item(command, "gitUrl").value, "")
        self.assertEqual(item(command, "newRepoName").value, "")
        self.assertNotEqual(os.path.normcase(item(command, "repoPath").value), os.path.normcase(self.work))
        self.describe(command)
        self.assertFalse(ok_enabled(command))  # nothing to back up to yet

    def test_after_removing_a_repository_nothing_is_ready_to_go_to_another_one(self):
        self.seed({"Designs": self.single_profile(), "Zebra": self.single_profile()},
                  meta={"lastSelectedRepo": "Zebra"})
        self.design()
        command = self.open_dialog()
        self.describe(command, "A note written for Zebra")
        self.assertTrue(ok_enabled(command))
        self.answer(YES)
        click(command, "removeRepo")
        self.assertIsNone(self.profile("Zebra"))
        self.assertEqual([i.name for i in item(command, "repoSelector").listItems if i.isSelected], ["Designs"])
        self.assertEqual(item(command, "commitMsgPush").value, "")
        self.assertFalse(ok_enabled(command))
        self.assertIn("'Zebra' was removed from the add-in.", self.last_message())
        self.assertIn("'Designs' is now selected.", self.last_message())


class DialogLayoutTests(Base):
    """DEF-004, found in Fusion with 0.9.4: the dialog was cramped and its labels cut off.

    Checked here: what the add-in asks Fusion for (size, groups, which inputs
    are shown). How the dialog then looks is a live check
    (tests/live/RETEST_0_9_5.md).
    """

    def saved(self):
        self.seed({"Designs": self.single_profile()}, meta={"lastSelectedRepo": "Designs"})
        self.design()
        return self.open_dialog()

    def shown_in(self, command, group_id):
        return [i.id for i in item(command, group_id).children.items if i.isVisible]

    def test_the_dialog_asks_fusion_for_a_usable_size(self):
        command = self.saved()
        self.assertEqual(command.dialogInitialSize, push_dialog.DIALOG_INITIAL_SIZE)
        self.assertEqual(command.dialogMinimumSize, push_dialog.DIALOG_MINIMUM_SIZE)
        (width, height), (least_width, least_height) = command.dialogInitialSize, command.dialogMinimumSize
        self.assertGreaterEqual(width, 500)  # room for the longest labels beside an address
        self.assertLessEqual(height, 640)  # fits a 1366 x 768 screen
        self.assertLessEqual(least_width, width)
        self.assertLessEqual(least_height, height)

    def test_a_fusion_that_cannot_size_a_dialog_still_opens_it(self):
        with mock.patch.object(adsk.core.Command, "setDialogInitialSize", side_effect=RuntimeError("not here")), \
                mock.patch.object(adsk.core.Command, "setDialogMinimumSize", side_effect=RuntimeError("not here")):
            command = self.saved()
        self.assertIsNone(command.dialogInitialSize)
        self.assertEqual(self.ui.messages, [])  # no error was reported
        change_input(command, "commitMsgPush", value="holes 5 mm")
        self.assertTrue(ok_enabled(command))

    def test_the_everyday_dialog_is_the_design_the_repository_and_the_note(self):
        command = self.saved()
        top = command.commandInputs.items
        self.assertEqual([i.id for i in top], [
            "designStatus", "repoGroup", "commitMsgPush", "exportGroup", "validationSummary",
            "manageGroup", "flowGroup", "logGroup"])
        self.assertEqual({i.id: i.isExpanded for i in top if i.id.endswith("Group")}, {
            "repoGroup": True, "exportGroup": False, "manageGroup": False, "flowGroup": False, "logGroup": False})
        self.assertEqual(self.shown_in(command, "repoGroup"), ["repoSelector", "destinationText"])

    def test_the_repository_buttons_have_a_group_of_their_own(self):
        command = self.saved()
        self.assertEqual(item(command, "manageGroup").name, "Manage repository")
        self.assertEqual(self.shown_in(command, "manageGroup"), ["checkSetup", "editRepo", "removeRepo"])
        click(command, "editRepo")
        self.assertEqual(self.shown_in(command, "manageGroup"), [
            "checkSetup", "editRepo", "removeRepo",
            "editRepoName", "editGitUrl", "editRepoPath", "editBrowse", "saveRepoEdit"])
        self.assertEqual(item(command, "editRepoName").value, "Designs")

    def test_a_new_repository_opens_the_group_for_check_my_setup(self):
        command = self.open_dialog()  # nothing saved yet
        self.assertTrue(item(command, "manageGroup").isExpanded)
        self.assertEqual(self.shown_in(command, "manageGroup"), ["checkSetup"])
        command = self.saved()
        self.assertFalse(item(command, "manageGroup").isExpanded)
        select_item(command, "repoSelector", push_dialog.ADD_NEW_OPTION)
        self.assertTrue(item(command, "manageGroup").isExpanded)
        self.assertEqual(self.shown_in(command, "manageGroup"), ["checkSetup"])

    def test_the_first_backup_steps_are_one_to_a_line_above_the_fields(self):
        command = self.open_dialog()
        steps = item(command, "helpText")
        self.assertTrue(steps.isVisible)
        self.assertTrue(steps.isFullWidth)
        lines = steps.text.split("<br />")
        self.assertEqual(lines[0], "<b>First backup</b>")
        self.assertEqual([line[:2] for line in lines[1:4]], ["1.", "2.", "3."])
        self.assertEqual(lines[4], "Check My Setup, under Manage repository, tests everything first.")
        self.assertGreater(steps.numRows, len(lines))  # a line may wrap in a narrow dialog
        order = [i.id for i in item(command, "repoGroup").children.items]
        self.assertLess(order.index("helpText"), order.index("gitUrl"))
        self.assertFalse(item(self.saved(), "helpText").isVisible)

    def test_a_status_line_with_nothing_to_say_takes_no_room(self):
        command = self.saved()
        for status in ("repoValidationStatus", "gitValidationStatus", "conversionStatus", "flowValidationStatus"):
            self.assertFalse(item(command, status).isVisible, status)
        flow = item(command, "flowValidationStatus")
        change_input(command, "exportSubfolder", value="../outside")
        self.assertTrue(flow.isVisible)
        self.assertIn("Design folders go in:", flow.text)
        change_input(command, "exportSubfolder", value="designs")
        self.assertFalse(flow.isVisible)
        self.assertEqual(flow.text, "")

    def test_the_status_lines_of_a_new_repository_show_when_they_speak(self):
        command = self.open_dialog()
        conversion = item(command, "conversionStatus")
        self.assertFalse(conversion.isVisible)
        change_input(command, "gitUrl", value="github.com/acme/designs")
        self.assertTrue(conversion.isVisible)
        self.assertIn("Will use: https://github.com/acme/designs.git", conversion.text)
        folder = item(command, "repoValidationStatus")
        self.assertTrue(folder.isVisible)
        self.assertTrue(folder.text)
        change_input(command, "gitUrl", value="")
        self.assertFalse(conversion.isVisible)
        # Chosen again later, a saved repository shows none of them.
        command = self.saved()
        select_item(command, "repoSelector", push_dialog.ADD_NEW_OPTION)
        self.assertTrue(item(command, "repoValidationStatus").isVisible)
        select_item(command, "repoSelector", "Designs")
        for status in ("repoValidationStatus", "gitValidationStatus", "conversionStatus"):
            self.assertFalse(item(command, status).isVisible, status)


if __name__ == "__main__":
    unittest.main()
