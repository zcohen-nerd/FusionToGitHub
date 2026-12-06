"""The simulated Fusion API agrees with what Autodesk documents, where the add-in depends on it.

Each fact below is a default or a signature stated in Autodesk's own
description of the member (the API definitions installed with Fusion, read on
2026-12-05; see tests/fakes/README.md, "Where each assumption comes from").
A stand-in that is kinder than Fusion hides defects: 0.9.2 shipped a Cancel
button that never existed because the stand-in showed one by default (audit
IA-01). These tests fail if a stand-in drifts from a documented fact again.

They can't show that Fusion behaves as documented; only Fusion can.
"""

import inspect
import unittest
from unittest import mock

import _paths  # noqa: F401
import adsk.core


def parameters(function):
    return [name for name in inspect.signature(function).parameters if name != "self"]


class DocumentedDefaults(unittest.TestCase):
    def setUp(self):
        self.app = adsk.core.Application.reset()
        self.ui = self.app.userInterface

    def test_a_progress_dialog_has_no_cancel_button_until_asked_for(self):
        progress = self.ui.createProgressDialog()
        self.assertIs(progress.isCancelButtonShown, False)  # "This is false by default."
        self.assertIs(progress.isBackgroundTranslucent, False)  # "This is false by default"
        self.assertEqual(progress.cancelButtonText, "Cancel")  # 'The default text label is "Cancel".'
        self.assertEqual(parameters(progress.show), ["title", "message", "minimum", "maximum", "delay"])

    def test_a_command_has_fusions_members_and_defaults(self):
        definition = self.ui.commandDefinitions.addButtonDefinition("C", "Name", "Tip", "")
        command = adsk.core.Command(definition)
        self.assertIs(command.isAutoExecute, True)  # "The default value for this property is true"
        self.assertIs(command.isExecutedWhenPreEmpted, True)  # "If true (the default)..."
        # Not a member of Fusion's Command (audit IA-07).
        self.assertFalse(hasattr(command, "isAutoTerminate"))

    def test_a_dialogs_size_is_a_width_and_a_height_in_whole_pixels(self):
        # "setDialogInitialSize(width: int, height: int) -> bool": "Sets the
        # initial size of the dialog when it is first displayed. If this is
        # not set, Fusion will use a default size for the dialog."
        # setDialogMinimumSize has the same signature. Read on 2026-12-06.
        definition = self.ui.commandDefinitions.addButtonDefinition("S", "Name", "Tip", "")
        command = adsk.core.Command(definition)
        self.assertIsNone(command.dialogInitialSize)  # Fusion's own size until set
        for setter in (command.setDialogInitialSize, command.setDialogMinimumSize):
            self.assertEqual(parameters(setter), ["width", "height"])
            self.assertIs(setter(500, 400), True)
            with self.assertRaises(TypeError):
                setter(500.0, 400)
        self.assertEqual(command.dialogInitialSize, (500, 400))
        self.assertEqual(command.dialogMinimumSize, (500, 400))

    def command_with_handlers(self, inputs_valid):
        definition = self.ui.commandDefinitions.addButtonDefinition("P", "Name", "Tip", "")
        command = adsk.core.Command(definition)
        seen = []
        handlers = [
            mock.Mock(notify=lambda args: setattr(args, "areInputsValid", inputs_valid)),
            mock.Mock(notify=lambda args: seen.append("execute")),
            mock.Mock(notify=lambda args: seen.append("destroy")),
        ]
        command.validateInputs.add(handlers[0])
        command.execute.add(handlers[1])
        command.destroy.add(handlers[2])
        self.addCleanup(handlers.clear)  # events hold handlers weakly: keep them until the test ends
        return command, seen

    def test_a_pre_empted_command_is_executed_unless_it_says_otherwise(self):
        # "Specifies what the behavior will be when a command is preempted by
        # the user executing another command. If true (the default), and all
        # of the current inputs are valid, the command will be executed just
        # the same as if the user clicked the OK button. If false, the
        # command is terminated."
        command, seen = self.command_with_handlers(inputs_valid=True)
        self.assertIsNotNone(adsk.core.preempt(command))
        self.assertEqual(seen, ["execute", "destroy"])

        command.parentCommandDefinition.deleteMe()
        command, seen = self.command_with_handlers(inputs_valid=False)
        self.assertIsNone(adsk.core.preempt(command))
        self.assertEqual(seen, ["destroy"])

        command.parentCommandDefinition.deleteMe()
        command, seen = self.command_with_handlers(inputs_valid=True)
        command.isExecutedWhenPreEmpted = False
        self.assertIsNone(adsk.core.preempt(command))
        self.assertEqual(seen, ["destroy"])
        self.assertTrue(command.isTerminated)

    def test_new_inputs_start_as_documented(self):
        inputs = adsk.core.CommandInputs()
        self.assertIs(inputs.addStringValueInput("s", "S", "").isPassword, False)
        self.assertIs(inputs.addTextBoxCommandInput("t", "T", "", 1, True).isFullWidth, False)
        table = inputs.addTableCommandInput("tb", "Table", 2, "1:1")
        self.assertEqual((table.maximumVisibleRows, table.columnSpacing, table.rowSpacing), (4, 1, 1))


class DocumentedSignatures(unittest.TestCase):
    def setUp(self):
        self.app = adsk.core.Application.reset()
        self.ui = self.app.userInterface
        self.controls = self.ui.allToolbarPanels.item(0).controls

    def test_a_toolbar_button_takes_its_command_definitions_id(self):
        # "The ID of the created command control is inherited from the
        # associated command definition." There is no id argument.
        self.assertEqual(parameters(self.controls.addCommand), ["commandDefinition", "positionID", "isBefore"])
        first = self.ui.commandDefinitions.addButtonDefinition("First", "First", "", "")
        second = self.ui.commandDefinitions.addButtonDefinition("Second", "Second", "", "")
        control = self.controls.addCommand(first)
        self.assertIsInstance(control, adsk.core.CommandControl)
        self.assertEqual(control.id, "First")
        self.assertIs(self.controls.itemById("First"), control)
        # positionID places the new button beside an existing one.
        self.controls.addCommand(second, "First", True)
        self.assertEqual([c.id for c in self.controls.items][-2:], ["Second", "First"])
        # One button per definition in a panel. Autodesk documents a null
        # result when a control can't be added; whether Fusion does that or
        # raises for this case isn't known, so the stand-in can do either.
        self.assertIsNone(self.controls.addCommand(first))
        with mock.patch.object(adsk.core.ToolbarControls, "duplicate_command", "raise"):
            with self.assertRaises(RuntimeError):
                self.controls.addCommand(first)
        self.assertEqual([c.id for c in self.controls.items].count("First"), 1)

    def test_an_unknown_position_never_becomes_the_buttons_id(self):
        definition = self.ui.commandDefinitions.addButtonDefinition("Mine", "Mine", "", "")
        control = self.controls.addCommand(definition, "Mine_Control")
        self.assertEqual(control.id, "Mine")
        self.assertIsNone(self.controls.itemById("Mine_Control"))

    def test_a_custom_event_id_can_be_registered_once(self):
        self.assertIsNotNone(self.app.registerCustomEvent("E"))
        # "Returns the registered CustomEvent or null in the case of failure,
        # which would typically be because the provided eventId is not unique."
        self.assertIsNone(self.app.registerCustomEvent("E"))
        self.assertIs(self.app.unregisterCustomEvent("E"), True)
        self.assertIsNotNone(self.app.registerCustomEvent("E"))

    def test_message_and_input_boxes(self):
        self.assertEqual(parameters(self.ui.messageBox), ["text", "title", "buttons", "icon"])
        self.assertEqual(parameters(self.ui.inputBox), ["prompt", "title", "default_value"])
        self.ui.input_answers.append(("typed", False))
        self.assertEqual(self.ui.inputBox("Prompt"), ("typed", False))  # (value, cancelled)


if __name__ == "__main__":
    unittest.main()
