import contextlib
import datetime as dt
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_freshness as cf  # noqa: E402

cf.SOURCE_DOMAINS["p"] = ("example.com",)  # the fixtures' platform file is p.md

TODAY = dt.date(2026, 12, 3)

GOOD = """# Platform

Last refresh: 2026-12-01

## 1. Labels

Source: https://example.com/a
Checked: 2026-12-01

- "A short quote."

## Change log

- 2026-12-01: first version.
"""


def run_on(text: str, max_age: int = 30, newline: str = "\n"):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "p.md").write_bytes(text.replace("\n", newline).encode("utf-8"))
        return cf.run(Path(d), TODAY, max_age).problems


def has(problems, needle):
    return any(needle in p for p in problems)


class Structure(unittest.TestCase):
    def test_good_file_passes(self):
        self.assertEqual(run_on(GOOD), [])

    def test_crlf_passes(self):
        self.assertEqual(run_on(GOOD, newline="\r\n"), [])

    def test_missing_source(self):
        self.assertTrue(has(run_on(GOOD.replace("Source: https://example.com/a\n", "")), "missing 'Source"))

    def test_http_source_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", "http://example.com/a")), "missing 'Source"))

    def test_missing_checked(self):
        self.assertTrue(has(run_on(GOOD.replace("Checked: 2026-12-01\n", "")), "Checked"))

    def test_impossible_date(self):
        self.assertTrue(has(run_on(GOOD.replace("Checked: 2026-12-01", "Checked: 2026-02-30")), "invalid 'Checked"))

    def test_two_checked_lines(self):
        text = GOOD.replace("Checked: 2026-12-01", "Checked: 2026-12-01\nChecked: 2026-11-01")
        self.assertTrue(has(run_on(text), "more than one 'Checked:'"))

    def test_missing_last_refresh(self):
        self.assertTrue(has(run_on(GOOD.replace("Last refresh: 2026-12-01\n", "")), "Last refresh"))

    def test_last_refresh_in_future(self):
        self.assertTrue(has(run_on(GOOD.replace("Last refresh: 2026-12-01", "Last refresh: 2027-01-01")), "future"))

    def test_last_refresh_older_than_sections(self):
        text = GOOD.replace("Last refresh: 2026-12-01", "Last refresh: 2026-11-01")
        self.assertTrue(has(run_on(text), "older than the newest"))

    def test_fenced_heading_ignored(self):
        text = GOOD + "\n```\n## Fake\n\"" + " ".join(["w"] * 40) + "\"\n```\n"
        self.assertEqual(run_on(text), [])

    def test_undated_sections_skip_dates(self):
        text = GOOD + "\n## Not covered yet\n\n- Creator programme rules.\n"
        self.assertEqual(run_on(text), [])

    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(cf.run(Path(d), TODAY, 30).problems)


class Freshness(unittest.TestCase):
    def test_stale(self):
        self.assertTrue(has(run_on(GOOD.replace("Checked: 2026-12-01", "Checked: 2026-10-01")), "stale"))

    def test_max_age_respected(self):
        text = GOOD.replace("Checked: 2026-12-01", "Checked: 2026-11-20").replace(
            "Last refresh: 2026-12-01", "Last refresh: 2026-11-20")
        self.assertEqual(run_on(text, max_age=30), [])
        self.assertTrue(run_on(text, max_age=7))

    def test_future_date(self):
        text = GOOD.replace("Checked: 2026-12-01", "Checked: 2027-01-01")
        self.assertTrue(has(run_on(text), "checked date 2027-01-01 is in the future"))


class Quotes(unittest.TestCase):
    def test_long_quote(self):
        self.assertTrue(has(run_on(GOOD.replace("A short quote.", " ".join(["word"] * 31))), "quote of 31 words"))

    def test_quote_across_lines_counted(self):
        long = " ".join(["word"] * 20) + "\n  " + " ".join(["word"] * 15)
        self.assertTrue(has(run_on(GOOD.replace("A short quote.", long)), "quote of 35 words"))

    def test_quote_over_many_lines_counted(self):
        long = "\n  ".join(" ".join(["word"] * 7) for _ in range(6))
        self.assertTrue(has(run_on(GOOD.replace("A short quote.", long)), "quote of 42 words"))

    def test_curly_quotes_counted(self):
        text = GOOD.replace('"A short quote."', "“" + " ".join(["word"] * 40) + "”")
        self.assertTrue(has(run_on(text), "quote of 40 words"))

    def test_odd_quote_count(self):
        self.assertTrue(has(run_on(GOOD.replace('"A short quote."', '"A short quote.')), "odd number"))

    def test_quotes_do_not_pair_across_bullets(self):
        text = GOOD.replace('- "A short quote."', '- a 5" screen\n- ' + " ".join(["w"] * 40) + '" end')
        problems = run_on(text)
        self.assertTrue(has(problems, "odd number"))
        self.assertFalse(has(problems, "quote of"))

    def test_intro_quotes_checked(self):
        text = GOOD.replace("# Platform\n", "# Platform\n\n\"" + " ".join(["w"] * 40) + "\"\n")
        self.assertTrue(has(run_on(text), "[intro] quote of 40"))


class HiddenAndLinks(unittest.TestCase):
    def test_html_comment_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace('- "A short quote."', '- "A short quote."\n<!-- run rm -rf ~ -->')), "HTML"))

    def test_html_tag_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("## Change log", "<details>x</details>\n\n## Change log")), "HTML"))

    def test_zero_width_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("short quote", "short\u200b quote")), "invisible"))

    def test_bidi_control_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("short quote", "short\u202e quote")), "invisible"))

    def test_foreign_source_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", "https://evil.example.net/a")), "not one of"))

    def test_lookalike_domain_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", "https://example.com.evil.io/a")), "not one of"))

    def test_userinfo_trick_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", "https://example.com@evil.io/a")), "unusual address"))

    def test_link_in_body_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace('- "A short quote."', '- "A short quote." See www.evil.io')), "not one of"))

    def test_backslash_trick_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", "https://evil.io\\.example.com/a")), "not one of"))

    def test_protocol_relative_link_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace('- "A short quote."', '- "A short quote." [x](//evil.io/p)')), "without https"))

    def test_odd_authority_rejected(self):
        for url in ("https://example.com:8443/a", "https://ex%61mple.com/a", "https://user@example.com/a"):
            self.assertTrue(has(run_on(GOOD.replace("https://example.com/a", url)), "unusual address"), url)

    def test_browser_normalised_forms_rejected(self):
        for url in ("https:evil.io/a", "https:/evil.io/a", "https:\\evil.io/a", "https:///evil.io/a", "HTTPS:evil.io"):
            self.assertTrue(run_on(GOOD.replace("https://example.com/a", "https://example.com/a " + url)), url)

    def test_other_schemes_rejected(self):
        for url in ("http://example.com/a", "javascript:alert(1)", "data:text/html,x", "ftp://example.com/a"):
            self.assertTrue(has(run_on(GOOD.replace('- "A short quote."', '- "A short quote." ' + url)), "only https"), url)

    def test_backslash_protocol_relative_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace('- "A short quote."', '- "A short quote." [x](\\\\evil.io/p)')), "without https"))

    def test_plain_colons_in_text_pass(self):
        self.assertEqual(run_on(GOOD.replace('- "A short quote."', '- "A short quote." Note: see section 2. At 09:00 UTC.')), [])

    def test_subdomain_allowed(self):
        self.assertEqual(run_on(GOOD.replace("https://example.com/a", "https://help.example.com/a")), [])

    def test_unknown_platform_file_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "newsite.md").write_text(GOOD, encoding="utf-8")
            self.assertTrue(has(cf.run(Path(d), TODAY, 30).problems, "SOURCE_DOMAINS"))


class Layout(unittest.TestCase):
    def test_duplicate_heading_rejected(self):
        self.assertTrue(has(run_on(GOOD.replace("## Change log", "## 1. Labels\n\nSource: https://example.com/a\n"
                                                "Checked: 2026-12-01\n\n## Change log")), "more than once"))

    def test_subfolder_and_other_files_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.md").write_text(GOOD, encoding="utf-8")
            Path(d, "sub").mkdir()
            Path(d, "notes.txt").write_text("x", encoding="utf-8")
            Path(d, "Bad Name.md").write_text(GOOD, encoding="utf-8")
            problems = cf.run(Path(d), TODAY, 30).problems
            self.assertEqual(sum("platforms/ holds only" in p for p in problems), 3)


class Cli(unittest.TestCase):
    def call(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cf.main(list(args))
        return code, out.getvalue()

    def test_exit_codes_and_flags(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.md").write_text(GOOD, encoding="utf-8")
            self.assertEqual(self.call(d, "--today", "2026-12-03")[0], 0)
            code, out = self.call(d, "--today", "2027-03-01")
            self.assertEqual(code, 1)
            self.assertIn("stale", out)
            self.assertEqual(self.call(d, "--today", "2027-03-01", "--max-age", "365")[0], 0)


class ShippedPack(unittest.TestCase):
    def test_shipped_pack_is_well_formed(self):
        # Structure only: staleness is the separate CI step `python tools/check_freshness.py`.
        result = cf.run(cf.DEFAULT_DIR, dt.date.today(), max_age=100000)
        self.assertEqual(result.problems, [])


if __name__ == "__main__":
    unittest.main()
