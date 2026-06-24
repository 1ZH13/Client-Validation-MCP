# Evidencias - Laboratorio MCP "qaLabMcp"

Servidor MCP local en Python que expone tools de QA a un cliente MCP a traves
del protocolo MCP por **stdio**. Objetivo: demostrar que un cliente (Claude Code /
GitHub Copilot) descubre e invoca las tools expuestas por `server.py`.

## Entorno

- Python 3.14.3 (Windows)
- SDK: `mcp[cli]` (mcp 1.28.0) — instalado con `python -m pip install "mcp[cli]"`
- Servidor FastMCP: `qaLabMcp`
- Compilacion sin errores: `python -m py_compile server.py`
- Cliente MCP usado para las pruebas: GitHub Copilot Chat (modo Agent) en VS Code,
  con el modelo **Claude Haiku 4.5**.

## Nota / leccion aprendida (modelo del cliente)

Las 7 tools se ejecutaron correctamente desde Copilot. Solo
`calcular_percentil_simple` (la unica con parametro tipo lista) revelo un detalle:
el modelo **Gemini 3.1 Pro** aplanaba el arreglo en claves `valores[0]`,
`valores[1]`... y la validacion fallaba. Al cambiar a un modelo **Claude
(Haiku 4.5)** la tool se invoco correctamente. Ademas la tool se hizo tolerante
para aceptar la lista como arreglo **o** como texto (`'[120,130,...]'`).
Conclusion: la fiabilidad de invocar tools MCP depende tambien del modelo cliente.

## Estructura del proyecto

```
Client-Validation-MCP/
├── .vscode/mcp.json        # registro para VS Code / GitHub Copilot (stdio)
├── .mcp.json               # registro para Claude Code (cliente MCP)
├── server.py               # 3 tools base + 4 retos (7 tools en total)
├── datos_prueba.json       # datos para el Reto 4 (buscar_cliente)
├── cliente_demo.py         # cliente MCP de demostracion (descubre e invoca tools)
└── EVIDENCIAS.md           # este archivo
```

## Tools descubiertas en `qaLabMcp`

```
- validar_cliente
- generar_caso_prueba
- calcular_percentil_simple
- clasificar_error_http        (Reto 1)
- evaluar_sla                  (Reto 2)
- validar_respuesta_api        (Reto 3)
- buscar_cliente               (Reto 4)
```

---

## Parte 3 - Pruebas base

### A) validar_cliente

**Prompt (Copilot):** Usa la tool validar_cliente con CIP 12345, telefono
6677-8899 y correo prueba@demo.com.

**Resultado:**
```json
{
  "cip": { "valor": "12345", "valido": true },
  "telefono": { "valor": "66778899", "valido": true },
  "email": { "valor": "prueba@demo.com", "valido": true },
  "cliente_valido": true
}
```

### B) generar_caso_prueba

**Prompt (Copilot):** Usa la tool generar_caso_prueba para POST /api/login con
el escenario credenciales invalidas.

**Resultado:**
```json
{
  "id": "TC-POST-API-LOGIN",
  "titulo": "Verificar POST /api/login - credenciales invalidas",
  "endpoint": "/api/login",
  "metodo": "POST",
  "escenario": "credenciales invalidas",
  "precondiciones": [
    "El servicio de la API esta disponible.",
    "El entorno de pruebas esta configurado."
  ],
  "pasos": [
    "Preparar la peticion POST hacia /api/login.",
    "Enviar los datos correspondientes al escenario: credenciales invalidas.",
    "Capturar el codigo de estado y el cuerpo de la respuesta."
  ],
  "resultado_esperado": "La API responde de forma coherente con el escenario 'credenciales invalidas'."
}
```

### C) calcular_percentil_simple

**Prompt (Copilot):** Usa la tool calcular_percentil_simple para el percentil 95
de [120,130,150,300,90,100,500,220].

**Resultado:**
```json
{
  "percentil": 95.0,
  "valores_ordenados": [90, 100, 120, 130, 150, 220, 300, 500],
  "cantidad": 8,
  "resultado": 430.0
}
```

> Nota: 430.0 es correcto. Con interpolacion lineal sobre los 8 valores ordenados,
> el percentil 95 cae entre 300 y 500.

---

## Parte 4 - Retos

### Reto 1 (Basico) - clasificar_error_http

**Prompt (Copilot):** Usa la tool clasificar_error_http con status_code 500.

**Resultado:**
```json
{ "status_code": 500, "categoria": "Error del servidor" }
```

### Reto 2 (Intermedio) - evaluar_sla

**Prompt (Copilot):** Usa la tool evaluar_sla con p95_ms 480 y limite_ms 500.

**Resultado:**
```json
{
  "p95_ms": 480.0,
  "limite_ms": 500.0,
  "cumple": true,
  "diferencia_ms": 20.0,
  "mensaje": "Cumple con 20.0 ms de margen."
}
```

### Reto 3 (Intermedio) - validar_respuesta_api

**Prompt (Copilot):** Usa la tool validar_respuesta_api con status_code 200,
tiempo_ms 350, limite_ms 500 y tiene_token true.

**Resultado:**
```json
{
  "valido": true,
  "detalle": { "status_ok": true, "tiempo_ok": true, "token_ok": true },
  "status_code": 200,
  "tiempo_ms": 350.0,
  "limite_ms": 500.0,
  "tiene_token": true
}
```

### Reto 4 (Avanzado) - buscar_cliente

**Prompt (Copilot):** Usa la tool buscar_cliente con CIP 12345.

**Resultado:**
```json
{
  "encontrado": true,
  "cliente": {
    "cip": "12345",
    "nombre": "Ana Torres",
    "telefono": "66778899",
    "email": "ana.torres@demo.com"
  }
}
```

**Prompt (caso no encontrado):** Usa la tool buscar_cliente con CIP 99999.

**Resultado:**
```json
{ "encontrado": false, "mensaje": "Cliente con CIP 99999 no encontrado." }
```

---

## Capturas

> Capturas tomadas en GitHub Copilot (modo Agent), cada una mostrando el prompt,
> `Ran <tool> - qaLabMcp (MCP Server)` y el resultado devuelto. El panel Output
> "MCP: qaLabMcp" registra cada `CallToolRequest`.

Las imagenes estan en la carpeta [evidencias/](evidencias/) (ver su README).

- [x] Servidor en VS Code: `Discovered 7 tools` — `evidencias/01_servidor_discovered_7_tools.jpg`
- [x] A) validar_cliente -> cliente_valido: true — `evidencias/02_validar_cliente.jpg`
- [x] B) generar_caso_prueba -> TC-POST-API-LOGIN — `evidencias/03_generar_caso_prueba.jpg`
- [x] C) calcular_percentil_simple -> 430.0 — `evidencias/04_calcular_percentil_simple.jpg`
- [x] Reto 1) clasificar_error_http -> Error del servidor — `evidencias/05_reto1_clasificar_error_http.jpg`
- [x] Reto 2) evaluar_sla -> cumple, 20 ms — `evidencias/06_reto2_evaluar_sla.jpg`
- [x] Reto 3) validar_respuesta_api -> valido — `evidencias/07_reto3_validar_respuesta_api.jpg`
- [x] Reto 4) buscar_cliente -> Ana Torres — `evidencias/08_reto4_buscar_cliente.jpg`
