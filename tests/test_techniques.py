import itertools, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import techniques as T


class TT(unittest.TestCase):
    def test_bva(self):
        r = {x["valor"]: x["clase"] for x in T.bva("1.00", "999999.99", "0.01", robust=False)}
        self.assertEqual(r["0.99"], "inválido"); self.assertEqual(r["1.00"], "válido")
        self.assertEqual(r["999999.99"], "válido"); self.assertEqual(r["1000000.00"], "inválido")

    def test_pairwise_covers_all_pairs(self):
        params = {"a": [1, 2, 3], "b": ["x", "y"], "c": [True, False], "d": ["p", "q", "r"]}
        res = T.tcover(params, 2)
        need = {((n1, v1), (n2, v2)) for n1, n2 in itertools.combinations(params, 2)
                for v1 in params[n1] for v2 in params[n2]}
        got = {((n1, r[n1]), (n2, r[n2])) for r in res["casos"] for n1, n2 in itertools.combinations(params, 2)}
        self.assertEqual(need, got)
        self.assertLess(len(res["casos"]), 3 * 2 * 2 * 3)

    def test_pairwise_exclude(self):
        res = T.tcover({"a": [1, 2], "b": ["x", "y"]}, 2, [{"a": 1, "b": "x"}])
        self.assertFalse(any(r == {"a": 1, "b": "x"} for r in res["casos"]))

    def test_states(self):
        spec = {"initial": "A", "states": ["A", "B", "C"], "transitions": [
            {"from": "A", "event": "go", "to": "B"}, {"from": "B", "event": "back", "to": "A"}]}
        r = T.states(spec)
        self.assertEqual(len(r["casos_validos"]), 2)
        self.assertEqual(r["estados_inalcanzables"], ["C"])
        self.assertTrue(any(c["estado"] == "A" and c["evento"] == "back" for c in r["casos_invalidos"]))
        self.assertEqual(len(T.states(spec, 1)["casos_validos"]), 2)

    def test_ep(self):
        r = T.ep_table({"monto": {"valid": ["50", "500"], "invalid": ["0"]}, "moneda": {"valid": ["PEN"], "invalid": ["EUR"]}})
        self.assertEqual(len(r["casos"]), 1 + 2 + 1)


if __name__ == "__main__":
    unittest.main()
