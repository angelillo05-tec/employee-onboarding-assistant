"""Orquestación: turno de chat y checklist (dueño: B).

STUB del día 1: el flujo completo ya funciona con los stubs de los demás
módulos. Mantened las firmas de procesar_turno y generar_checklist.
"""
import json
from context import seleccionar_contexto
from gemini_client import llamar_llm
from validators import clasificar, validar, mensaje_rechazo 
from prompts import construir_prompt_chat, construir_prompt_checklist
from state import agregar_mensaje, obtener_historial 


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.

    TODO (B, D3): prompt con <empleado>, <docs>, <historial> y <pregunta>,
    tono según el perfil y día de onboarding; historial acotado a 4 turnos.
    """
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": mensaje_rechazo(categoria),
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    historial = obtener_historial(state)
    prompt = construir_prompt_chat(empleado, dia, docs, faq, historial, mensaje)
    texto, metricas = llamar_llm(prompt)
    if metricas.get("error"):
        return respuesta_error("El modelo no respondió", [metricas["error"]])

    agregar_mensaje(state, "user", mensaje)
    agregar_mensaje(state, "assistant", texto)
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def _validar_checklist(cl: dict, empleado_id: str, dia: int, ids_validos: set) -> list[str]:
    """Devuelve la lista de problemas; vacía = checklist válida."""
    errores = []
    if cl.get("empleado_id") != empleado_id:
        errores.append("empleado_id no coincide")
    if cl.get("dia") != dia:
        errores.append("dia no coincide")
    tareas = cl.get("tareas")
    if not isinstance(tareas, list) or not tareas:
        errores.append("tareas vacía o no es lista")
        tareas = []
    for t in tareas:
        if not t.get("id") or not t.get("titulo"):
            errores.append(f"tarea sin id o titulo: {t}")
        if t.get("completada") is not False:
            errores.append(f"{t.get('id')}: completada debe ser false")
        if t.get("fuente_doc") not in ids_validos:
            errores.append(f"{t.get('id')}: fuente_doc inventada ({t.get('fuente_doc')})")
    if not cl.get("mensaje_resumen"):
        errores.append("falta mensaje_resumen")
    return errores


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1-5), validado contra los docs."""
    docs, _faq = seleccionar_contexto(f"tareas del día {dia} de onboarding", empleado, dia)
    ids_validos = {d["id"] for d in docs}

    prompt = construir_prompt_checklist(empleado, dia, docs)
    texto, metricas = llamar_llm(prompt, json_mode=True)
    if metricas.get("error"):
        return respuesta_error("El modelo no respondió", [metricas["error"]])

    try:
        checklist = json.loads(texto)
    except json.JSONDecodeError:
        return respuesta_error("La respuesta no es JSON", [texto[:200]])

    errores = _validar_checklist(checklist, empleado.get("id"), dia, ids_validos)
    if errores:
        return respuesta_error("Checklist no válido", errores)

    return respuesta_ok(
        "Checklist generado",
        {"checklist": checklist, "docs_usados": sorted(ids_validos), "metricas": metricas},
    )