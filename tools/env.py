"""Carga mínima de .env (sin dependencias). Las variables ya definidas en el entorno tienen prioridad."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=None):
    f = Path(path) if path else ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        os.environ.setdefault(k.strip(), v)


def need(*names):
    miss = [n for n in names if not os.environ.get(n)]
    if miss:
        raise SystemExit(f"Faltan variables en .env: {', '.join(miss)} (ver .env.example)")
    return [os.environ[n] for n in names]
