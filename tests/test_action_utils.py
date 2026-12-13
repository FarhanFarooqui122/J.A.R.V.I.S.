"""Unit tests for the pure action-payload helpers."""
import unittest

from action_utils import extract_json_object


class ExtractJsonObjectTests(unittest.TestCase):
    def test_reads_a_plain_object(self):
        self.assertEqual(
            extract_json_object('{"say": "hi", "actions": []}'),
            {"say": "hi", "actions": []},
        )

    def test_ignores_prose_around_the_object(self):
        self.assertEqual(
            extract_json_object('Sure, here you go:\n{"say": "hi", "actions": []}\nDone.'),
            {"say": "hi", "actions": []},
        )

    def test_skips_braces_that_are_not_json(self):
        self.assertEqual(
            extract_json_object('Use {curly braces} for this: {"say": "hi", "actions": []}'),
            {"say": "hi", "actions": []},
        )

    def test_returns_the_first_valid_object(self):
        self.assertEqual(
            extract_json_object('{"say": "first", "actions": []} {"say": "second", "actions": []}'),
            {"say": "first", "actions": []},
        )

    def test_returns_none_without_a_json_object(self):
        self.assertIsNone(extract_json_object("no json here"))
        self.assertIsNone(extract_json_object(""))
        self.assertIsNone(extract_json_object(None))


if __name__ == "__main__":
    unittest.main()
