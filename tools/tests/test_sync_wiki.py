import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sync_wiki  # noqa: E402


class MirrorTest(unittest.TestCase):
    def test_mirror_adds_changes_removes_and_keeps_git(self):
        with tempfile.TemporaryDirectory() as t:
            src, dst = Path(t) / "src", Path(t) / "dst"
            (src / "images").mkdir(parents=True)
            (src / "Home.md").write_text("new")
            (src / "Same.md").write_text("same")
            (src / "images" / "a.png").write_bytes(b"png")
            (dst / ".git").mkdir(parents=True)
            (dst / ".git" / "HEAD").write_text("ref")
            (dst / "Home.md").write_text("old")
            (dst / "Same.md").write_text("same")
            (dst / "old").mkdir()
            (dst / "old" / "Gone.md").write_text("gone")
            self.assertEqual(sync_wiki.mirror(src, dst), 3)  # Home changed, a.png added, Gone removed
            self.assertEqual((dst / "Home.md").read_text(), "new")
            self.assertTrue((dst / "images" / "a.png").is_file())
            self.assertFalse((dst / "old").exists())
            self.assertEqual((dst / ".git" / "HEAD").read_text(), "ref")
            self.assertEqual(sync_wiki.mirror(src, dst), 0)

    def test_mirror_never_writes_through_a_link(self):
        with tempfile.TemporaryDirectory() as t:
            src, dst, out = Path(t) / "src", Path(t) / "dst", Path(t) / "outside.txt"
            src.mkdir()
            dst.mkdir()
            out.write_text("keep")
            (src / "Home.md").write_text("new")
            (dst / "Home.md").symlink_to(out)
            sync_wiki.mirror(src, dst)
            self.assertEqual(out.read_text(), "keep")
            self.assertFalse((dst / "Home.md").is_symlink())
            self.assertEqual((dst / "Home.md").read_text(), "new")


class HookEnv(unittest.TestCase):
    """Run from a git hook in a linked worktree, it must not act on the repo the hook's GIT_DIR names."""

    def test_git_c_reaches_the_clone(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "repo", Path(tmp) / "clone"
            clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            for d in (a, b):
                subprocess.run(["git", "init", "-q", str(d)], check=True, env=clean)
            hook = {"GIT_DIR": str(a / ".git"), "GIT_INDEX_FILE": str(a / ".git" / "index")}
            with mock.patch.dict(os.environ, hook):
                where = ["git", "-C", str(b), "rev-parse", "--absolute-git-dir"]
                self.assertEqual(Path(sync_wiki.run(where)).resolve(), (a / ".git").resolve())  # the trap
                sync_wiki.drop_git_env()
                self.assertEqual(Path(sync_wiki.run(where)).resolve(), (b / ".git").resolve())


if __name__ == "__main__":
    unittest.main()
