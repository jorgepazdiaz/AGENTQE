#!/usr/bin/env python3
"""Sube a Jira la versión final de una HU (descripción) desde backlog/<ID>.md.

Uso:
  python3 tools/push_hu.py <ID>            # SIMULACIÓN: muestra el diff, no escribe en Jira
  python3 tools/push_hu.py <ID> --apply    # actualiza la descripción en Jira (solo con confirmación humana)

Qué sube: el contenido de la sección `## Descripción` del archivo (y, si hay JIRA_AC_FIELD,
la sección `## Criterios de aceptación` va a ese campo). El texto se envía TAL CUAL, en formato
wiki de Jira (h2., *negrita*, * viñetas), para que un `fetch_hu.py` posterior devuelva el mismo
contenido y no caduquen las aprobaciones.

Componentes: se leen de la línea de metadatos `**Componentes:** A, B` y se asignan al campo
Components de Jira. Solo se asignan los que ya existen en el proyecto (crearlos requiere permisos
de administrador): los faltantes se informan y no se suben.
  python3 tools/push_hu.py <ID> --list-components   # componentes disponibles en el proyecto

Compuerta: la versión del archivo debe ser exactamente la analizada y guardada por el hu-analyst
(`history.py save`) con veredicto READY y sin preguntas bloqueantes abiertas.
Antes de escribir guarda la descripción anterior de Jira en history/<ID>/jira-prev-<fecha>.md.
Solo Jira (no Azure DevOps).
"""
import argparse, difflib, datetime, os, re, sys, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import net
from env import load_env
import history

ROOT = history.ROOT
SECTION = re.compile(r"^## (.+?)\s*$", re.M)


def sections(text):
    """{título: cuerpo} de las secciones '## ' del archivo de backlog."""
    marks = list(SECTION.finditer(text))
    return {m.group(1): text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)].strip()
            for i, m in enumerate(marks)}


COMPONENTS = re.compile(r"\*\*Componentes:\*\*\s*(.+?)\s*$", re.M)


def parse_components(text):
    """Componentes de la línea de metadatos '**Componentes:** A, B' ('-' o vacío = ninguno)."""
    m = COMPONENTS.search(text)
    if not m or m.group(1).strip() in ("", "-"):
        return []
    return [c.strip() for c in m.group(1).split(",") if c.strip()]


def project_components(base, hdr, project):
    """Nombres de los componentes que existen en el proyecto de Jira."""
    return [c["name"] for c in net.request_json("GET", f"{base}/rest/api/2/project/{urllib.parse.quote(project)}/components", hdr)]


def split_components(wanted, existing):
    """(existentes a asignar con el nombre exacto de Jira, faltantes en el proyecto). Ignora mayúsculas."""
    idx = {e.lower(): e for e in existing}
    return [idx[w.lower()] for w in wanted if w.lower() in idx], [w for w in wanted if w.lower() not in idx]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", help="Clave Jira, p. ej. PROJ-123")
    ap.add_argument("--apply", action="store_true", help="Escribe en Jira (sin esto es simulación)")
    ap.add_argument("--list-components", action="store_true", help="Lista los componentes del proyecto en Jira y sale")
    a = ap.parse_args()
    hid = a.id.upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]+-\d+", hid):
        sys.exit("Solo claves de Jira (PROJ-123).")
    if a.list_components:
        load_env()
        print("\n".join(project_components(net.jira_base(), net.jira_headers(), hid.split("-")[0])) or "(el proyecto no tiene componentes)")
        return
    f = ROOT / "backlog" / f"{hid}.md"
    if not f.exists():
        sys.exit(f"No existe {f.relative_to(ROOT)}")
    text = f.read_text(encoding="utf-8")
    sec = sections(text)
    desc = sec.get("Descripción", "")
    if not desc:
        sys.exit("El archivo no tiene sección '## Descripción'.")

    # Compuerta: lo que se sube es lo analizado, READY y sin bloqueantes.
    m = history.load(hid)
    ok, last, pend = history.analysis_ready(m)
    why = []
    if not ok:
        why.append(f"análisis no listo (veredicto={last and last['verdict']}, bloqueantes abiertas={len(pend)})")
    elif last["hash"] != history.sha(text):
        why.append("el archivo cambió después del último análisis guardado: ejecuta hu-analyst (history.py save) sobre esta versión")
    if why:
        sys.exit("BLOQUEADO: " + "; ".join(why))

    load_env()
    base, hdr = net.jira_base(), net.jira_headers()
    ac_field = os.environ.get("JIRA_AC_FIELD")
    fields = {"description": desc}
    if ac_field and sec.get("Criterios de aceptación"):
        fields[ac_field] = sec["Criterios de aceptación"]

    url = f"{base}/rest/api/2/issue/{urllib.parse.quote(hid)}"
    cur = net.request_json("GET", f"{url}?fields={','.join(list(fields) + ['components'])}", hdr)["fields"]
    changed = {k: v for k, v in fields.items() if (cur.get(k) or "").strip() != v.strip()}

    # Componentes: solo se asignan los que ya existen en el proyecto (crearlos requiere admin).
    wanted = parse_components(text)
    cur_comp = sorted(c["name"] for c in cur.get("components") or [])
    missing = []
    if wanted:
        assign, missing = split_components(wanted, project_components(base, hdr, hid.split("-")[0]))
        if missing:
            print(f"! Componentes que NO existen en el proyecto (no se asignan; pídelos a un admin de Jira): {', '.join(missing)}")
        if assign and sorted(assign) != cur_comp:
            changed["components"] = [{"name": n} for n in assign]
            print(f"--- components: {', '.join(cur_comp) or '-'} → {', '.join(assign)}")
    if not changed:
        print(f"= {hid}: Jira ya tiene esta versión (sin cambios)")
        return
    for k, v in changed.items():
        if k == "components": continue
        print(f"--- {k}: Jira actual → versión final")
        print("\n".join(difflib.unified_diff((cur.get(k) or "").splitlines(), v.splitlines(), "jira", "final", lineterm="", n=1)))
    if not a.apply:
        print(f"\nSIMULACIÓN: no se escribió nada. Con confirmación humana: python3 tools/push_hu.py {hid} --apply")
        return

    bak = history.HIST / hid / f"jira-prev-{datetime.datetime.now():%Y%m%d-%H%M%S}.md"
    bak.parent.mkdir(parents=True, exist_ok=True)
    prev = lambda k: ", ".join(cur_comp) or "-" if k == "components" else (cur.get(k) or "")
    bak.write_text("\n\n".join(f"## {k}\n{prev(k)}" for k in changed) + "\n", encoding="utf-8")
    net.request_json("PUT", url, hdr, {"fields": changed})
    print(f"✔ {hid} actualizado en Jira ({', '.join(changed)}). Respaldo: {bak.relative_to(ROOT)}")
    print(f"  Verifica: python3 tools/fetch_hu.py {hid}  → debe decir '(sin cambios)'")


if __name__ == "__main__":
    main()
