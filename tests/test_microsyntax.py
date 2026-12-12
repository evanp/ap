import unittest
from unittest.mock import patch
from ap.commands.command import Command

OTHER_URL = "https://social.example/user/other"


class TestTransformMicrosyntax(unittest.TestCase):
    def setUp(self):
        self.command = Command(args=None, env={})

    def transform(self, source):
        return self.command.transform_microsyntax(source)

    def test_plain_text(self):
        html, tags = self.transform("Hello, world!")
        self.assertEqual(html, "<p>Hello, world!</p>")
        self.assertEqual(tags, [])

    def test_escape_markup(self):
        html, tags = self.transform("This > that & that < this")
        self.assertEqual(html, "<p>This &gt; that &amp; that &lt; this</p>")
        self.assertEqual(tags, [])

    def test_apostrophe(self):
        # Regression test: the apostrophe must not become a #x27 hashtag.
        html, tags = self.transform("nobody cc'd")
        self.assertEqual(html, "<p>nobody cc&apos;d</p>")
        self.assertNotIn("tags.pub", html)
        self.assertEqual(tags, [])

    def test_quotes(self):
        html, tags = self.transform('say "hi"')
        self.assertEqual(html, "<p>say &quot;hi&quot;</p>")
        self.assertEqual(tags, [])

    def test_hashtag(self):
        html, tags = self.transform("Hello, World! #greeting")
        self.assertEqual(
            html,
            '<p>Hello, World! <a href="https://tags.pub/greeting">#greeting</a></p>',
        )
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0]["type"], "Hashtag")
        self.assertEqual(tags[0]["href"], "https://tags.pub/greeting")
        self.assertEqual(tags[0]["name"], "#greeting")

    def test_hashtag_at_start(self):
        html, tags = self.transform("#fediverse hello")
        self.assertEqual(
            html,
            '<p><a href="https://tags.pub/fediverse">#fediverse</a> hello</p>',
        )
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0]["name"], "#fediverse")

    def test_apostrophe_with_hashtag(self):
        html, tags = self.transform("it's a #test")
        self.assertEqual(
            html,
            '<p>it&apos;s a <a href="https://tags.pub/test">#test</a></p>',
        )
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0]["type"], "Hashtag")
        self.assertEqual(tags[0]["name"], "#test")

    def test_mid_word_hashtag(self):
        html, tags = self.transform("see page#section")
        self.assertEqual(html, "<p>see page#section</p>")
        self.assertNotIn("tags.pub", html)
        self.assertEqual(tags, [])

    def test_link(self):
        html, tags = self.transform("Hello, https://example.com")
        self.assertEqual(
            html,
            '<p>Hello, <a href="https://example.com">https://example.com</a></p>',
        )
        self.assertEqual(tags, [])

    def test_link_with_fragment(self):
        html, tags = self.transform("see https://example.com/path#frag now")
        self.assertEqual(
            html,
            '<p>see <a href="https://example.com/path#frag">'
            "https://example.com/path#frag</a> now</p>",
        )
        self.assertEqual(tags, [])

    def test_mention(self):
        with patch.object(
            self.command, "_home_page", return_value=OTHER_URL
        ) as mock_home_page:
            html, tags = self.transform("Hello, @other@social.example")
        mock_home_page.assert_called_once_with("other@social.example")
        self.assertEqual(
            html,
            f'<p>Hello, <a href="{OTHER_URL}">@other@social.example</a></p>',
        )
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0]["type"], "Mention")
        self.assertEqual(tags[0]["href"], OTHER_URL)
        self.assertEqual(tags[0]["name"], "@other@social.example")


if __name__ == "__main__":
    unittest.main()
