# Evidencias (capturas)

Capturas de pantalla de cada tool ejecutada desde GitHub Copilot Chat (modo
Agent) contra el servidor MCP `qaLabMcp`. Cada una muestra el prompt, la línea
`Ran <tool> — qaLabMcp (MCP Server)` y el resultado. El panel *Output*
(`MCP: qaLabMcp`) registra cada `CallToolRequest`.

| # | Archivo | Prueba | Resultado |
|---|---------|--------|-----------|
| 01 | `01_servidor_discovered_7_tools.jpg` | Arranque del servidor | `Discovered 7 tools` |
| 02 | `02_validar_cliente.jpg` | A) validar_cliente | `cliente_valido: true` |
| 03 | `03_generar_caso_prueba.jpg` | B) generar_caso_prueba | `TC-POST-API-LOGIN` |
| 04 | `04_calcular_percentil_simple.jpg` | C) calcular_percentil_simple | `430.0` |
| 05 | `05_reto1_clasificar_error_http.jpg` | Reto 1) clasificar_error_http | `Error del servidor` |
| 06 | `06_reto2_evaluar_sla.jpg` | Reto 2) evaluar_sla | `cumple, 20 ms` |
| 07 | `07_reto3_validar_respuesta_api.jpg` | Reto 3) validar_respuesta_api | `válido` |
| 08 | `08_reto4_buscar_cliente.jpg` | Reto 4) buscar_cliente | `Ana Torres` |

> Cliente usado: GitHub Copilot Chat (modo Agent) en VS Code, modelo Claude
> Haiku 4.5. Detalle de cada prueba en [../EVIDENCIAS.md](../EVIDENCIAS.md).
