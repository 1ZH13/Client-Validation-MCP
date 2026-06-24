"""Servidor MCP 'qaLabMcp' - Laboratorio de QA.

Expone herramientas (tools) de QA a un cliente MCP (Claude Code, GitHub Copilot,
etc.) a traves del protocolo MCP por stdio.
"""

import json
import os
import re

from mcp.server.fastmcp import FastMCP

# El servidor se llama "qaLabMcp" (asi lo vera el cliente).
mcp = FastMCP("qaLabMcp")


@mcp.tool()
def validar_cliente(cip: str, telefono: str, email: str) -> dict:
    """Valida y normaliza los datos de un cliente (CIP, telefono y email).

    - CIP: debe contener solo digitos.
    - Telefono: se quitan guiones/espacios; valido si quedan 8 digitos.
    - Email: debe cumplir el patron usuario@dominio.extension.
    """
    cip_normalizado = str(cip).strip()
    cip_valido = cip_normalizado.isdigit()

    telefono_normalizado = re.sub(r"[\s\-()]", "", str(telefono))
    telefono_valido = telefono_normalizado.isdigit() and len(telefono_normalizado) == 8

    email_normalizado = str(email).strip().lower()
    email_valido = bool(
        re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email_normalizado)
    )

    return {
        "cip": {"valor": cip_normalizado, "valido": cip_valido},
        "telefono": {"valor": telefono_normalizado, "valido": telefono_valido},
        "email": {"valor": email_normalizado, "valido": email_valido},
        "cliente_valido": cip_valido and telefono_valido and email_valido,
    }


@mcp.tool()
def generar_caso_prueba(endpoint: str, metodo: str, escenario: str) -> dict:
    """Genera un caso de prueba funcional para un endpoint de API.

    Devuelve un caso estructurado con id, titulo, precondiciones, pasos,
    datos de entrada y resultado esperado.
    """
    metodo = metodo.upper().strip()
    caso_id = f"TC-{metodo}-{re.sub(r'[^A-Za-z0-9]+', '-', endpoint).strip('-').upper()}"

    return {
        "id": caso_id,
        "titulo": f"Verificar {metodo} {endpoint} - {escenario}",
        "endpoint": endpoint,
        "metodo": metodo,
        "escenario": escenario,
        "precondiciones": [
            "El servicio de la API esta disponible.",
            "El entorno de pruebas esta configurado.",
        ],
        "pasos": [
            f"Preparar la peticion {metodo} hacia {endpoint}.",
            f"Enviar los datos correspondientes al escenario: {escenario}.",
            "Capturar el codigo de estado y el cuerpo de la respuesta.",
        ],
        "datos_entrada": {"endpoint": endpoint, "metodo": metodo, "escenario": escenario},
        "resultado_esperado": (
            f"La API responde de forma coherente con el escenario '{escenario}'."
        ),
    }


def _parsear_valores(valores) -> list[float]:
    """Convierte 'valores' a una lista de floats.

    Acepta una lista real o un texto como '[120,130]' o '120, 130' para ser
    compatible con clientes MCP que pasan los arreglos como cadena (p. ej. algunos
    modelos en Copilot).
    """
    if isinstance(valores, str):
        texto = valores.strip().strip("[]")
        if not texto:
            return []
        return [float(parte) for parte in texto.split(",") if parte.strip()]
    return [float(v) for v in valores]


@mcp.tool()
def calcular_percentil_simple(valores: list[float] | str, percentil: float) -> dict:
    """Calcula un percentil simple de una lista de valores numericos.

    'valores' acepta una lista de numeros o un texto como '[120,130,150]', para
    ser compatible con distintos clientes MCP. 'percentil' va de 0 a 100.
    Usa interpolacion lineal entre los valores ordenados.
    """
    valores = _parsear_valores(valores)

    if not valores:
        return {"error": "La lista de valores esta vacia."}
    if not 0 <= percentil <= 100:
        return {"error": "El percentil debe estar entre 0 y 100."}

    ordenados = sorted(float(v) for v in valores)
    n = len(ordenados)

    if n == 1:
        resultado = ordenados[0]
    else:
        # Posicion segun el metodo de interpolacion lineal (rank = p/100 * (n-1)).
        rank = (percentil / 100) * (n - 1)
        inferior = int(rank)
        fraccion = rank - inferior
        if inferior + 1 < n:
            resultado = ordenados[inferior] + fraccion * (
                ordenados[inferior + 1] - ordenados[inferior]
            )
        else:
            resultado = ordenados[inferior]

    return {
        "percentil": percentil,
        "valores_ordenados": ordenados,
        "cantidad": n,
        "resultado": round(resultado, 2),
    }


# ---------------------------------------------------------------------------
# Retos practicos
# ---------------------------------------------------------------------------


@mcp.tool()
def clasificar_error_http(status_code: int) -> dict:
    """Reto 1 - Clasifica un codigo de estado HTTP en su categoria.

    2xx -> Exito, 3xx -> Redireccion, 4xx -> Error del cliente,
    5xx -> Error del servidor.
    """
    if 200 <= status_code < 300:
        categoria = "Exito"
    elif 300 <= status_code < 400:
        categoria = "Redireccion"
    elif 400 <= status_code < 500:
        categoria = "Error del cliente"
    elif 500 <= status_code < 600:
        categoria = "Error del servidor"
    else:
        categoria = "Codigo fuera de rango"

    return {"status_code": status_code, "categoria": categoria}


@mcp.tool()
def evaluar_sla(p95_ms: float, limite_ms: float) -> dict:
    """Reto 2 - Evalua si un p95 cumple el SLA y la diferencia en ms.

    Cumple cuando p95_ms <= limite_ms. La diferencia es limite - p95
    (positiva = margen a favor; negativa = exceso).
    """
    cumple = p95_ms <= limite_ms
    diferencia_ms = round(limite_ms - p95_ms, 2)

    return {
        "p95_ms": p95_ms,
        "limite_ms": limite_ms,
        "cumple": cumple,
        "diferencia_ms": diferencia_ms,
        "mensaje": (
            f"Cumple con {diferencia_ms} ms de margen."
            if cumple
            else f"No cumple por {abs(diferencia_ms)} ms."
        ),
    }


@mcp.tool()
def validar_respuesta_api(
    status_code: int, tiempo_ms: float, limite_ms: float, tiene_token: bool
) -> dict:
    """Reto 3 - Valida una respuesta de API.

    Es valida solo si el status es 2xx, el tiempo cumple el limite y
    existe token.
    """
    status_ok = 200 <= status_code < 300
    tiempo_ok = tiempo_ms <= limite_ms
    token_ok = bool(tiene_token)
    valido = status_ok and tiempo_ok and token_ok

    return {
        "valido": valido,
        "detalle": {
            "status_ok": status_ok,
            "tiempo_ok": tiempo_ok,
            "token_ok": token_ok,
        },
        "status_code": status_code,
        "tiempo_ms": tiempo_ms,
        "limite_ms": limite_ms,
        "tiene_token": token_ok,
    }


@mcp.tool()
def buscar_cliente(cip: str) -> dict:
    """Reto 4 - Busca un cliente por CIP en datos_prueba.json.

    Devuelve el cliente si existe o un mensaje de 'no encontrado'.
    """
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos_prueba.json")

    try:
        with open(ruta, encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        return {"encontrado": False, "mensaje": "No se encontro datos_prueba.json."}
    except json.JSONDecodeError:
        return {"encontrado": False, "mensaje": "datos_prueba.json no es un JSON valido."}

    clientes = datos.get("clientes", []) if isinstance(datos, dict) else datos
    cip_buscado = str(cip).strip()

    for cliente in clientes:
        if str(cliente.get("cip", "")).strip() == cip_buscado:
            return {"encontrado": True, "cliente": cliente}

    return {
        "encontrado": False,
        "mensaje": f"Cliente con CIP {cip_buscado} no encontrado.",
    }


if __name__ == "__main__":
    mcp.run()
