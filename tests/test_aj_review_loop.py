from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "aj-review-loop" / "scripts" / "tier0_review.py"
sys.path.insert(0, str(SCRIPT_PATH.parent))

from tier0_review import run_tier0_review  # noqa: E402


def git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return proc.stdout.strip()


def make_temp_repo(tmp_path: Path, trailing_ws: bool = False) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "user.email", "test@example.com")

    readme = repo / "README.md"
    readme.write_text("# Demo\n\nInitial docs.\n", encoding="utf-8")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "Initial commit")
    git(repo, "branch", "origin/main")

    git(repo, "checkout", "-b", "docs/fix-copy")
    line = "# Demo\n\nUpdated docs line.   \n" if trailing_ws else "# Demo\n\nUpdated docs line.\n"
    readme.write_text(line, encoding="utf-8")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "Update README copy")
    return repo


class TestAjReviewLoopTier0(unittest.TestCase):
    def test_clean_tier0_diff_writes_five_out_of_five_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_temp_repo(Path(tmp), trailing_ws=False)
            result = run_tier0_review(repo, base_branch="origin/main", cycle=1)

            expected_report = repo / ".aj-pstack" / "reviews" / "docs-fix-copy-cycle-1.md"
            self.assertEqual(result.score, "5/5")
            self.assertEqual(result.report_path, expected_report)
            self.assertTrue(expected_report.is_file(), "Tier 0 must write a cycle report file")
            text = expected_report.read_text(encoding="utf-8")
            self.assertIn("Tier 0", text)
            self.assertIn("- **Score**: `5/5`", text)
            self.assertIn("Proceed to `aj-handoff`", text)

    def test_whitespace_defect_writes_four_out_of_five_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_temp_repo(Path(tmp), trailing_ws=True)
            result = run_tier0_review(repo, base_branch="origin/main", cycle=1)

            expected_report = repo / ".aj-pstack" / "reviews" / "docs-fix-copy-cycle-1.md"
            self.assertEqual(result.score, "4/5")
            self.assertEqual(result.report_path, expected_report)
            self.assertTrue(expected_report.is_file(), "Tier 0 must write a cycle report on failure too")
            self.assertTrue(result.blocking_findings)
            text = expected_report.read_text(encoding="utf-8")
            self.assertIn("- **Score**: `4/5`", text)
            self.assertIn("trailing whitespace", text)
            self.assertNotIn("- **Score**: `5/5`", text)

    def test_missing_base_branch_fails_without_writing_five_out_of_five(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_temp_repo(Path(tmp), trailing_ws=True)
            with self.assertRaises(ValueError):
                run_tier0_review(repo, base_branch="nonexistent/branch", cycle=1)
            self.assertFalse((repo / ".aj-pstack" / "reviews").exists())

            cli = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--repo", str(repo), "--base", "nonexistent/branch"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(cli.returncode, 0)
            self.assertIn("Invalid base branch", cli.stderr)

    def test_non_git_directory_fails_without_writing_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            non_repo = Path(tmp) / "plain-dir"
            non_repo.mkdir()
            with self.assertRaises(ValueError):
                run_tier0_review(non_repo, base_branch="origin/main", cycle=1)
            self.assertFalse((non_repo / ".aj-pstack" / "reviews").exists())

    def test_skill_markdown_requires_tier0_score_report(self) -> None:
        skill_md = REPO_ROOT / "skills" / "aj-review-loop" / "SKILL.md"
        self.assertTrue(skill_md.is_file(), "skills/aj-review-loop/SKILL.md must exist")
        content = skill_md.read_text(encoding="utf-8")
        self.assertIn("Tier 0", content)
        self.assertIn("Score: 5/5", content)
        self.assertIn(".aj-pstack/reviews/", content)
        self.assertIn("<skill-dir>/scripts/tier0_review.py", content)


if __name__ == "__main__":
    unittest.main()
