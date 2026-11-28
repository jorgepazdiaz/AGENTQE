#!/usr/bin/env python3
"""Historial/caché de análisis de HU (solo librería estándar).

Objetivo: que el agente consulte aquí ANTES de analizar, para no gastar tokens
repitiendo análisis ni volviendo a preguntar al PO lo ya respondido.

Comandos:
  lookup <hu.md>                       NEW | HIT | CHANGED (+ diff, preguntas, respuestas)
  save   <id> --hu F --analysis F --verdict V   registra versión y análisis
  ask    <id> --file preguntas.json    agrega preguntas (sin duplicar) [{"text","blocking"}]
  answer <id> <Qn> "<respuesta>"       registra respuesta del PO
  questions <id> [--open]              lista preguntas
  gate   <id>                          exit 0 si HU lista para especificar
  list                                 resumen de todas las HU
Verdicts: READY | NEEDS_CLARIFICATION | NOT_READY
"""
import argparse, datetime, difflib, hashlib, json, re, shutil, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
HIST = ROOT / "history"
VERDICTS = {"READY", "NEEDS_CLARIFICATION", "NOT_READY"}


def norm(t): return re.sub(r"\s+", " ", t.strip().lower())
def sha(t): return hashlib.sha256(norm(t).encode()).hexdigest()[:16]
def now(): return datetime.datetime.now().isoformat(timespec="seconds")
def out(o): print(json.dumps(o, ensure_ascii=False, indent=2))
def rel(p): return str(Path(p).relative_to(ROOT))


def meta_file(i): return HIST / i / "meta.json"


def load(i):
    f = meta_file(i)
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return {"id": i, "versions": [], "questions": []}


def store(m):
    d = HIST / m["id"]
    d.mkdir(parents=True, exist_ok=True)
    meta_file(m["id"]).write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")


def open_qs(m, blocking_only=False):
    return [q for q in m["questions"] if q["status"] == "open" and (q["blocking"] or not blocking_only)]


def cmd_lookup(a):
    p = Path(a.hu)
    text = p.read_text(encoding="utf-8")
    m, h = load(p.stem), sha(text)
    base = {"id": p.stem, "hash": h}
    answered = [q for q in m["questions"] if q["status"] == "answered"]
    same = next((v for v in m["versions"] if v["hash"] == h and v.get("analysis")), None)
    if same:
        return out({**base, "status": "HIT", "version": same["n"], "verdict": same["verdict"],
                    "analysis": same["analysis"], "open_questions": open_qs(m),
                    "action": "Reusar análisis guardado. NO volver a analizar."})
    if m["versions"]:
        last = m["versions"][-1]
        prev = (ROOT / last["file"]).read_text(encoding="utf-8").splitlines()
        diff = "\n".join(difflib.unified_diff(prev, text.splitlines(), f"v{last['n']}", "actual", lineterm="", n=1))
        return out({**base, "status": "CHANGED", "previous_version": last["n"], "previous_verdict": last["verdict"],
                    "previous_analysis": last.get("analysis"), "diff": diff,
                    "answered_questions": answered, "open_questions": open_qs(m),
                    "action": "Analizar SOLO el diff; respuestas del PO ya son contexto resuelto."})
    out({**base, "status": "NEW", "action": "Análisis completo."})


def cmd_save(a):
    m, text = load(a.id), Path(a.hu).read_text(encoding="utf-8")
    if a.verdict not in VERDICTS:
        sys.exit(f"verdict inválido: {sorted(VERDICTS)}")
    h = sha(text)
    v = next((v for v in m["versions"] if v["hash"] == h), None)
    d = HIST / a.id
    d.mkdir(parents=True, exist_ok=True)
    if not v:
        v = {"n": len(m["versions"]) + 1, "hash": h}
        m["versions"].append(v)
    n = v["n"]
    (d / f"v{n:03d}.hu.md").write_text(text, encoding="utf-8")
    shutil.copyfile(a.analysis, d / f"v{n:03d}.analysis.md")
    v.update(file=rel(d / f"v{n:03d}.hu.md"), analysis=rel(d / f"v{n:03d}.analysis.md"),
             verdict=a.verdict, saved_at=now())
    store(m)
    out({"id": a.id, "version": n, "verdict": a.verdict, "analysis": v["analysis"]})


def cmd_ask(a):
    m = load(a.id)
    known = {norm(q["text"]) for q in m["questions"]}
    added, skipped = [], []
    for q in json.loads(Path(a.file).read_text(encoding="utf-8")):
        if norm(q["text"]) in known:
            skipped.append(q["text"]); continue
        known.add(norm(q["text"]))
        item = {"id": f"Q{len(m['questions']) + 1}", "text": q["text"], "blocking": q.get("blocking", True),
                "status": "open", "answer": None, "asked_at": now(), "answered_at": None}
        m["questions"].append(item); added.append(item)
    store(m)
    out({"added": added, "skipped_duplicates": skipped})


def cmd_answer(a):
    m = load(a.id)
    q = next((q for q in m["questions"] if q["id"] == a.qid), None)
    if not q: sys.exit(f"No existe {a.qid}")
    q.update(status="answered", answer=a.text, answered_at=now())
    store(m); out(q)


def cmd_questions(a):
    m = load(a.id)
    out(open_qs(m) if a.open else m["questions"])


def cmd_gate(a):
    m = load(a.id)
    last = m["versions"][-1] if m["versions"] else None
    pend = open_qs(m, blocking_only=True)
    ok = bool(last) and last["verdict"] == "READY" and not pend
    out({"id": a.id, "ready": ok, "verdict": last and last["verdict"], "blocking_open": pend})
    sys.exit(0 if ok else 1)


def cmd_list(_):
    rows = []
    for f in sorted(HIST.glob("*/meta.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        v = m["versions"][-1] if m["versions"] else {}
        rows.append({"id": m["id"], "versions": len(m["versions"]), "verdict": v.get("verdict"),
                     "open_questions": len(open_qs(m))})
    out(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    s = sp.add_parser("lookup"); s.add_argument("hu"); s.set_defaults(f=cmd_lookup)
    s = sp.add_parser("save"); s.add_argument("id"); s.add_argument("--hu", required=True)
    s.add_argument("--analysis", required=True); s.add_argument("--verdict", required=True); s.set_defaults(f=cmd_save)
    s = sp.add_parser("ask"); s.add_argument("id"); s.add_argument("--file", required=True); s.set_defaults(f=cmd_ask)
    s = sp.add_parser("answer"); s.add_argument("id"); s.add_argument("qid"); s.add_argument("text"); s.set_defaults(f=cmd_answer)
    s = sp.add_parser("questions"); s.add_argument("id"); s.add_argument("--open", action="store_true"); s.set_defaults(f=cmd_questions)
    s = sp.add_parser("gate"); s.add_argument("id"); s.set_defaults(f=cmd_gate)
    s = sp.add_parser("list"); s.set_defaults(f=cmd_list)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
