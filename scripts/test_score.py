"""Compare the CLI row with the published hard-split baseline."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MarkdownTests(unittest.TestCase):
    def test_published_row(self):
        output = subprocess.check_output(
            [sys.executable, "scripts/score.py", "--markdown", "--pred",
             "baselines/predictions/gemma4-26b.jsonl"], cwd=ROOT, text=True)
        rows = (ROOT / "baselines/RESULTS.md").read_text(encoding="utf-8").splitlines()
        reference = next(row for row in rows if row.startswith("| gemma4:26b "))
        self.assertEqual(output, "| gemma4-26b |" + reference.split("|", 2)[2] + "\n")


if __name__ == "__main__":
    unittest.main()
