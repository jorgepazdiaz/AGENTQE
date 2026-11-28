import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import testcases as TC

CASE = {"id": "TC-X-1", "title": "Monto mínimo", "req": ["REQ-1"], "technique": "BVA", "priority": "High",
        "given": ["saldo suficiente"], "when": ["transfiere 1.00", "confirma"], "then": ["se programa", "se notifica"],
        "data": {"monto": "1.00"}, "reuse": {"decision": "new", "key": None}}


class T(unittest.TestCase):
    def test_gherkin_es_en(self):
        g = TC.render_gherkin(CASE)
        self.assertIn("# language: es", g); self.assertIn("Dado saldo suficiente", g)
        self.assertIn("Cuando transfiere 1.00", g); self.assertIn("  Y confirma", g); self.assertIn("Entonces se programa", g)
        self.assertIn("Then se programa", TC.render_gherkin(CASE, "en"))

    def test_manual_steps(self):
        s = TC.render_steps(CASE)
        self.assertEqual(len(s), 2); self.assertEqual(s[0]["data"], "monto=1.00")
        self.assertEqual(s[-1]["result"], "se programa\nse notifica")

    def test_payloads(self):
        m = TC.build_test("PAY-7", CASE, "manual", "PAY")
        self.assertEqual(m["testtype"], "Manual"); self.assertIn("AIQE-TC-X-1", m["fields"]["labels"])
        g = TC.build_test("PAY-7", CASE, "gherkin", "PAY")
        self.assertEqual(g["testtype"], "Cucumber"); self.assertIn("gherkin_def", g)

    def test_validate(self):
        ok = {"hu": "PAY-7", "cases": [CASE]}
        self.assertEqual([e for e in TC.validate("PAY-7", ok) if "cobertura" not in e], [])
        bad = {"hu": "PAY-7", "cases": [{**CASE, "technique": "X", "reuse": {"decision": "reuse"}, "when": []}]}
        e = " ".join(TC.validate("PAY-7", bad))
        self.assertIn("technique", e); self.assertIn("reuse.key", e); self.assertIn("'when'", e)

    def test_jql(self):
        j = TC.catalog_jql("PAY-7", ['a"b'])
        self.assertIn('linkedIssues("PAY-7")', j); self.assertIn('text ~ "a\\"b"', j)
        self.assertNotIn("linkedIssues", TC.catalog_jql("ADO-5", []))


class Approvals(unittest.TestCase):
    ID = "HU-APPR-TMP"

    def run_cli(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "history.py"), *a], capture_output=True,
                              text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})

    def tearDown(self):
        for d in ("history", "specs", "testcases"):
            shutil.rmtree(ROOT / d / self.ID, ignore_errors=True)

    def test_chain_and_staleness(self):
        d = Path(tempfile.mkdtemp()); hu = d / f"{self.ID}.md"; an = d / "a.md"
        hu.write_text("Como X quiero Y", encoding="utf-8"); an.write_text("ok", encoding="utf-8")
        self.run_cli("save", self.ID, "--hu", str(hu), "--analysis", str(an), "--verdict", "READY")
        self.assertEqual(self.run_cli("gate", self.ID, "--for", "qa-plan").returncode, 1)   # spec sin aprobar
        sp = ROOT / "specs" / self.ID; sp.mkdir(parents=True)
        for f in ("requirements", "design", "tasks"): (sp / f"{f}.md").write_text("v1", encoding="utf-8")
        self.assertEqual(self.run_cli("approve", self.ID, "spec", "--by", "qa").returncode, 0)
        self.assertEqual(self.run_cli("gate", self.ID, "--for", "qa-plan").returncode, 0)
        self.assertEqual(self.run_cli("approve", self.ID, "test-cases", "--by", "qa").returncode, 1)  # salta qa-plan
        (sp / "design.md").write_text("v2", encoding="utf-8")                               # artefacto cambia
        self.assertEqual(self.run_cli("gate", self.ID, "--for", "qa-plan").returncode, 1)   # caducó
        (sp / "design.md").write_text("v1", encoding="utf-8")
        self.assertEqual(self.run_cli("gate", self.ID, "--for", "qa-plan").returncode, 0)   # vuelve a vigente
        self.assertEqual(self.run_cli("gate", self.ID, "--for", "publish").returncode, 1)

    def test_review_changes_requested_blocks(self):
        d = Path(tempfile.mkdtemp()); hu = d / f"{self.ID}.md"; an = d / "a.md"
        hu.write_text("x", encoding="utf-8"); an.write_text("ok", encoding="utf-8")
        self.run_cli("save", self.ID, "--hu", str(hu), "--analysis", str(an), "--verdict", "READY")
        sp = ROOT / "specs" / self.ID; sp.mkdir(parents=True)
        for f in ("requirements", "design", "tasks"): (sp / f"{f}.md").write_text("v1", encoding="utf-8")
        (sp / "review.md").write_text("**Veredicto:** CHANGES_REQUESTED", encoding="utf-8")
        self.assertEqual(self.run_cli("approve", self.ID, "spec", "--by", "qa").returncode, 1)


if __name__ == "__main__":
    unittest.main()
