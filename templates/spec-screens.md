# Pantallas y flujos (bosquejo) · HU-XXX

> Bosquejo de baja fidelidad para entender flujos y diseñar pruebas E2E. No es el diseño visual final (eso es de UX / Figma).
> Lo inferido lleva `[SUPUESTO]`.

## Flujo de pantallas
```mermaid
flowchart LR
  P1[Pantalla 1] -->|acción| P2[Pantalla 2]
  P1 -->|error| P1
```

## P1 · <nombre de pantalla>
**REQ:** REQ-1 · **Entrada desde:** - · **Sale a:** P2
```
+--------------------------------------+
|  Título                              |
|  Campo: [____________________]       |
|  [ Botón ]                           |
|  ! mensaje de error                  |
+--------------------------------------+
```
| Elemento | Tipo | Regla / validación | REQ |
|---|---|---|---|
| Campo | texto | obligatorio | REQ-1 |

**Mensajes:** "…" (REQ-n)

## Matriz pantalla × requisito
| Pantalla | REQ |
|---|---|
| P1 | REQ-1 |

## Figma (opcional)
Enlace al diseño de alta fidelidad si UX lo provee: _[pendiente]_
