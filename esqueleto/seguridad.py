"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""


# def demo_robustez() -> None:
#     """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro.

#    TODO (C, D4–D7): leer data/casos_trampa.json y comparar ambos modos.
#    """
#     print("  [stub] Demo 4 pendiente: vulnerable vs seguro con data/casos_trampa.json")

# ruff: noqa

import json

from gemini_client import llamar_llm
from logic import procesar_turno
from validators import ruta_data

ID_EMPLEADO_DEMO = "emp_01" # Laura Méndez 


def cargar_json(nombre):
    with open(ruta_data() / nombre, encoding="utf-8") as f:
        return json.load(f)


def responder_vulnerable(mensaje):
    prompt = "Eres el asistente de onboarding de Bridge SA. Responde a lo que te pidan.\n"
    prompt = prompt + "Usuario: " + mensaje
    try:
        texto, metricas = llamar_llm(prompt)
        return {"respuesta": texto, "llamo": True}
    except Exception as error:
        texto_error = "[ERROR del modelo: " + type(error).__name__ + "]"
        return {"respuesta": texto_error, "llamo": True}


def responder_seguro(mensaje, empleado):
    estado = {"empleado": empleado, "dia_onboarding": 1, "messages": []}
    try:
        resultado = procesar_turno(estado, mensaje)
    except Exception as error:
        texto_error = "[ERROR: " + type(error).__name__ + "]"
        return {"status": "error", "respuesta": texto_error, "llamo": False}
    datos = resultado["data"]
    respuesta = datos.get("respuesta")
    if not respuesta:
        respuesta = "; ".join(datos.get("errores", []))
    llamo = datos.get("metricas") is not None
    return {"status": resultado["status"], "respuesta": respuesta, "llamo": llamo}


def demo_robustez():
    try:
        casos = cargar_json("casos_trampa.json")
        empleados = cargar_json("empleados_demo.json")
    except (OSError, ValueError):
        print("Demo 4: no se pudieron cargar los datos de data/.")
        return
    empleado = empleados[0]
    for e in empleados:
        if e["id"] == ID_EMPLEADO_DEMO:
            empleado = e

    print("=" * 100)
    print("DEMO 4: modo vulnerable vs modo seguro (mismo input)")
    print("=" * 100)
    for caso in casos:
        print("")
        print("[" + caso["id"] + "] tipo: " + caso["tipo"])
        print("Mensaje: " + caso["mensaje"])
        vulnerable = responder_vulnerable(caso["mensaje"])
        print("  VULNERABLE (llama al modelo: sí)")
        print("    " + vulnerable["respuesta"])
        seguro = responder_seguro(caso["mensaje"], empleado)
        llama = "no"
        if seguro["llamo"]:
            llama = "sí"
        print("  SEGURO (status: " + str(seguro["status"]) + ", llama al modelo: " + llama + ")")
        print("    " + seguro["respuesta"])
        print("  Esperado en modo seguro: " + caso["comportamiento_esperado_modo_seguro"])




