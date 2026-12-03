#!/usr/bin/env python3
"""Tests for the helper time-limit alerts (codex-watchdog.py check_helpers), alert.py and usage-pick.py.

Run: python3 -I ~/.claude/shared/test_alerts_usage.py
Nothing here sends a real notification: the alert functions are replaced with recorders.
"""
import importlib.util
import json
import os
import subprocess
import tempfile
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


watchdog = load("watchdog", "codex-watchdog.py")
usage = load("usage", "usage-pick.py")
alert = load("alert_mod", "alert.py")


class HelperAlerts(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        watchdog.HELPER_DIR = self.dir
        watchdog.log = lambda message: None
        self.sent = []
        self.phone_ok = True
        watchdog.ALERT = types.SimpleNamespace(
            mac=lambda t, m: self.sent.append("mac") or True,
            phone=lambda t, m: self.sent.append("phone") or self.phone_ok)
        self.args = types.SimpleNamespace(dry_run=False)

    def stamp(self, agent_id, minutes_ago):
        with open(os.path.join(self.dir, agent_id + ".json"), "w") as f:
            json.dump({"agent_id": agent_id, "started": time.time() - minutes_ago * 60,
                       "cwd": "/x/proj"}, f)

    def test_overdue_alerts_once_per_channel(self):
        self.stamp("a1", 25)  # no transcript, so the 20-minute default applies
        state = {}
        watchdog.check_helpers(state, time.time(), self.args)
        watchdog.check_helpers(state, time.time(), self.args)
        self.assertEqual(self.sent, ["mac", "phone"])

    def test_failed_phone_retries_without_resending_mac(self):
        self.stamp("a2", 25)
        state = {}
        self.phone_ok = False
        watchdog.check_helpers(state, time.time(), self.args)
        self.phone_ok = True
        watchdog.check_helpers(state, time.time(), self.args)
        self.assertEqual(self.sent, ["mac", "phone", "phone"])

    def test_within_limit_and_finished_are_silent(self):
        self.stamp("a3", 5)
        watchdog.check_helpers({}, time.time(), self.args)
        self.assertEqual(self.sent, [])

    def test_limit_read_from_brief(self):
        watchdog.TRANSCRIPT_GLOBS = [os.path.join(self.dir, "agent-{id}.jsonl")]
        with open(os.path.join(self.dir, "agent-a4.jsonl"), "w") as f:
            f.write(json.dumps({"message": {"content": "Time limit: 1 minutes\nDo the thing"}}) + "\n")
        self.assertEqual(watchdog.helper_limit("a4"), 1)
        self.assertEqual(watchdog.helper_limit("missing"), watchdog.DEFAULT_HELPER_MINUTES)

    def test_old_stamp_forgotten_and_race_safe(self):
        self.stamp("a5", 25 * 60)
        path = os.path.join(self.dir, "a5.json")
        real_remove = os.remove

        def remove_twice(p):  # the stop hook deletes it first; the watchdog must not crash
            real_remove(p)
            real_remove(p)
        watchdog.os.remove = remove_twice
        try:
            watchdog.check_helpers({}, time.time(), self.args)
        finally:
            watchdog.os.remove = real_remove
        self.assertFalse(os.path.exists(path))
        self.assertEqual(self.sent, [])


class AlertDelivery(unittest.TestCase):
    def test_send_survives_missing_programs(self):
        real_run = alert.subprocess.run

        def boom(*a, **k):
            raise OSError("no such program")
        alert.subprocess.run = boom
        alert.HA_ENV = os.path.join(tempfile.mkdtemp(), ".ha_env")
        with open(alert.HA_ENV, "w") as f:
            f.write("HA_URL=http://localhost:9\nHA_TOKEN=t\n")
        try:
            self.assertEqual(alert.send("t", "m"), (False, False))
        finally:
            alert.subprocess.run = real_run

    def test_unreachable_home_assistant_returns_false_quickly(self):
        alert.HA_ENV = os.path.join(tempfile.mkdtemp(), ".ha_env")
        with open(alert.HA_ENV, "w") as f:
            f.write("HA_URL=http://localhost:9\nHA_TOKEN=t\n")
        start = time.time()
        self.assertFalse(alert.phone("t", "m"))
        self.assertLess(time.time() - start, 25)


class UsagePick(unittest.TestCase):
    def side(self, week, five=None, age_days=0):
        return {"weekly_used": week, "five_hour_used": five, "saved_at": time.time() - age_days * 86400}

    def test_cases(self):
        s = self.side
        cases = [
            (s(90), s(5), "codex"),             # Codex has more room
            (s(10), s(50), "claude"),           # Claude has more room
            (s(30), s(30), "claude"),           # tie keeps the default
            (s(10), s(5, five=95), "claude"),   # Codex at its 5-hour limit
            (s(90, five=95), s(95), "codex"),   # Claude at its 5-hour limit
            (s(90), s(5, age_days=8), "claude"),  # Codex number too old
            (None, s(5), "codex"),              # Claude number missing
            (None, None, "claude"),             # nothing known: default
        ]
        for claude, codex, want in cases:
            self.assertEqual(usage.pick(claude, codex)[0], want, (claude, codex))


if __name__ == "__main__":
    unittest.main(verbosity=1)
