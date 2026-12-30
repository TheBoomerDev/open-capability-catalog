"""The reference for going on after a cut passes its own proof, and a runner without its rules does not."""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "capabilities/agents/harness/keep-agent-runs-going/scripts"


class Runs(unittest.TestCase):
    def prove(self, change=None):
        with tempfile.TemporaryDirectory() as folder:
            for f in SCRIPTS.glob("*.py"):
                shutil.copy(f, folder)
            if change:
                reference = Path(folder) / "threads.py"
                text = reference.read_text("utf-8")
                self.assertEqual(text.count(change[0]), 1)
                reference.write_text(text.replace(*change), "utf-8")
            r = subprocess.run([sys.executable, str(Path(folder) / "cut_everywhere.py")], capture_output=True, text=True, timeout=240, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            return r.returncode, r.stdout.splitlines(), r.stderr

    def test_it_goes_on_from_every_cut(self):
        code, said, errors = self.prove()
        self.assertEqual((code, errors), (0, ""))
        self.assertIn("killed at each of its 20 points, and cut at each two of them, 0 faults", said[0])
        self.assertEqual(len([line for line in said if line.startswith("Without")]), 6)
        self.assertNotIn("nothing goes wrong", " ".join(said))

    def test_an_old_yes_decides_nothing(self):
        code, said, _ = self.prove(('{"is": "late answer"} if entry["is"] == "answer" and last["is"] != "question" else entry', "entry"))
        self.assertEqual((code, "an old yes did what nobody was asking any more" in " ".join(said)), (1, True))


if __name__ == "__main__":
    unittest.main()
