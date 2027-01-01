"""Unit tests for the pure action-payload helpers."""
import datetime
import unittest

from action_utils import (
    as_bool,
    coerce_int,
    extract_json_object,
    is_protected_title,
    is_safe_app_name,
    normalize_instagram_user,
    normalize_keys,
    normalize_plan,
    normalize_scroll_amount,
    normalize_scroll_direction,
    normalize_search_query,
    normalize_text_input,
    normalize_volume_direction,
    normalize_volume_steps,
    normalize_wait_seconds,
    normalize_web_url,
    quick_answer,
    should_refuse_typing,
)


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


class NormalizeInstagramUserTests(unittest.TestCase):
    def test_accepts_a_normal_username(self):
        self.assertEqual(normalize_instagram_user("team.jarv1s_"), "team.jarv1s_")
        self.assertEqual(normalize_instagram_user("  @team.jarv1s_  "), "team.jarv1s_")

    def test_rejects_path_characters(self):
        for value in ("../admin", "foo/bar", "name?tab=1", "name#frag", "a" * 31):
            self.assertEqual(normalize_instagram_user(value), "", value)

    def test_rejects_non_string_values(self):
        self.assertEqual(normalize_instagram_user(None), "")
        self.assertEqual(normalize_instagram_user(42), "")


class NormalizeSearchQueryTests(unittest.TestCase):
    def test_strips_string_queries(self):
        self.assertEqual(normalize_search_query("  lofi beats  "), "lofi beats")
        self.assertEqual(normalize_search_query(" "), "")

    def test_rejects_missing_or_non_string_queries(self):
        for value in (None, 42, [], {}):
            self.assertEqual(normalize_search_query(value), "", repr(value))


class NormalizeTextInputTests(unittest.TestCase):
    def test_preserves_text_by_default_and_strips_on_request(self):
        self.assertEqual(normalize_text_input("  hello  "), "  hello  ")
        self.assertEqual(normalize_text_input("  hello  ", strip=True), "hello")
        self.assertEqual(normalize_text_input("   ", strip=True), "")

    def test_rejects_missing_or_non_string_values(self):
        for value in (None, True, 42, [], {}):
            self.assertEqual(normalize_text_input(value), "", repr(value))


class NormalizeWebUrlTests(unittest.TestCase):
    def test_adds_https_to_a_bare_host(self):
        self.assertEqual(normalize_web_url("example.com/path"), "https://example.com/path")
        self.assertEqual(normalize_web_url("  localhost:8000  "), "https://localhost:8000")

    def test_keeps_http_and_https_urls(self):
        self.assertEqual(normalize_web_url("http://example.com"), "http://example.com")
        self.assertEqual(normalize_web_url("https://example.com/a?b=1"), "https://example.com/a?b=1")
        self.assertEqual(normalize_web_url("https://[::1]:8080/path"), "https://[::1]:8080/path")

    def test_rejects_non_web_schemes(self):
        for value in ("javascript:alert(1)", "mailto:user@example.com", "ftp://example.com"):
            self.assertEqual(normalize_web_url(value), "", value)

    def test_rejects_blank_or_malformed_values(self):
        for value in ("", "   ", "https://", "http://", "not a url", None, 42):
            self.assertEqual(normalize_web_url(value), "", value)

    def test_rejects_quotes_backslashes_and_control_characters(self):
        for value in (
            'https://example.com/"&calc&"',
            "https://example.com/'quoted'",
            r"https://example.com\path",
            "https://example.com/\x00evil",
            "https://example.com/\x7f",
        ):
            self.assertEqual(normalize_web_url(value), "", repr(value))

    def test_rejects_missing_hostnames_and_malformed_ports(self):
        for value in (
            "http://[::1",
            "https://:80",
            "https://user@:80",
            "https://@/",
            "https://example.com:0",
            "https://[::1]:0/path",
            "https://example.com:bad",
            "https://example.com:99999",
        ):
            self.assertEqual(normalize_web_url(value), "", value)


class NormalizeScrollDirectionTests(unittest.TestCase):
    def test_accepts_supported_directions_case_insensitively(self):
        self.assertEqual(normalize_scroll_direction(" UP "), "up")
        self.assertEqual(normalize_scroll_direction("Left"), "left")
        self.assertEqual(normalize_scroll_direction("bottom"), "bottom")

    def test_defaults_to_down_when_missing(self):
        self.assertEqual(normalize_scroll_direction(None), "down")

    def test_rejects_unknown_directions(self):
        self.assertIsNone(normalize_scroll_direction("sideways"))
        self.assertIsNone(normalize_scroll_direction(""))


class NormalizeScrollAmountTests(unittest.TestCase):
    PRESETS = {"small": 3, "medium": 8, "large": 16}
    DELAYS = {"small": 0.25, "medium": 0.12, "large": 0.05}

    def test_trims_and_matches_presets(self):
        self.assertEqual(
            normalize_scroll_amount(" large ", self.PRESETS, self.DELAYS),
            (16, 0.05),
        )
        self.assertEqual(
            normalize_scroll_amount(None, self.PRESETS, self.DELAYS),
            (8, 0.12),
        )

    def test_accepts_numeric_amounts_and_clamps_them(self):
        self.assertEqual(
            normalize_scroll_amount(" 10 ", self.PRESETS, self.DELAYS),
            (10, 0.12),
        )
        self.assertEqual(
            normalize_scroll_amount("0", self.PRESETS, self.DELAYS),
            (1, 0.12),
        )
        self.assertEqual(
            normalize_scroll_amount("100", self.PRESETS, self.DELAYS),
            (50, 0.12),
        )

    def test_falls_back_on_invalid_values(self):
        for value in ("", "huge", "1_0", True, []):
            self.assertEqual(
                normalize_scroll_amount(value, self.PRESETS, self.DELAYS),
                (8, 0.12),
                repr(value),
            )


class NormalizeVolumeDirectionTests(unittest.TestCase):
    def test_accepts_supported_directions_case_insensitively(self):
        self.assertEqual(normalize_volume_direction(" UP "), "up")
        self.assertEqual(normalize_volume_direction("Down"), "down")
        self.assertEqual(normalize_volume_direction("MUTE"), "mute")

    def test_defaults_to_up_when_missing(self):
        self.assertEqual(normalize_volume_direction(None), "up")

    def test_rejects_unknown_directions(self):
        self.assertIsNone(normalize_volume_direction("sideways"))
        self.assertIsNone(normalize_volume_direction(""))


class NormalizeVolumeStepsTests(unittest.TestCase):
    def test_uses_default_and_clamps_steps(self):
        self.assertEqual(normalize_volume_steps(None), 5)
        self.assertEqual(normalize_volume_steps(" 3 "), 3)
        self.assertEqual(normalize_volume_steps(0), 1)
        self.assertEqual(normalize_volume_steps(-4), 1)
        self.assertEqual(normalize_volume_steps(100), 50)

    def test_rejects_invalid_types_without_overflow(self):
        for value in (True, False, float("inf"), float("-inf"), float("nan"), "many", []):
            self.assertEqual(normalize_volume_steps(value), 5, repr(value))


class NormalizeWaitSecondsTests(unittest.TestCase):
    def test_returns_clamped_finite_values(self):
        self.assertEqual(normalize_wait_seconds(None), 1.0)
        self.assertEqual(normalize_wait_seconds(" 2 "), 2.0)
        self.assertEqual(normalize_wait_seconds(-3), 0.0)
        self.assertEqual(normalize_wait_seconds(100), 10.0)

    def test_rejects_invalid_and_non_finite_values(self):
        for value in (True, False, float("nan"), float("inf"), "soon", []):
            self.assertEqual(normalize_wait_seconds(value), 1.0, repr(value))


class AsBoolTests(unittest.TestCase):
    def test_accepts_booleans_and_truthy_numbers(self):
        self.assertTrue(as_bool(True))
        self.assertTrue(as_bool(1))
        self.assertFalse(as_bool(False))
        self.assertFalse(as_bool(0))

    def test_accepts_common_truthy_strings(self):
        for value in ("true", " TRUE ", "1", "yes", "on"):
            self.assertTrue(as_bool(value), value)

    def test_rejects_other_values(self):
        for value in ("false", "0", "no", "off", "", None, [], {}, float("nan")):
            self.assertFalse(as_bool(value), value)


class CoerceIntTests(unittest.TestCase):
    def test_accepts_integers_and_integer_strings(self):
        self.assertEqual(coerce_int(3), 3)
        self.assertEqual(coerce_int(" 3 "), 3)
        self.assertEqual(coerce_int("+3"), 3)
        self.assertEqual(coerce_int(3.0), 3)

    def test_rejects_booleans_and_fractions(self):
        self.assertIsNone(coerce_int(True))
        self.assertIsNone(coerce_int(False))
        self.assertIsNone(coerce_int(3.5))

    def test_rejects_non_numeric_values(self):
        for value in ("three", "3.0", "1_0", "٣", None, []):
            self.assertIsNone(coerce_int(value), repr(value))


class NormalizeKeysTests(unittest.TestCase):
    def test_accepts_lists_and_lowercases_them(self):
        self.assertEqual(normalize_keys(["CTRL", "Shift", "T"]), ["ctrl", "shift", "t"])

    def test_accepts_a_plus_joined_string(self):
        self.assertEqual(normalize_keys("Ctrl+T"), ["ctrl", "t"])
        self.assertEqual(normalize_keys("alt + left"), ["alt", "left"])

    def test_rejects_empty_or_non_string_values(self):
        self.assertEqual(normalize_keys(None), [])
        self.assertEqual(normalize_keys(""), [])
        self.assertEqual(normalize_keys([]), [])
        self.assertEqual(normalize_keys(["ctrl", 3, None]), ["ctrl"])

    def test_rejects_oversized_combinations(self):
        self.assertEqual(normalize_keys(["ctrl", "shift", "alt", "t", "x"]), [])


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

    def test_strips_surrounding_whitespace_from_action_names(self):
        plan = normalize_plan(
            {"say": "", "actions": [{"action": "  open_app  ", "name": "notepad"}]}
        )
        self.assertEqual(plan["actions"], [{"action": "open_app", "name": "notepad"}])

    def test_ignores_a_non_list_actions_field(self):
        self.assertEqual(
            normalize_plan({"say": "hi", "actions": {"action": "screenshot"}}),
            {"say": "hi", "actions": []},
        )

    def test_replaces_non_string_say_values(self):
        self.assertEqual(normalize_plan({"say": 42, "actions": []}), {"say": "", "actions": []})


class SafeAppNameTests(unittest.TestCase):
    def test_accepts_plain_app_names(self):
        for value in ("notepad", "VLC media player", "Notepad++", "7-Zip", "OBS Studio", "  zoom  "):
            self.assertTrue(is_safe_app_name(value), value)

    def test_rejects_shell_characters_paths_and_non_strings(self):
        for value in (
            "",
            "   ",
            None,
            42,
            'notepad" & calc & "',
            "notepad & calc",
            "notepad | calc",
            "%COMSPEC%",
            "C:\\Windows\\notepad.exe",
            "notepad\ncalc",
            "foo;calc",
        ):
            self.assertFalse(is_safe_app_name(value), repr(value))


class ProtectedTitleTests(unittest.TestCase):
    PROTECTED = ["powershell", "command prompt", "windows terminal", "visual studio code", "jarvis"]

    def test_matches_titles_ignoring_case_punctuation_and_spacing(self):
        for title in (
            "Windows PowerShell",
            "Power Shell",
            "Administrator: Command Prompt",
            "Windows Terminal",
            "Visual Studio Code - main.py",
            "J.A.R.V.I.S",
            "Jarvis",
            "J A R V I S",
        ):
            self.assertTrue(is_protected_title(title, self.PROTECTED), title)

    def test_does_not_match_unprotected_or_invalid_values(self):
        for title in ("Notepad", "chrome.exe", "Java", "", "   ", None, 42):
            self.assertFalse(is_protected_title(title, self.PROTECTED), title)


class TypingProtectionTests(unittest.TestCase):
    def test_refuses_powershell_command_prompt_and_jarvis_titles(self):
        for title in (
            "Windows PowerShell",
            "Power Shell",
            "Administrator: Command Prompt",
            "Jarvis",
            "J.A.R.V.I.S",
            "J A R V I S",
        ):
            self.assertTrue(should_refuse_typing(title), title)

    def test_allows_editors_and_other_windows(self):
        for title in ("Visual Studio Code - main.py", "Notepad", "", None):
            self.assertFalse(should_refuse_typing(title), title)


class QuickAnswerTests(unittest.TestCase):
    NOW = datetime.datetime(2026, 12, 30, 21, 5)  # Wednesday

    def test_answers_direct_time_questions(self):
        for value in (
            "what time is it",
            "what time is it right now?",
            "what's the time?",
            "whats the time",
            "what is the current time",
            "tell me the time",
            "can you tell me the time now",
            "do you know the time",
            "current time",
            "time please",
            "Hey Jarvis, what time is it?",
        ):
            self.assertEqual(quick_answer(value, self.NOW), "It's 9:05 PM.", value)

    def test_answers_direct_date_and_day_questions(self):
        for value in (
            "what's today's date",
            "what is today’s date?",
            "whats todays date",
            "what's the date today",
            "what date is it",
            "what day is it?",
            "what day of the week is it",
            "what day is today",
            "what's the day",
            "what's today",
            "today's date",
            "the date today",
            "tell me today's date",
            "tell me the day of the week",
            "date please",
        ):
            self.assertEqual(
                quick_answer(value, self.NOW),
                "Today is Wednesday, 30 December 2026.",
                value,
            )

    def test_answers_combined_date_and_time_questions(self):
        for value in (
            "what's the date and time",
            "what is the date and time today?",
            "whats todays date and time",
            "what's today's date and time",
            "what time and date is it",
            "date and time please",
            "tell me the time and date",
        ):
            self.assertEqual(
                quick_answer(value, self.NOW),
                "It's 9:05 PM on Wednesday, 30 December 2026.",
                value,
            )

    def test_defers_event_and_place_questions(self):
        for value in (
            "what time is the meeting",
            "what time does the store open",
            "what time is it in London",
            "what day is the exam",
            "what day is my birthday",
            "what date is the party",
            "what's the date of the wedding",
            "what's the date and time of the meeting",
            "do you have time tomorrow",
            "what's today's weather",
            "timer for 5 minutes",
            "hello",
            "",
            None,
        ):
            self.assertIsNone(quick_answer(value, self.NOW), value)


if __name__ == "__main__":
    unittest.main()
