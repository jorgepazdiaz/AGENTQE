"""Cliente HTTP/JSON mínimo y autenticación de Jira compartidos por las herramientas."""
import base64, json, os, urllib.error, urllib.parse, urllib.request
from env import need


def request_json(method, url, headers=None, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    h = {"Accept": "application/json", **(headers or {})}
    if data is not None:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        hint = {401: "credenciales inválidas o expiradas", 403: "sin permisos", 404: "no existe o sin acceso"}.get(e.code, "")
        u = urllib.parse.urlsplit(url)
        detail = ""
        try:  # el cuerpo de error de Jira/Xray no contiene credenciales; se recorta
            detail = " | " + e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        raise SystemExit(f"HTTP {e.code} {method} {u.netloc}{u.path} {hint}{detail}")
    except urllib.error.URLError as e:
        raise SystemExit(f"No se pudo conectar: {e.reason}")


def jira_base():
    return need("JIRA_BASE_URL")[0].rstrip("/")


def jira_headers():
    if os.environ.get("JIRA_AUTH", "basic") == "bearer":
        return {"Authorization": "Bearer " + need("JIRA_API_TOKEN")[0]}
    email, tok = need("JIRA_EMAIL", "JIRA_API_TOKEN")
    return {"Authorization": "Basic " + base64.b64encode(f"{email}:{tok}".encode()).decode()}
