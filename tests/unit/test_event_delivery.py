"""What Fusion says about posting a message is advice, not proof (DEF-005).

In Fusion, on 2026-12-06 with 0.9.4, ``fireCustomEvent`` returned a false
value for the message that ends a backup, and Fusion delivered that message
8 ms later. The log called the result lost; the summary appeared all the
same. The code of 0.9.5 could do worse with the same false value: forget the
job before its result arrived, or count a question as answered No and then
put it to the user with nobody waiting for the answer.

These tests cover both layers:

- the worker alone (no Fusion), with a ``post`` that reports what the test
  chooses;
- the add-in through the simulated Fusion, whose ``fireCustomEvent`` can be
  made to misreport (``custom_event_fault``): a false value for an event it
  delivers (seen in Fusion), a false value for an event it loses (what the
  documentation's false means; not seen), or an exception (not seen).

Nothing here shows how Fusion behaves. It shows what the add-in does for
each of those answers. Waits are bounded; where a test needs time to pass
(the worker's own bounded wait), the bound is set small for that test.
"""

import contextlib
import json
import logging
import threading
import time
from unittest import mock

import _paths  # noqa: F401
import adsk.core
from addin_harness import DialogResults, worker_threads
from test_push_worker import ScriptedController, WorkerTestCase
from test_worker_bridge import BridgeTestCase

import fusion_bridge
import fusion_git_core as core
import push_worker
import Push_To_GitHub as addin

YES = DialogResults.DialogYes
WAIT = 30  # seconds; upper bound for any single wait
TOKEN = "ghp_" + "k" * 36
SUMMARY = 'Backed up "Bracket" to GitHub.'
OLD_ERROR = "couldn't be passed to Fusion"


def wait_until(condition, timeout=WAIT):
    """True as soon as *condition()* is; False after *timeout* s."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.01)
    return bool(condition())


# -- the worker alone ---------------------------------------------------------------


class Post:
    """A ``post`` for the worker that answers as scripted and keeps what was sent.

    ``Post(confirm=False)``: every question is reported as not sent.
    ``Post(done=[False, True])``: the first result is, the second isn't.
    ``Post(confirm="raise")``: posting a question raises.
    ``Post(confirm=lambda message: ...)``: decided for each message.
    """

    def __init__(self, **script):
        self.script = script
        self.sent = []
        self._lock = threading.Lock()

    def __call__(self, message):
        with self._lock:
            self.sent.append(message)
            answer = self.script.get(message["type"], True)
            if isinstance(answer, list):
                answer = answer.pop(0) if answer else True
            elif callable(answer):
                answer = answer(message)
        if answer == "raise":
            raise OSError("Fusion went away")
        return answer

    def of(self, kind):
        with self._lock:
            return [m for m in self.sent if m["type"] == kind]

    def wait_for(self, kind, count=1, timeout=WAIT):
        return wait_until(lambda: len(self.of(kind)) >= count, timeout)


def asks(text="Go on?"):
    def script(plan, ui, on_step, cancel):
        return {"answer": ui.confirm(text)}

    return script


def returns(result):
    def script(plan, ui, on_step, cancel):
        return result

    return script


class WorkerDeliveryCase(WorkerTestCase):
    def start(self, script, post, **kw):
        kw.setdefault("delivery_retry", 0.05)
        self.logger = mock.Mock()
        worker = push_worker.PushWorker(ScriptedController(script), "plan", post, self.logger, **kw)
        worker.start()
        return worker

    def result(self, worker, post):
        self.assertTrue(post.wait_for("done"), post.sent)
        self.assertTrue(wait_until(lambda: not worker.is_alive()))
        return post.of("done")[0]["result"]


class WorkerQuestionTests(WorkerDeliveryCase):
    def test_a_question_reported_as_not_sent_that_is_shown_waits_for_its_answer(self):
        post = Post(confirm=False)
        worker = self.start(asks(), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("confirm"))
        question = post.of("confirm")[0]
        # It arrived after all: the main thread says so, asks, and answers.
        self.assertTrue(worker.question_shown(question["id"]))
        self.assertFalse(worker.question_shown(question["id"]))  # a second copy isn't asked
        self.assertTrue(worker.answer(question["id"], True))
        self.assertEqual(self.result(worker, post), {"answer": True})

    def test_a_question_on_screen_is_not_withdrawn_when_the_wait_for_its_arrival_ends(self):
        post = Post(confirm=False)
        worker = self.start(asks(), post, delivery_grace=0.3)
        self.assertTrue(post.wait_for("confirm"))
        question = post.of("confirm")[0]
        self.assertTrue(worker.question_shown(question["id"]))  # it is on screen
        sent = len(post.of("confirm"))
        time.sleep(0.6)  # the user reads it for longer than the wait for its arrival
        self.assertLessEqual(len(post.of("confirm")), sent + 1)  # no longer sent again
        self.assertEqual(post.of("done"), [])  # still waiting for the answer
        self.assertTrue(worker.answer(question["id"], True))
        self.assertEqual(self.result(worker, post), {"answer": True})
        self.assertFalse(self.logger.warning.called)

    def test_a_late_copy_of_one_question_is_not_taken_for_the_next(self):
        def script(plan, ui, on_step, cancel):
            return {"first": ui.confirm("First?"), "second": ui.confirm("Second?")}

        # Only the first question is reported as not sent, and it never arrives.
        post = Post(confirm=lambda message: message["id"] != 1)
        worker = self.start(script, post, delivery_grace=0.3)
        self.assertTrue(wait_until(lambda: any(q["id"] == 2 for q in post.of("confirm"))))
        first = post.of("confirm")[0]
        self.assertEqual((first["id"], first["text"]), (1, "First?"))
        # The first turns up now, while the second is open: not asked, and a Yes to it goes nowhere.
        self.assertFalse(worker.question_shown(first["id"]))
        self.assertFalse(worker.answer(first["id"], True))
        self.assertEqual(post.of("done"), [])  # the second is still waiting
        self.assertTrue(worker.question_shown(2))
        self.assertTrue(worker.answer(2, True))
        self.assertEqual(self.result(worker, post), {"first": False, "second": True})

    def test_a_yes_after_a_cancel_does_not_count(self):
        post = Post()
        gate = threading.Event()

        def script(plan, ui, on_step, cancel):
            answer = ui.confirm("Go on?")
            gate.wait(WAIT)
            return {"answer": answer}

        worker = self.start(script, post)
        self.assertTrue(post.wait_for("confirm"))
        question = post.of("confirm")[0]
        self.assertTrue(worker.question_shown(question["id"]))
        worker.cancel()  # releases the question as No
        self.assertFalse(worker.answer(question["id"], True))  # the box is answered afterwards
        gate.set()
        self.assertEqual(self.result(worker, post), {"answer": False})

    def test_a_question_that_never_arrives_is_no_after_a_bounded_wait(self):
        post = Post(confirm=False)
        started = time.monotonic()
        worker = self.start(asks(), post, delivery_grace=0.5)
        self.assertEqual(self.result(worker, post), {"answer": False})
        self.assertGreaterEqual(time.monotonic() - started, 0.4)  # not at once: it was given time to arrive
        questions = post.of("confirm")
        self.assertGreater(len(questions), 1)  # sent again meanwhile
        self.assertEqual({(q["seq"], q["id"]) for q in questions}, {(questions[0]["seq"], questions[0]["id"])})
        # A copy that turns up now isn't asked, and a Yes to it changes nothing.
        self.assertFalse(worker.question_shown(questions[0]["id"]))
        self.assertFalse(worker.answer(questions[0]["id"], True))
        self.assertIn("couldn't be shown", self.logger.warning.call_args[0][0])

    def test_a_question_whose_posting_raises_is_no_after_the_same_bounded_wait(self):
        post = Post(confirm="raise")
        worker = self.start(asks(), post, delivery_grace=0.3)
        self.assertEqual(self.result(worker, post), {"answer": False})
        self.assertGreater(len(post.of("confirm")), 1)  # tried again, and it raised each time
        self.assertEqual(self.logger.exception.call_count, 1)  # the traceback once, not per attempt
        self.assertEqual(worker.refused["confirm"], len(post.of("confirm")))

    def test_a_question_that_fusion_takes_at_a_later_attempt_waits_for_its_answer(self):
        post = Post(confirm=[False, False, True])
        worker = self.start(asks(), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("confirm", 3))
        self.assertTrue(worker.answer(post.of("confirm")[0]["id"], True))
        self.assertEqual(self.result(worker, post), {"answer": True})
        self.assertEqual(len(post.of("confirm")), 3)  # not sent again once it was taken

    def test_cancel_ends_the_wait_for_a_question_that_has_not_arrived(self):
        post = Post(confirm=False)
        worker = self.start(asks(), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("confirm"))
        started = time.monotonic()
        worker.cancel()
        self.assertEqual(self.result(worker, post), {"answer": False})
        self.assertLess(time.monotonic() - started, 10)
        self.assertFalse(worker.question_shown(post.of("confirm")[0]["id"]))

    def test_shutdown_ends_the_wait_for_a_question_that_has_not_arrived(self):
        post = Post(confirm=False)
        worker = self.start(asks(), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("confirm"))
        self.assertTrue(worker.shutdown(10))
        self.assertEqual(post.of("done")[0]["result"], {"answer": False})

    def test_a_question_fusion_takes_is_sent_once(self):
        post = Post()
        worker = self.start(asks(), post, confirm_timeout=0.3)
        self.assertEqual(self.result(worker, post), {"answer": False})  # nobody answered
        self.assertEqual(len(post.of("confirm")), 1)
        self.assertEqual(worker.refused, {})


class WorkerResultTests(WorkerDeliveryCase):
    RESULT = {"branch": "main", "commit": "c" * 40}

    def ended(self, worker):
        self.assertTrue(wait_until(lambda: not worker.is_alive()))

    def errors(self):
        return [call[0][0] % call[0][1:] for call in self.logger.error.call_args_list]

    def test_a_result_reported_as_not_sent_that_arrives_is_not_called_lost(self):
        post = Post(done=False)
        worker = self.start(returns(self.RESULT), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("done"))
        self.assertIsNone(worker.terminal_delivered)  # not known yet; nothing has been given up
        worker.result_received()  # the event arrived: the main thread has it
        self.ended(worker)
        self.assertIs(worker.terminal_delivered, True)
        self.assertEqual(self.errors(), [])
        self.assertTrue(any("reached Fusion although" in call[0][0] for call in self.logger.info.call_args_list))

    def test_a_result_that_never_arrives_is_kept_and_the_log_says_what_is_known(self):
        post = Post(done=False)
        worker = self.start(returns(self.RESULT), post, delivery_grace=0.4)
        self.ended(worker)
        self.assertIs(worker.terminal_delivered, False)
        self.assertEqual(worker.terminal["result"], self.RESULT)  # still there for the main thread
        results = post.of("done")
        self.assertGreater(len(results), 1)
        self.assertEqual(len({m["seq"] for m in results}), 1)  # the same message each time
        self.assertEqual(len(self.errors()), 1)
        self.assertIn("No sign that the push's result (done) reached Fusion", self.errors()[0])
        self.assertNotIn(OLD_ERROR, self.errors()[0])
        # It arrives after all: taking it is still possible, and is recorded.
        worker.result_received()
        self.assertIs(worker.terminal_delivered, True)

    def test_a_result_fusion_takes_at_a_later_attempt_is_delivered(self):
        post = Post(done=[False, True])
        worker = self.start(returns(self.RESULT), post, delivery_grace=WAIT)
        self.ended(worker)
        self.assertIs(worker.terminal_delivered, True)
        self.assertEqual(len(post.of("done")), 2)
        self.assertEqual(self.errors(), [])

    def test_a_result_whose_posting_raises_is_kept_too(self):
        post = Post(done="raise")
        worker = self.start(returns(self.RESULT), post, delivery_grace=0.3)
        self.ended(worker)
        self.assertIs(worker.terminal_delivered, False)
        self.assertEqual(worker.terminal["result"], self.RESULT)

    def test_shutdown_ends_a_worker_that_is_still_sending_its_result(self):
        post = Post(done=False)
        worker = self.start(returns(self.RESULT), post, delivery_grace=WAIT)
        self.assertTrue(post.wait_for("done", 2))
        started = time.monotonic()
        self.assertTrue(worker.shutdown(10))
        self.assertLess(time.monotonic() - started, 10)
        self.assertIs(worker.terminal_delivered, False)
        self.assertEqual(self.errors(), [])  # stopping isn't an error

    def test_a_result_fusion_takes_is_sent_once(self):
        post = Post()
        worker = self.start(returns(self.RESULT), post)
        self.ended(worker)
        self.assertIs(worker.terminal_delivered, True)
        self.assertEqual(len(post.of("done")), 1)
        self.assertEqual(self.errors(), [])
        self.assertEqual(worker.refused, {})

    def test_warnings_and_errors_reported_as_not_sent_are_kept_for_the_main_thread(self):
        def script(plan, ui, on_step, cancel):
            ui.warn("careful")
            ui.error("it broke")
            return None

        post = Post(warn=False, error=False, done=True)
        worker = self.start(script, post)
        self.ended(worker)
        self.assertEqual([(m["type"], m["text"]) for m in worker.unconfirmed_messages()],
                         [("warn", "careful"), ("error", "it broke")])
        self.assertEqual(worker.refused, {"warn": 1, "error": 1})
        self.assertEqual(len(post.of("warn")), 1)  # the push doesn't wait for these


# -- the add-in, through the simulated Fusion -----------------------------------------


class Faults:
    """Makes the simulated ``fireCustomEvent`` misreport messages of the given types; keeps what was fired."""

    def __init__(self, modes):
        self.modes = modes
        self.fired = []
        self._lock = threading.Lock()

    def __call__(self, event_id, info):
        message = json.loads(info)
        with self._lock:
            self.fired.append(message)
        return self.modes.get(message.get("type"))

    def of(self, kind):
        with self._lock:
            return [m for m in self.fired if m.get("type") == kind]

    def wait_for(self, kind, count=1, timeout=WAIT):
        return wait_until(lambda: len(self.of(kind)) >= count, timeout)


class _CapturedLog(logging.Handler):
    """Keeps the add-in's log records, beside the handlers the add-in set up itself."""

    def __init__(self):
        super().__init__(level=logging.INFO)
        self.records = []

    def emit(self, record):
        self.records.append(record)

    @property
    def output(self):
        return [f"{record.levelname}:{record.getMessage()}" for record in self.records]


class DeliveryTestCase(BridgeTestCase):
    retry = 0.05
    grace = WAIT  # long: the test decides when a message arrives

    def setUp(self):
        super().setUp()
        for name, value in (("DELIVERY_RETRY_SECONDS", self.retry), ("DELIVERY_GRACE_SECONDS", self.grace)):
            # create=True: so that these tests can also be run against a source
            # without the constants (0.9.5), to see them fail for the right reason.
            patcher = mock.patch.object(push_worker, name, value, create=True)
            patcher.start()
            self.addCleanup(patcher.stop)
        # A worker that was sending its result again ends a moment after the
        # main thread has taken it; the harness looks for leftover threads at once.
        self.addCleanup(wait_until, lambda: worker_threads() == [], 10)

    def misreport(self, **modes):
        faults = Faults(modes)
        self.app.custom_event_fault = faults
        return faults

    @contextlib.contextmanager
    def log(self):
        """The add-in's log records from here on. Use after the add-in has started (open_dialog)."""
        # Not assertLogs: it sets the logger's own handlers aside and puts
        # them back afterwards, so an add-in stopped inside the capture
        # would never close its log file, and the test's temporary folder
        # could not be removed on Windows.
        captured = _CapturedLog()
        target = logging.getLogger(addin.CMD_ID)
        target.addHandler(captured)
        try:
            yield captured
        finally:
            target.removeHandler(captured)

    def errors(self, captured):
        return [record.getMessage() for record in captured.records if record.levelno >= logging.ERROR]

    def summaries(self):
        return [text for text in self.ui.texts() if SUMMARY in text]

    def commits(self):
        """Backups on the remote, on any branch (not counting the commit that set the repository up)."""
        return int(core.git_run(self.origin, "rev-list", "--count", "--all").stdout) - 1

    def worker_ended(self):
        self.assertTrue(wait_until(lambda: worker_threads() == []), worker_threads())

    def ask_to_reuse_main(self):
        """A dialog whose backup asks, from the worker, whether to add to the main branch."""
        command = self.open_dialog()
        command.commandInputs.itemById("branchPreview").value = "main"
        return command

    def branch_questions(self):
        return [q for q in self.ui.questions if "main branch" in q]


class ResultDeliveryTests(DeliveryTestCase):
    def test_the_sequence_seen_in_fusion_ends_with_one_summary_and_no_error(self):
        # 2026-12-06: false for "done", delivered 8 ms later.
        command = self.open_dialog()
        self.misreport(done=adsk.core.FIRE_FALSE_BUT_QUEUED)
        with self.log() as captured:
            self.assertFalse(self.push(command).executeFailed, self.ui.texts())
            self.worker_ended()
        self.assertEqual(len(self.summaries()), 1)
        self.assertEqual(self.commits(), 1)
        self.assertFalse(addin.bridge.busy)
        self.assertEqual(self.errors(captured), [])
        self.assertNotIn(OLD_ERROR, "\n".join(captured.output))
        # Kept for diagnosis, without a claim about who reported it or why.
        self.assertIn("were reported as not sent: done x1", "\n".join(captured.output))

    def test_asking_whether_a_backup_is_running_does_not_lose_a_result_on_its_way(self):
        # 0.9.5 forgot the job here, and the summary with it.
        command = self.open_dialog()
        faults = self.misreport(done=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.assertTrue(faults.wait_for("done"))  # fired and reported as not sent; nothing is delivered yet
        self.assertTrue(addin.bridge.busy)
        self.wait_for_push()
        self.assertEqual(len(self.summaries()), 1)

    def test_a_result_sent_several_times_is_shown_once(self):
        command = self.open_dialog()
        faults = self.misreport(done=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.assertTrue(faults.wait_for("done", 3))  # nothing is delivered meanwhile: three copies are queued
        self.wait_for_push()
        self.app.process_events(timeout=0.3)  # the other copies
        self.assertEqual(len(self.summaries()), 1)
        self.assertEqual(self.commits(), 1)

    def test_when_fusion_takes_every_message_nothing_is_sent_twice(self):
        command = self.open_dialog()
        faults = self.misreport()
        with self.log() as captured:
            self.assertFalse(self.push(command).executeFailed, self.ui.texts())
            self.worker_ended()
        seqs = [m["seq"] for m in faults.fired]
        self.assertEqual(len(seqs), len(set(seqs)))
        self.assertEqual(len(self.summaries()), 1)
        self.assertNotIn("not sent", "\n".join(captured.output))


class LostResultTests(DeliveryTestCase):
    grace = 0.4  # the worker stops waiting soon; nothing arrives in these tests

    def lose(self, mode, reopen=False):
        """Start a backup whose result Fusion never delivers; return when the worker has stopped waiting.

        With *reopen*, the user opens the dialog again while that backup is
        still running; ``self.reopened`` is that dialog.
        """
        command = self.open_dialog()
        faults = self.misreport(done=mode)
        with self.log() as captured:
            self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
            worker = addin.bridge.worker
            if reopen:
                self.reopened = self.open_dialog()
                self.assertIsNot(worker.terminal_delivered, False)  # opened before anything was given up
            # Nothing is delivered meanwhile: the worker needs no answer from the main thread.
            self.assertTrue(wait_until(lambda: worker.terminal_delivered is False))
            self.worker_ended()
        self.app.custom_event_fault = None
        return faults, captured

    def test_a_result_that_never_arrives_is_reported_when_the_dialog_is_next_opened(self):
        self.lose(adsk.core.FIRE_FALSE_NOT_QUEUED)
        self.assertEqual(self.summaries(), [])
        self.assertTrue(any(p.isShowing for p in self.ui.progress_dialogs))  # still "Pushing to GitHub"
        command = self.open_dialog()
        self.assertEqual(len(self.summaries()), 1)
        self.assertFalse(any(p.isShowing for p in self.ui.progress_dialogs))
        self.assertFalse(addin.bridge.busy)
        self.assertFalse(self.push(command, message="Second").executeFailed, self.ui.texts())
        self.assertEqual(len(self.summaries()), 2)

    def test_a_result_that_never_arrives_is_reported_when_the_next_backup_is_started(self):
        # The dialog was opened again before the earlier backup's result went missing.
        faults, captured = self.lose(adsk.core.FIRE_FALSE_NOT_QUEUED, reopen=True)
        self.assertEqual(self.summaries(), [])  # nothing has reached the main thread
        self.assertGreater(len(faults.of("done")), 1)  # sent again, as the same message
        self.assertEqual(len({m["seq"] for m in faults.of("done")}), 1)
        errors = self.errors(captured)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("No sign that the push's result (done) reached Fusion", errors[0])
        self.assertEqual(self.commits(), 1)  # GitHub has the backup, and the user is about to be told
        # The next backup: first the earlier result, then its own.
        self.assertFalse(self.push(self.reopened, message="Second").executeFailed, self.ui.texts())
        self.assertEqual(len(self.summaries()), 2)
        self.assertEqual(self.commits(), 2)
        self.assertFalse(addin.bridge.busy)
        # A copy of the first result that turns up now changes nothing.
        shown = len(self.ui.messages)
        addin.bridge.handle(json.dumps(faults.of("done")[0]))
        self.assertEqual(len(self.ui.messages), shown)

    def test_a_result_whose_posting_raises_is_reported_the_next_time_it_is_asked_about(self):
        self.lose(adsk.core.FIRE_RAISES)
        self.assertEqual(self.summaries(), [])
        self.assertFalse(addin.bridge.busy)  # asks; the result is reported here
        self.assertEqual(len(self.summaries()), 1)
        self.assertFalse(any(p.isShowing for p in self.ui.progress_dialogs))
        self.assertFalse(addin.bridge.busy)
        self.assertEqual(len(self.summaries()), 1)  # once

    def test_a_result_that_arrives_after_the_worker_stopped_waiting_is_still_shown_once(self):
        self.lose(adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.app.process_events(timeout=0.3)  # here it is, late
        self.assertEqual(len(self.summaries()), 1)
        self.assertFalse(addin.bridge.busy)
        self.assertEqual(len(self.summaries()), 1)

    def test_a_setup_check_whose_result_never_arrives_is_reported_when_the_dialog_is_next_opened(self):
        command = self.open_dialog()
        self.misreport(done=adsk.core.FIRE_FALSE_NOT_QUEUED)
        adsk.core.click(command, "checkSetup")
        worker = addin.bridge.worker
        self.assertEqual(addin.bridge.job.kind, "setup_check")
        self.assertTrue(wait_until(lambda: worker.terminal_delivered is False))
        self.worker_ended()
        self.app.custom_event_fault = None
        self.assertEqual([t for t in self.ui.texts() if t.startswith("Check My Setup")], [])
        self.open_dialog()
        reports = [t for t in self.ui.texts() if t.startswith("Check My Setup")]
        self.assertEqual(len(reports), 1, self.ui.texts())
        self.assertIn("GitHub accepted the sign-in.", reports[0])
        self.assertFalse(any(p.isShowing for p in self.ui.progress_dialogs))
        self.assertFalse(addin.bridge.busy)
        self.assertEqual(self.remote_branches(), [])  # a check; nothing was backed up

    def test_a_warning_that_never_arrives_is_shown_before_the_result_that_refers_to_it(self):
        # A token in the folder's address: warned about by the worker; the
        # backup to this unreachable address then fails.
        core.git_run(self.work, "remote", "set-url", "origin",
                     f"https://user:{TOKEN}@example.invalid/acme/designs.git")
        self.set_address("Designs", "https://example.invalid/acme/designs.git")
        command = self.open_dialog()
        self.misreport(warn=adsk.core.FIRE_FALSE_NOT_QUEUED)
        self.push(command)
        texts = self.ui.texts()
        warned = [i for i, text in enumerate(texts) if "contains a password or token" in text]
        ended = [i for i, text in enumerate(texts) if "The backup didn't complete" in text]
        self.assertEqual((len(warned), len(ended)), (1, 1), texts)
        self.assertLess(warned[0], ended[0])
        self.assertNotIn(TOKEN, "\n".join(texts))

    def test_a_warning_that_arrives_all_the_same_is_shown_once(self):
        core.git_run(self.work, "remote", "set-url", "origin",
                     f"https://user:{TOKEN}@example.invalid/acme/designs.git")
        self.set_address("Designs", "https://example.invalid/acme/designs.git")
        command = self.open_dialog()
        self.misreport(warn=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.push(command)
        self.assertEqual(len([t for t in self.ui.texts() if "contains a password or token" in t]), 1)


class QuestionDeliveryTests(DeliveryTestCase):
    def test_a_question_reported_as_not_queued_that_arrives_is_asked_once_and_its_answer_counts(self):
        # 0.9.5 counted it as No at once, then asked it with nobody waiting.
        self.first_push()
        command = self.ask_to_reuse_main()
        faults = self.misreport(confirm=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.answer(YES)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        # Nothing is delivered meanwhile: copies of the question queue up.
        self.assertTrue(faults.wait_for("confirm", 3))
        self.wait_for_push()
        self.assertEqual(len(self.branch_questions()), 1)
        self.assertIn("Saved to: main", self.last_message())
        self.assertEqual(self.commits(), 2)

    def test_cancel_while_a_question_is_on_its_way_backs_up_nothing_and_asks_nothing(self):
        self.first_push()
        command = self.ask_to_reuse_main()
        faults = self.misreport(confirm=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.assertTrue(faults.wait_for("confirm"))
        addin.bridge.worker.cancel()  # what Cancel in the progress window does
        self.wait_for_push()
        self.assertEqual(self.branch_questions(), [])
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.commits(), 1)


class LostQuestionTests(DeliveryTestCase):
    grace = 0.4

    def test_a_question_that_never_arrives_backs_up_nothing(self):
        # No answer is scripted: the harness fails the test if anything is asked.
        self.first_push()
        command = self.ask_to_reuse_main()
        self.misreport(confirm=adsk.core.FIRE_FALSE_NOT_QUEUED)
        with self.log() as captured:
            self.push(command)
        self.assertEqual(self.branch_questions(), [])
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.commits(), 1)
        self.assertIn("couldn't be shown in Fusion", "\n".join(captured.output))

    def test_a_question_whose_posting_raises_backs_up_nothing(self):
        self.first_push()
        command = self.ask_to_reuse_main()
        self.misreport(confirm=adsk.core.FIRE_RAISES)
        self.push(command)
        self.assertEqual(self.branch_questions(), [])
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.commits(), 1)

    def test_a_question_that_arrives_after_the_push_stopped_waiting_is_not_asked(self):
        self.first_push()
        command = self.ask_to_reuse_main()
        faults = self.misreport(confirm=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.assertTrue(faults.wait_for("done"))  # the push has given the question up and ended
        self.wait_for_push()  # only now is anything delivered
        self.app.process_events(timeout=0.3)
        self.assertEqual(self.branch_questions(), [])
        self.assertEqual(self.last_message(), fusion_bridge.NOTHING_PUSHED)
        self.assertEqual(self.commits(), 1)


class StopTests(DeliveryTestCase):
    def test_stopping_the_add_in_ends_a_push_that_is_still_sending_its_result(self):
        command = self.open_dialog()
        faults = self.misreport(done=adsk.core.FIRE_FALSE_NOT_QUEUED)
        with self.log() as captured:
            self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
            self.assertTrue(faults.wait_for("done", 2))  # being sent again
            started = time.monotonic()
            addin.stop(None)
            self.assertLess(time.monotonic() - started, 15)
            self.worker_ended()
        self.assertEqual(self.app.registered_custom_events, [])
        self.assertEqual(self.summaries(), [])
        self.assertEqual(self.errors(captured), [])  # stopping isn't an error

    def test_stopping_the_add_in_ends_a_push_that_waits_for_a_question_to_arrive(self):
        self.first_push()
        command = self.ask_to_reuse_main()
        faults = self.misreport(confirm=adsk.core.FIRE_FALSE_NOT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.assertTrue(faults.wait_for("confirm"))
        started = time.monotonic()
        addin.stop(None)
        self.assertLess(time.monotonic() - started, 15)
        self.worker_ended()
        self.assertEqual(self.branch_questions(), [])
        self.assertEqual(self.commits(), 1)

    def test_stopping_the_add_in_while_a_question_is_on_screen_backs_up_nothing(self):
        # The question arrives although it was reported as not sent; while it
        # is open the add-in is stopped, and then the user answers Yes.
        self.first_push()
        command = self.ask_to_reuse_main()
        self.misreport(confirm=adsk.core.FIRE_FALSE_BUT_QUEUED)
        self.assertFalse(self.press_ok(command).executeFailed, self.ui.texts())
        self.ui.while_message_box_open = lambda: addin.stop(None)
        self.answer(YES)
        self.app.process_events(timeout=WAIT, until=lambda: self.branch_questions())
        self.assertEqual(len(self.branch_questions()), 1)
        self.worker_ended()
        self.assertEqual(self.commits(), 1)  # the Yes came after the stop: nothing was added
        self.assertEqual(self.summaries(), [])


if __name__ == "__main__":
    import unittest

    unittest.main()
