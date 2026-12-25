"""Fusion's main thread side of a background push (decision Q6).

``push_worker`` runs git on a background thread and must never call Fusion.
This module is the other half: it registers a Fusion custom event, and the
worker's ``post`` becomes ``app.fireCustomEvent(id, json)``, which is safe
from any thread. Fusion then calls ``PushEventHandler.notify`` on its main
thread, where the progress dialog, questions and the final summary are
shown (Autodesk's "Working in a Separate Thread" guide).

Only one push runs at a time (``push_worker.is_busy``). The dialog has
closed by the time the push runs, so a job carries the plain data needed for
the summary, never a reference to the dialog or its inputs.
"""

from __future__ import annotations

import contextlib
import json
import logging
import posixpath
import webbrowser
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import urlsplit

import adsk.core

from . import error_catalog, github_links, setup_check
from .push_worker import PushWorker, WorkerBusy

EVENT_SUFFIX = "_PushWorker"
SHUTDOWN_TIMEOUT_SECONDS = 3.0
PROGRESS_TITLE = "Fusion → GitHub"

NOTHING_PUSHED = "Push cancelled — nothing was pushed."
BUSY_TEXT = (
    "A push is already running. Wait for it to finish (or press Cancel in its progress window), "
    "then push again."
)


@dataclass
class PushJob:
    """What the summary needs once the dialog has closed. Plain data, apart from *on_result*."""

    repo_name: str
    exported_names: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    design_name: str = ""
    remote_url: str = ""
    fusion_version: str = ""
    # "push", or "setup_check" for Check My Setup's connection test.
    kind: str = "push"
    # Check My Setup: the local checks already made, as dicts (setup_check.Check).
    checks: List[Dict[str, str]] = field(default_factory=list)
    # Called on Fusion's main thread with the push result, before the summary.
    on_result: Optional[Callable[[Dict[str, Any]], Any]] = None


# -- texts (no Fusion calls) --------------------------------------------------


LINK_QUESTION = "Open it on GitHub?\nYes: open in your browser    No: copy the link    Cancel: close"


def export_folder(git_result: Dict[str, Any]) -> str:
    """The folder the backup's files went to in the repository ("" for the top level)."""
    files = git_result.get("files") or []
    return posixpath.dirname(files[0]) if files else ""


def backup_link(remote_url: str, git_result: Dict[str, Any]) -> Optional[str]:
    """A link to the backup on GitHub (its folder on its branch), or None."""
    return github_links.folder_url(remote_url, git_result.get("branch") or "", export_folder(git_result))


def success_text(repo_name: str, git_result: Dict[str, Any], exported_names, warnings, *,
                 design_name: str = "", remote_url: str = "", fusion_version: str = "",
                 link: Optional[str] = None) -> str:
    """The summary of a successful backup, in plain words (audit UX-05)."""
    branch = git_result.get("branch") or "?"
    folder = export_folder(git_result)
    commit_short = (git_result.get("commit") or "")[:7]
    what = f'"{design_name}"' if design_name else "Your design"
    web = github_links.web_repository_url(remote_url)
    repository = urlsplit(web).path.strip("/") if web else repo_name
    where = f"{branch} › {folder}/" if folder else branch
    lines =[f"Backed up {what} to GitHub.", "", f"Repository: {repository}", f"Saved to: {where}"]
    version = f"Commit: {commit_short}" if commit_short else ""
    if fusion_version:
        version += (" · " if version else "") + f"Fusion version: {fusion_version}"
    if version:
        lines.append(version)
    if exported_names:
        lines.append("Files: " + ", ".join(posixpath.basename(name) for name in exported_names))
    notes = []
    if git_result.get("bootstrapped"):
        notes.append(f"The GitHub repository was empty, so it was set up with a '{git_result.get('base_branch') or 'main'}' branch.")
    if git_result.get("relocated_from"):
        # Either another design owns the folder this one was given, or this
        # design already has a folder on GitHub (risk R-24).
        notes.append(f"On GitHub this design's folder is '{git_result.get('design_folder')}', not "
                     f"'{git_result['relocated_from']}' (that name is used by another design, or this "
                     "design was backed up there before), so the backup went there.")
    if notes:
        lines += [""] + notes
    if warnings:
        lines += ["", "Please note:"] + [f" • {w}" for w in warnings]
    lines += ["", "Your files and branches in the local repository folder weren't changed."]
    if link:
        lines += ["", LINK_QUESTION]
    return "\n".join(lines)


# Shown from the moment Cancel is pressed until the result is known.
CANCELLING_TEXT = "Cancelling… checking what reached GitHub."


def cancelled_text(result: Dict[str, Any]) -> str:
    """Say plainly what a cancelled push did, using push_export's cancellation result."""
    if result.get("published"):
        commit_short = (result.get("commit") or "")[:7]
        where = f"branch {result.get('branch')}" + (f" (commit {commit_short})" if commit_short else "")
        return (
            "Push cancelled, but GitHub had already received this export: it is on "
            f"{where}. There is no need to push it again."
        )
    if result.get("uncertain"):
        return (
            "Push cancelled while sending to GitHub, and it couldn't be checked whether the export "
            "arrived. Look at the repository on GitHub before pushing again."
        )
    if result.get("repository_initialized"):
        return (
            "Push cancelled. The empty GitHub repository received its first commit, but this "
            "export was not pushed."
        )
    return NOTHING_PUSHED


def failed_text(git_result_missing: bool, warnings, error: str = "") -> str:
    if git_result_missing:
        lines = ["The backup didn't complete. The previous message said why.",
                 "", error_catalog.LOG_HINT]
    else:
        lines = [
            "The backup stopped because of an unexpected error. Check the repository on GitHub before "
            "backing up again.",
            "",
            error_catalog.LOG_HINT,
            "",
            "Technical details:",
            error,
        ]
    if warnings:
        lines += ["", "Warnings:"] + [f" • {w}" for w in warnings]
    return "\n".join(lines)


# -- the progress window, and prompts -------------------------------------------


class PromptUI:
    """Fusion's ``UserInterface`` with one rule added: a prompt has the screen to itself.

    ``messageBox`` and ``inputBox`` close the progress window before they
    open (``ProgressWindow.prompt``). Everything else is Fusion's own object.
    """

    def __init__(self, ui, window: "ProgressWindow"):
        self._ui = ui
        self._window = window

    def __bool__(self) -> bool:
        return self._ui is not None

    def __getattr__(self, name: str):
        return getattr(self._ui, name)

    def messageBox(self, *args, **kwargs):  # noqa: N802  (Fusion's name)
        with self._window.prompt():
            return self._ui.messageBox(*args, **kwargs)

    def inputBox(self, *args, **kwargs):  # noqa: N802  (Fusion's name)
        with self._window.prompt():
            return self._ui.inputBox(*args, **kwargs)


class ProgressWindow:
    """The add-in's one progress window, kept clear of everything the user must answer.

    In Fusion, 0.9.4 showed a progress window over a question whose buttons
    then couldn't be reached (DEF-002). The window had been hidden part-way
    and kept, and the question came next. So:

    - there is one progress window, and this class owns it;
    - every prompt (message box, question, input box, folder dialog) runs
      inside ``prompt()``: the window is closed first, nothing can show it
      while the prompt is open, and ``after_prompt`` lets the owner show it
      again once the user has answered;
    - closing finishes the bar, hides the window and lets go of Fusion's
      object, as Autodesk's sample does at the end of its work. Each showing
      is a new ``ProgressDialog``; none is hidden and shown again.

    Main thread only, like everything that touches Fusion's UI.
    """

    def __init__(self, ui, logger: Optional[logging.Logger] = None):
        self._ui = ui
        self.logger = logger
        self.dialog = None  # Fusion's ProgressDialog while the window is on screen
        self._prompts = 0  # prompts open now; they can nest (see WorkerBridge.handle)
        # Set by the owner: called before the window closes for a prompt, and
        # when the last open prompt has been answered.
        self.before_prompt: Optional[Callable[[], None]] = None
        self.after_prompt: Optional[Callable[[], None]] = None
        self.ui = PromptUI(ui, self)

    @property
    def prompt_open(self) -> bool:
        return self._prompts > 0

    @property
    def was_cancelled(self) -> bool:
        """True once the user has pressed Cancel in the window now on screen."""
        return self.dialog is not None and bool(self.dialog.wasCancelled)

    def show(self, text: str, cancellable: bool = False) -> bool:
        """Show the window with *text*. Does nothing, and returns False, while a prompt is open."""
        if self._prompts:
            return False
        self.close()
        try:
            dialog = self._ui.createProgressDialog()
            # An ordinary, opaque window. A translucent one (asked for until
            # 0.9.4) leaves the text and the button floating over the model
            # (DEF-003). False is Fusion's default and what Autodesk's sample sets.
            dialog.isBackgroundTranslucent = False
            # Fusion leaves the Cancel button out unless asked for it
            # ("false by default"); without it wasCancelled never becomes
            # True and the push can't be stopped (audit IA-01).
            dialog.isCancelButtonShown = bool(cancellable)
            dialog.cancelButtonText = "Cancel" if cancellable else ""
            dialog.show(PROGRESS_TITLE, text, 0, 1, 0)
        except Exception:
            if self.logger:
                self.logger.exception("Couldn't show the progress window")
            return False
        self.dialog = dialog
        return True

    def set_message(self, text: str) -> None:
        if self.dialog is not None:
            self.dialog.message = text

    def close(self) -> None:
        """Finish, hide and let go of the window. Safe to call when there is none."""
        dialog, self.dialog = self.dialog, None
        if dialog is None:
            return
        try:
            dialog.progressValue = dialog.maximumValue
        except Exception:
            if self.logger:
                self.logger.debug("Couldn't finish the progress bar", exc_info=True)
        try:
            dialog.hide()
        except Exception:
            if self.logger:
                self.logger.exception("Couldn't hide the progress window")

    @contextlib.contextmanager
    def prompt(self):
        """Wrap anything that waits for the user: the progress window is off the screen meanwhile."""
        if not self._prompts:
            self._call(self.before_prompt)
        self.close()
        self._prompts += 1
        try:
            yield
        finally:
            self._prompts -= 1
            if not self._prompts:
                self._call(self.after_prompt)

    def _call(self, hook: Optional[Callable[[], None]]) -> None:
        if hook is None:
            return
        try:
            hook()
        except Exception:
            if self.logger:
                self.logger.exception("A progress window hook failed")


# -- the bridge -----------------------------------------------------------------


class PushEventHandler(adsk.core.CustomEventHandler):
    """Runs on Fusion's main thread for every message the worker posts."""

    def __init__(self, bridge: "WorkerBridge"):
        super().__init__()
        self.bridge = bridge

    def notify(self, args):
        # An exception escaping a Fusion event handler is swallowed by Fusion
        # and can leave the push looking stuck; log it instead.
        try:
            self.bridge.handle(args.additionalInfo)
        except Exception:
            if self.bridge.logger:
                self.bridge.logger.exception("PushEventHandler failed")


class WorkerBridge:
    """Owns the custom event, the running worker and the progress window."""

    def __init__(self, app, ui, event_id: str, title: str, logger: Optional[logging.Logger] = None):
        self.app = app
        # The dialog shares this window (its export progress) and this ui,
        # so every prompt of the add-in closes the same progress window.
        self.window = ProgressWindow(ui, logger)
        self.window.before_prompt = self._check_cancel
        self.window.after_prompt = self._resume_progress
        self.ui = self.window.ui
        self.event_id = event_id
        self.title = title
        self.logger = logger
        self.registered = False
        self._event = None
        self._handler: Optional[PushEventHandler] = None
        self.worker: Optional[PushWorker] = None
        self.job: Optional[PushJob] = None
        self._cancel_shown = False
        # ``seq`` of every message of the running job that has been handled.
        # The worker sends a question or its result again when Fusion reports
        # it as not queued, so the same message can arrive twice (DEF-005).
        self._handled: set = set()

    @property
    def progress(self):
        """Fusion's ProgressDialog while the progress window is on screen, else None."""
        return self.window.dialog

    # -- lifetime (main thread) ------------------------------------------------

    def register(self) -> bool:
        """Register the custom event. Called from the add-in's run()."""
        if self.registered:
            return True
        try:
            event = self.app.registerCustomEvent(self.event_id)
        except Exception:
            event = None
        if not event:
            # Left registered by an earlier copy of this add-in that didn't stop
            # cleanly. Fusion documents a null result for an id that is taken;
            # an exception is treated the same way.
            try:
                self.app.unregisterCustomEvent(self.event_id)
                event = self.app.registerCustomEvent(self.event_id)
            except Exception:
                if self.logger:
                    self.logger.exception("Couldn't register the custom event %s", self.event_id)
                return False
        if not event:
            if self.logger:
                self.logger.error("Couldn't register the custom event %s", self.event_id)
            return False
        handler = PushEventHandler(self)
        event.add(handler)
        # Fusion keeps only a weak reference to handlers: hold this one.
        self._event, self._handler = event, handler
        self.registered = True
        return True

    def close(self, timeout: float = SHUTDOWN_TIMEOUT_SECONDS) -> bool:
        """Stop the running push (if any), then release the event. True if no push is left running."""
        stopped = True
        if self.worker is not None:
            stopped = self.worker.shutdown(timeout)
            if not stopped and self.logger:
                self.logger.warning("The background push did not stop within %.0f s.", timeout)
        self.window.close()
        self.worker = None
        self.job = None
        if self.registered:
            try:
                if self._event is not None and self._handler is not None:
                    self._event.remove(self._handler)
            except Exception:
                pass
            try:
                self.app.unregisterCustomEvent(self.event_id)
            except Exception:
                if self.logger:
                    self.logger.exception("Couldn't unregister the custom event %s", self.event_id)
        self.registered = False
        self._event = self._handler = None
        return stopped

    @property
    def busy(self) -> bool:
        """True from start() until the job's last message has been handled.

        Main thread only: asking can report a finished push whose result
        no event brought (see collect_lost_result), which shows messages.
        """
        self.collect_lost_result()
        return self.job is not None

    def collect_lost_result(self) -> None:
        """Report a push whose last message no event has brought, so it is neither lost nor in the way.

        Called whenever the add-in is about to do something for the user:
        open the dialog, start a backup or a setup check.

        The worker sets ``terminal_delivered`` to False when it has seen no
        sign of its result reaching Fusion (DEF-005). The result itself is
        still on the worker, and this is the main thread: it is reported
        here, once. If the event turns up afterwards it finds no job and is
        ignored. Until 0.9.5 the job was dropped and its result with it.
        """
        worker = self.worker
        if self.job is None or worker is None or worker.terminal_delivered is not False:
            return
        if self.logger:
            self.logger.warning("No event brought the previous push's result; it is reported now.")
        worker.result_received()
        # The worker sets ``terminal`` before it can set terminal_delivered
        # to False, so there is always a result here.
        self._finish(worker.terminal)

    def start(self, controller, plan, job: PushJob, on_finish: Optional[Callable[[], None]] = None) -> PushWorker:
        """Start a background push. Raises WorkerBusy if one is running (or RuntimeError)."""
        if not self.registered:
            raise RuntimeError("The add-in's background push isn't available. Restart the add-in and try again.")
        self.collect_lost_result()
        if self.job is not None:
            raise WorkerBusy(BUSY_TEXT)
        worker = PushWorker(controller, plan, self.post, self.logger, on_finish=on_finish)
        self.job, self.worker = job, worker
        self._cancel_shown = False
        self._handled = set()
        self._show_progress()
        try:
            worker.start()
        except BaseException:
            self.job = self.worker = None
            self.window.close()
            raise
        return worker

    # -- any thread -----------------------------------------------------------------

    def post(self, message: Dict[str, Any]) -> bool:
        """The worker's ``post``: queue *message* for Fusion's main thread.

        Returns what Fusion returned, which the worker treats as advice:
        Fusion has returned false for an event it then delivered (DEF-005).
        """
        if not self.registered:
            return False
        return bool(self.app.fireCustomEvent(self.event_id, json.dumps(message)))

    # -- main thread ------------------------------------------------------------------

    def handle(self, payload: str) -> None:
        message = json.loads(payload or "{}")
        worker = self.worker
        if worker is None or message.get("job") != worker.job:
            return  # from a push that was shut down; nothing to show
        seq = message.get("seq")
        if seq is not None:
            if seq in self._handled:
                return  # the same message again (DEF-005): handled once
            self._handled.add(seq)
        kind = message.get("type")
        if kind == "tick":
            self._check_cancel()
        elif kind == "step":
            if not worker.cancel_requested:
                self.window.set_message(message.get("text", ""))
        elif kind == "confirm":
            # Not asked if the worker has stopped waiting for it (timed out,
            # cancelled, withdrawn as undelivered): an answer would go nowhere.
            if not worker.question_shown(message.get("id")):
                if self.logger:
                    self.logger.info("A question arrived after the push had stopped waiting for it; not asked.")
                return
            # self.ui closes the progress window while the question is open
            # and _resume_progress shows it again afterwards (DEF-002).
            answer = self.ui.messageBox(
                message.get("text", ""), self.title, adsk.core.MessageBoxButtonTypes.YesNoButtonType
            )
            worker.answer(message.get("id"), answer == adsk.core.DialogResults.DialogYes)
        elif kind in ("warn", "error"):
            self._show_notice(message)
        elif kind in ("done", "failed"):
            worker.result_received()
            self._finish(message)

    def _show_notice(self, message: Dict[str, Any]) -> None:
        text = message.get("text", "")
        if message.get("type") == "error":
            text = error_catalog.explain(text)
        self.ui.messageBox(text, self.title)

    def _check_cancel(self) -> None:
        """Pass a pressed Cancel on to the worker. Also runs before the window closes for a prompt,

        so a Cancel pressed just before a question isn't lost with the window.
        """
        if self.worker is None or self.worker.cancel_requested:
            return
        if self.window.was_cancelled:
            if self.logger:
                self.logger.info("Push cancelled by the user")
            self.worker.cancel()
            # Fusion takes its progress window off the screen when Cancel is
            # pressed, and stopping isn't instant: GitHub is asked, for up to
            # TIMEOUTS["settle"] seconds, whether the backup had already
            # arrived (DEF-011). Say so, in a window without a Cancel button.
            if not self.window.show(CANCELLING_TEXT):
                self.window.set_message(CANCELLING_TEXT)

    def _progress_message(self) -> str:
        if self.worker is not None and self.worker.cancel_requested:
            return CANCELLING_TEXT
        return "Checking your setup…" if self.job is not None and self.job.kind == "setup_check" else "Pushing to GitHub…"

    def _show_progress(self) -> None:
        """The running job's progress window, with its Cancel button (audit IA-01)."""
        cancelling = self.worker is not None and self.worker.cancel_requested
        self.window.show(self._progress_message(), cancellable=not cancelling)

    def _resume_progress(self) -> None:
        """A prompt has been answered: show the progress again if a job is still running."""
        if self.worker is not None and self.job is not None:
            self._show_progress()

    def _finish(self, message: Dict[str, Any]) -> None:
        job = self.job or PushJob(repo_name="")
        worker = self.worker
        # No job from here on, so nothing shows the progress window again
        # behind the summary and the question about the link.
        self.job = self.worker = None
        self.window.close()
        # A warning or an error that was reported as not sent and that
        # never arrived is shown now, before the result that refers to it.
        for missed in (worker.unconfirmed_messages() if worker is not None else []):
            if missed.get("seq") not in self._handled:
                self._handled.add(missed.get("seq"))
                self._show_notice(missed)
        if job.kind == "setup_check":
            self._finish_setup_check(job, message)
            return
        link = None
        if message.get("type") == "failed":
            text = failed_text(False, job.warnings, message.get("error", ""))
        else:
            result = message.get("result")
            if not result:
                text = failed_text(True, job.warnings)
            elif result.get("cancelled"):
                text = cancelled_text(result)
            else:
                result = dict(result)
                if job.on_result is not None:
                    try:
                        moved_from = job.on_result(result)
                        if moved_from:
                            result["relocated_from"] = moved_from
                    except Exception:
                        if self.logger:
                            self.logger.exception("Recording the push result failed")
                link = backup_link(job.remote_url, result)
                text = success_text(job.repo_name, result, job.exported_names, job.warnings,
                                    design_name=job.design_name, remote_url=job.remote_url,
                                    fusion_version=job.fusion_version, link=link)
        if self.logger:
            self.logger.info("Push finished: %s", text.splitlines()[0])
        if not link:
            self.ui.messageBox(text, self.title)
            return
        answer = self.ui.messageBox(text, self.title, adsk.core.MessageBoxButtonTypes.YesNoCancelButtonType)
        if answer == adsk.core.DialogResults.DialogYes:
            self.open_link(link)
        elif answer == adsk.core.DialogResults.DialogNo:
            self.copy_link(link)

    def open_link(self, link: str) -> None:
        try:
            if webbrowser.open(link):
                return
        except Exception:
            if self.logger:
                self.logger.exception("Couldn't open the browser")
        self.copy_link(link, "The browser couldn't be opened.")

    def copy_link(self, link: str, reason: str = "") -> None:
        prefix = f"{reason} " if reason else ""
        if github_links.copy_to_clipboard(link):
            self.ui.messageBox(f"{prefix}The link is on the clipboard:\n{link}", self.title)
        else:
            # The link is selectable in the input box, so it can be copied by hand.
            self.ui.inputBox(f"{prefix}Copy this link (select it and press Ctrl+C or Cmd+C):", self.title, link)

    def _finish_setup_check(self, job: PushJob, message: Dict[str, Any]) -> None:
        checks: List[Any] = list(job.checks)
        if message.get("type") == "failed":
            checks.append(setup_check.Check(setup_check.PROBLEM, "The connection test stopped unexpectedly.",
                                            message.get("error", "")))
        else:
            checks.append(setup_check.connection_check(message.get("result")))
        text = setup_check.format_report(checks)
        if self.logger:
            self.logger.info("Setup check finished: %s", text.splitlines()[1] if len(text.splitlines()) > 1 else "")
        self.ui.messageBox(text, self.title)


__all__ = [
    "BUSY_TEXT",
    "LINK_QUESTION",
    "backup_link",
    "EVENT_SUFFIX",
    "NOTHING_PUSHED",
    "ProgressWindow",
    "PromptUI",
    "PushEventHandler",
    "PushJob",
    "WorkerBridge",
    "WorkerBusy",
    "cancelled_text",
    "failed_text",
    "success_text",
]
