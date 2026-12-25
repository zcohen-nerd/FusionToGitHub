"""SIMULATED adsk.core: application, user interface, commands and command inputs.

Simulation only (see the package docstring). Deliberately strict where real
Fusion is strict and silent failures would hide bugs: adding two inputs with
the same id to one command raises, as does adding a toolbar control whose id
already exists in a panel; events hold their handlers weakly; input values
have Fusion's types; and the UI may only be used from the thread that
created the Application ("Fusion's main thread"). Custom events fired from
any thread are queued and only delivered by ``Application.process_events``,
which a test calls on the main thread, as Fusion's message loop would.
"""

import queue
import threading
import time
import weakref
from collections import deque


# -- Fusion's main thread -------------------------------------------------------

_MAIN = {"thread": threading.get_ident(), "violations": []}


def _on_main_thread(what):
    """Record and refuse a UI call made from a thread other than Fusion's main thread."""
    if threading.get_ident() != _MAIN["thread"]:
        _MAIN["violations"].append(f"{what} called from thread {threading.current_thread().name}")
        raise RuntimeError(f"Fusion API '{what}' called from a worker thread")


# -- enums --------------------------------------------------------------------


class DropDownStyles:
    LabeledIconDropDownStyle = 0
    CheckBoxDropDownStyle = 1
    TextListDropDownStyle = 2


class MessageBoxButtonTypes:
    OKButtonType = 0
    OKCancelButtonType = 1
    RetryCancelButtonType = 2
    YesNoButtonType = 3
    YesNoCancelButtonType = 4


class DialogResults:
    DialogError = -1
    DialogOK = 0
    DialogCancel = 1
    DialogNo = 2
    DialogYes = 3


class LogLevels:
    InfoLogLevel = 0
    WarningLogLevel = 1
    ErrorLogLevel = 2


# -- events -------------------------------------------------------------------


class Event:
    """Holds handlers by weak reference, as Fusion does: an add-in must keep its own."""

    def __init__(self):
        self._refs = []

    @property
    def handlers(self):
        return [h for h in (ref() for ref in self._refs) if h is not None]

    def add(self, handler):
        if handler in self.handlers:
            return False
        self._refs.append(weakref.ref(handler))
        return True

    def remove(self, handler):
        for ref in list(self._refs):
            if ref() is handler:
                self._refs.remove(ref)
                return True
        return False

    def fire(self, args):
        for handler in self.handlers:
            handler.notify(args)


# What a test can make Application.fireCustomEvent do (see there).
FIRE_FALSE_BUT_QUEUED = "false-but-queued"
FIRE_FALSE_NOT_QUEUED = "false-not-queued"
FIRE_RAISES = "raises"


class CustomEvent(Event):
    def __init__(self, event_id):
        super().__init__()
        self.eventId = event_id


class CustomEventHandler:
    def __init__(self):
        pass


class CustomEventArgs:
    def __init__(self, event, additional_info):
        self.firingEvent = event
        self.additionalInfo = additional_info


class ValidateInputsEventHandler:
    def __init__(self):
        pass


class ValidateInputsEventArgs:
    def __init__(self, command, inputs):
        self.firingEvent = None
        self.inputs = inputs
        self.areInputsValid = True


class CommandCreatedEventHandler:
    def __init__(self):
        pass


class InputChangedEventHandler:
    def __init__(self):
        pass


class CommandEventHandler:
    def __init__(self):
        pass


class CommandCreatedEventArgs:
    def __init__(self, command):
        self.command = command


class InputChangedEventArgs:
    def __init__(self, changed_input, inputs):
        self.input = changed_input
        self.inputs = inputs


class CommandEventArgs:
    def __init__(self, command):
        self.command = command
        self.executeFailed = False
        self.executeFailedMessage = ""


# -- command inputs -----------------------------------------------------------


class CommandInput:
    # Real Fusion raises when a deleted input is used; so does this stand-in,
    # so a stale reference kept after deleteMe() can't pass a test.
    _ALWAYS_USABLE = frozenset({"isValid", "id", "deleteMe"})

    def __getattribute__(self, name):
        if not name.startswith("_") and name not in CommandInput._ALWAYS_USABLE:
            if not object.__getattribute__(self, "__dict__").get("isValid", True):
                raise RuntimeError(f"input '{object.__getattribute__(self, 'id')}' was deleted and can't be used")
        return object.__getattribute__(self, name)

    def __setattr__(self, name, value):
        if not name.startswith("_") and name not in CommandInput._ALWAYS_USABLE:
            if not self.__dict__.get("isValid", True):
                raise RuntimeError(f"input '{self.__dict__.get('id')}' was deleted and can't be changed")
        object.__setattr__(self, name, value)

    def __init__(self, registry, input_id, name):
        self._registry = registry
        self.id = input_id
        self.name = name
        self.isVisible = True
        self.isEnabled = True
        self.isFullWidth = False
        self.tooltip = ""
        self.isValid = True
        self.parentList = None

    def deleteMe(self):  # noqa: N802
        if not self.isValid:
            raise RuntimeError(f"input '{self.id}' was already deleted")
        self.isValid = False
        self._registry.pop(self.id, None)
        if self.parentList is not None and self in self.parentList:
            self.parentList.remove(self)
        return True


class StringValueCommandInput(CommandInput):
    def __init__(self, registry, input_id, name, value):
        super().__init__(registry, input_id, name)
        self.value = value
        self.isPassword = False
        self.isReadOnly = False

    def __setattr__(self, name, value):
        # Fusion's StringValueCommandInput.value is a str; anything else raises.
        if name == "value" and not isinstance(value, str):
            raise TypeError(f"StringValueCommandInput.value must be str, not {type(value).__name__}")
        super().__setattr__(name, value)


class BoolValueCommandInput(CommandInput):
    def __init__(self, registry, input_id, name, is_check_box, resource, value):
        super().__init__(registry, input_id, name)
        self.isCheckBox = is_check_box
        self.value = value

    def __setattr__(self, name, value):
        if name == "value" and not isinstance(value, bool):
            raise TypeError(f"BoolValueCommandInput.value must be bool, not {type(value).__name__}")
        super().__setattr__(name, value)


class TextBoxCommandInput(CommandInput):
    def __init__(self, registry, input_id, name, text, rows, read_only):
        super().__init__(registry, input_id, name)
        self.text = text
        self.numRows = rows
        self.isReadOnly = read_only

    @property
    def formattedText(self):  # noqa: N802
        return self.text


class ListItem:
    def __init__(self, owner, name, selected, icon):
        self._owner = owner
        self.name = name
        self._selected = False
        self.icon = icon
        self.isSelected = selected

    @property
    def isSelected(self):  # noqa: N802
        return self._selected

    @isSelected.setter
    def isSelected(self, value):  # noqa: N802
        value = bool(value)
        if value and self._owner.single_select:
            for item in self._owner.items:
                if item is not self:
                    item._selected = False
        self._selected = value


class ListItems:
    def __init__(self, single_select):
        self.single_select = single_select
        self.items = []

    def add(self, name, is_selected, icon=""):
        item = ListItem(self, name, False, icon)
        self.items.append(item)
        item.isSelected = is_selected
        return item

    def item(self, index):
        return self.items[index]

    @property
    def count(self):
        return len(self.items)

    def clear(self):
        self.items = []
        return True

    def __iter__(self):
        return iter(list(self.items))


class DropDownCommandInput(CommandInput):
    def __init__(self, registry, input_id, name, style):
        super().__init__(registry, input_id, name)
        self.dropDownStyle = style
        self.listItems = ListItems(single_select=style != DropDownStyles.CheckBoxDropDownStyle)

    @property
    def selectedItem(self):  # noqa: N802
        for item in self.listItems.items:
            if item.isSelected:
                return item
        return None


class TableCommandInput(CommandInput):
    def __init__(self, registry, input_id, name, columns, ratio):
        super().__init__(registry, input_id, name)
        self.numberOfColumns = columns
        self.columnRatio = ratio
        self.cells = {}
        self.maximumVisibleRows = 4
        self.columnSpacing = 1  # Autodesk: "defaults to 1" for a new table
        self.rowSpacing = 1

    def addCommandInput(self, command_input, row, column, row_span=0, column_span=0):  # noqa: N802
        if not command_input.isValid:
            raise RuntimeError("can't add a deleted input to a table")
        self.cells[(row, column)] = command_input
        return True

    def clear(self):
        # As in Fusion: rows are detached, the inputs themselves survive.
        self.cells = {}
        return True

    @property
    def rowCount(self):  # noqa: N802
        return len({row for row, _ in self.cells})


class GroupCommandInput(CommandInput):
    def __init__(self, registry, input_id, name):
        super().__init__(registry, input_id, name)
        self.isExpanded = True
        self.isEnabledCheckBoxDisplayed = False
        self.children = CommandInputs(registry)


class CommandInputs:
    """Inputs of one command. Ids are unique across the whole command, as in Fusion."""

    def __init__(self, registry=None):
        self._registry = registry if registry is not None else {}
        self.items = []

    def _add(self, command_input):
        if command_input.id in self._registry:
            raise RuntimeError(f"an input with id '{command_input.id}' already exists in this command")
        self._registry[command_input.id] = command_input
        self.items.append(command_input)
        command_input.parentList = self.items
        return command_input

    def addGroupCommandInput(self, input_id, name):  # noqa: N802
        return self._add(GroupCommandInput(self._registry, input_id, name))

    def addStringValueInput(self, input_id, name, initial_value=""):  # noqa: N802
        return self._add(StringValueCommandInput(self._registry, input_id, name, initial_value))

    def addBoolValueInput(self, input_id, name, is_check_box, resource_folder="", initial_value=False):  # noqa: N802
        return self._add(BoolValueCommandInput(self._registry, input_id, name, is_check_box, resource_folder, initial_value))

    def addTextBoxCommandInput(self, input_id, name, formatted_text, num_rows, is_read_only):  # noqa: N802
        return self._add(TextBoxCommandInput(self._registry, input_id, name, formatted_text, num_rows, is_read_only))

    def addDropDownCommandInput(self, input_id, name, drop_down_style):  # noqa: N802
        return self._add(DropDownCommandInput(self._registry, input_id, name, drop_down_style))

    def addTableCommandInput(self, input_id, name, number_of_columns, column_ratio):  # noqa: N802
        return self._add(TableCommandInput(self._registry, input_id, name, number_of_columns, column_ratio))

    def itemById(self, input_id):  # noqa: N802
        return self._registry.get(input_id)

    @property
    def count(self):
        return len(self.items)

    def item(self, index):
        return self.items[index]


# -- commands -------------------------------------------------------------------


class Command:
    """Only members Fusion's ``Command`` has. There is no ``isAutoTerminate`` in
    Fusion's API (audit IA-07): this stand-in doesn't pretend otherwise.

    ``isExecutedWhenPreEmpted`` is True by default, as Autodesk documents: when
    the user starts another command while this one's dialog is open and its
    inputs are valid, Fusion executes this command as if OK had been clicked.
    ``preempt()`` below plays the user starting another command.
    """

    def __init__(self, definition):
        self.parentCommandDefinition = definition
        self.commandInputs = CommandInputs()
        self.isAutoExecute = True
        self.isExecutedWhenPreEmpted = True
        self.inputChanged = Event()
        self.execute = Event()
        self.destroy = Event()
        self.validateInputs = Event()
        self.isTerminated = False
        # (width, height) as last set, or None: Fusion's own size.
        self.dialogInitialSize = None
        self.dialogMinimumSize = None

    def setDialogInitialSize(self, width, height):  # noqa: N802
        """"Sets the initial size of the dialog when it is first displayed." (Autodesk)"""
        self.dialogInitialSize = _dialog_size("setDialogInitialSize", width, height)
        return True

    def setDialogMinimumSize(self, width, height):  # noqa: N802
        """"Sets the minimum size for the dialog when resized to by the user." (Autodesk)"""
        self.dialogMinimumSize = _dialog_size("setDialogMinimumSize", width, height)
        return True


def _dialog_size(method, width, height):
    for label, value in (("width", width), ("height", height)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"Command.{method} {label} must be an int, not {type(value).__name__}")
    return (width, height)


class CommandDefinition:
    def __init__(self, collection, def_id, name, tooltip, resource_folder):
        self._collection = collection
        self.id = def_id
        self.name = name
        self.tooltip = tooltip
        self.resourceFolder = resource_folder
        self.commandCreated = Event()
        self.isValid = True

    def deleteMe(self):  # noqa: N802
        self.isValid = False
        self._collection.items.pop(self.id, None)
        return True

    def execute(self, input=None):  # noqa: A002 - Fusion's name
        """Start the command, as a click on its button does.

        Not at once: the command starts when the code that asked has
        returned (assumption 37). ``start_pending_commands`` plays that.
        """
        if not self.isValid:
            raise RuntimeError("the command definition has been deleted")
        _PENDING_COMMANDS.append(self)
        return True


class CommandDefinitions:
    def __init__(self):
        self.items = {}

    def itemById(self, def_id):  # noqa: N802
        return self.items.get(def_id)

    def addButtonDefinition(self, def_id, name, tooltip, resource_folder=""):  # noqa: N802
        if def_id in self.items:
            raise RuntimeError(f"command definition '{def_id}' already exists")
        definition = CommandDefinition(self, def_id, name, tooltip, resource_folder)
        self.items[def_id] = definition
        return definition

    @property
    def count(self):
        return len(self.items)


# -- toolbars -------------------------------------------------------------------


class ToolbarControl:
    def __init__(self, controls, control_id):
        self._controls = controls
        self.id = control_id
        self.isValid = True
        self.isVisible = True

    def deleteMe(self):  # noqa: N802
        self.isValid = False
        self._controls.items = [c for c in self._controls.items if c is not self]
        return True


class CommandControl(ToolbarControl):
    """What ``ToolbarControls.addCommand`` returns. Its id is its command definition's id."""

    def __init__(self, controls, definition):
        super().__init__(controls, definition.id)
        self.commandDefinition = definition
        self.isPromoted = False
        self.isPromotedByDefault = False


class ToolbarControls:
    # What addCommand does when the panel already has a control with that id:
    # "none" (Autodesk documents a null result on failure) or "raise". Which
    # one Fusion does for this case is not known; the add-in handles both.
    duplicate_command = "none"

    def __init__(self):
        self.items = []

    def addCommand(self, commandDefinition, positionID="", isBefore=True):  # noqa: N802, N803
        """Autodesk's signature: there is no id argument. "The ID of the created
        command control is inherited from the associated command definition";
        *positionID* names an existing control to place the new one beside.

        Until 0.9.3 this stand-in took a control id as its second argument,
        which hid that the add-in's own "control id" was never the id of any
        control in Fusion. What Fusion does with a *positionID* that matches no
        control isn't documented; versions 0.3-0.9.2 passed one and got their
        button, so the stand-in adds the control at the end.
        """
        if self.itemById(commandDefinition.id):
            if self.duplicate_command == "none":
                return None
            raise RuntimeError(f"a control with id '{commandDefinition.id}' already exists in this panel")
        control = CommandControl(self, commandDefinition)
        reference = self.itemById(positionID) if positionID else None
        if reference is None:
            self.items.append(control)
        else:
            self.items.insert(self.items.index(reference) + (0 if isBefore else 1), control)
        return control

    def itemById(self, control_id):  # noqa: N802
        for control in self.items:
            if control.id == control_id:
                return control
        return None

    @property
    def count(self):
        return len(self.items)

    def item(self, index):
        return self.items[index]


class ToolbarPanel:
    def __init__(self, panel_id, name):
        self.id = panel_id
        self.name = name
        self.controls = ToolbarControls()


class ToolbarPanels:
    def __init__(self, panels=()):
        self.items = list(panels)

    def itemById(self, panel_id):  # noqa: N802
        for panel in self.items:
            if panel.id == panel_id:
                return panel
        return None

    @property
    def count(self):
        return len(self.items)

    def item(self, index):
        return self.items[index]


class Workspace:
    def __init__(self, workspace_id, panels):
        self.id = workspace_id
        self.toolbarPanels = panels


class Workspaces:
    def __init__(self, workspaces=()):
        self.items = list(workspaces)

    def itemById(self, workspace_id):  # noqa: N802
        for workspace in self.items:
            if workspace.id == workspace_id:
                return workspace
        return None


# -- dialogs --------------------------------------------------------------------


class FolderDialog:
    def __init__(self, ui):
        self._ui = ui
        self.title = ""
        self.folder = ""
        self.initialDirectory = ""

    def showDialog(self):  # noqa: N802
        self._ui.prompt_opened("the folder dialog")
        if self._ui.folder_answers:
            self.folder = self._ui.folder_answers.popleft()
            return DialogResults.DialogOK
        return DialogResults.DialogCancel


class ProgressDialog:
    """``show(title, message, minimumValue, maximumValue, delay)``: the last one is a
    delay in seconds before the dialog appears, not a value. ``wasCancelled``
    becomes True when the user presses Cancel (``press_cancel`` in tests).

    ``isCancelButtonShown`` is **False by default**, as Autodesk documents
    ("Gets and sets if the cancel button is included in the dialog. This is
    false by default."): a dialog has no Cancel button, and ``wasCancelled``
    can never become True, until the add-in sets it. Until 0.9.3 this fake
    defaulted to True, which hid that the add-in never set it (audit IA-01).
    """

    def __init__(self):
        object.__setattr__(self, "_ready", False)
        self.isShowing = False
        self.message = ""
        self.title = ""
        self.progressValue = 0
        self.minimumValue = 0
        self.maximumValue = 0
        self.cancelButtonText = "Cancel"
        self.isCancelButtonShown = False
        self.isBackgroundTranslucent = False  # the documented name (audit BUG-09)
        self.wasCancelled = False
        self.shown = []
        self.messages = []
        object.__setattr__(self, "_ready", True)

    def __setattr__(self, name, value):
        if self.__dict__.get("_ready"):
            _on_main_thread(f"ProgressDialog.{name}")
            if name == "message":
                self.messages.append(value)
        object.__setattr__(self, name, value)

    def show(self, title, message, minimum, maximum, delay=0):
        _on_main_thread("ProgressDialog.show")
        for label, value in (("minimumValue", minimum), ("maximumValue", maximum), ("delay", delay)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"ProgressDialog.show {label} must be an int, not {type(value).__name__}")
        self.isShowing = True
        self.title = title
        self.message = message
        self.minimumValue, self.maximumValue = minimum, maximum
        self.progressValue = minimum
        self.shown.append(message)
        return True

    def hide(self):
        _on_main_thread("ProgressDialog.hide")
        self.isShowing = False
        return True

    # test helper
    def press_cancel(self):
        if not self.isShowing:
            raise AssertionError("the progress dialog isn't showing, so Cancel can't be pressed")
        if self.isCancelButtonShown is not True:
            raise AssertionError("the progress dialog has no Cancel button (isCancelButtonShown is False by "
                                 "default in Fusion), so Cancel can't be pressed")
        self.wasCancelled = True
        # Fusion takes the dialog off the screen when Cancel is pressed
        # (README assumption 38): what the add-in wants shown while it
        # stops, it has to show itself.
        self.isShowing = False


class UserInterface:
    """Records every message and answers questions from scripted queues.

    ``answers``: results for messageBox calls with Yes/No-type buttons. A
    question with no scripted answer is recorded in ``unscripted`` and gets
    ``DialogNo``, the cautious answer; the test harness fails any test that
    leaves unscripted questions or unused answers. ``input_answers``:
    (value, cancelled) tuples for inputBox. ``folder_answers``: folders the
    folder dialog "chooses".
    """

    def __init__(self):
        self.messages = []  # (text, title, buttons)
        self.questions = []  # text of messageBoxes that asked something
        self.answers = deque()
        self.unscripted = []
        self.input_answers = deque()
        self.input_prompts = []
        self.folder_answers = deque()
        # (text in the question, answer) used when no answer is scripted;
        # for questions a test doesn't care about, such as "Open it on GitHub?".
        self.auto_answers = []
        self.progress_dialogs = []
        # Progress windows found in the way of a prompt (prompt_opened).
        self.prompt_overlaps = []
        self.commandDefinitions = CommandDefinitions()
        utilities = ToolbarPanel("SolidUtilitiesAddinsPanel", "ADD-INS")
        scripts = ToolbarPanel("SolidScriptsAddinsPanel", "Scripts")
        self.allToolbarPanels = ToolbarPanels([utilities, scripts])
        self.workspaces = Workspaces([Workspace("FusionSolidEnvironment", ToolbarPanels([utilities, scripts]))])

    def messageBox(self, text, title="", buttons=MessageBoxButtonTypes.OKButtonType, icon=0):  # noqa: N802
        _on_main_thread("messageBox")
        self.prompt_opened(text)
        self.messages.append((text, title, buttons))
        # Simulation of a modal message box that keeps Fusion's message loop
        # running, so other events are delivered while it is open (assumed
        # possible in real Fusion; see README). One-shot: set by a test.
        while_open, self.while_message_box_open = getattr(self, "while_message_box_open", None), None
        if while_open is not None:
            while_open()
        if buttons == MessageBoxButtonTypes.OKButtonType:
            return DialogResults.DialogOK
        self.questions.append(text)
        if self.answers:
            return self.answers.popleft()
        for marker, answer in self.auto_answers:
            if marker in text:
                return answer
        self.unscripted.append(text)
        return DialogResults.DialogNo

    def inputBox(self, prompt, title="", default_value=""):  # noqa: N802
        _on_main_thread("inputBox")
        self.prompt_opened(prompt)
        self.input_prompts.append(prompt)
        if self.input_answers:
            return self.input_answers.popleft()
        return ("", True)

    def createFolderDialog(self):  # noqa: N802
        return FolderDialog(self)

    def createProgressDialog(self):  # noqa: N802
        _on_main_thread("createProgressDialog")
        dialog = ProgressDialog()
        self.progress_dialogs.append(dialog)
        return dialog

    # test helpers ------------------------------------------------------------

    def prompt_opened(self, what):
        """Something that waits for the user is opening: note a progress window in its way.

        Not a simulation of what Fusion draws. It checks the add-in's own
        rule, made after 0.9.4 showed a progress window over a question in
        Fusion (DEF-002): when a prompt opens, no progress window is on
        screen, and none has been left hidden part-way (every window that
        was shown has had its bar finished before it was hidden). The test
        harness fails any test that leaves an entry here.
        """
        first_line = (str(what).splitlines() or [""])[0][:70]
        for dialog in self.progress_dialogs:
            if dialog.isShowing:
                self.prompt_overlaps.append(
                    f"'{first_line}' opened while the progress window '{dialog.message}' was on screen")
            elif dialog.shown and dialog.progressValue < dialog.maximumValue:
                self.prompt_overlaps.append(
                    f"'{first_line}' opened after the progress window '{dialog.shown[-1]}' was hidden part-way "
                    f"({dialog.progressValue} of {dialog.maximumValue})")

    def texts(self):
        return [text for text, _, _ in self.messages]

    def open_command(self, def_id):
        """Simulate the user clicking the button: create a command, fire commandCreated."""
        definition = self.commandDefinitions.itemById(def_id)
        if definition is None:
            raise AssertionError(f"no command definition '{def_id}'")
        command = Command(definition)
        definition.commandCreated.fire(CommandCreatedEventArgs(command))
        return command


class Application:
    _instance = None

    def __init__(self):
        # The thread that creates the Application plays Fusion's main thread.
        _MAIN["thread"] = threading.get_ident()
        _MAIN["violations"] = []
        self.userInterface = UserInterface()
        self._active_product = None
        self.logs = []
        self._custom_events = {}
        self.duplicate_custom_event = "none"  # or "raise"; see registerCustomEvent
        self.custom_event_fault = None  # see fireCustomEvent
        self._queue = queue.Queue()

    @property
    def activeProduct(self):  # noqa: N802
        _on_main_thread("Application.activeProduct")
        return self._active_product

    @activeProduct.setter
    def activeProduct(self, value):  # noqa: N802
        self._active_product = value

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls):
        _PENDING_COMMANDS.clear()
        cls._instance = cls()
        return cls._instance

    @property
    def thread_violations(self):
        """UI calls made from a thread other than the main one (each one raised)."""
        return list(_MAIN["violations"])

    def log(self, message, level=None, log_type=None):
        _on_main_thread("Application.log")
        self.logs.append((message, level))

    # -- custom events ---------------------------------------------------------

    def registerCustomEvent(self, event_id):  # noqa: N802
        """Autodesk: "Returns the registered CustomEvent or null in the case of
        failure, which would typically be because the provided eventId is not
        unique." Whether Fusion's Python API returns None or raises for an id
        that is taken hasn't been observed, so tests choose with
        ``duplicate_custom_event`` ("none", the documented result, or "raise")
        and the add-in has to cope with both.
        """
        _on_main_thread("registerCustomEvent")
        if event_id in self._custom_events:
            if self.duplicate_custom_event == "none":
                return None
            raise RuntimeError(f"custom event '{event_id}' is already registered")
        event = CustomEvent(event_id)
        self._custom_events[event_id] = event
        return event

    def unregisterCustomEvent(self, event_id):  # noqa: N802
        _on_main_thread("unregisterCustomEvent")
        return self._custom_events.pop(event_id, None) is not None

    def fireCustomEvent(self, event_id, additional_info=""):  # noqa: N802
        """Safe from any thread. Queued: handlers run later, in process_events().

        Autodesk: "Returns true if the event was successfully added to the
        event queue." A test can make it misreport with
        ``custom_event_fault``, a callable ``(event_id, additional_info)``
        that returns None (as documented) or one of:

        - ``FIRE_FALSE_BUT_QUEUED``: returns False and delivers the event all
          the same. Seen in Fusion once, on 2026-12-06 (DEF-005), for the
          ``done`` message of a backup; for any other message it is an
          extrapolation.
        - ``FIRE_FALSE_NOT_QUEUED``: returns False and the event is lost,
          which is what the documentation's false means. Not seen in Fusion.
        - ``FIRE_RAISES``: raises. Not documented and not seen; the add-in
          has to survive it.

        The callable runs on the calling thread, so keep it thread-safe.
        """
        if event_id not in self._custom_events:
            return False
        fault = self.custom_event_fault
        mode = fault(event_id, additional_info) if fault is not None else None
        if mode == FIRE_RAISES:
            raise RuntimeError("fireCustomEvent failed (simulated)")
        if mode != FIRE_FALSE_NOT_QUEUED:
            self._queue.put((event_id, additional_info))
        return mode not in (FIRE_FALSE_BUT_QUEUED, FIRE_FALSE_NOT_QUEUED)

    @property
    def registered_custom_events(self):
        return sorted(self._custom_events)

    def process_events(self, timeout=0.0, until=None):
        """Deliver queued custom events on this (the main) thread, like Fusion's message loop.

        Without *until*: deliver what is queued, waiting up to *timeout* s for
        more. With *until*: keep delivering until ``until()`` is true; raise
        TimeoutError after *timeout* s. Returns the number delivered.
        """
        _on_main_thread("process_events")
        deadline = time.monotonic() + timeout
        delivered = 0
        while True:
            if until is not None and until():
                return delivered
            remaining = deadline - time.monotonic()
            if remaining <= 0 and (until is not None or self._queue.empty()):
                if until is not None:
                    raise TimeoutError(f"condition not met within {timeout} s ({delivered} events delivered)")
                return delivered
            try:
                event_id, info = self._queue.get(timeout=max(0.0, min(remaining, 0.05)))
            except queue.Empty:
                if until is None and remaining <= 0:
                    return delivered
                continue
            event = self._custom_events.get(event_id)
            if event is not None:  # unregistered since it was fired: dropped, as in Fusion
                event.fire(CustomEventArgs(event, info))
                delivered += 1


# -- simulated user actions -------------------------------------------------------


def _user_changed(command, changed):
    # Fusion fires inputChanged, then validateInputs, after a user edit.
    if command.isTerminated:
        raise AssertionError("the dialog has closed")
    command.inputChanged.fire(InputChangedEventArgs(changed, command.commandInputs))
    command.validateInputs.fire(ValidateInputsEventArgs(command, command.commandInputs))


def change_input(command, input_id, **attributes):
    """Set attributes on an input as the user would, then fire inputChanged and validateInputs."""
    changed = command.commandInputs.itemById(input_id)
    if changed is None:
        raise AssertionError(f"no input '{input_id}'")
    for key, value in attributes.items():
        setattr(changed, key, value)
    _user_changed(command, changed)
    return changed


def select_item(command, input_id, name):
    """Select a dropdown item by name, then fire inputChanged."""
    dropdown = command.commandInputs.itemById(input_id)
    for item in dropdown.listItems:
        if item.name == name:
            item.isSelected = True
            break
    else:
        raise AssertionError(f"'{name}' is not in '{input_id}'")
    _user_changed(command, dropdown)


def click(command, input_id):
    """Press a button (BoolValueInput used as a button)."""
    return change_input(command, input_id, value=True)


_PENDING_COMMANDS = []  # definitions whose execute() was called and that haven't started yet


def start_pending_commands():
    """Start the commands asked for with ``CommandDefinition.execute()``; returns the new commands."""
    started = []
    while _PENDING_COMMANDS:
        definition = _PENDING_COMMANDS.pop(0)
        if not definition.isValid:
            continue
        command = Command(definition)
        definition.commandCreated.fire(CommandCreatedEventArgs(command))
        started.append(command)
    return started


def _terminate(command):
    command.isTerminated = True
    command.destroy.fire(CommandEventArgs(command))


def ok_enabled(command):
    """Whether OK can be clicked: Fusion asks validateInputs, and OK is greyed out while it says no."""
    args = ValidateInputsEventArgs(command, command.commandInputs)
    command.validateInputs.fire(args)
    return bool(args.areInputsValid)


def press_ok(command):
    """Click OK: fire execute, then the command ends (destroy) and the dialog closes.

    It closes when ``executeFailed`` is set as well: seen in Fusion
    2707.1.38 on 2026-12-25, three times out of three (DEF-006; assumption
    6, which said the opposite until then). A command the execute handler
    asked for with ``CommandDefinition.execute()`` starts afterwards; it is
    returned as ``args.reopened`` (None if there was none).

    A user can't click a disabled OK button, so this fails the test when
    validateInputs says the inputs aren't valid. Returns the event args
    (check executeFailed).
    """
    if command.isTerminated:
        raise AssertionError("the dialog has closed")
    if not ok_enabled(command):
        raise AssertionError("OK is disabled: validateInputs says the inputs aren't valid")
    args = CommandEventArgs(command)
    command.execute.fire(args)
    _terminate(command)
    started = start_pending_commands()
    args.reopened = started[-1] if started else None
    return args


def press_cancel(command):
    """Close the dialog with Cancel: the command ends (destroy) without execute."""
    if command.isTerminated:
        raise AssertionError("the dialog has closed")
    _terminate(command)


def preempt(command):
    """The user starts another Fusion command while this one's dialog is open.

    Autodesk, on ``Command.isExecutedWhenPreEmpted``: "If true (the default),
    and all of the current inputs are valid, the command will be executed
    just the same as if the user clicked the OK button. If false, the command
    is terminated." The dialog is gone afterwards in every case; that this
    also holds when the execute handler sets ``executeFailed`` is the
    stand-in's assumption (the other command is starting). Returns the
    execute event's args, or None when execute wasn't fired.
    """
    if command.isTerminated:
        raise AssertionError("the dialog has closed")
    args = None
    if command.isExecutedWhenPreEmpted and ok_enabled(command):
        args = CommandEventArgs(command)
        command.execute.fire(args)
    _terminate(command)
    return args
