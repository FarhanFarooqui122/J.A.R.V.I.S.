"""Unit tests for the pure action-payload helpers."""
import unittest

from action_utils import extract_json_object, normalize_plan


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


class NormalizePlanTests(unittest.TestCase):
    def test_returns_an_empty_plan_for_non_objects(self):
        self.assertEqual(normalize_plan(None), {"say": "", "actions": []})
        self.assertEqual(normalize_plan(["not", "a", "plan"]), {"say": "", "actions": []})

    def test_keeps_only_action_objects_with_a_name(self):
        plan = normalize_plan(
            {
                "say": "  working  ",
                "actions": [
                    {"action": "open_app", "name": "notepad"},
                    {"name": "missing action"},
                    {"action": "  "},
                    "not an object",
                    {"action": "screenshot"},
                ],
            }
        )
        self.assertEqual(plan["say"], "working")
        self.assertEqual(plan["actions"], [
            {"action": "open_app", "name": "notepad"},
            {"action": "screenshot"},
        ])

    def test_ignores_a_non_list_actions_field(self):
        self.assertEqual(
            normalize_plan({"say": "hi", "actions": {"action": "screenshot"}}),
            {"say": "hi", "actions": []},
        )

    def test_replaces_non_string_say_values(self):
        self.assertEqual(normalize_plan({"say": 42, "actions": []}), {"say": "", "actions": []})


if __name__ == "__main__":
    unittest.main()
