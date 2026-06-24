# Client-Validation-MCP — Servidor MCP `qaLabMcp`

Servidor **MCP (Model Context Protocol)** local en Python que expone herramientas
(*tools*) de QA a un cliente de IA (GitHub Copilot Chat, Claude Code, etc.) a
través del protocolo MCP por **stdio**.

El objetivo del laboratorio es demostrar que un **cliente** (el agente de IA)
puede **descubrir** e **invocar** las tools expuestas por el **servidor**
(`server.py`) sin acoplarse a su implementación: el cliente solo ve el nombre, la
descripción y los parámetros de cada tool, y decide cuándo llamarlas.

## ¿Qué es MCP en una línea?

- **Servidor** = `server.py`. Solo expone funciones; no conversa ni razona.
- **Cliente** = el agente de IA. Ve las tools disponibles y las llama según lo
  que el usuario pide en lenguaje natural.
- **Transporte** = `stdio` (entrada/salida estándar). El cliente arranca el
  servidor como subproceso y se comunican por ese canal.

## Herramientas expuestas (7)

| Tool | Descripción |
|------|-------------|
| `validar_cliente(cip, telefono, email)` | Valida y normaliza datos de un cliente. |
| `generar_caso_prueba(endpoint, metodo, escenario)` | Genera un caso de prueba funcional. |
| `calcular_percentil_simple(valores, percentil)` | Calcula un percentil por interpolación lineal. |
| `clasificar_error_http(status_code)` | Clasifica un código HTTP (Éxito / Redirección / Error del cliente / Error del servidor). |
| `evaluar_sla(p95_ms, limite_ms)` | Indica si un p95 cumple el SLA y la diferencia en ms. |
| `validar_respuesta_api(status_code, tiempo_ms, limite_ms, tiene_token)` | Válida solo si es 2xx, el tiempo cumple y hay token. |
| `buscar_cliente(cip)` | Busca un cliente en `datos_prueba.json` por CIP. |

## Estructura

```
Client-Validation-MCP/
├── .vscode/mcp.json     # registro del servidor para VS Code / GitHub Copilot (stdio)
├── .mcp.json            # registro del servidor para un cliente MCP local
├── server.py            # servidor FastMCP "qaLabMcp" con las 7 tools
├── datos_prueba.json    # datos de ejemplo para buscar_cliente
├── cliente_demo.py      # cliente MCP de demostración (descubre e invoca por stdio)
├── EVIDENCIAS.md        # pruebas y retos verificados, con resultados
└── README.md
```

## Requisitos

- Python 3.10+ (probado en 3.14).
- SDK de MCP:
  ```bash
  python -m pip install "mcp[cli]"
  ```
- Para usarlo desde GitHub Copilot: VS Code con la extensión **GitHub Copilot Chat**.

## Cómo ejecutarlo

### Opción A — Demostración rápida sin IDE

Corre el cliente de demostración, que arranca `server.py`, descubre las tools y
las invoca:

```bash
python cliente_demo.py
```

### Opción B — Desde GitHub Copilot Chat (modo Agent)

1. Abre la carpeta del proyecto en VS Code.
2. `Ctrl+Shift+P` → **MCP: List Servers** → `qaLabMcp` → **Start Server**.
   - En el panel *Output* (`MCP: qaLabMcp`) debe aparecer `Discovered 7 tools`.
3. Abre Copilot Chat (`Ctrl+Alt+I`) en **modo Agent** y pide, por ejemplo:
   > Usa la tool validar_cliente con CIP 12345, telefono 6677-8899 y correo prueba@demo.com

> No ejecutes `python server.py` en una terminal aparte: el cliente (VS Code)
> administra el proceso por stdio.

## Verificación

```bash
python -m py_compile server.py     # comprueba que compila sin errores
python cliente_demo.py             # ejecuta las 7 tools por stdio
```

## Nota sobre el modelo del cliente

`calcular_percentil_simple` es la única tool con un parámetro tipo lista. Algunos
modelos serializan los arreglos de forma distinta; por eso la tool acepta los
valores como **lista** o como **texto** (`"[120,130,150]"`) para ser compatible
con distintos clientes MCP. Detalle documentado en `EVIDENCIAS.md`.
