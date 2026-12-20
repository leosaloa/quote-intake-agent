import json
import subprocess
import sys
import unittest


def chat(*lines):
    result = subprocess.run(
        [sys.executable, "intake.py"], input="\n".join(lines) + "\n",
        capture_output=True, text=True, check=True, timeout=5,
    )
    return [json.loads(line) for line in result.stdout.splitlines()]


class Conversations(unittest.TestCase):
    def test_intake(self):
        first, second, last = chat("Lemon cake, for 18 guests, on 2096-06-12",
                                   "berry filling", "stars")
        self.assertIn("filling", first["message"])
        self.assertIn("decoration", second["message"])
        self.assertEqual(last["status"], "summary")
        self.assertEqual(last["preferences"], dict(
            date="2096-06-12", servings=18, flavor="lemon",
            filling="berry", decoration="stars"))

    def test_invalid_turn_rolls_back(self):
        for bad in ["0", "-1", "1000", "2096-02-31", "2000-01-01"]:
            with self.subTest(bad=bad):
                first, error, retry = chat("cream", "lemon and " + bad, "cocoa")
                self.assertEqual(error["status"], "invalid")
                self.assertEqual(first["preferences"], error["preferences"])
                self.assertEqual(retry["status"], "ask")

    def test_conflicts(self):
        for line in ["18 and cocoa", "18 and 20"]:
            first, end = chat("lemon", line)
            self.assertTrue(end["reason"].startswith("conflicting"))
            self.assertEqual(first["preferences"], end["preferences"])

    def test_terminal_review(self):
        for line, reason in [("Confirm the price?", "pricing"),
                             ("nut-free", "special request"),
                             ("delivery tomorrow", "unsupported message")]:
            with self.subTest(line=line):
                first, end = chat("plain", "12, " + line, "lemon")
                self.assertEqual(end["status"], "handoff")
                self.assertEqual(end["reason"], reason)
                self.assertEqual(end["preferences"], first["preferences"])

    def test_post_summary(self):
        _, end = chat("2096-12-03, 10, lemon, cream, plain", "How much?")
        self.assertEqual(end["reason"], "pricing")
