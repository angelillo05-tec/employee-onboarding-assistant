"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json
import unicodedata
import re

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


# Palabras que no aportan demasiado significado a la búsqueda.
PALABRAS_VACIAS = {
    "que", "como", "cuando", "donde", "quien",
    "puedo", "puede", "debo", "tengo", "hacer",
    "un", "una", "el", "la", "los", "las",
    "de", "del", "en", "a", "y", "o",
    "por", "para", "con", "desde", "durante",
    "me", "mi", "se", "si", "es", "al",
    "otro", "otra", "cual"
}


# Palabras relacionadas que ayudan a encontrar documentos.
SINONIMOS = {
    "trabajar": {"remoto", "teletrabajo", "trabajo"},
    "mes": {"temporal", "temporalmente", "dias", "consecutivos"},
    "pais": {"internacional", "extranjero", "ubicacion"},
    "extranjero": {"internacional", "pais", "remoto"},
    "remoto": {"teletrabajo", "internacional"},
    "vacaciones": {"dias", "descanso", "factorial"},
    "portatil": {"hardware", "equipo", "ordenador"},
    "buddy": {"compañero", "onboarding"}
}


def _normalizar(texto: str) -> str:
    """Pasa el texto a minúsculas y elimina tildes y signos."""

    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)

    texto_limpio = ""

    for caracter in texto:
        if unicodedata.category(caracter) != "Mn":
            texto_limpio += caracter

    texto = texto_limpio

    for signo in "¿?¡!.,:;":
        texto = texto.replace(signo, "")

    return texto


def _palabras(texto: str) -> set[str]:
    """Obtiene las palabras importantes de un texto."""
    return {
        palabra
        for palabra in _normalizar(texto).split()
        if palabra not in PALABRAS_VACIAS and len(palabra) > 2
    }


def _expandir_palabras(palabras: set[str]) -> set[str]:
    """Añade sinónimos para mejorar la búsqueda."""
    resultado = set(palabras)

    for palabra in palabras:
        resultado.update(SINONIMOS.get(palabra, set()))

    return resultado


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:

    # 1. Preparamos las palabras de la consulta.
    palabras = _palabras(consulta)
    palabras_busqueda = _expandir_palabras(palabras)

    # 2. Comprobamos si la pregunta trata sobre onboarding.
    palabras_onboarding = {
        "onboarding", "primera", "semana",
        "dia", "bienvenida", "checklist"
    }

    consulta_onboarding = False

    for palabra in palabras:
        if palabra in palabras_onboarding:
            consulta_onboarding = True

    # 3. Buscamos las FAQ relacionadas con la pregunta.
    faq_puntuadas = []

    for faq in cargar_faq():

        puntuacion = 0

        tags = _palabras(" ".join(faq.get("tags", [])))
        pregunta = _palabras(faq.get("pregunta", ""))
        respuesta = _palabras(faq.get("respuesta_corta", ""))

        # Sumamos puntos por cada coincidencia.
        for palabra in palabras_busqueda:

            if palabra in tags:
                puntuacion += 5

            if palabra in pregunta:
                puntuacion += 3

            if palabra in respuesta:
                puntuacion += 1

        if puntuacion > 0:
            faq_puntuadas.append((puntuacion, faq))

    # Ordenamos las FAQ de mayor a menor puntuación.
    faq_puntuadas.sort(key=lambda x: x[0], reverse=True)

    # 4. Guardamos los ID de los documentos relacionados con las FAQ.
    ids_faq = []

    for puntuacion, faq in faq_puntuadas[:MAX_FAQ]:
        ids_faq.append(faq.get("doc_id"))


    # 5. Buscamos los documentos más relacionados.
    docs_puntuados = []

    for doc in cargar_docs():

        puntuacion = 0

        tags = _palabras(" ".join(doc.get("tags", [])))
        titulo = _palabras(doc.get("titulo", ""))
        cuerpo = _palabras(doc.get("cuerpo", ""))

        # Sumamos puntos por coincidencias.
        for palabra in palabras_busqueda:

            if palabra in tags:
                puntuacion += 5

            if palabra in titulo:
                puntuacion += 3

            if palabra in cuerpo:
                puntuacion += 1

        # Si una FAQ está relacionada con el documento, sumamos 8.
        if doc.get("id") in ids_faq:
            puntuacion += 8

        # Si coincide el departamento, sumamos 1.
        if puntuacion > 0 and doc.get("departamento") == empleado.get("departamento"):
            puntuacion += 1

        # Priorizamos onboarding durante los primeros 5 días.
        if dia <= 5 and consulta_onboarding and puntuacion > 0:

            if "onboarding" in tags or "primeras" in tags:
                puntuacion += 2

        # Guardamos documentos que tengan puntuación.
        if puntuacion > 0:
            docs_puntuados.append((puntuacion, doc))

    # 6. Ordenamos los documentos de mayor a menor puntuación.
    docs_puntuados.sort(key=lambda x: x[0], reverse=True)

    # 7. Seleccionamos los documentos permitidos.
    mejores_docs = []

    for puntuacion, doc in docs_puntuados[:2]:
        mejores_docs.append(doc)

    # Seleccionamos las FAQ permitidas.
    mejores_faq = []

    for puntuacion, faq in faq_puntuadas[:MAX_FAQ]:
        mejores_faq.append(faq)

    # 8. Devolvemos los resultados.
    return mejores_docs, mejores_faq