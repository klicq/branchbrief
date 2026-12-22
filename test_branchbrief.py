import subprocess
import tempfile
import unittest

from branchbrief import history, summarize


class BriefTests(unittest.TestCase):
    def test_priority_scope_and_escaping(self):
        report = summarize("aaaa\tfix(ui): avoid [jump]\nbbbb\tfeat(api)!: drop v1")
        self.assertEqual(report, "## Breaking changes\n\n- api — drop v1 (bbbb)"
                                 "\n\n## Fixes\n\n- ui — avoid \\[jump\\] (aaaa)")

    def test_unclassified_commits_are_preserved(self):
        self.assertIn("chore: bump version", summarize("abc\tchore: bump version"))
        self.assertIn("Update assets", summarize("abc\tUpdate assets"))

    def test_empty_log(self):
        self.assertEqual(summarize(""), "No matching commits.")

    def test_read_local_repository(self):
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                subprocess.run(["git", "-C", repo, "-c", "user.name=Alex",
                                "-c", "user.email=alex@example.org",
                                "-c", "commit.gpgsign=false", *args],
                               check=True, capture_output=True)

            git("init", "-b", "main")
            git("commit", "--allow-empty", "-m", "docs: add intro")
            self.assertIn("## Documentation", summarize(history(repo, "yesterday", "Alex")))
            self.assertEqual(history(repo, "yesterday", "Taylor"), "")
