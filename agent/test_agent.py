import tempfile
import unittest
from pathlib import Path

from yangyang_agent import list_files, read_file, resolve_workspace, safe_path, write_file, run_check


class AgentToolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = resolve_workspace(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_read_and_list(self):
        (self.root / "hello.txt").write_text("hello", encoding="utf-8")
        self.assertEqual(read_file(self.root, "hello.txt")["content"], "hello")
        self.assertIn("hello.txt", [x["name"] for x in list_files(self.root)["entries"]])

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            safe_path(self.root, "../outside.txt")

    def test_write_requires_confirmation(self):
        result = write_file(self.root, "new.txt", "hello", confirm=False)
        self.assertEqual(result["status"], "confirmation_required")
        self.assertFalse((self.root / "new.txt").exists())

    def test_confirmed_write(self):
        result = write_file(self.root, "new.txt", "hello", confirm=True)
        self.assertEqual(result["status"], "written")
        self.assertEqual((self.root / "new.txt").read_text(encoding="utf-8"), "hello")

    def test_unknown_check_rejected(self):
        self.assertIn("error", run_check(self.root, "rm-rf"))


if __name__ == "__main__":
    unittest.main()
