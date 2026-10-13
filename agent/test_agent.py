import tempfile
import unittest
from pathlib import Path

from yangyang_agent import (
    execute_tool, list_files, read_file, resolve_workspace, safe_path,
    tools_for_mode, write_file, run_check,
)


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

    def test_plan_and_review_profiles_only_expose_read_tools(self):
        for mode in ("plan", "review"):
            names = {tool["function"]["name"] for tool in tools_for_mode(mode)}
            self.assertEqual(names, {"list_files", "read_file"})

    def test_build_profile_exposes_confirmed_write_and_allowlisted_check(self):
        names = {tool["function"]["name"] for tool in tools_for_mode("build")}
        self.assertIn("write_file", names)
        self.assertIn("run_check", names)

    def test_read_only_mode_blocks_write_even_if_model_requests_it(self):
        result = execute_tool(
            self.root, "write_file",
            {"path": "blocked.txt", "content": "no"},
            mode="plan",
        )
        self.assertIn("disabled", result["error"])
        self.assertFalse((self.root / "blocked.txt").exists())

    def test_read_only_mode_blocks_checks_even_if_model_requests_them(self):
        result = execute_tool(self.root, "run_check", {"check": "git-status"}, mode="review")
        self.assertIn("disabled", result["error"])

    def test_invalid_mode_rejected(self):
        with self.assertRaises(ValueError):
            tools_for_mode("unrestricted")

    def test_unknown_check_rejected(self):
        self.assertIn("error", run_check(self.root, "rm-rf"))


if __name__ == "__main__":
    unittest.main()
