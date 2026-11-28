#!/usr/bin/env python3
"""Trae una HU desde Jira o Azure DevOps y la guarda en backlog/<ID>.md.

  python3 tools/fetch_hu.py PROJ-123            # Jira (por patrón de clave)
  python3 tools/fetch_hu.py 4567                # Azure DevOps (id numérico) -> backlog/ADO-4567.md
  python3 tools/fetch_hu.py PROJ-1 PROJ-2 --source jira --comments

Credenciales en .env (ver .env.example). El token nunca se imprime.
El archivo generado es determinista (sin fechas) para que el hash del historial
solo cambie cuando cambia la HU de verdad.
"""
import argparse, base64, html, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env import ROOT, load_env, need  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

JIRA_KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_]+-\d+$")


# ---------- utilidades ----------
class _Html2Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.o = []
    def handle_starttag(self, t, a):
        if t == "li": self.o.append("\n- ")
        elif t in ("br", "p", "div", "tr", "h1", "h2", "h3", "h4"): self.o.append("\n")
    def handle_data(self, d): self.o.append(d)
    def text(self):
        s = html.unescape("".join(self.o)).replace("\xa0", " ")
        s = re.sub(r"[ \t]+", " ", s)
        return re.sub(r"\n{3,}", "\n\n", s).strip()


def html_to_text(s):
    if not s: return ""
    p = _Html2Text(); p.feed(s); return p.text()


def http_json(url, headers):
    req = urllib.request.Request(url, headers={**headers, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        hint = {401: "credenciales inválidas o expiradas", 403: "sin permisos", 404: "no existe o sin acceso"}.get(e.code, "")
        raise SystemExit(f"HTTP {e.code} en {urllib.parse.urlsplit(url).netloc}{urllib.parse.urlsplit(url).path} {hint}")
    except urllib.error.URLError as e:
        raise SystemExit(f"No se pudo conectar: {e.reason}")


def block(title, body):
    return f"\n## {title}\n{body.strip()}\n" if body and body.strip() else ""


# ---------- Jira ----------
def jira_fetch(key, comments):
    base, = need("JIRA_BASE_URL")
    base = base.rstrip("/")
    if os.environ.get("JIRA_AUTH", "basic") == "bearer":
        auth = "Bearer " + need("JIRA_API_TOKEN")[0]
    else:
        email, tok = need("JIRA_EMAIL", "JIRA_API_TOKEN")
        auth = "Basic " + base64.b64encode(f"{email}:{tok}".encode()).decode()
    fields = ["summary", "description", "issuetype", "status", "priority", "labels", "components", "issuelinks"]
    ac = os.environ.get("JIRA_AC_FIELD")
    if ac: fields.append(ac)
    if comments: fields.append("comment")
    url = f"{base}/rest/api/2/issue/{urllib.parse.quote(key)}?fields={','.join(fields)}"
    return http_json(url, {"Authorization": auth}), base


def jira_render(issue, base, ac_field=None, comments=False):
    f = issue["fields"]
    links = []
    for l in f.get("issuelinks") or []:
        o = l.get("outwardIssue") or l.get("inwardIssue")
        if o: links.append(f"- {(l['type'].get('outward') if 'outwardIssue' in l else l['type'].get('inward'))}: {o['key']} · {o['fields']['summary']}")
    meta = [f"**Fuente:** Jira · {base}/browse/{issue['key']}",
            f"**Tipo:** {(f.get('issuetype') or {}).get('name', '')} · **Estado:** {(f.get('status') or {}).get('name', '')} · "
            f"**Prioridad:** {(f.get('priority') or {}).get('name', '')}",
            f"**Etiquetas:** {', '.join(f.get('labels') or []) or '-'} · "
            f"**Componentes:** {', '.join(c['name'] for c in f.get('components') or []) or '-'}"]
    out = f"# {issue['key']} · {f.get('summary', '')}\n\n" + "\n".join(meta) + "\n"
    out += block("Descripción", f.get("description") or "")
    if ac_field and isinstance(f.get(ac_field), str):
        out += block("Criterios de aceptación", f[ac_field])
    out += block("Enlaces", "\n".join(links))
    if comments:
        cs = (f.get("comment") or {}).get("comments", [])
        out += block("Comentarios", "\n\n".join(f"**{c['author']['displayName']}:** {c['body']}" for c in cs))
    return out


# ---------- Azure DevOps ----------
def ado_fetch(wid, comments):
    org, proj, pat = need("ADO_ORG_URL", "ADO_PROJECT", "ADO_PAT")
    auth = "Basic " + base64.b64encode(f":{pat}".encode()).decode()
    org = org.rstrip("/")
    url = f"{org}/{urllib.parse.quote(proj)}/_apis/wit/workitems/{wid}?$expand=relations&api-version=7.1"
    wi = http_json(url, {"Authorization": auth})
    if comments:
        c = http_json(f"{org}/{urllib.parse.quote(proj)}/_apis/wit/workItems/{wid}/comments?api-version=7.1-preview.4",
                      {"Authorization": auth})
        wi["_comments"] = c.get("comments", [])
    return wi, org, proj


def ado_render(wi, org, proj, comments=False):
    f, wid = wi["fields"], wi["id"]
    meta = [f"**Fuente:** Azure DevOps · {org}/{urllib.parse.quote(proj)}/_workitems/edit/{wid}",
            f"**Tipo:** {f.get('System.WorkItemType', '')} · **Estado:** {f.get('System.State', '')} · "
            f"**Prioridad:** {f.get('Microsoft.VSTS.Common.Priority', '-')}",
            f"**Etiquetas:** {f.get('System.Tags', '-')} · **Área:** {f.get('System.AreaPath', '-')}"]
    out = f"# ADO-{wid} · {f.get('System.Title', '')}\n\n" + "\n".join(meta) + "\n"
    out += block("Descripción", html_to_text(f.get("System.Description")))
    out += block("Criterios de aceptación", html_to_text(f.get("Microsoft.VSTS.Common.AcceptanceCriteria")))
    rel = [f"- {r.get('attributes', {}).get('name', r['rel'])}: {r['url'].rsplit('/', 1)[-1]}"
           for r in wi.get("relations") or [] if r["rel"].startswith("System.LinkTypes")]
    out += block("Enlaces", "\n".join(rel))
    if comments:
        out += block("Comentarios", "\n\n".join(
            f"**{c['createdBy']['displayName']}:** {html_to_text(c['text'])}" for c in wi.get("_comments", [])))
    return out


# ---------- main ----------
def pick_source(ref, forced):
    if forced: return forced
    if re.fullmatch(r"(?i)(ado-)?\d+", ref): return "ado"
    if JIRA_KEY.match(ref): return "jira"
    return os.environ.get("AIQE_SOURCE", "jira")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("refs", nargs="+", help="Clave Jira (PROJ-123) o id de work item de Azure DevOps")
    ap.add_argument("--source", choices=["jira", "ado"])
    ap.add_argument("--comments", action="store_true", help="Incluir comentarios (pueden contener respuestas del PO)")
    ap.add_argument("--out", default=str(ROOT / "backlog"))
    a = ap.parse_args()
    load_env()
    for ref in a.refs:
        src = pick_source(ref, a.source)
        if src == "jira":
            issue, base = jira_fetch(ref.upper(), a.comments)
            hid, text = issue["key"], jira_render(issue, base, os.environ.get("JIRA_AC_FIELD"), a.comments)
        else:
            wid = re.sub(r"(?i)^ado-", "", ref)
            wi, org, proj = ado_fetch(wid, a.comments)
            hid, text = f"ADO-{wi['id']}", ado_render(wi, org, proj, a.comments)
        dest = Path(a.out) / f"{hid}.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and dest.read_text(encoding="utf-8") == text + "\n":
            print(f"= {dest.relative_to(ROOT)} (sin cambios)"); continue
        dest.write_text(text + "\n", encoding="utf-8")
        print(f"✔ {dest.relative_to(ROOT)}  → siguiente: python3 tools/history.py lookup {dest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
