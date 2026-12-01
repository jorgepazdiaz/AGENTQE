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
  gate   <id> [--for ETAPA]            exit 0 si se puede iniciar la etapa (spec|qa-plan|test-cases|publish)
  approve <id> <etapa> --by NOMBRE     aprobación humana (spec|qa-plan|test-cases); caduca si cambia la HU o el artefacto
  approvals <id>                       estado de aprobaciones (vigente/caducada)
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
# Cadena de etapas con aprobación humana. Cada etapa exige vigentes las anteriores.
STAGES = ["spec", "qa-plan", "test-cases"]
STAGE_FILES = {
    # '?' = opcional: entra en el hash si existe (contrato de API y pantallas solo cuando aplican).
    "spec": ["specs/{id}/requirements.md", "specs/{id}/design.md", "specs/{id}/tasks.md",
             "?specs/{id}/api.yaml", "?specs/{id}/screens.md", "?specs/{id}/wireframes.html"],
    "qa-plan": ["specs/{id}/qa-strategy.md"],
    "test-cases": ["testcases/{id}/cases.json"],
}
STAGE_REVIEW = {"spec": "specs/{id}/review.md", "qa-plan": "specs/{id}/qa-review.md",
                "test-cases": "testcases/{id}/review.md"}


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


def artifact_hash(stage, i):
    """Hash del contenido de los archivos de la etapa (None si falta alguno)."""
    h = hashlib.sha256()
    for pat in STAGE_FILES[stage]:
        optional = pat.startswith("?")
        f = ROOT / pat.lstrip("?").format(id=i)
        if not f.exists():
            if optional:
                continue
            return None
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def review_verdict(stage, i):
    f = ROOT / STAGE_REVIEW[stage].format(id=i)
    if not f.exists():
        return "missing"
    txt = f.read_text(encoding="utf-8")
    if re.search(r"Veredicto:?\**:?\s*\**\s*CHANGES_REQUESTED", txt): return "CHANGES_REQUESTED"
    if re.search(r"Veredicto:?\**:?\s*\**\s*APPROVED", txt): return "APPROVED"
    return "unknown"


def stage_status(m, stage):
    """('ok'|'missing'|'stale', detalle)"""
    ap = m.get("approvals", {}).get(stage)
    if not ap:
        return "missing", f"etapa '{stage}' sin aprobar"
    last = m["versions"][-1] if m["versions"] else None
    if not last or ap["hu_hash"] != last["hash"]:
        return "stale", f"'{stage}' caducó: la HU cambió después de aprobarse"
    if ap["artifact_hash"] != artifact_hash(stage, m["id"]):
        return "stale", f"'{stage}' caducó: el artefacto cambió después de aprobarse"
    return "ok", ""


def analysis_ready(m):
    last = m["versions"][-1] if m["versions"] else None
    pend = open_qs(m, blocking_only=True)
    return bool(last) and last["verdict"] == "READY" and not pend, last, pend


def gate_check(m, target):
    """Devuelve lista de motivos por los que NO se puede iniciar `target`."""
    ok, last, pend = analysis_ready(m)
    why = []
    if not ok:
        why.append(f"análisis no listo (veredicto={last and last['verdict']}, bloqueantes abiertas={len(pend)})")
    upto = STAGES if target == "publish" else STAGES[:STAGES.index(target)]
    for s in upto:
        st, d = stage_status(m, s)
        if st != "ok": why.append(d)
    return why


def cmd_gate(a):
    m = load(a.id)
    why = gate_check(m, a.target)
    ok, last, pend = analysis_ready(m)
    out({"id": a.id, "for": a.target, "ready": not why, "reasons": why,
         "verdict": last and last["verdict"], "blocking_open": pend})
    sys.exit(0 if not why else 1)


def cmd_approve(a):
    m = load(a.id)
    why = gate_check(m, a.stage)  # para aprobar X deben estar vigentes las anteriores
    if why:
        out({"approved": False, "reasons": why}); sys.exit(1)
    ah = artifact_hash(a.stage, a.id)
    if ah is None:
        missing = [p.format(id=a.id) for p in STAGE_FILES[a.stage]
                   if not p.startswith("?") and not (ROOT / p.format(id=a.id)).exists()]
        out({"approved": False, "reasons": [f"faltan archivos: {missing}"]}); sys.exit(1)
    rv = review_verdict(a.stage, a.id)
    if rv == "CHANGES_REQUESTED":
        out({"approved": False, "reasons": ["la revisión automática pidió cambios (CHANGES_REQUESTED)"]}); sys.exit(1)
    rec = {"by": a.by, "at": now(), "note": a.note, "hu_hash": m["versions"][-1]["hash"],
           "artifact_hash": ah, "review": rv}
    m.setdefault("approvals", {})[a.stage] = rec
    store(m)
    out({"approved": True, "stage": a.stage, **rec})


def cmd_approvals(a):
    m = load(a.id)
    res = {}
    for s in STAGES:
        st, d = stage_status(m, s)
        ap = m.get("approvals", {}).get(s, {})
        res[s] = {"status": st, "by": ap.get("by"), "at": ap.get("at"), "detail": d}
    out(res)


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
    s = sp.add_parser("gate"); s.add_argument("id")
    s.add_argument("--for", dest="target", default="spec", choices=STAGES + ["publish"]); s.set_defaults(f=cmd_gate)
    s = sp.add_parser("approve"); s.add_argument("id"); s.add_argument("stage", choices=STAGES)
    s.add_argument("--by", required=True); s.add_argument("--note", default=""); s.set_defaults(f=cmd_approve)
    s = sp.add_parser("approvals"); s.add_argument("id"); s.set_defaults(f=cmd_approvals)
    s = sp.add_parser("list"); s.set_defaults(f=cmd_list)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
