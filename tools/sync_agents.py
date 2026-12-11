#!/usr/bin/env python3
"""Sincroniza los agentes de `agents/` y el contexto de `context/` hacia los clientes de IA.

  python3 tools/sync_agents.py              # todos los destinos
  python3 tools/sync_agents.py --target copilot|claude

Destinos (GENERADOS, no editar a mano):
  copilot -> .github/agents/*.agent.md, .github/instructions/*.instructions.md,
             .github/prompts/*.prompt.md, .github/copilot-instructions.md
  claude  -> .claude/agents/*.md, .claude/skills/*/SKILL.md, CLAUDE.md

Fuente: skills/*/SKILL.md (Copilot las usa vía prompts), agents/*.md (frontmatter: name, description, tools) y context/*.md (frontmatter: load: always|manual).
"""
import argparse, re, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->"
# Herramientas (nombres de la fuente) -> Copilot. Ajustar si tu versión de Copilot usa otros nombres.
COPILOT_TOOLS = {"Edit": "editFiles", "Read": "codebase", "Grep": "search", "Glob": "search", "Write": "editFiles", "Bash": "runCommands"}

PROMPTS = {  # nombre -> (agente | None, descripción, instrucción)
    "analizar-hu": ("hu-analyst", "Analiza una HU (historial primero), ambigüedades, CA propuestos y preguntas al PO",
                    "Analiza la HU ${input:hu:backlog/HU-001.md}. Empieza con `python3 tools/history.py lookup`."),
    "traer-hu": (None, "Trae una HU de Jira/Azure DevOps y la analiza",
                 "Ejecuta `python3 tools/fetch_hu.py ${input:ref:PROJ-123}` y luego analiza la HU resultante con el rol de hu-analyst."),
    "generar-spec": ("spec-writer", "Genera la spec de una HU que pasó la compuerta",
                     "Genera la especificación de ${input:id:HU-001}; verifica `history.py gate` primero."),
    "revisar-spec": ("spec-reviewer", "Revisa la spec de una HU", "Revisa la especificación de ${input:id:HU-001}."),
    "estrategia-qa": ("qa-strategist", "Define la estrategia y plan de pruebas (spec aprobada)",
                      "Define la estrategia y plan de pruebas de ${input:id:HU-001}."),
    "revisar-qa": ("qa-reviewer", "Revisa el plan de QA o los casos de prueba",
                   "Revisa la etapa ${input:etapa:qa-plan o test-cases} de ${input:id:HU-001}."),
    "disenar-casos": ("test-case-designer", "Diseña casos y data (catálogo primero; EP, BVA, estados, pairwise)",
                      "Diseña los casos de prueba y la data de ${input:id:HU-001}."),
    "refinar-casos": ("test-case-refiner", "Revisa contigo los casos: diferencias, dónde corregir, aplica y pide aprobación",
                      "Revisemos los casos de ${input:id:HU-001}. Pregúntame qué casos tienen diferencias y dónde modificar."),
    "automatizacion": ("automation-strategist", "Propone qué casos son manuales y cuáles automatizados",
                       "Propón qué casos aprobados de ${input:id:HU-001} se ejecutan manualmente y cuáles se automatizan."),
    "automatizar-web": ("qa-automation", "Automatiza casos web (UI/E2E) en el framework Playwright",
                        "Automatiza los casos web aceptados de ${input:id:HU-001} siguiendo `skills/automation-web/SKILL.md`."),
    "automatizar-api": ("qa-automation", "Automatiza casos de API en el framework Playwright",
                        "Automatiza los casos de API aceptados de ${input:id:HU-001} siguiendo `skills/automation-api/SKILL.md`."),
    "autocorregir-scripts": ("qa-healer", "Ejecuta y autocorrige scripts Playwright rotos por cambios en la app",
                             "Ejecuta los scripts de ${input:id:HU-001} y corrige los que fallen por cambios en la aplicación."),
    "integrar-automatizacion": ("automation-integrator", "Revisa el PR e integra la automatización en una rama de integración (nunca main)",
                                "Revisa el PR de la automatización de ${input:id:HU-001} e intégrala en la rama de integración siguiendo `context/automation.md`. No toques `main`: el pase a PROD es aprobación humana. Simulación primero."),
    "publicar-testplan": ("testplan-publisher", "Publica en Jira el Plan de Pruebas con subtareas de estrategia y casos",
                          "Publica en Jira el Plan de Pruebas de ${input:id:HU-001} con `tools/testplan.py` (simulación primero). "
                          "Estrategia a Listo con qa-plan aprobado; casos En curso→Listo con test-cases aprobado; inactivos los `active:false`."),
    "publicar-xray": ("xray-publisher", "(EN PAUSA) Publica en Xray los casos aprobados (Manual o Gherkin)",
                      "Publica en Xray los casos aprobados de ${input:id:HU-001}. Pregúntame el formato. (Nota: xray-publisher está en pausa; usa testplan-publisher.)"),
    "flujo-completo": (None, "Flujo completo: análisis → spec → revisión → plan QA",
                       "Ejecuta el flujo de context/workflow.md para ${input:id:HU-001} respetando compuertas; "
                       "ante preguntas bloqueantes, detente y entrégalas."),
}


def split_fm(text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    return dict(l.split(": ", 1) for l in m.group(1).splitlines() if ": " in l), m.group(2)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("✔", path.relative_to(ROOT))


def agents():
    for f in sorted((ROOT / "agents").glob("*.md")):
        fm, body = split_fm(f.read_text(encoding="utf-8"))
        yield fm, body


def always_context():
    for f in sorted((ROOT / "context").glob("*.md")):
        fm, body = split_fm(f.read_text(encoding="utf-8"))
        if fm.get("load") == "always":
            yield f, body


GUIDE = """Proyecto de análisis de HU para QA. Responde siempre en español.

- Flujo: HU → `hu-analyst` → `spec-writer` → `spec-reviewer` → `qa-strategist` → `qa-reviewer` → `test-case-designer` → `qa-reviewer` → `test-case-refiner` → `automation-strategist` → `qa-automation` (→ `qa-healer` si fallan) → `automation-integrator` → `testplan-publisher`, con aprobación humana entre etapas (`history.py approve`). `automation-integrator` integra en una rama de integración, nunca en `main`: el pase a PROD es aprobación humana. `testplan-publisher` publica en Jira un **Plan de Pruebas** con subtareas de estrategia y casos (estados En curso/Listo/Inactivo, campo Resultado); `xray-publisher` queda en pausa. Detalle en `context/workflow.md`.
- Nunca apruebes en nombre del humano ni uses `--apply` al publicar sin su confirmación.
- Traer HU de Jira/Azure DevOps: `python3 tools/fetch_hu.py <ID>` (credenciales en `.env`; **nunca** leas, imprimas ni pegues `.env`).
- **Antes de analizar** una HU: `python3 tools/history.py lookup backlog/<ID>.md` y sigue `context/token-policy.md`.
- Criterios y estándares al analizar/especificar: `context/hu-quality-criteria.md`, `context/qa-standards.md`.
- Fuente de verdad: `agents/` y `context/`. Tras editarlos: `python3 tools/sync_agents.py`.
"""


def copilot():
    gh = ROOT / ".github"
    for fm, body in agents():
        tools = sorted({COPILOT_TOOLS[t.strip()] for t in fm.get("tools", "").split(",") if t.strip() in COPILOT_TOOLS})
        d = fm["description"].replace("'", "''")
        write(gh / "agents" / f"{fm['name']}.agent.md",
              f"---\nname: {fm['name']}\ndescription: '{d}'\ntools: [{', '.join(repr(t) for t in tools)}]\n---\n{MARK}\n{body}")
    for f, body in always_context():
        write(gh / "instructions" / f"{f.stem}.instructions.md", f"---\napplyTo: \"**\"\n---\n{MARK}\n{body}")
    for name, (agent, desc, prompt) in PROMPTS.items():
        role = f"Actúa con el rol definido en `.github/agents/{agent}.agent.md`.\n\n" if agent else ""
        write(gh / "prompts" / f"{name}.prompt.md", f"---\nmode: agent\ndescription: '{desc}'\n---\n{MARK}\n{role}{prompt}\n")
    cmds = ", ".join(f"`/{n}`" for n in PROMPTS)
    write(gh / "copilot-instructions.md", f"{MARK}\n# Instrucciones del repositorio (AIQE)\n\n{GUIDE}- Prompts: {cmds}.\n")


def skills():
    for f in sorted((ROOT / "skills").glob("*/SKILL.md")):
        yield f.parent.name, f.read_text(encoding="utf-8")


def claude():
    for name, text in skills():
        fm, body = split_fm(text)
        head = "\n".join(f"{k}: {v}" for k, v in fm.items())
        write(ROOT / ".claude" / "skills" / name / "SKILL.md", f"---\n{head}\n---\n{MARK}\n{body}")
    for fm, body in agents():
        head = "\n".join(f"{k}: {v}" for k, v in fm.items())
        write(ROOT / ".claude" / "agents" / f"{fm['name']}.md", f"---\n{head}\n---\n{MARK}\n{body}")
    write(ROOT / "CLAUDE.md", f"{MARK}\n# AIQE\n\n{GUIDE}- Agentes en `.claude/agents/`.\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", choices=["copilot", "claude"])
    t = ap.parse_args().target
    if t in (None, "copilot"): copilot()
    if t in (None, "claude"): claude()
