#!/usr/bin/env python3
"""Técnicas de diseño de pruebas deterministas (solo librería estándar).

Se calculan aquí, no con el LLM: son exactas, reproducibles y no gastan tokens.
El agente decide QUÉ técnica aplica y con qué entradas; esta herramienta calcula.

  bva --min 1.00 --max 999999.99 [--step 0.01] [--robust]
        Análisis de valores límite de un rango numérico.
  states --file transiciones.json [--switch 0|1]
        Transición de estados: casos válidos (0-switch / 1-switch) e inválidos.
        {"initial":"A","states":["A","B"],"transitions":[{"from":"A","event":"x","to":"B"}]}
  pairwise --file parametros.json [--strength 2]
        Combinatoria t-wise (2 = pairwise, 3 = triples) sobre clases de equivalencia.
        {"params":{"moneda":["PEN","USD"],"horario":["10am","2pm"]},
         "exclude":[{"moneda":"USD","horario":"10am"}]}
  ep-table --file parametros.json
        Tabla de partición de equivalencia: 1 caso por clase válida + 1 por cada clase inválida.
        {"params":{"monto":{"valid":["50"],"invalid":["0","-1"]}}}

Nota sobre arrays ortogonales: pairwise/t-wise cubre el mismo objetivo (todas las combinaciones
de t parámetros) con arreglos generalmente más pequeños y admite restricciones; un OA exacto solo
existe para ciertas combinaciones de niveles.
"""
import argparse, itertools, json, sys
from decimal import Decimal
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def out(o): print(json.dumps(o, ensure_ascii=False, indent=2))


# ---------- BVA ----------
def bva(lo, hi, step, robust=True):
    lo, hi, step = Decimal(lo), Decimal(hi), Decimal(step)
    if lo > hi: raise SystemExit("min > max")
    pts = [(lo - step, "inválido", "justo debajo del mínimo"), (lo, "válido", "mínimo"),
           (lo + step, "válido", "justo sobre el mínimo"), (hi - step, "válido", "justo bajo el máximo"),
           (hi, "válido", "máximo"), (hi + step, "inválido", "justo sobre el máximo")]
    if robust:  # valores extremos adicionales
        pts = [(lo - 10 * step, "inválido", "muy por debajo del mínimo")] + pts + [(hi + 10 * step, "inválido", "muy por encima del máximo")]
    seen, res = set(), []
    for v, k, why in pts:
        if v in seen: continue
        seen.add(v); res.append({"valor": str(v), "clase": k, "motivo": why})
    return res


# ---------- Transición de estados ----------
def states(spec, switch=0):
    S, T, init = spec["states"], spec["transitions"], spec.get("initial")
    events = sorted({t["event"] for t in T})
    defined = {(t["from"], t["event"]) for t in T}
    valid = [{"tipo": "válido", "ruta": [t], "desde": t["from"], "hasta": t["to"]} for t in T]
    if switch >= 1:
        valid = [{"tipo": "válido-1switch", "ruta": [a, b], "desde": a["from"], "hasta": b["to"]}
                 for a in T for b in T if a["to"] == b["from"]]
    invalid = [{"tipo": "inválido", "estado": s, "evento": e, "esperado": "evento rechazado / sin cambio de estado"}
               for s in S for e in events if (s, e) not in defined]
    unreachable = []
    if init:
        seen, todo = {init}, [init]
        while todo:
            c = todo.pop()
            for t in T:
                if t["from"] == c and t["to"] not in seen: seen.add(t["to"]); todo.append(t["to"])
        unreachable = [s for s in S if s not in seen]
    return {"casos_validos": valid, "casos_invalidos": invalid, "estados_inalcanzables": unreachable,
            "cobertura": f"{len(valid)} válidos + {len(invalid)} inválidos"}


# ---------- Pairwise / t-wise ----------
def _allowed(row, exclude):
    return not any(all(row.get(k) == v for k, v in ex.items()) for ex in exclude)


def tcover(params, strength=2, exclude=()):
    names = list(params)
    if strength < 1 or strength > len(names):
        raise SystemExit("strength inválido para esa cantidad de parámetros")
    total = 1
    for n in names: total *= len(params[n])
    if total > 200000:
        raise SystemExit(f"{total} combinaciones totales: reduce las clases de equivalencia antes de combinar")
    cands = [dict(zip(names, c)) for c in itertools.product(*(params[n] for n in names))]
    cands = [c for c in cands if _allowed(c, exclude)]
    def tuples(row):
        return {tuple((n, row[n]) for n in comb) for comb in itertools.combinations(names, strength)}
    cand_t = [tuples(c) for c in cands]
    uncovered = set().union(*cand_t) if cand_t else set()
    rows = []
    while uncovered:  # voraz determinista: el candidato que cubre más tuplas pendientes (desempate: orden)
        best = max(range(len(cands)), key=lambda i: (len(cand_t[i] & uncovered), -i))
        gain = cand_t[best] & uncovered
        if not gain: break
        rows.append(cands[best]); uncovered -= gain
    return {"strength": strength, "casos": rows, "total_combinaciones": total,
            "reduccion": f"{len(rows)} casos de {len(cands)} combinaciones válidas"}


# ---------- Partición de equivalencia ----------
def ep_table(params):
    base = {n: v["valid"][0] for n, v in params.items()}
    rows = [{"tipo": "válido", "valores": dict(base), "nota": "todas las clases válidas"}]
    for n, v in params.items():
        for bad in v.get("invalid", []):
            rows.append({"tipo": "inválido", "valores": {**base, n: bad}, "nota": f"una sola clase inválida: {n}={bad}"})
    for n, v in params.items():
        for ok in v["valid"][1:]:
            rows.append({"tipo": "válido-alterno", "valores": {**base, n: ok}, "nota": f"otra clase válida: {n}={ok}"})
    return {"casos": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    s = sp.add_parser("bva"); s.add_argument("--min", required=True); s.add_argument("--max", required=True)
    s.add_argument("--step", default="1"); s.add_argument("--robust", action="store_true")
    s = sp.add_parser("states"); s.add_argument("--file", required=True); s.add_argument("--switch", type=int, default=0, choices=[0, 1])
    s = sp.add_parser("pairwise"); s.add_argument("--file", required=True); s.add_argument("--strength", type=int, default=2)
    s = sp.add_parser("ep-table"); s.add_argument("--file", required=True)
    a = ap.parse_args()
    ld = lambda f: json.loads(Path(f).read_text(encoding="utf-8"))
    if a.c == "bva": out(bva(a.min, a.max, a.step, a.robust))
    elif a.c == "states": out(states(ld(a.file), a.switch))
    elif a.c == "pairwise":
        d = ld(a.file); out(tcover(d["params"], a.strength, d.get("exclude", [])))
    else: out(ep_table(ld(a.file)["params"]))


if __name__ == "__main__":
    main()
