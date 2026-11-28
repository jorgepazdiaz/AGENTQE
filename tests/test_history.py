import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "tools" / "history.py"
ID = "HU-TEST-TMP"


def run(*a, ok=True):
    r = subprocess.run([sys.executable, str(CLI), *a], capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONUTF8": "1"})
    if ok:
        assert r.returncode == 0, r.stderr + r.stdout
    return r


class T(unittest.TestCase):
    def tearDown(self):
        import shutil
        shutil.rmtree(ROOT / "history" / ID, ignore_errors=True)

    def test_flow(self):
        d = Path(tempfile.mkdtemp())
        hu, an, qs = d / f"{ID}.md", d / "a.md", d / "q.json"
        hu.write_text("Como usuario quiero X", encoding="utf-8"); an.write_text("analisis", encoding="utf-8")
        self.assertEqual(json.loads(run("lookup", str(hu)).stdout)["status"], "NEW")
        run("save", ID, "--hu", str(hu), "--analysis", str(an), "--verdict", "NEEDS_CLARIFICATION")
        self.assertEqual(json.loads(run("lookup", str(hu)).stdout)["status"], "HIT")
        qs.write_text(json.dumps([{"text": "¿Límite?", "blocking": True}], ensure_ascii=False), encoding="utf-8")
        run("ask", ID, "--file", str(qs))
        r = json.loads(run("ask", ID, "--file", str(qs)).stdout)
        self.assertEqual(len(r["skipped_duplicates"]), 1)
        self.assertEqual(run("gate", ID, ok=False).returncode, 1)
        run("answer", ID, "Q1", "5 intentos")
        hu.write_text("Como usuario quiero X con límite de 5", encoding="utf-8")
        c = json.loads(run("lookup", str(hu)).stdout)
        self.assertEqual(c["status"], "CHANGED")
        self.assertEqual(c["answered_questions"][0]["answer"], "5 intentos")
        run("save", ID, "--hu", str(hu), "--analysis", str(an), "--verdict", "READY")
        self.assertEqual(run("gate", ID).returncode, 0)


if __name__ == "__main__":
    unittest.main()
