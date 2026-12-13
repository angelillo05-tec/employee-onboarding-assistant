"""Estado de sesión: empleado, día de onboarding e historial (dueño: A)."""


from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Crea el estado inicial de la conversación."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


def agregar_mensaje(estado: dict, role: str, text: str) -> None:
    """Añade un mensaje al historial."""
    mensaje = {
        "role": role,
        "text": text
    }

    estado["messages"].append(mensaje)

    if len(estado["messages"]) > MAX_HISTORY:
        estado["messages"].pop(0)


def obtener_historial(estado: dict) -> list:
    """Devuelve los últimos mensajes de la conversación."""
    return estado["messages"][-MAX_HISTORY:]