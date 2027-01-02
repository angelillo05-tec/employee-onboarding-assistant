from config import DATA_DIR, MODELS, TEMPERATURE
from gemini_client import llamar_llm
import time
import json

PAUSA=13
"""Benchmark: cada caso × cada modelo (dueño: D)."""

def cargar_preguntas() -> list[dict]:
    ruta_json=DATA_DIR / "preguntas_benchmark.json"
    with ruta_json.open("r", encoding="utf-8") as f:
        datos = json.load(f)
    if not isinstance(datos, list) or not datos:
        raise ValueError(f"El fichero de benchmark está vacío o no es una lista: {ruta_json}")
    return datos

def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error).
    TODO (D, D3–D7): implementar y guardar CSV e informe en output/ (report.py).
    """
    #print("  [stub] Benchmark pendiente: data/preguntas_benchmark.json × MODELS")
    #return []
    casos=cargar_preguntas()
    filas:list[dict] = []
    ultima_llamada = len(casos) * len(MODELS)
    cont=0
    for caso in casos:
        caso_id = caso.get("id", "")
        prompt = caso["prompt"]
        for modelo in MODELS:
            cont+=1
            texto, metricas=llamar_llm(prompt, model=modelo, temperature=TEMPERATURE, json_mode=False)
            filas.append({
                    "caso_id": caso_id,
                    "modelo": metricas.get("model", modelo),
                    "elapsed_ms": metricas.get("elapsed_ms", 0),
                    "prompt_tokens": metricas.get("prompt_tokens", 0),
                    "output_tokens": metricas.get("output_tokens", 0),
                    "total_tokens": metricas.get("total_tokens", 0),
                    "error": metricas.get("error"),
                    "respuesta": texto,
                })
            if metricas.get("error"):
                print(f"ERR {caso_id} con {modelo}: {metricas['error']}")
            else:
                print(f"OK {caso_id} con {modelo} ({metricas.get('elapsed_ms', 0)} ms)")
            if cont < ultima_llamada:
                time.sleep(PAUSA)

    return filas

if __name__ == "__main__":
    from report import generar_informes

    filas = ejecutar_benchmark()
    csv_path, md_path = generar_informes(filas)
    print(f"CSV: {csv_path}")
    print(f"Informe: {md_path}")



