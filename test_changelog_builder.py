#!/usr/bin/env python3
"""Unit tests for the pure helpers in changelog_builder.py. Run: python3 -m unittest test_changelog_builder"""
import unittest

from changelog_builder import clean, md_escape, group, render_md, render_playstore


class MdEscapeTest(unittest.TestCase):
    def test_escapes_markdown_and_html(self):
        self.assertEqual(md_escape("a|b"), "a\\|b")
        self.assertEqual(md_escape("[x](http://evil)"), "\\[x\\](http://evil)")
        self.assertEqual(md_escape("`code`"), "\\`code\\`")
        self.assertEqual(md_escape("a\\b"), "a\\\\b")
        self.assertEqual(md_escape("<img src=x onerror=alert(1)>"), "&lt;img src=x onerror=alert(1)&gt;")
        self.assertEqual(md_escape("a & b"), "a &amp; b")
        self.assertEqual(md_escape("line1\nline2\r\nx"), "line1 line2  x")

    def test_plain_text_unchanged(self):
        self.assertEqual(md_escape("add login screen"), "add login screen")

    def test_render_md_escapes_items_and_title(self):
        md = render_md(group(["feat: <b>bold</b> [link](x)", "random | text"]), "repo<1>")
        self.assertIn("# repo&lt;1&gt;", md)
        self.assertIn("- &lt;b&gt;bold&lt;/b&gt; \\[link\\](x)", md)
        self.assertIn("- random \\| text", md)
        self.assertNotIn("<b>", md)


class CleanTest(unittest.TestCase):
    def test_strips_control_chars(self):
        self.assertEqual(clean("fix: \x1b]0;pwned\x07ok\x1b[2J"), "fix: ]0;pwnedok[2J")


class PlayStoreTest(unittest.TestCase):
    def test_single_long_line_is_truncated_not_dropped(self):
        text = render_playstore(group(["feat: " + "x" * 600]))
        self.assertLessEqual(len(text), 500)
        self.assertTrue(text.endswith("…"))
        self.assertIn("• X", text)

    def test_blank_subject_does_not_crash(self):
        self.assertEqual(render_playstore(group(["feat:  "])), "What's new:\n• ")


if __name__ == "__main__":
    unittest.main()
