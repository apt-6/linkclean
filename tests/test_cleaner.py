import unittest

from linkclean.cleaner import clean_url


class CleanUrlTest(unittest.TestCase):
    def kinds(self, result):
        return [change.kind for change in result.changes]

    def test_removes_utm(self):
        result = clean_url("https://example.com/page?utm_source=x&a=1")
        self.assertEqual(result.url, "https://example.com/page?a=1")
        self.assertEqual(self.kinds(result), ["tracking"])

    def test_removes_multiple_tracking(self):
        result = clean_url("https://example.com/?utm_source=x&fbclid=y&gclid=z&q=hi")
        self.assertEqual(result.url, "https://example.com/?q=hi")
        self.assertEqual(len(result.changes), 3)

    def test_redacts_secret_value(self):
        result = clean_url("https://example.com/cb?token=abc123&x=1")
        self.assertEqual(result.url, "https://example.com/cb?token=[REDACTED]&x=1")
        self.assertNotIn("abc123", result.url)
        self.assertEqual(self.kinds(result), ["secret"])

    def test_redacts_userinfo_password(self):
        result = clean_url("https://user:hunter2@example.com/private")
        self.assertEqual(result.url, "https://user:[REDACTED]@example.com/private")
        self.assertNotIn("hunter2", result.url)
        self.assertEqual(self.kinds(result), ["userinfo"])

    def test_keeps_fragment(self):
        result = clean_url("https://example.com/p?utm_source=x#section")
        self.assertEqual(result.url, "https://example.com/p#section")

    def test_keep_wins(self):
        result = clean_url(
            "https://example.com/?utm_source=x&token=abc", keep=["utm_source"]
        )
        self.assertIn("utm_source=x", result.url)
        self.assertNotIn("abc", result.url)

    def test_no_tracking(self):
        result = clean_url("https://example.com/?utm_source=x", remove_tracking=False)
        self.assertIn("utm_source=x", result.url)

    def test_no_secrets(self):
        result = clean_url("https://example.com/?token=abc", redact_secrets=False)
        self.assertIn("token=abc", result.url)

    def test_extra_tracking(self):
        result = clean_url("https://example.com/?promo=1", extra_tracking=["promo"])
        self.assertEqual(result.url, "https://example.com/")

    def test_unchanged_url(self):
        result = clean_url("https://example.com/a?b=1")
        self.assertEqual(result.url, "https://example.com/a?b=1")
        self.assertFalse(result.changed)


if __name__ == "__main__":
    unittest.main()
