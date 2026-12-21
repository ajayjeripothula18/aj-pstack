from __future__ import annotations

import base64
import io
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import bump_pstack_lock  # noqa: E402
import check_commit_and_pr_hygiene  # noqa: E402
import check_pstack_refs  # noqa: E402

OLD_SHA = "e" * 40
NEW_SHA = "a" * 40
DIFF_SHA = "f" * 40
SAME_TREE_SHA = "d" * 40
OLD_TREE_SHA = "1" * 40
NEW_TREE_SHA = "2" * 40


def make_lock_payload(
    sha: str = OLD_SHA,
    version: str = "0.15.51",
    path: str = "pstack",
    skills_path: str = "pstack/skills",
) -> str:
    return (
        json.dumps(
            {
                "repository": "cursor/plugins",
                "path": path,
                "skills_path": skills_path,
                "sha": sha,
                "version": version,
            },
            indent=2,
        )
        + "\n"
    )


def make_mock_api(
    new_sha: str,
    new_version: str = "0.16.0",
    old_sha: str = OLD_SHA,
    old_tree_sha: str = OLD_TREE_SHA,
    new_tree_sha: str = NEW_TREE_SHA,
    path: str = "pstack",
):
    manifest_b64 = base64.b64encode(json.dumps({"version": new_version}).encode("utf-8")).decode("ascii")
    quoted_path = urllib.parse.quote(path.strip("/"), safe="/")

    def fake_get(endpoint: str):
        if endpoint.startswith("repos/cursor/plugins/commits?"):
            return [{"sha": new_sha, "commit": {"committer": {"date": "2026-12-04T02:00:21Z"}}}]
        if endpoint == f"repos/cursor/plugins/git/trees/{old_sha}:{quoted_path}":
            return {"sha": old_tree_sha, "truncated": False}
        if endpoint == f"repos/cursor/plugins/git/trees/{new_sha}:{quoted_path}":
            return {"sha": new_tree_sha, "truncated": False}
        if ".cursor-plugin/plugin.json" in endpoint:
            return {"content": manifest_b64}
        if endpoint.startswith("repos/cursor/plugins/contents/pstack/skills"):
            return [{"type": "dir", "name": "poteto-mode"}]
        raise RuntimeError(f"Unexpected endpoint: {endpoint}")

    return fake_get


class TestBumpPstackLock(unittest.TestCase):
    def test_dry_run_detects_update_without_mutating_lock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            original = make_lock_payload(OLD_SHA, "0.15.51")
            lock_file.write_text(original, encoding="utf-8")

            skills_dir = tmp_root / "skills" / "aj-demo"
            skills_dir.mkdir(parents=True)
            (skills_dir / "SKILL.md").write_text("---\nname: aj-demo\ndescription: d\n---\nUse `pstack:poteto-mode`.\n", encoding="utf-8")

            buf = io.StringIO()
            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=make_mock_api(NEW_SHA, "0.16.0")), \
                 mock.patch.object(check_pstack_refs, "github_get_json", side_effect=make_mock_api(NEW_SHA, "0.16.0")), \
                 redirect_stdout(buf):
                plan = bump_pstack_lock.run_bump(lock_file=lock_file, root=tmp_root, write=False)

            self.assertTrue(plan.updated)
            self.assertEqual(plan.new_sha, NEW_SHA)
            self.assertEqual(plan.new_version, "0.16.0")
            self.assertEqual(plan.refs_checked, 1)
            self.assertEqual(plan.missing_refs, [])
            self.assertEqual(lock_file.read_text(encoding="utf-8"), original)
            output = buf.getvalue()
            self.assertIn("DRY_RUN:", output)
            self.assertIn(f'-  "sha": "{OLD_SHA}"', output)
            self.assertIn(f'+  "sha": "{NEW_SHA}"', output)

    def test_write_updates_lock_only_and_passes_hygiene(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            lock_file.write_text(make_lock_payload(OLD_SHA, "0.15.51"), encoding="utf-8")
            pr_body_file = tmp_root / "pr_body.md"
            gh_output_file = tmp_root / "gh_output.txt"

            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=make_mock_api(NEW_SHA, "0.16.0")), \
                 mock.patch.object(check_pstack_refs, "github_get_json", side_effect=make_mock_api(NEW_SHA, "0.16.0")):
                plan = bump_pstack_lock.run_bump(
                    lock_file=lock_file,
                    root=tmp_root,
                    write=True,
                    pr_body_out=pr_body_file,
                    github_output=gh_output_file,
                )

            updated_lock = json.loads(lock_file.read_text(encoding="utf-8"))
            self.assertEqual(updated_lock["sha"], NEW_SHA)
            self.assertEqual(updated_lock["version"], "0.16.0")
            self.assertTrue(pr_body_file.is_file())
            gh_out = gh_output_file.read_text(encoding="utf-8")
            self.assertIn("updated=true", gh_out)
            self.assertIn(f"pr_title={plan.pr_title}", gh_out)

            commit_file = tmp_root / "commit.txt"
            commit_file.write_text(plan.pr_title + "\n", encoding="utf-8")
            hygiene_proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "check_commit_and_pr_hygiene.py"),
                    "--commit-msg-file",
                    str(commit_file),
                    "--pr-title",
                    plan.pr_title,
                    "--pr-body-file",
                    str(pr_body_file),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(hygiene_proc.returncode, 0, hygiene_proc.stdout + hygiene_proc.stderr)

    def test_up_to_date_noop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            lock_file.write_text(make_lock_payload(OLD_SHA, "0.15.51"), encoding="utf-8")
            gh_output_file = tmp_root / "gh_output.txt"

            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=make_mock_api(OLD_SHA)):
                plan = bump_pstack_lock.run_bump(
                    lock_file=lock_file,
                    root=tmp_root,
                    write=True,
                    github_output=gh_output_file,
                )

            self.assertFalse(plan.updated)
            self.assertIn("updated=false", gh_output_file.read_text(encoding="utf-8"))

    def test_same_tree_sha_is_up_to_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            original = make_lock_payload(OLD_SHA, "0.15.51")
            lock_file.write_text(original, encoding="utf-8")
            gh_output_file = tmp_root / "gh_output.txt"
            called: list[str] = []

            def tracking_fake_get(endpoint: str):
                called.append(endpoint)
                return make_mock_api(
                    DIFF_SHA,
                    old_sha=OLD_SHA,
                    old_tree_sha=SAME_TREE_SHA,
                    new_tree_sha=SAME_TREE_SHA,
                )(endpoint)

            buf = io.StringIO()
            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=tracking_fake_get), \
                 redirect_stdout(buf):
                plan = bump_pstack_lock.run_bump(
                    lock_file=lock_file,
                    root=tmp_root,
                    write=False,
                    github_output=gh_output_file,
                )

            self.assertFalse(plan.updated)
            self.assertEqual(lock_file.read_text(encoding="utf-8"), original)
            self.assertIn("UP_TO_DATE:", buf.getvalue())
            self.assertIn("updated=false", gh_output_file.read_text(encoding="utf-8"))
            self.assertTrue(any("git/trees/" in item for item in called))
            self.assertFalse(any(".cursor-plugin/plugin.json" in item for item in called))
            self.assertFalse(any("contents/pstack/skills" in item for item in called))

    def test_tree_lookup_failure_does_not_report_update(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            original = make_lock_payload(OLD_SHA, "0.15.51")
            lock_file.write_text(original, encoding="utf-8")

            def failing_fake_get(endpoint: str):
                if "git/trees/" in endpoint:
                    raise RuntimeError("FAIL [bump]: tree lookup failed")
                return make_mock_api(NEW_SHA)(endpoint)

            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=failing_fake_get):
                with self.assertRaises(RuntimeError):
                    bump_pstack_lock.run_bump(lock_file=lock_file, root=tmp_root, write=False)

            self.assertEqual(lock_file.read_text(encoding="utf-8"), original)

    def test_nested_path_tree_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            lock_file = tmp_root / "pstack.lock"
            lock_file.write_text(
                make_lock_payload(OLD_SHA, "0.15.51", path="pstack/skills", skills_path="pstack/skills"),
                encoding="utf-8",
            )
            called: list[str] = []

            def tracking_fake_get(endpoint: str):
                called.append(endpoint)
                return make_mock_api(
                    DIFF_SHA,
                    old_sha=OLD_SHA,
                    old_tree_sha=SAME_TREE_SHA,
                    new_tree_sha=SAME_TREE_SHA,
                    path="pstack/skills",
                )(endpoint)

            with mock.patch.object(bump_pstack_lock, "github_get_json", side_effect=tracking_fake_get):
                plan = bump_pstack_lock.run_bump(lock_file=lock_file, root=tmp_root, write=False)

            self.assertFalse(plan.updated)
            self.assertTrue(
                any(endpoint.endswith(f"{OLD_SHA}:pstack/skills") for endpoint in called),
                f"missing nested tree lookup in {called}",
            )

    def test_github_get_json_falls_back_cleanly(self) -> None:
        with mock.patch.dict("os.environ", {"GITHUB_TOKEN": ""}, clear=False), \
             mock.patch.object(check_pstack_refs.shutil, "which", return_value="/usr/bin/gh"), \
             mock.patch.object(check_pstack_refs, "_fetch_via_gh_api", return_value={"ok": True}) as gh_mock:
            res = check_pstack_refs.github_get_json("repos/cursor/plugins/contents/pstack/skills?ref=abc")
            self.assertEqual(res, {"ok": True})
            gh_mock.assert_called_once()

        fake_resp = mock.MagicMock()
        fake_resp.__enter__.return_value.read.return_value = b'{"ok": "urllib"}'
        with mock.patch.dict("os.environ", {"GITHUB_TOKEN": ""}, clear=False), \
             mock.patch.object(check_pstack_refs.shutil, "which", return_value="/usr/bin/gh"), \
             mock.patch.object(check_pstack_refs, "_fetch_via_gh_api", side_effect=RuntimeError("not logged in")), \
             mock.patch.object(check_pstack_refs.urllib.request, "urlopen", return_value=fake_resp) as url_mock:
            res = check_pstack_refs.github_get_json("repos/cursor/plugins/contents/pstack/skills?ref=abc")
            self.assertEqual(res, {"ok": "urllib"})
            url_mock.assert_called_once()

        http_403 = urllib.error.HTTPError("https://api.github.com/x", 403, "Forbidden", {}, None)
        with mock.patch.dict("os.environ", {"GITHUB_TOKEN": "tok"}, clear=False), \
             mock.patch.object(check_pstack_refs.shutil, "which", return_value="/usr/bin/gh"), \
             mock.patch.object(check_pstack_refs.urllib.request, "urlopen", side_effect=http_403), \
             mock.patch.object(check_pstack_refs, "_fetch_via_gh_api", return_value={"ok": "gh-403"}) as gh_mock:
            res = check_pstack_refs.github_get_json("repos/cursor/plugins/contents/pstack/skills?ref=abc")
            self.assertEqual(res, {"ok": "gh-403"})
            gh_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()