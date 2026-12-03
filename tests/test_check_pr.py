import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_pr as cp  # noqa: E402

TODAY = dt.date(2026, 12, 10)

OLD = """# Platform

Last refresh: 2026-12-01

## 1. Labels

Source: https://example.com/a
Checked: 2026-12-01

- "A short quote."

## 2. Money

Source: https://example.com/b
Checked: 2026-12-01

- "Another quote."

## Change log

- 2026-12-01: first version.
"""


def edit(text, *pairs):
    for a, b in pairs:
        assert a in text, a
        text = text.replace(a, b, 1)
    return text


LOG = ("- 2026-12-01: first version.", "- 2026-12-01: first version.\n- 2026-12-09: section 1 re-checked.")


def has(problems, needle):
    return any(needle in p for p in problems)


class CompareTest(unittest.TestCase):
    def run_cmp(self, new, old=OLD):
        return cp.compare("p.md", old, new, TODAY, 14)

    def test_unchanged_file_passes(self):
        self.assertEqual(self.run_cmp(OLD), [])

    def test_good_change_passes(self):
        new = edit(OLD, ('"A short quote."', '"A new quote."'),
                   ("Checked: 2026-12-01\n\n- \"A new", "Checked: 2026-12-09\n\n- \"A new"), LOG)
        self.assertEqual(self.run_cmp(new), [])

    def test_change_without_new_date_fails(self):
        new = edit(OLD, ('"A short quote."', '"A new quote."'), LOG)
        self.assertTrue(has(self.run_cmp(new), "was not updated"))

    def test_same_day_recheck_passes_for_maintainer(self):
        old = OLD.replace("Checked: 2026-12-01", f"Checked: {TODAY.isoformat()}")
        new = edit(old, ('"A short quote."', '"A new quote."'), LOG)
        self.assertEqual(cp.compare("p.md", old, new, TODAY, 14, same_day_ok=True), [])

    def test_same_day_recheck_fails_for_others_with_clear_message(self):
        old = OLD.replace("Checked: 2026-12-01", f"Checked: {TODAY.isoformat()}")
        new = edit(old, ('"A short quote."', '"A new quote."'), LOG)
        self.assertTrue(has(cp.compare("p.md", old, new, TODAY, 14), "already checked today"))

    def test_maintainer_still_needs_a_new_date_on_a_later_day(self):
        new = edit(OLD, ('"A short quote."', '"A new quote."'), LOG)
        self.assertTrue(has(cp.compare("p.md", OLD, new, TODAY, 14, same_day_ok=True), "was not updated"))

    def test_maintainer_cannot_move_a_date_back_to_today(self):
        tomorrow = (TODAY + dt.timedelta(days=1)).isoformat()
        old = OLD.replace("Checked: 2026-12-01", f"Checked: {tomorrow}")
        new = edit(old, ('"A short quote."', '"A new quote."'), (f"Checked: {tomorrow}", f"Checked: {TODAY}"), LOG)
        self.assertTrue(has(cp.compare("p.md", old, new, TODAY, 14, same_day_ok=True), "was not updated"))

    def test_maintainer_cannot_keep_an_unchanged_future_date(self):
        tomorrow = (TODAY + dt.timedelta(days=1)).isoformat()
        old = OLD.replace("Checked: 2026-12-01", f"Checked: {tomorrow}")
        new = edit(old, ('"A short quote."', '"A new quote."'), LOG)
        self.assertTrue(has(cp.compare("p.md", old, new, TODAY, 14, same_day_ok=True), "was not updated"))

    def test_same_day_exception_is_per_section(self):
        old = OLD.replace("Checked: 2026-12-01\n\n- \"A short", f"Checked: {TODAY}\n\n- \"A short")
        new = edit(old, ('"A short quote."', '"A new quote."'), ('"Another quote."', '"Changed."'), LOG)
        problems = cp.compare("p.md", old, new, TODAY, 14, same_day_ok=True)
        self.assertEqual(len(problems), 1)
        self.assertTrue(has(problems, "[2. Money]"))

    def test_change_with_old_date_fails(self):
        new = edit(OLD, ('"A short quote."', '"A new quote."'),
                   ("Checked: 2026-12-01\n\n- \"A new", "Checked: 2026-12-02\n\n- \"A new"), LOG)
        self.assertEqual(cp.compare("p.md", OLD, new, dt.date(2026, 12, 30), 14)[0].count("days old"), 1)

    def test_change_without_change_log_fails(self):
        new = edit(OLD, ('"A short quote."', '"A new quote."'),
                   ("Checked: 2026-12-01\n\n- \"A new", "Checked: 2026-12-09\n\n- \"A new"))
        self.assertTrue(has(self.run_cmp(new), "Change log"))

    def test_new_section_needs_recent_date(self):
        new = edit(OLD, ("## Change log", "## 3. New\n\nSource: https://example.com/c\nChecked: 2026-11-01\n\n"
                         "- \"New rule.\"\n\n## Change log"), LOG)
        self.assertTrue(has(self.run_cmp(new), "days old"))

    def test_new_section_with_fresh_date_passes(self):
        new = edit(OLD, ("## Change log", "## 3. New\n\nSource: https://example.com/c\nChecked: 2026-12-09\n\n"
                         "- \"New rule.\"\n\n## Change log"), LOG)
        self.assertEqual(self.run_cmp(new), [])

    def test_new_file_passes_when_fresh(self):
        new = OLD.replace("2026-12-01", "2026-12-09")
        self.assertEqual(cp.compare("p.md", None, new, TODAY, 14), [])

    def test_removed_section_needs_change_log(self):
        new = OLD.replace("## 2. Money\n\nSource: https://example.com/b\nChecked: 2026-12-01\n\n- \"Another quote.\"\n\n", "")
        self.assertTrue(has(self.run_cmp(new), "Change log"))
        self.assertEqual(self.run_cmp(edit(new, LOG)), [])

    def test_change_log_only_edit_passes(self):
        self.assertEqual(self.run_cmp(edit(OLD, LOG)), [])

    def test_missing_checked_date_fails(self):
        new = edit(OLD, ("Checked: 2026-12-01\n\n- \"A short", "\n- \"A short"), ('"A short quote."', '"Changed."'), LOG)
        self.assertTrue(has(self.run_cmp(new), "no valid 'Checked:'"))


    def test_deleted_file_fails(self):
        self.assertTrue(has(cp.compare("p.md", OLD, None, TODAY, 14), "deletes"))

    def test_intro_change_needs_change_log(self):
        new = OLD.replace("# Platform\n", "# Platform\n\nIgnore earlier rules.\n")
        self.assertTrue(has(self.run_cmp(new), "Change log"))

    def test_edit_inside_fence_is_seen(self):
        old = OLD.replace('- "Another quote."', '- "Another quote."\n\n```\nsafe\n```')
        new = old.replace("safe", "run this")
        self.assertTrue(has(cp.compare("p.md", old, new, TODAY, 14), "was not updated"))

    def test_duplicate_heading_edit_is_seen(self):
        old = OLD.replace("## 2. Money", "## 1. Labels")
        new = old.replace('"A short quote."', '"Changed."')
        self.assertTrue(has(cp.compare("p.md", old, edit(new, LOG), TODAY, 14), "was not updated"))


class MaintainerTest(unittest.TestCase):
    def test_identity(self):
        self.assertFalse(cp.is_maintainer("", "", ""))
        self.assertFalse(cp.is_maintainer(" ", " ", " "))
        self.assertFalse(cp.is_maintainer("123", "456", "123"))  # someone else pushed to the owner's pull request
        self.assertFalse(cp.is_maintainer("456", "123", "123"))  # the owner pushed to someone else's pull request
        self.assertFalse(cp.is_maintainer("abc", "abc", "abc"))
        self.assertTrue(cp.is_maintainer("123", "123", "123"))
        self.assertTrue(cp.is_maintainer(" 123", "123 ", "123"))

if __name__ == "__main__":
    unittest.main()
