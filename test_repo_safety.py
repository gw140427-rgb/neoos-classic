"""Regression tests for NeoOS repository safety diagnostics."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import neoos_repo_safety as safety


class RepositorySafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def make_repo(self, branch="feature/test"):
        repo = self.root / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "tests@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "NeoOS tests"], check=True)
        (repo / "tracked.txt").write_text("baseline\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "tracked.txt"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "baseline"], check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "-qb", branch], check=True)
        return repo

    def test_clean_feature_branch_is_safe(self):
        report = safety.inspect_repository(self.make_repo())
        self.assertTrue(report["safe_to_edit"])
        self.assertEqual(report["branch"], "feature/test")
        self.assertEqual(report["changed_entry_count"], 0)

    def test_modified_tracked_file_is_unsafe(self):
        repo = self.make_repo()
        (repo / "tracked.txt").write_text("changed\n", encoding="utf-8")
        report = safety.inspect_repository(repo)
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("working_tree_dirty", report["issues"])

    def test_untracked_file_is_unsafe(self):
        repo = self.make_repo()
        (repo / "new.txt").write_text("new\n", encoding="utf-8")
        report = safety.inspect_repository(repo)
        self.assertFalse(report["safe_to_edit"])
        self.assertEqual(report["changed_entry_count"], 1)

    def test_main_branch_is_protected(self):
        repo = self.make_repo("main")
        report = safety.inspect_repository(repo)
        self.assertTrue(report["protected_branch"])
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("protected_branch", report["issues"])

    def test_detached_head_is_unsafe(self):
        repo = self.make_repo()
        subprocess.run(["git", "-C", str(repo), "checkout", "--detach", "-q"], check=True)
        report = safety.inspect_repository(repo)
        self.assertTrue(report["detached_head"])
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("detached_head", report["issues"])

    def test_subdirectory_resolves_repository_root(self):
        repo = self.make_repo()
        nested = repo / "one" / "two"
        nested.mkdir(parents=True)
        report = safety.inspect_repository(nested)
        self.assertEqual(report["repository_root"], str(repo.resolve()))
        self.assertTrue(report["safe_to_edit"])

    def test_plain_directory_is_not_a_repository(self):
        plain = self.root / "plain"
        plain.mkdir()
        report = safety.inspect_repository(plain)
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("not_a_git_repository", report["issues"])

    def test_missing_path_is_rejected(self):
        report = safety.inspect_repository(self.root / "missing")
        self.assertFalse(report["safe_to_edit"])
        self.assertEqual(report["issues"], ["path_unavailable"])

    def test_file_path_is_rejected(self):
        file_path = self.root / "file.txt"
        file_path.write_text("x", encoding="utf-8")
        report = safety.inspect_repository(file_path)
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("path_not_directory", report["issues"])

    def test_missing_git_is_rejected(self):
        with mock.patch.object(safety.shutil, "which", return_value=None):
            report = safety.inspect_repository(self.root)
        self.assertFalse(report["safe_to_edit"])
        self.assertFalse(report["git_available"])
        self.assertIn("git_not_available", report["issues"])

    def test_git_timeout_fails_closed(self):
        with mock.patch.object(safety.shutil, "which", return_value="/usr/bin/git"), mock.patch.object(
            safety.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 5)
        ):
            report = safety.inspect_repository(self.root)
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("git_check_unavailable", report["issues"])

    def test_git_command_failure_fails_closed(self):
        failed = subprocess.CompletedProcess(["git"], 128, stdout="", stderr="error")
        with mock.patch.object(safety.shutil, "which", return_value="/usr/bin/git"), mock.patch.object(
            safety.subprocess, "run", return_value=failed
        ):
            report = safety.inspect_repository(self.root)
        self.assertFalse(report["safe_to_edit"])
        self.assertIn("not_a_git_repository", report["issues"])

    def test_require_safe_returns_nonzero_for_unsafe_path(self):
        with mock.patch.object(safety, "inspect_repository", return_value={
            "path": ".", "safe_to_edit": False, "issues": ["protected_branch"]
        }), mock.patch("builtins.print"):
            self.assertEqual(safety.main(["--path", str(self.root), "--require-safe"]), 2)


if __name__ == "__main__":
    unittest.main()
