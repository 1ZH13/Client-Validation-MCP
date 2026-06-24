"""Cliente MCP de demostracion.

Se conecta a server.py por stdio, descubre las tools y las invoca.
Demuestra el objetivo del lab: un cliente MCP descubre e invoca las tools
expuestas por el servidor a traves del protocolo MCP (transporte stdio).

Uso:  python cliente_demo.py
"""

import asyncio
import json

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    # Arrancamos server.py como subproceso y hablamos MCP por stdio.
    params = StdioServerParameters(command="python", args=["server.py"])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1) DESCUBRIR las tools que expone el servidor.
            tools = await session.list_tools()
            print("=== TOOLS DESCUBIERTAS EN 'qaLabMcp' ===")
            for t in tools.tools:
                print(f"  - {t.name}")
            print()

            # 2) INVOCAR cada prueba del lab.
            pruebas = [
                ("A) validar_cliente", "validar_cliente",
                 {"cip": "12345", "telefono": "6677-8899", "email": "prueba@demo.com"}),
                ("B) generar_caso_prueba", "generar_caso_prueba",
                 {"endpoint": "/api/login", "metodo": "POST",
                  "escenario": "credenciales invalidas"}),
                ("C) calcular_percentil_simple", "calcular_percentil_simple",
                 {"valores": "[120,130,150,300,90,100,500,220]", "percentil": 95}),
                ("Reto 1) clasificar_error_http", "clasificar_error_http",
                 {"status_code": 500}),
                ("Reto 2) evaluar_sla", "evaluar_sla",
                 {"p95_ms": 480, "limite_ms": 500}),
                ("Reto 3) validar_respuesta_api", "validar_respuesta_api",
                 {"status_code": 200, "tiempo_ms": 350, "limite_ms": 500,
                  "tiene_token": True}),
                ("Reto 4) buscar_cliente", "buscar_cliente",
                 {"cip": "12345"}),
            ]

            for titulo, nombre, args in pruebas:
                print(f"=== {titulo} ===")
                print(f"  prompt -> {nombre}({json.dumps(args, ensure_ascii=False)})")
                resultado = await session.call_tool(nombre, args)
                for bloque in resultado.content:
                    if bloque.type == "text":
                        print("  resultado ->", bloque.text)
                print()


if __name__ == "__main__":
    asyncio.run(main())
