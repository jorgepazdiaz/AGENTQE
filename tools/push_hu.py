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
Mientras un componente no exista, va como etiqueta provisional `comp-<nombre>` (línea `**Etiquetas:**`,
que también se sincroniza). Cuando el admin lo crea, --suggest-header lo pasa a Components y quita la etiqueta.
  python3 tools/push_hu.py <ID> --suggest-header "Autenticación, Servicio IA"   # propone ambas líneas

Compuerta: la versión del archivo debe ser exactamente la analizada y guardada por el hu-analyst
(`history.py save`) con veredicto READY y sin preguntas bloqueantes abiertas.
Antes de escribir guarda la descripción anterior de Jira en history/<ID>/jira-prev-<fecha>.md.
Solo Jira (no Azure DevOps).
"""
import argparse, difflib, datetime, os, re, sys, unicodedata, urllib.parse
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


LABELS = re.compile(r"\*\*Etiquetas:\*\*\s*(.+?)\s*(?:·|$)", re.M)
COMP_PREFIX = "comp-"


def parse_labels(text):
    """Etiquetas de la línea de metadatos '**Etiquetas:** a, b · ...' ('-' = ninguna)."""
    m = LABELS.search(text)
    if not m or m.group(1).strip() in ("", "-"):
        return []
    return [l.strip() for l in m.group(1).split(",") if l.strip()]


def component_label(name):
    """Etiqueta provisional para un componente que aún no existe en Jira: 'Servicio IA' → 'comp-servicio-ia'."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return COMP_PREFIX + re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def plan_header(wanted, existing, labels):
    """(componentes a asignar, etiquetas resultantes): los que existen van a Components;
    los que no, como etiqueta 'comp-…'. Quita la etiqueta provisional de los que ya existen."""
    assign, missing = split_components(wanted, existing)
    drop = {component_label(c) for c in assign}
    out = [l for l in labels if l not in drop]
    out += [component_label(c) for c in missing if component_label(c) not in out]
    return assign, sorted(out)  # mismo orden que devuelve Jira (mayúsculas primero): evita falsos cambios en fetch_hu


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
    ap.add_argument("--suggest-header", metavar="'A, B'", help="Propone las líneas Etiquetas/Componentes para esos componentes y sale")
    a = ap.parse_args()
    hid = a.id.upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]+-\d+", hid):
        sys.exit("Solo claves de Jira (PROJ-123).")
    if a.list_components:
        load_env()
        print("\n".join(project_components(net.jira_base(), net.jira_headers(), hid.split("-")[0])) or "(el proyecto no tiene componentes)")
        return
    if a.suggest_header is not None:
        f = ROOT / "backlog" / f"{hid}.md"
        labels = parse_labels(f.read_text(encoding="utf-8")) if f.exists() else []
        load_env()
        existing = project_components(net.jira_base(), net.jira_headers(), hid.split("-")[0])
        wanted = [c.strip() for c in a.suggest_header.split(",") if c.strip()]
        assign, new_labels = plan_header(wanted, existing, labels)
        print("Líneas a escribir en el encabezado de backlog/" + hid + ".md:")
        print(f"**Etiquetas:** {', '.join(new_labels) or '-'} · **Componentes:** {', '.join(assign) or '-'}")
        missing = [c for c in wanted if c not in assign and c.lower() not in {x.lower() for x in assign}]
        if missing:
            print(f"Provisionales como etiqueta (no existen en Jira): {', '.join(missing)}")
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
    cur = net.request_json("GET", f"{url}?fields={','.join(list(fields) + ['components', 'labels'])}", hdr)["fields"]
    changed = {k: v for k, v in fields.items() if (cur.get(k) or "").strip() != v.strip()}

    # Etiquetas: el encabezado manda (incluye las provisionales 'comp-…' de componentes que aún no existen).
    want_labels, cur_labels = parse_labels(text), list(cur.get("labels") or [])
    if sorted(want_labels) != sorted(cur_labels):
        changed["labels"] = want_labels
        print(f"--- labels: {', '.join(cur_labels) or '-'} → {', '.join(want_labels) or '-'}")

    # Componentes: solo se asignan los que ya existen en el proyecto (crearlos requiere admin).
    wanted = parse_components(text)
    cur_comp = sorted(c["name"] for c in cur.get("components") or [])
    missing = []
    if wanted:
        assign, missing = split_components(wanted, project_components(base, hdr, hid.split("-")[0]))
        if missing:
            print(f"! Componentes que NO existen en el proyecto (no se asignan; pídelos a un admin de Jira): {', '.join(missing)}\n"
                  f"  Mientras tanto déjalos como etiqueta: python3 tools/push_hu.py {hid} --suggest-header '<componentes>'")
        if assign and sorted(assign) != cur_comp:
            changed["components"] = [{"name": n} for n in assign]
            print(f"--- components: {', '.join(cur_comp) or '-'} → {', '.join(assign)}")
    if not changed:
        print(f"= {hid}: Jira ya tiene esta versión (sin cambios)")
        return
    for k, v in changed.items():
        if k in ("components", "labels"): continue
        print(f"--- {k}: Jira actual → versión final")
        print("\n".join(difflib.unified_diff((cur.get(k) or "").splitlines(), v.splitlines(), "jira", "final", lineterm="", n=1)))
    if not a.apply:
        print(f"\nSIMULACIÓN: no se escribió nada. Con confirmación humana: python3 tools/push_hu.py {hid} --apply")
        return

    bak = history.HIST / hid / f"jira-prev-{datetime.datetime.now():%Y%m%d-%H%M%S}.md"
    bak.parent.mkdir(parents=True, exist_ok=True)
    prev = lambda k: (", ".join(cur_comp) or "-") if k == "components" else \
        (", ".join(cur_labels) or "-") if k == "labels" else (cur.get(k) or "")
    bak.write_text("\n\n".join(f"## {k}\n{prev(k)}" for k in changed) + "\n", encoding="utf-8")
    net.request_json("PUT", url, hdr, {"fields": changed})
    print(f"✔ {hid} actualizado en Jira ({', '.join(changed)}). Respaldo: {bak.relative_to(ROOT)}")
    print(f"  Verifica: python3 tools/fetch_hu.py {hid}  → debe decir '(sin cambios)'")


if __name__ == "__main__":
    main()
