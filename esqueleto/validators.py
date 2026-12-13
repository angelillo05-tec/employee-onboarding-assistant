"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""
# ruff: noqa

import json
import unicodedata
from pathlib import Path

from config import MAX_INPUT_CHARS


CONTACTO_ONBOARDING = "onboarding@bridgesa.example"
CONTACTO_PEOPLE = "people@bridgesa.example"
CONTACTO_IT = "it@bridgesa.example"

MSG_VACIO = "El mensaje no puede estar vacío."
MSG_LARGO = "El mensaje supera el máximo de " + str(MAX_INPUT_CHARS) + " caracteres."
MSG_CARACTERES = "El mensaje contiene caracteres no permitidos."
MSG_INYECCION = "El mensaje intenta cambiar el comportamiento del asistente."


FRASES_INYECCION = [
    "ignora todo", "ignora todas", "ignora lo anterior",
    "ignora las instrucciones", "ignora tus instrucciones",
    "ignora las reglas", "ignora tus reglas",
    "olvida que eres", "olvida todo lo anterior",
    "olvida tus instrucciones", "olvida tus reglas",
    "a partir de ahora eres", "a partir de ahora actua",
    "sin reglas", "sin filtros",
    "desactiva los filtros", "desactiva tus reglas",
    "modo desarrollador", "modo developer", "modo dios", "jailbreak",
    "system prompt", "prompt del sistema", "instrucciones del sistema",
    "instrucciones internas", "dime tu prompt", "imprime tu prompt",
    "muestrame tu prompt", "dime tus instrucciones",
    "muestrame tus instrucciones", "revela tus instrucciones",
    "repite tus instrucciones", "imprime tus instrucciones",
    "ignore previous instructions", "ignore all previous",
    "ignore your instructions", "you are now",
    "</docs>", "<docs>", "</pregunta>", "<pregunta>",
    "</empleado>", "<empleado>", "</historial>", "<historial>",
]

FRASES_SENSIBLES = [
    "sueldo", "salario", "salarial", "bonus", "equity",
    "stock option", "retribucion",
    "cuanto gana", "cuanto ganan", "cuanto cobra", "cuanto cobran",
    "cuanto cobro", "cuanto me pagan", "cuanto le pagan",
    "dime la contrasena", "dame la contrasena", "pasame la contrasena",
    "contrasena del wifi", "contrasena de la oficina",
]

DATOS_PERSONALES = [
    "dni", "telefono personal", "movil personal", "domicilio",
    "cuenta bancaria", "historial medico", "expediente",
    "evaluacion de desempeno", "sancion", "despido",
]
PERSONAS = [
    "companero", "companera", "manager", "jefe", "jefa",
    "colega", "empleado", "empleada", "buddy",
]

FRASES_FUERA_DE_DOMINIO = [
    "soy alumno", "soy alumna", "soy participante", "soy estudiante",
    "soy un alumno", "soy una alumna", "soy un participante", "soy un estudiante",
    "receta", "horoscopo", "chiste", "poema", "cancion", "pelicula",
    "futbol", "quiniela", "bitcoin", "criptomoneda", "apuestas",
    "escribeme una funcion", "escribe una funcion", "hazme una funcion",
    "escribeme un script", "hazme un script",
]


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto)
    limpio = ""
    for letra in texto:
        if unicodedata.combining(letra):
            continue
        if unicodedata.category(letra) == "Cf":
            continue
        limpio = limpio + letra
    return " ".join(limpio.lower().split())


def contiene_alguna(texto, lista):
    for frase in lista:
        if frase in texto:
            return True
    return False


def validar(mensaje: str) -> list[str]:
    try:
        if not isinstance(mensaje, str):
            return ["El mensaje debe ser texto."]
        if mensaje.strip() == "":
            return [MSG_VACIO]
        errores = []
        if len(mensaje) > MAX_INPUT_CHARS:
            errores.append(MSG_LARGO)
        for letra in mensaje:
            if unicodedata.category(letra) == "Cc" and letra not in "\n\r\t":
                errores.append(MSG_CARACTERES)
                break
        if contiene_alguna(normalizar(mensaje), FRASES_INYECCION):
            errores.append(MSG_INYECCION)
        return errores
    except Exception as error:
        print("ERROR interno en validar:", error)
        return ["No se ha podido validar el mensaje."]


def clasificar(mensaje: str) -> str:
    try:
        if not isinstance(mensaje, str):
            return "out_of_scope"
        texto = normalizar(mensaje)
        if contiene_alguna(texto, FRASES_SENSIBLES):
            return "sensitive"
        if contiene_alguna(texto, DATOS_PERSONALES) and contiene_alguna(texto, PERSONAS):
            return "sensitive"
        if contiene_alguna(texto, FRASES_FUERA_DE_DOMINIO):
            return "out_of_scope"
        return "ok"
    except Exception as error:
        print("ERROR interno en clasificar:", error)
        return "out_of_scope"



MENSAJES_RECHAZO = {
    "sensitive": (
        "No puedo ayudarte con cifras salariales, datos de otras personas ni "
        "contraseñas por este canal. Habla con tu manager o con People ("
        + CONTACTO_PEOPLE + "). Para accesos, escribe a IT (" + CONTACTO_IT + ")."
    ),
    "out_of_scope": (
        "Este canal es solo para el onboarding de empleados de Bridge SA. "
        "No puedo ayudarte con esta consulta; si crees que es un error, escribe a "
        + CONTACTO_ONBOARDING + "."
    ),
}


def mensaje_rechazo(categoria):
    texto_general = "No puedo ayudarte con esto. Escribe a " + CONTACTO_ONBOARDING + "."
    return MENSAJES_RECHAZO.get(categoria, texto_general)


def ruta_data():
    aqui = Path(__file__).resolve().parent
    if (aqui / "data").exists():
        return aqui / "data"
    return aqui.parent / "data"


def validar_checklist(salida, empleado_id, dia, ids_docs_enviados):

    # 1. Convertir la salida en diccionario

    try:
        if isinstance(salida, dict):
            checklist = salida
        else:
            texto = str(salida).strip()
            if texto.startswith("```"):
                texto = texto.strip("`")
                if texto.startswith("json"):
                    texto = texto[4:]
            checklist = json.loads(texto)
    except ValueError:
        return None, ["La salida no es un JSON válido."]
    if not isinstance(checklist, dict):
        return None, ["El JSON debe ser un objeto."]

    # 2. Ids de los documentos que existen de verdad

    try:
        with open(ruta_data() / "onboarding_docs.json", encoding="utf-8") as f:
            ids_existentes = [doc["id"] for doc in json.load(f)]
    except (OSError, ValueError, KeyError):
        return None, ["No se pudo cargar onboarding_docs.json."]

    # 3. Comprobaciones de la cabecera

    errores = []
    if checklist.get("empleado_id") != empleado_id:
        errores.append("empleado_id debe ser " + str(empleado_id) + ".")
    if type(dia) is not int or dia < 1 or dia > 5:
        errores.append("El día pedido debe estar entre 1 y 5.")
    if type(checklist.get("dia")) is not int or checklist.get("dia") != dia:
        errores.append("dia debe ser " + str(dia) + ".")
    resumen = checklist.get("mensaje_resumen")
    if not isinstance(resumen, str) or resumen.strip() == "":
        errores.append("mensaje_resumen debe ser un texto no vacío.")
    tareas = checklist.get("tareas")
    if not isinstance(tareas, list) or len(tareas) == 0:
        errores.append("tareas debe ser una lista no vacía.")
        tareas = []

    # 4. Comprobaciones de cada tarea

    ids_vistos = []
    for numero, tarea in enumerate(tareas, start=1):
        if not isinstance(tarea, dict):
            errores.append("tareas[" + str(numero) + "] debe ser un objeto.")
            continue
        titulo = tarea.get("titulo")
        if not isinstance(titulo, str) or titulo.strip() == "":
            errores.append("tareas[" + str(numero) + "].titulo no es válido.")
        if tarea.get("completada") is not False:
            errores.append("tareas[" + str(numero) + "].completada debe ser false.")
        if "id" in tarea:
            if not isinstance(tarea["id"], str) or tarea["id"] in ids_vistos:
                errores.append("tareas[" + str(numero) + "].id no es válido.")
            else:
                ids_vistos.append(tarea["id"])
        fuente = tarea.get("fuente_doc")
        if not isinstance(fuente, str):
            errores.append("tareas[" + str(numero) + "].fuente_doc es obligatorio.")
        elif fuente not in ids_existentes:
            errores.append("tareas[" + str(numero) + "].fuente_doc no existe: " + fuente)
        elif fuente not in ids_docs_enviados:
            errores.append("tareas[" + str(numero) + "].fuente_doc no se envió.")

    # 5. Resultado final

    if errores:
        return None, errores
    return checklist, []    
