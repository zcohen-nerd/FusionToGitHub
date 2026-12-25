# Simulated Fusion API (`tests/fakes/adsk`)

These are **test doubles, not Fusion**. They let `tests/unit/test_dialog.py`
and `tests/unit/test_addin_lifecycle.py` drive the add-in's real dialog and
lifecycle code outside Fusion. A passing test shows that the add-in's own
logic is right, *if* Fusion behaves the way these fakes assume. Each
assumption below must be confirmed in Fusion itself (see the manual
checklist in `tests/MANUAL_CHECKLIST.md`).

A stand-in that is kinder than Fusion hides defects. Two examples: until 0.9.3
the progress dialog here showed a Cancel button by default, which Fusion
doesn't (audit IA-01), and `addCommand` here took a control id, which Fusion's
doesn't (assumption 10). "Where each assumption comes from", at the end of
this file, says what each assumption rests on, and
`tests/unit/test_fake_contract.py` holds the stand-ins to the documented
facts.

## Assumptions about Fusion

1. Input ids are unique per command. Adding a second input with an existing id
   fails (the fake raises), and `deleteMe()` frees the id.
2. `TableCommandInput.clear()` detaches rows but doesn't delete their inputs.
   The 4-argument form `addTableCommandInput(id, name, columns, ratio)` exists.
3. A `TextListDropDownStyle` dropdown is single-select: selecting an item
   deselects the others. `CheckBoxDropDownStyle` is multi-select.
   `listItems.clear()` empties the list.
4. Changing an input's value from code does **not** fire `inputChanged`; only
   user actions do. The dialog refreshes itself after programmatic changes.
5. `StringValueCommandInput.isPassword = True` masks the field (dots).
6. **Contradicted in Fusion (DEF-006).** The dialog closes after the execute
   event whether or not the handler sets `executeFailed = True`: seen three
   times out of three in Fusion 2707.1.38 on 2026-12-25. `press_ok` ends the
   command in both cases. The add-in starts the command again itself and
   carries the typed note over (assumption 37).
7. `messageBox(text, title, YesNoButtonType)` returns `DialogResults.DialogYes`
   or `DialogNo`; `YesNoCancelButtonType` can also return `DialogCancel`.
8. `inputBox(prompt, title, default)` returns `(value, cancelled)`.
9. **Contradicted in Fusion (DEF-002), and no longer relied on.** The
   assumption was that `createProgressDialog()` can be shown, hidden and
   shown again, and that a `messageBox` opened while it's hidden is visible
   to the user. With 0.9.4 in Fusion, a progress window that had been
   hidden part-way lay over the question that followed. Since 0.9.5 the
   add-in finishes, hides and releases a progress dialog before any prompt
   and creates a new one afterwards. The stand-in doesn't simulate what
   Fusion draws. Instead `UserInterface.prompt_opened` notes, for every
   message box, input box and folder dialog, a progress dialog that is
   showing or was hidden before its bar was finished, and the test harness
   fails such a test. Which of finishing or releasing the dialog matters
   to Fusion isn't known; the stand-in can only see the first.
10. `ToolbarControls.addCommand(commandDefinition, positionID, isBefore)` has
    no id argument: Autodesk documents that "the ID of the created command
    control is inherited from the associated command definition". It returns
    a `CommandControl`. The stand-in fails if the panel already has a control
    for that definition, so the add-in deletes stale controls first.
    **Corrected in 0.9.3.** The stand-in used to take a control id as its
    second argument. The add-in passed `CMD_ID + "_Control"` there and later
    looked for its button under that id, which no button in Fusion ever had:
    leftover buttons were never found or removed. The add-in now looks under
    the definition's id. What Fusion does with a `positionID` that matches no
    control isn't documented; 0.3-0.9.2 passed one and got their button, so
    the stand-in adds the control at the end.
11. `design.parentDocument.dataFile.id` is stable across renames of a saved
    design, and `dataFile` is `None` for a design that was never saved.
12. `exportManager.execute(options)` returns `True` and writes the file at
    `options.filename` when it succeeds.
13. `adsk.doEvents()` can be called between git steps without side effects.
    (Since S4 the add-in no longer calls it during a push.)

### Events and threads (S4 background push)

14. Events keep only weak references to their handlers: a handler the add-in
    doesn't hold itself is collected and never called. The fake's `Event`
    holds weak references, so a missing reference fails the tests.
15. Fusion's API may only be used on its main thread (Autodesk's "Working in
    a Separate Thread" guide: don't call any Fusion API from a worker thread;
    even `messageBox` can crash). The fake refuses `messageBox`, `inputBox`,
    `createProgressDialog`, progress dialog use, `app.log` and custom event
    registration from any other thread, and the test harness fails a test
    that tried.
16. `app.registerCustomEvent(id)` returns an event you add a handler to;
    registering an id twice fails; `unregisterCustomEvent(id)` removes it.
    Autodesk documents the failure as a null result ("Returns the registered
    CustomEvent or null in the case of failure, which would typically be
    because the provided eventId is not unique"). Whether Fusion's Python API
    returns `None` or raises hasn't been observed, so the stand-in does either
    (`app.duplicate_custom_event = "none"`, the default, or `"raise"`) and the
    add-in is tested with both. **Corrected in 0.9.3:** the stand-in only
    raised, and the add-in didn't recover from a `None`. `app.fireCustomEvent(id, text)` may be called from any thread,
    returns False for an id that isn't registered, and **queues** the event:
    the handler runs later on the main thread, with `args.additionalInfo`
    being *text*. Events still queued when the id is unregistered are dropped.
    In tests, `app.process_events(timeout, until=...)` plays Fusion's message
    loop; nothing is delivered inside `fireCustomEvent`. **Observed once in
    Fusion, 2026-12-06 (DEF-005):** `fireCustomEvent` gave a false result
    for an event that Fusion then delivered. It was the `done` message of
    one backup. Nothing is known about other messages, so applying the
    observation to questions and warnings in tests is an extrapolation. By
    default the stand-in still returns True for every queued event, as
    documented. **Since 0.9.6** a test can set `app.custom_event_fault`, a
    callable `(event_id, text)` that returns `None` or one of
    `FIRE_FALSE_BUT_QUEUED` (false, and delivered all the same: what was
    observed), `FIRE_FALSE_NOT_QUEUED` (false, and lost: what the
    documentation's false means; not observed) and `FIRE_RAISES` (not
    documented, not observed). The add-in no longer takes the result as
    proof either way (`tests/unit/test_event_delivery.py`). Why Fusion gave
    that result is not known.
17. `ProgressDialog.show(title, message, minimumValue, maximumValue, delay)`
    takes integers; the last is a delay in seconds before the dialog appears.
    The dialog has **no Cancel button unless `isCancelButtonShown` is set to
    True** (Autodesk: "This is false by default."). `cancelButtonText` labels
    the button ("Cancel" by default) and `wasCancelled` becomes True once the
    user presses it. `press_cancel()` in tests fails when the button isn't
    shown. **Corrected in 0.9.3:** the stand-in showed the button by default,
    so every cancellation test passed while Fusion would have shown no button
    (audit IA-01). Still assumed, not documented: that the dialog stays
    responsive while the add-in's code is idle, with the push running in the
    background (live checks; audit IA-09; reported so in the exploratory
    session of 2026-12-06). `isBackgroundTranslucent` is False by default,
    as documented; 0.9.x set it to True until 0.9.5, and the window was
    then seen without a background (DEF-003).
18. A command ends when OK is pressed and `executeFailed` stays False, or
    when it is cancelled; `destroy` is then fired and the dialog is gone.
    `validateInputs` fires after each `inputChanged`. (Autodesk calls the
    timing of `validateInputs` "indeterminate"; the stand-in's regular timing
    is a simplification.) The stand-in's `Command` has no `isAutoTerminate`,
    because Fusion's has none (audit IA-07; the add-in's assignment to it has
    no effect). `Command.isExecutedWhenPreEmpted` is True by default, as
    documented: when the user starts another command, Fusion executes a
    command whose inputs are valid as if OK had been clicked, and only ends
    it when the property is False. `preempt()` in tests plays the user
    starting another command. **Corrected in 0.9.4:** the stand-in had the
    default but didn't simulate pre-emption, and the add-in left the default
    on, so no test showed that an open backup dialog could be executed by
    clicking another tool (risk R-30). Assumed, not documented: that a
    pre-empted command ends even when its execute handler sets
    `executeFailed`. Whether Fusion does what the documentation says is the
    live check H19.
19. `StringValueCommandInput.value` is a `str` and
    `BoolValueCommandInput.value` a `bool`; other types raise.
20. Command definitions and toolbar controls created by another add-in (for
    example a second installed copy using the same command id) are visible
    through `commandDefinitions.itemById`.

## Exports and design structure (S4)

`adsk.fusion` in these fakes is a simulation of the design structure and the
export manager. It writes small files that only *look like* each format, so
the add-in's basic file checks (`src/export_checks.py`) can run:

| Format | What the fake writes |
|--------|----------------------|
| f3d    | a ZIP with one `Manifest.dat` entry |
| step   | an `ISO-10303-21;` header and footer |
| stl    | a complete binary STL (80-byte header, count, 2 triangles) |
| iges   | one 80-column start (`S`) record |
| sat    | a line of text |

None of these files can be opened in a CAD program. Failure injection:
`design.exportManager.failures[fmt]` is `"raise"`, `"false"`, `"empty"`,
`"missing"` or `"corrupt"`; `fail_formats` is the older spelling of
`"false"`. `exportManager.stl_unit_type_supported = False` simulates a Fusion
version whose `STLExportOptions` has no `unitType`.

`Component.add_occurrence(component, linked=..., broken=...)` and
`Occurrence.add_occurrence(...)` build assemblies; they are test helpers, not
Fusion API (Fusion uses `occurrences.addNewComponent` and friends).

Assumptions about Fusion, to confirm in Fusion itself:

21. `rootComponent.allOccurrences` lists every occurrence at every depth,
    and `Occurrence.isReferencedComponent` is `True` for a component inserted
    from another document. Reading it can raise for a reference Fusion can't
    resolve (the fake's `broken=True`). The fake also marks the children of a
    linked occurrence as linked.
22. `Occurrence.fullPathName` is the `+`-separated path of occurrence names
    (`Arm:1+Bolt:2`), and `Occurrence.bRepBodies` returns proxies of the
    component's bodies whose `isVisible` reflects the occurrence's visibility.
23. `createSTLExportOptions(body, path)` exports one body, and a body proxy
    exports at its position in the assembly (a community report says bodies
    in components may export at the component's own origin instead).
24. `STLExportOptions.unitType` exists in recent Fusion builds and accepts
    `adsk.fusion.DistanceUnits.MillimeterDistanceUnits`; older builds have no
    such attribute.
25. `exportManager.execute` returns `False`, or raises, when an export fails,
    and Fusion's `.f3d` export does not bundle linked components (there is
    no documented API for a self-contained `.f3z`).

26. A modal `messageBox` may let Fusion deliver other events (custom events
    from the background push) while it is open. The fake does that only when a
    test sets `ui.while_message_box_open`; the bridge must cope either way.

### Dialog validation (S5)

27. Fusion fires `validateInputs` after `commandCreated` and after each input
    change, and before OK can be clicked; while the handler sets
    `args.areInputsValid = False`, OK is greyed out. The fake's `press_ok`
    fails a test that clicks a disabled OK; `ok_enabled(command)` asks.
28. `Command.okButtonText` renames the OK button ("Back up now").
29. A `TextBoxCommandInput`'s `text` can be changed while the dialog is open
    and the new text is shown at once (used for the "Saves to" line and the
    validation summary).
30. `CommandControl.isPromotedByDefault = True` shows a newly added button
    on the toolbar; a user who moves it into the panel's menu keeps that
    choice, because the add-in no longer sets `isPromoted` (audit COMP-13).
31. `CommandDefinitions.addButtonDefinition(id, name, tooltip, folder)` reads
    `16x16.png`, `32x32.png` and their `@2x` versions from *folder*.
32. `webbrowser.open(url)` opens the user's browser from Fusion's Python, and
    `clip.exe` (Windows) or `pbcopy` (macOS) can be run to copy a link.

### Linked components (S7, risk R-06)

33. `exportManager.createFusionArchiveExportOptions(path, root)` with a path
    ending in `.f3z`, for a design with linked components, writes Fusion's
    `.f3z` archive (the design with its references), but names it
    `<path>.f3d`, that is `Name.f3z.f3d`. This is reported by a community
    add-in (nofuturekid/fusion-export, issue #33), not documented by Autodesk.
    The fake writes `Name.f3z.f3d` by default; `f3z_behaviour = "exact"`
    writes `Name.f3z`, and `"fail"` makes the export fail (the add-in then
    falls back to `.f3d`). Whether the archive really includes the linked
    designs is checked by live check J2.

### Main thread (S7)

34. Every Fusion API call, not only UI calls, must happen on Fusion's main
    thread. The fake now also refuses `exportManager.execute` and
    `Application.activeProduct` from other threads, so a background push that
    touched the design would fail the tests (S7 test-quality review).

### How Fusion loads the add-in (DEF-001, found in live testing)

35. **Observed, not assumed.** Fusion 2026 (Python 3.14) doesn't import the main
    file. Its host (`NsBase10.dll`, `PythonManager::runScript`) creates a
    "sandbox" module and sets only `__builtins__`, `__file__`, `__name__` and
    `__path__` (the add-in folder), then runs `Push_To_GitHub.py` in it. There
    is no `__package__` or `__spec__`. Because `__path__` is set, Python treats
    that module as the package, so `from . import x` loads `<__name__>.x` from
    the add-in folder (which is also how Autodesk's own add-ins and template
    work). A bare `__package__` in such a module reads the builtins module's
    `""`.

    Until 0.9.2 the tests loaded the folder as a regular package, which set
    `__package__`. That is why the entry point's package check passed in every
    test and refused to start in Fusion (DEF-001).

    `tests/addin_package.py` and the isolation scenarios now load the add-in
    this way. The scenarios also run with a new module object on every Run, and
    with the old package loading, because whether Fusion reuses the module
    object on Run isn't known.

    Still unconfirmed: the module's exact `__name__`, which the add-in doesn't
    depend on, and what Run and Stop do to the module (live checks K1–K5).

37. **Observed, not assumed.** `CommandDefinition.execute()` called inside an
    execute handler doesn't start the command at once: it starts when that
    handler has returned and its own command has ended. Seen in Fusion
    2707.1.38 on 2026-12-25 with the correction for DEF-006: the dialog that
    a declined backup closed came back, with the note. `press_ok` returns the
    command started this way as `args.reopened`.

38. **Observed, not assumed.** A progress dialog is modal: while it is shown,
    Fusion's main window takes no input (`IsWindowEnabled` is False; probe in
    Fusion 2707.1.38 on 2026-12-25), so nothing else can be started or closed
    until it goes. The stand-in doesn't model this; nothing in the add-in
    depends on it, but the guides must not say Fusion can be used meanwhile
    (DEF-010). Pressing its Cancel button takes the dialog off the screen
    (seen once in the same session: no window one second after Cancel, the
    result two seconds later). `press_cancel` therefore sets `isShowing` to
    False, and the add-in shows a window of its own while it stops (DEF-011).

## Where each assumption comes from

Reviewed for 0.9.3 against the API definitions installed with Fusion (build
`dad436f0…`, deployed 2026-12-01, read on 2026-12-05), which carry Autodesk's
description of every member. The review covered the members the add-in uses,
not the whole API.

- **Documented**: Autodesk's description states it.
- **Observed**: seen in Fusion itself and recorded.
- **Reported**: other people's evidence, not Autodesk's.
- **Unverified**: an assumption of this project. Only Fusion can settle it.

"Documented" is not "confirmed in Fusion": DEF-001 and audit IA-01 were both
found where a stand-in and Fusion disagreed.

| # | Assumption | Rests on |
|---|------------|----------|
| 1 | Input ids are unique per command | Documented. That a duplicate raises (and not returns null), and that `deleteMe()` frees the id: unverified |
| 2 | `TableCommandInput.clear()` keeps the inputs of the rows it removes | Unverified ("Removes all rows in the table and the toolbar"). The 4-argument `addTableCommandInput`: documented |
| 3 | Drop-down selection rules | Documented (`ListItem.isSelected`) |
| 4 | Changing a value from code fires no `inputChanged` | Unverified |
| 5 | `isPassword` shows dots; False for a new input | Documented |
| 6 | The dialog closes after execute even with `executeFailed = True` | Observed in Fusion 2707.1.38, 2026-12-25 (DEF-006); the earlier assumption said the opposite. Documented only as aborting the command's transaction |
| 7, 8 | `messageBox` returns the button pressed; `inputBox` returns `(value, cancelled)` | Documented |
| 9 | A progress dialog can be hidden and shown again around a message box | Contradicted in Fusion (DEF-002); not relied on since 0.9.5. The harness rule that replaces it is the add-in's own, from that observation |
| 10 | A button has its command definition's id; `addCommand` has no id argument | Documented. An unknown `positionID` is tolerated: observed indirectly (0.3-0.9.2 passed one). A second button for the same definition in one panel: documented only as "null in the case of failure"; whether Fusion returns null or raises is unverified, the stand-in can do either (`duplicate_command`) and the add-in is tested with both |
| 11 | `dataFile.id` identifies a design across renames; `dataFile` is `None` before the first save | That `dataFile.id` exists: documented. That it stays the same across renames, and `None` before saving: unverified |
| 12, 25 | `exportManager.execute` returns true on success, false on failure | Documented. That it can raise, and what `.f3d` leaves out: unverified |
| 14 | Events hold handlers weakly | Autodesk's guidance for Python add-ins (not re-read in this review) |
| 15, 34 | The API is for Fusion's main thread only | Autodesk's guidance ("Working in a Separate Thread"), from memory: not re-read in this review, and not stated in the API definitions |
| 16 | Custom events are queued and handled on the main thread when Fusion is idle; `fireCustomEvent` returns true if queued | Documented; a false result for a delivered event was observed once, for a `done` message (DEF-005), and since 0.9.6 the add-in doesn't rely on the result. A taken id: documented as null, raise unverified. False for an unknown id, and queued events being dropped on unregistering: unverified |
| 17 | No Cancel button unless `isCancelButtonShown` is True; "Cancel" label; `delay` in seconds; integer values | Documented. Responsiveness while a push runs: unverified (live checks) |
| 18 | When a command ends; `destroy`; `validateInputs` timing; pre-emption | Unverified (timing documented as "indeterminate"). `isAutoExecute` and `isExecutedWhenPreEmpted` defaults, and what pre-emption does with the property on and off: documented. That Fusion does so, and that a pre-empted command ends when `executeFailed` is set: unverified (live H19) |
| 19 | Value types of inputs | Documented (signatures) |
| 20 | Another add-in's definitions and controls are visible through `itemById` | Unverified |
| 21, 22 | `allOccurrences`, `isReferencedComponent`, `fullPathName`, body proxies, `isVisible` | Documented. That reading a broken reference raises, and that children of a linked occurrence are linked: unverified |
| 23 | One STL per body, placed as in the assembly | Per-body export: documented. Placement: reported (community), unverified |
| 24 | `STLExportOptions.unitType` | Documented for the installed build; older builds unverified. Observed in Fusion 2707.1.38, 2026-12-25 (DEF-008): for a design in inches the getter raises `RuntimeError` ("3 : unexpected document units") until a value is set; setting it works, and the STL is then in the unit set (10 mm cube measured 10.0 with millimetres, 0.3937 with inches) |
| 26 | Events can be delivered while a message box is open | Unverified (both cases are tested) |
| 27, 28 | `areInputsValid = False` disables OK; `okButtonText` | Documented |
| 29 | A text box's text can change while the dialog is open | Unverified |
| 30 | `isPromotedByDefault`; the user's own placement is kept | That the property exists: documented. What it does once the user has moved the button: unverified |
| 31 | Icon files read from the resource folder | The `resourceFolder` argument: documented. Which file names and sizes Fusion reads from it: Autodesk's guidance, not re-read in this review |
| 32 | `webbrowser.open`, `clip.exe`, `pbcopy` from Fusion's Python | Unverified (not Fusion API) |
| 33 | `.f3z` export written as `Name.f3z.f3d` | Reported (community add-in), unverified: live check J2 |
| 35 | How Fusion loads the add-in | Observed (DEF-001) |
| 36 | `Command.setDialogInitialSize` and `setDialogMinimumSize` take a width and a height in pixels | Documented. What size Fusion then gives the dialog, and whether it keeps a size the user chose earlier: unverified (live check H20) |
| 37 | `CommandDefinition.execute()` in an execute handler starts the command after that handler's command has ended | Observed in Fusion 2707.1.38, 2026-12-25 (DEF-006 correction) |
| 38 | A progress dialog is modal, and its Cancel button takes it off the screen | Observed in Fusion 2707.1.38, 2026-12-25 (formal run of 0.9.7: probe of the main window; DEF-010, DEF-011) |

Table defaults (`maximumVisibleRows` 4, `columnSpacing` 1, `rowSpacing` 1) and
`isBackgroundTranslucent` (False) are documented and held by the contract
test. The stand-in's spacing defaults were 0 until 0.9.3; the add-in sets its
own, so nothing depended on them.

Not Fusion API, only helpers for tests: `press_cancel`, `preempt`, `process_events`,
`prompt_opened`, `prompt_overlaps`, `dialogInitialSize`, `dialogMinimumSize`,
`open_command`, `texts`, `reset`, `thread_violations`,
`registered_custom_events`, `duplicate_custom_event`, `custom_event_fault`
(with `FIRE_FALSE_BUT_QUEUED`, `FIRE_FALSE_NOT_QUEUED`, `FIRE_RAISES`), `duplicate_command`,
`add_occurrence`,
`fusion.Collection`, `fusion.LegacySTLExportOptions`, and the `format` and
`applicationProtocol` attributes of the simulated export options.
