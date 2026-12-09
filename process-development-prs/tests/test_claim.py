import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


HELPER = Path(__file__).resolve().parents[1] / "scripts" / "claim.py"


class ClaimTests(unittest.TestCase):
    def test_shared_worktree_claim_and_decisions(self):
        with TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            other = Path(directory) / "other"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-c", "user.name=Test", "-c",
                            "user.email=test@example.org", "-c", "commit.gpgsign=false",
                            "commit", "-qm", "Initial commit", "--allow-empty"],
                           cwd=repo, check=True)
            subprocess.run(["git", "worktree", "add", "-q", "--detach", str(other)],
                           cwd=repo, check=True)

            def run(path, *args, success=True):
                result = subprocess.run([sys.executable, str(HELPER), *args],
                                        cwd=path, text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                return result.stdout.strip()

            first = ("first", "1", "head", "base")
            second = ("second", "2", "other-head", "base")
            self.assertEqual(run(repo, "acquire", *first), "acquired")
            self.assertEqual(run(other, "acquire", *second), "busy")
            run(other, "finish", *second, "retry", success=False)
            self.assertEqual(run(other, "clear", "1"), "busy")
            run(repo, "finish", *first, "decision")
            self.assertEqual(run(other, "acquire", *first), "already handled")
            self.assertEqual(run(other, "acquire", *second), "acquired")
            run(other, "finish", *second, "retry")
            self.assertEqual(run(repo, "acquire", *second), "acquired")
            run(repo, "finish", *second, "incident")
            self.assertEqual(run(other, "acquire", "new", "2", "new", "new"),
                             "already handled")
            self.assertEqual(run(repo, "acquire", "new", "1", "head", "new"), "acquired")
            run(repo, "finish", "new", "1", "head", "new", "merged")
            run(repo, "clear", "2")
            self.assertEqual(run(other, "acquire", *second), "acquired")


if __name__ == "__main__":
    unittest.main()
