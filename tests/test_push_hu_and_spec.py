import json, shutil, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import history  # noqa: E402
import push_hu  # noqa: E402

ID = "HU-TEST-SPEC"


class Components(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(push_hu.parse_components("**Etiquetas:** x · **Componentes:** Autenticación, Exportación Excel\n"),
                         ["Autenticación", "Exportación Excel"])
        self.assertEqual(push_hu.parse_components("**Componentes:** -\n"), [])
        self.assertEqual(push_hu.parse_components("sin metadatos"), [])

    def test_split_case_insensitive(self):
        assign, missing = push_hu.split_components(["autenticación", "Servicio IA"], ["Autenticación", "Consulta"])
        self.assertEqual(assign, ["Autenticación"]); self.assertEqual(missing, ["Servicio IA"])


    def test_labels_and_provisional_components(self):
        self.assertEqual(push_hu.parse_labels("**Etiquetas:** Ideacion, comp-consulta · **Componentes:** -"),
                         ["Ideacion", "comp-consulta"])
        self.assertEqual(push_hu.parse_labels("**Etiquetas:** - · **Componentes:** -"), [])
        self.assertEqual(push_hu.component_label("Exportación Excel"), "comp-exportacion-excel")
        # Ninguno existe: todos como etiqueta, se conserva la previa.
        assign, labels = push_hu.plan_header(["Autenticación", "Servicio IA"], [], ["Ideacion"])
        self.assertEqual(assign, []); self.assertEqual(labels, ["Ideacion", "comp-autenticacion", "comp-servicio-ia"])
        # Luego el admin crea 'Autenticación': pasa a Components y se quita su etiqueta.
        assign, labels = push_hu.plan_header(["Autenticación", "Servicio IA"], ["Autenticación"], labels)
        self.assertEqual(assign, ["Autenticación"]); self.assertEqual(labels, ["Ideacion", "comp-servicio-ia"])


class OptionalSpecFiles(unittest.TestCase):
    def setUp(self):
        self.d = ROOT / "specs" / ID
        self.d.mkdir(parents=True, exist_ok=True)
        for n in ("requirements.md", "design.md", "tasks.md"):
            (self.d / n).write_text(n, encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_hash_changes_with_optional_files(self):
        base = history.artifact_hash("spec", ID)
        self.assertIsNotNone(base)
        (self.d / "api.yaml").write_text("openapi: 3.0.3", encoding="utf-8")
        with_api = history.artifact_hash("spec", ID)
        self.assertNotEqual(base, with_api)
        (self.d / "screens.md").write_text("# P1", encoding="utf-8")
        with_screens = history.artifact_hash("spec", ID)
        self.assertNotEqual(with_api, with_screens)
        (self.d / "wireframes.html").write_text("<!doctype html>", encoding="utf-8")
        self.assertNotEqual(with_screens, history.artifact_hash("spec", ID))

    def test_wireframe_template_is_self_contained(self):
        html = (ROOT / "templates" / "spec-wireframes.html").read_text(encoding="utf-8")
        for bad in ("http://", "https://", "<link", "src=\"http", "@import"):
            self.assertNotIn(bad, html)

    def test_required_file_missing(self):
        (self.d / "tasks.md").unlink()
        self.assertIsNone(history.artifact_hash("spec", ID))


class MarkdownCases(unittest.TestCase):
    def setUp(self):
        self.d = ROOT / "testcases" / ID
        self.d.mkdir(parents=True, exist_ok=True)
        (self.d / "cases.json").write_text(json.dumps({"hu": ID, "technique_rationale": [], "cases": [
            {"id": f"TC-{ID}-001", "title": "Caso | con barra", "req": ["REQ-1"], "technique": "EP", "priority": "High",
             "given": ["a"], "when": ["b"], "then": ["c", "d"], "data": {"x": 1}, "labels": [],
             "reuse": {"decision": "new", "key": None}}]}), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_markdown(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "testcases.py"), "markdown", ID],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        md = (self.d / "cases.md").read_text(encoding="utf-8")
        self.assertIn(f"### TC-{ID}-001", md); self.assertIn("Caso \\| con barra", md)
        self.assertIn("  Entonces c", md); self.assertIn("  Y d", md); self.assertIn("| REQ-1 |", md)


if __name__ == "__main__":
    unittest.main()
