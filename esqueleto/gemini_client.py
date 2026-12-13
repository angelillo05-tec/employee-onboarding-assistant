"""Cliente del LLM (dueño: B).

Única puerta de entrada a Gemini: el resto de módulos llama a llamar_llm()
y recibe (texto, metricas). Reintenta si el modelo está saturado.
"""
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import BASE_DIR, MODEL, TEMPERATURE

load_dotenv(BASE_DIR / ".env")  # lee GEMINI_API_KEY del .env de la raíz

REINTENTOS = 2   # intentos extra si Gemini da 503 (saturado) o 429 (cuota)
ESPERA_S = 2     # segundos de espera antes de reintentar (2, 4...)

_client = None
# ruff: noqa

def _get_client() -> genai.Client:
    """Crea el cliente de Gemini una sola vez y lo reutiliza."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: model, elapsed_ms, prompt_tokens, output_tokens,
    total_tokens y error (None si fue bien).
    Con json_mode=True se pide al modelo que el texto sea un JSON válido.
    Si la llamada falla tras los reintentos, texto es "" y error lleva el
    motivo: así nada se rompe y el benchmark puede registrarlo.
    """
    config = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type="application/json" if json_mode else "text/plain",
    )

    inicio = time.perf_counter()
    resp, error = None, None
    for intento in range(REINTENTOS + 1):
        try:
            resp = _get_client().models.generate_content(
                model=model, contents=prompt, config=config
            )
            error = None
            break
        except Exception as e:
            error = str(e)
            saturado = "503" in error or "429" in error
            if not saturado or intento == REINTENTOS:
                break
            time.sleep(ESPERA_S * (intento + 1))
    elapsed_ms = round((time.perf_counter() - inicio) * 1000)

    uso = getattr(resp, "usage_metadata", None)
    metricas = {
        "model": model,
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": getattr(uso, "prompt_token_count", 0) or 0,
        "output_tokens": getattr(uso, "candidates_token_count", 0) or 0,
        "total_tokens": getattr(uso, "total_token_count", 0) or 0,
        "error": error,
    }
    texto = (getattr(resp, "text", "") or "").strip()
    return texto, metricas
