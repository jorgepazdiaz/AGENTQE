import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import fetch_hu as F


class T(unittest.TestCase):
    def test_jira(self):
        issue = {"key": "PAY-7", "fields": {"summary": "Pagar", "description": "Como cliente...",
                 "issuetype": {"name": "Story"}, "status": {"name": "To Do"}, "priority": {"name": "High"},
                 "labels": ["a"], "components": [], "issuelinks": [], "customfield_1": "Dado X"}}
        t = F.jira_render(issue, "https://x.atlassian.net", "customfield_1")
        self.assertIn("# PAY-7 · Pagar", t); self.assertIn("## Criterios de aceptación\nDado X", t)
        self.assertEqual(t, F.jira_render(issue, "https://x.atlassian.net", "customfield_1"))  # determinista

    def test_ado(self):
        wi = {"id": 12, "fields": {"System.Title": "T", "System.Description": "<div>Hola<br>mundo</div>",
              "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>uno</li><li>dos</li></ul>"}}
        t = F.ado_render(wi, "https://dev.azure.com/o", "P")
        self.assertIn("# ADO-12 · T", t); self.assertIn("- uno\n- dos", t)

    def test_source(self):
        self.assertEqual(F.pick_source("PAY-7", None), "jira")
        self.assertEqual(F.pick_source("4567", None), "ado")
        self.assertEqual(F.pick_source("ADO-4567", None), "ado")


if __name__ == "__main__":
    unittest.main()
