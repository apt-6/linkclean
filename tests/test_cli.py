import contextlib
import io
import json
import unittest
from unittest import mock

from linkclean.cli import main


class CliTest(unittest.TestCase):
    def run_cli(self, argv, stdin=""):
        out = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(stdin)), contextlib.redirect_stdout(
            out
        ), contextlib.redirect_stderr(io.StringIO()):
            code = main(argv)
        return code, out.getvalue()

    def test_clean_prints_url(self):
        code, out = self.run_cli(["https://e.com/?utm_source=x&q=1"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "https://e.com/?q=1")

    def test_check_returns_one_when_changed(self):
        code, _ = self.run_cli(["https://e.com/?utm_source=x", "--check"])
        self.assertEqual(code, 1)

    def test_check_returns_zero_when_clean(self):
        code, _ = self.run_cli(["https://e.com/?q=1", "--check"])
        self.assertEqual(code, 0)

    def test_explain(self):
        code, out = self.run_cli(["https://e.com/?utm_source=x", "--explain"])
        self.assertEqual(code, 0)
        self.assertIn("removed utm_source", out)

    def test_json(self):
        code, out = self.run_cli(["https://e.com/?token=abc", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["url"], "https://e.com/?token=[REDACTED]")
        self.assertNotIn("abc", out)

    def test_stdin(self):
        code, out = self.run_cli([], stdin="https://e.com/?utm_source=x\n")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "https://e.com/")

    def test_keep(self):
        code, out = self.run_cli(["https://e.com/?utm_source=x", "--keep", "utm_source"])
        self.assertEqual(code, 0)
        self.assertIn("utm_source=x", out)

    def test_no_tracking(self):
        code, out = self.run_cli(["https://e.com/?utm_source=x", "--no-tracking"])
        self.assertEqual(code, 0)
        self.assertIn("utm_source=x", out)


if __name__ == "__main__":
    unittest.main()
