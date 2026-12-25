"""Run a planned push on a background thread (decision Q6). No Fusion dependency.

Fusion's API may only be used on its main thread: Autodesk's threading
guide says not to call any Fusion API function from a worker thread, and
that even ``messageBox`` can crash Fusion there. So the worker never touches
Fusion. Everything it has to say leaves through one callable, ``post``,
as a JSON-serialisable dict; the add-in's ``fusion_bridge`` forwards those
to Fusion's main thread with a custom event and answers questions back
through :meth:`PushWorker.answer`.

Messages (every one has ``type``, ``job`` and an increasing ``seq``):

``step``     ``text``: what the push is doing now.
``tick``     sent about every 0.5 s while the push runs, so the main thread
             can check the progress dialog's Cancel button.
``confirm``  ``id``, ``text``: a Yes/No question. The worker waits for
             ``answer(id, yes)``; no answer within ``confirm_timeout``
             seconds, a cancel, or a shutdown all count as No. The main
             thread calls ``question_shown(id)`` before it asks.
``warn``     ``text``: a warning to show; the push carries on.
``error``    ``text``: an error to show; the push will end without success.
``done``     ``result``: push_export's result (a dict, ``{"cancelled": True,
             ...}``, or None when git failed and said why in ``error``).
``failed``   ``error``: an unexpected exception, with secrets redacted.

``done`` or ``failed`` is always the last message of a job, and the
single-push guard (``is_busy``) is already released when it is sent. The
main thread calls ``result_received()`` when it has it.

What ``post`` returns is advice, not proof (DEF-005). Fusion documents
``fireCustomEvent`` as returning true when the event was queued, and in
Fusion it has returned false for an event it then delivered. The worker
can't tell that report from the other ways a post fails (the event isn't
registered, or posting raised), so its log calls all of them "reported as
not sent". Such a report never decides anything by itself: a question and
the last message are sent again, with the same ``seq``, until the main
thread says it has them, for at most ``delivery_grace`` seconds. A message
may therefore arrive twice or late; the receiver handles each ``seq`` once.
After that time an unshown question counts as No, and the last message
stays in ``terminal`` for the main thread to pick up.
"""

from __future__ import annotations

import itertools
import json
import logging
import threading
from typing import Any, Callable, Dict, List, Optional

from .fusion_git_core import redact_secrets

CONFIRM_TIMEOUT_SECONDS = 10 * 60
TICK_SECONDS = 0.5
# After a question or the last message is reported as not sent: how often
# it is sent again, and for how long before the worker stops waiting for it
# to arrive. Not a claim about Fusion's timing (one delivery was seen 8 ms
# after such a report); a bound, so that nothing waits for ever. The time
# is the sum of the waits: what posting itself takes comes on top.
DELIVERY_RETRY_SECONDS = 1.0
DELIVERY_GRACE_SECONDS = 30.0

Post = Callable[[Dict[str, Any]], Any]

_guard = threading.Lock()
_active: Optional["PushWorker"] = None
_job_ids = itertools.count(1)


class WorkerBusy(RuntimeError):
    """A push is already running; only one may run at a time."""


def is_busy() -> bool:
    """True while a push is running (from start() until just before its last message)."""
    with _guard:
        return _active is not None


def active_worker() -> Optional["PushWorker"]:
    with _guard:
        return _active


def shutdown_active(timeout: float = 5.0) -> bool:
    """Cancel the running push, if any, and wait up to *timeout* s. True if none is left running."""
    worker = active_worker()
    return worker.shutdown(timeout) if worker else True


class WorkerGitUI:
    """fusion_git_core's GitUI for the worker thread: posts instead of showing."""

    def __init__(self, worker: "PushWorker"):
        self._worker = worker

    def info(self, message: str) -> None:
        if self._worker.logger:
            self._worker.logger.info(message)

    def warn(self, message: str) -> None:
        if self._worker.logger:
            self._worker.logger.warning(message)
        self._worker.post_message({"type": "warn", "text": redact_secrets(message)})

    def error(self, message: str) -> None:
        if self._worker.logger:
            self._worker.logger.error(message)
        self._worker.post_message({"type": "error", "text": redact_secrets(message)})

    def confirm(self, message: str) -> bool:
        return self._worker.ask(redact_secrets(message))


def _jsonable(value: Any) -> Any:
    return json.loads(json.dumps(value, default=str))


class PushWorker:
    """One background push: ``controller.execute(plan, ...)`` on a daemon thread."""

    def __init__(
        self,
        controller: Any,
        plan: Any,
        post: Post,
        logger: Optional[logging.Logger] = None,
        *,
        confirm_timeout: float = CONFIRM_TIMEOUT_SECONDS,
        tick_seconds: float = TICK_SECONDS,
        on_finish: Optional[Callable[[], None]] = None,
        delivery_retry: Optional[float] = None,
        delivery_grace: Optional[float] = None,
    ):
        self.controller = controller
        self.plan = plan
        self.logger = logger
        self.job = next(_job_ids)
        self._post = post
        self._confirm_timeout = confirm_timeout
        self._tick_seconds = tick_seconds
        self._on_finish = on_finish
        self._delivery_retry = DELIVERY_RETRY_SECONDS if delivery_retry is None else delivery_retry
        self._delivery_grace = DELIVERY_GRACE_SECONDS if delivery_grace is None else delivery_grace
        # The last message ("done" or "failed") once the push has ended. Kept
        # so the main thread can report it even if no event brings it.
        self.terminal: Optional[Dict[str, Any]] = None
        # None while running, and while the last message is still being sent
        # again. True: Fusion took it, or the main thread has it. False: no
        # sign of it within delivery_grace (or the add-in is stopping); it
        # may still arrive, and it is still in ``terminal``.
        self.terminal_delivered: Optional[bool] = None
        self._result_received = False
        self._settled = threading.Event()  # the main thread has the result, or the worker is closing
        self.refused: Dict[str, int] = {}  # message type -> sends reported as not sent
        self.posted = 0  # sends, counting each repeat
        self._post_raised = False
        self._unconfirmed: List[Dict[str, Any]] = []  # warnings and errors reported as not sent
        self._cancel = threading.Event()
        self._finished = threading.Event()  # the push itself has returned
        self._closing = False
        self._lock = threading.Lock()
        self._seq = itertools.count(1)
        self._questions = itertools.count(1)
        self._pending: Dict[int, List[Any]] = {}  # id -> [event, answer, shown to the user]
        self._thread: Optional[threading.Thread] = None
        self._ticker: Optional[threading.Thread] = None

    # -- main-thread API ------------------------------------------------------

    def start(self) -> "PushWorker":
        """Start the push. Raises WorkerBusy if another push is running."""
        global _active
        with _guard:
            if _active is not None:
                raise WorkerBusy("A push is already running.")
            _active = self
        try:
            self._thread = threading.Thread(target=self._run, name=f"PushToGitHub-push-{self.job}", daemon=True)
            self._ticker = threading.Thread(target=self._tick, name=f"PushToGitHub-tick-{self.job}", daemon=True)
            # The ticker first: a push that ends at once must find it started.
            self._ticker.start()
            self._thread.start()
        except BaseException:
            with _guard:
                _active = None
            raise
        return self

    def cancel(self) -> None:
        """Ask the push to stop; any open question is answered No."""
        self._cancel.set()
        self._release_questions()

    @property
    def cancel_requested(self) -> bool:
        return self._cancel.is_set()

    def answer(self, request_id: int, yes: bool) -> bool:
        """Answer question *request_id*. False if it is no longer waiting (timed out, cancelled).

        The first answer stands: a question released as No by a cancel or
        a shutdown can't be turned into Yes by an answer that comes after.
        """
        with self._lock:
            entry = self._pending.get(request_id)
            if entry is None or entry[0].is_set():
                return False
            entry[1] = bool(yes)
            entry[0].set()
            return True

    def question_shown(self, request_id: int) -> bool:
        """The main thread is about to ask question *request_id*. False: don't ask it.

        False when the worker no longer waits for it (answered, timed out,
        cancelled, given up as undelivered) or it has been shown already, so
        a question that arrives late or twice is never put to the user. True
        also tells the worker that the question did arrive.
        """
        with self._lock:
            entry = self._pending.get(request_id)
            if entry is None or entry[2] or entry[0].is_set():
                return False
            entry[2] = True
            return True

    def result_received(self) -> None:
        """The main thread has the last message: stop sending it again."""
        with self._lock:
            self._result_received = True
            self.terminal_delivered = True
        self._settled.set()

    def shutdown(self, timeout: float = 5.0) -> bool:
        """Cancel, release open questions as No, and wait up to *timeout* s. True if it ended."""
        self._closing = True
        self.cancel()
        self._settled.set()  # stop waiting for the result to be collected
        for thread in (self._thread, self._ticker):
            if thread is not None and thread is not threading.current_thread():
                thread.join(timeout)
        return not self.is_alive()

    def is_alive(self) -> bool:
        return any(t is not None and t.is_alive() for t in (self._thread, self._ticker))

    # -- worker-thread side ---------------------------------------------------

    def post_message(self, message: Dict[str, Any]) -> bool:
        """Send one message to the main thread. Never raises.

        False means that the message was reported as not sent, which is not
        proof that it won't arrive (DEF-005); see the module docstring.
        """
        return self._send(self._stamp(message))

    def _stamp(self, message: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            return dict(message, job=self.job, seq=next(self._seq))

    def _send(self, stamped: Dict[str, Any]) -> bool:
        """Post a stamped message (again). The same ``seq`` marks it as the same message."""
        kind = str(stamped.get("type"))
        try:
            accepted = self._post(stamped) is not False
        except Exception:
            # The traceback once per push: a post that keeps failing is
            # tried again up to delivery_grace / delivery_retry times.
            if self.logger and not self._post_raised:
                self.logger.exception("Couldn't pass a push message to Fusion")
            self._post_raised = True
            accepted = False
        with self._lock:
            self.posted += 1
            if not accepted:
                self.refused[kind] = self.refused.get(kind, 0) + 1
                if kind in ("warn", "error") and stamped not in self._unconfirmed:
                    self._unconfirmed.append(stamped)
        return accepted

    def unconfirmed_messages(self) -> List[Dict[str, Any]]:
        """Warnings and errors that were reported as not sent, oldest first.

        They aren't sent again (the push doesn't wait for them). The main
        thread shows those it never received before it reports the result,
        so "the previous message said why" stays true.
        """
        with self._lock:
            return list(self._unconfirmed)

    def ask(self, text: str) -> bool:
        """Ask the main thread a Yes/No question and wait for the answer (No on timeout)."""
        if self._cancel.is_set() or self._closing:
            return False
        event = threading.Event()
        with self._lock:
            request_id = next(self._questions)
            self._pending[request_id] = [event, False, False]
        # A cancel or shutdown between the check above and registering this
        # question would otherwise leave it waiting for the full timeout.
        if self._cancel.is_set() or self._closing:
            with self._lock:
                self._pending.pop(request_id, None)
            return False
        try:
            question = self._stamp({"type": "confirm", "id": request_id, "text": text})
            if not self._send(question) and not self._question_arrives(question, request_id, event):
                return False
            if not event.wait(self._confirm_timeout):
                if self.logger:
                    self.logger.warning("No answer to a question within %s s; treated as No.", self._confirm_timeout)
                return False
            with self._lock:
                return bool(self._pending[request_id][1])
        finally:
            with self._lock:
                self._pending.pop(request_id, None)

    def _question_arrives(self, question: Dict[str, Any], request_id: int, event: threading.Event) -> bool:
        """The question was reported as not sent; wait, within bounds, for a sign that it arrived.

        Until 0.9.5 that report was an immediate No, and a question that
        arrived all the same was put to the user with nobody waiting for the
        answer (DEF-005). Now the question is sent again every
        ``delivery_retry`` seconds until Fusion takes it, the main thread
        shows it, or it is answered or released. True then: the caller waits
        for the answer as usual. False after ``delivery_grace`` seconds
        without any of that: the question is withdrawn, so that a late copy
        isn't shown, and it counts as No. Never Yes without an answer.
        """
        waited = 0.0
        while waited < self._delivery_grace:
            step = min(self._delivery_retry, self._delivery_grace - waited)
            if event.wait(step):
                return True  # answered, or released by a cancel or a shutdown
            waited += step
            with self._lock:
                if self._pending[request_id][2]:
                    return True  # on screen
            if waited < self._delivery_grace and self._send(question):
                return True  # queued this time
        with self._lock:
            if self._pending[request_id][2] or event.is_set():
                return True
            self._pending.pop(request_id, None)
        if self.logger:
            self.logger.warning(
                "A question couldn't be shown in Fusion: no sign of it %s s after it was first reported as "
                "not sent. Treated as No.", self._delivery_grace)
        return False

    def _release_questions(self) -> None:
        with self._lock:
            for entry in self._pending.values():
                entry[1] = False
                entry[0].set()

    def _tick(self) -> None:
        while not self._finished.wait(self._tick_seconds):
            self.post_message({"type": "tick", "cancel_requested": self._cancel.is_set()})

    def _run(self) -> None:
        global _active
        # Replaced below; kept if something other than an Exception (for
        # example SystemExit) ends the push, so the main thread still hears.
        terminal: Dict[str, Any] = {"type": "failed", "error": "The push stopped unexpectedly."}
        try:
            result = self.controller.execute(
                self.plan, WorkerGitUI(self), on_step=self._step, cancel=self._cancel
            )
            terminal = {"type": "done", "result": _jsonable(result)}
        except Exception as exc:
            if self.logger:
                self.logger.exception("Background push failed")
            terminal = {"type": "failed", "error": redact_secrets(f"{type(exc).__name__}: {exc}")}
        finally:
            # Whatever happens here, the single-push guard is released.
            try:
                self._finished.set()
                self._release_questions()
                ticker = self._ticker
                if ticker is not None and ticker.ident is not None and ticker is not threading.current_thread():
                    ticker.join(max(self._tick_seconds * 4, 2.0))
                if self._on_finish is not None:
                    self._on_finish()
            except Exception:
                if self.logger:
                    self.logger.exception("Clean-up after the push failed")
            finally:
                with _guard:
                    if _active is self:
                        _active = None
                self._send_result(terminal)
                self._log_refusals()

    def _send_result(self, terminal: Dict[str, Any]) -> None:
        """Send the last message, and keep at it if it is reported as not sent (DEF-005).

        Until 0.9.5 one such report was logged as a failure and made the
        bridge forget the job, although the result then arrived. Now the
        result is kept in ``terminal`` and sent again until the main thread
        has it. If there is still no sign of it after ``delivery_grace``
        seconds, ``terminal_delivered`` becomes False and the bridge reports
        the result itself the next time the dialog is opened or a backup or
        a setup check is started.
        """
        self.terminal = terminal = self._stamp(terminal)
        kind = terminal.get("type")
        if self._send(terminal):
            with self._lock:
                self.terminal_delivered = True
            return
        if self.logger and not self._closing:
            # INFO, not a warning: in Fusion 2707.1.38 every send is reported
            # this way and every one arrives (live run of 0.9.7: 23 of 23
            # pushes). What does go wrong is logged below, as an error.
            self.logger.info(
                "The push's result (%s) was reported as not sent. It may arrive all the same; "
                "sending it again until it does.", kind)
        attempts, waited = 1, 0.0
        while waited < self._delivery_grace:
            step = min(self._delivery_retry, self._delivery_grace - waited)
            if self._settled.wait(step):
                break
            waited += step
            if waited >= self._delivery_grace:
                break
            attempts += 1
            if self._send(terminal):
                with self._lock:
                    self.terminal_delivered = True
                if self.logger:
                    self.logger.info("Fusion took the push's result (%s) at attempt %d.", kind, attempts)
                return
        with self._lock:
            received = self._result_received
            if not received:
                self.terminal_delivered = False
        if not self.logger:
            return
        if received:
            self.logger.info(
                "The push's result (%s) reached Fusion although it had been reported as not sent "
                "(%d time(s)).", kind, attempts)
        elif self._closing:
            self.logger.info("The add-in stopped before the push's result (%s) could be shown.", kind)
        else:
            self.logger.error(
                "No sign that the push's result (%s) reached Fusion within %s s (sent %d times). It is kept, "
                "and is reported when it arrives or the next time the Push to GitHub dialog is opened.",
                kind, self._delivery_grace, attempts)

    def _log_refusals(self) -> None:
        """One line per job, for diagnosis: how many sends were reported as not sent."""
        with self._lock:
            refused, posted = dict(self.refused), self.posted
        if refused and self.logger:
            self.logger.info(
                "%d of this push's %d sends to Fusion were reported as not sent: %s.",
                sum(refused.values()), posted,
                ", ".join(f"{kind} x{count}" for kind, count in sorted(refused.items())))

    def _step(self, text: str) -> None:
        self.post_message({"type": "step", "text": redact_secrets(text)})


__all__ = [
    "CONFIRM_TIMEOUT_SECONDS",
    "DELIVERY_GRACE_SECONDS",
    "DELIVERY_RETRY_SECONDS",
    "TICK_SECONDS",
    "PushWorker",
    "WorkerBusy",
    "WorkerGitUI",
    "active_worker",
    "is_busy",
    "shutdown_active",
]
