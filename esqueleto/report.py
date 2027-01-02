import csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from config import MODELS, OUTPUT_DIR, TEMPERATURE

def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

def guardar_csv(filas: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"benchmark_{_stamp()}.csv"
    if not filas:
        path.write_text("", encoding="utf-8")
        return path

    campos: list[str] = []
    for fila in filas:
        for clave in fila.keys():
            if clave not in campos:
                campos.append(clave)

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        for fila in filas:
            fila_limpia = dict(fila)
            if isinstance(fila_limpia.get("respuesta"), str):
                fila_limpia["respuesta"] = fila_limpia["respuesta"].replace("\r\n", "\n")
            writer.writerow(fila_limpia)
    return path


def _medias_por_modelo(filas: list[dict]) -> dict[str, dict]:
    """Calcula runs OK, latencia media y medias de tokens por modelo."""
    ok = [f for f in filas if not f.get("error")]
    lat: dict[str, list[float]] = defaultdict(list)
    prompt_tok: dict[str, list[int]] = defaultdict(list)
    out_tok: dict[str, list[int]] = defaultdict(list)
    tot_tok: dict[str, list[int]] = defaultdict(list)

    for f in ok:
        modelo = f.get("modelo", "")
        if not modelo:
            continue
        elapsed = f.get("elapsed_ms")
        if isinstance(elapsed, (int, float)):
            lat[modelo].append(float(elapsed))

        p_tok = f.get("prompt_tokens")
        if isinstance(p_tok, int):
            prompt_tok[modelo].append(p_tok)

        o_tok = f.get("output_tokens")
        if isinstance(o_tok, int):
            out_tok[modelo].append(o_tok)

        t_tok = f.get("total_tokens")
        if isinstance(t_tok, int):
            tot_tok[modelo].append(t_tok)

    resumen: dict[str, dict[str, float]] = {}
    for modelo in MODELS:
        resumen[modelo] = {
            "runs_ok": float(len(lat.get(modelo, []))),
            "elapsed_ms_media": mean(lat[modelo]) if lat.get(modelo) else 0.0,
            "prompt_tokens_media": mean(prompt_tok[modelo]) if prompt_tok.get(modelo) else 0.0,
            "output_tokens_media": mean(out_tok[modelo]) if out_tok.get(modelo) else 0.0,
            "total_tokens_media": mean(tot_tok[modelo]) if tot_tok.get(modelo) else 0.0,
        }
    return resumen


def generar_reporte_md(
    filas: list[dict],
    csv_path: Path,
) -> Path:
    """Genera un informe Markdown en output/ con métricas por modelo y errores."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"report_{_stamp()}.md"
    medias = _medias_por_modelo(filas)
    errores = [f for f in filas if f.get("error")]
    modelos = MODELS

    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant",
        "",
        f"- **Generado:** {datetime.now(timezone.utc).isoformat()}",
        f"- **Temperatura:** {TEMPERATURE}",
        f"- **Modelos:** {', '.join(modelos)}",
        f"- **Total de filas:** {len(filas)}",
        f"- **CSV asociado:** `{csv_path.name}`",
        "",
        "## Métricas medias por modelo (ejecuciones sin error)",
        "",
        "| Modelo | Runs OK | Latencia media (ms) | Prompt tokens media | Output tokens media | Total tokens media |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for modelo in modelos:
        m = medias[modelo]
        lineas.append(
            f"| `{modelo}` | {int(m['runs_ok'])} | {m['elapsed_ms_media']:.1f} | "
            f"{m['prompt_tokens_media']:.1f} | {m['output_tokens_media']:.1f} | "
            f"{m['total_tokens_media']:.1f} |"
        )

    lineas.extend(["", "## Errores", ""])
    if errores:
        for e in errores:
            caso_id = e.get("caso_id") or e.get("pregunta_id") or "sin_id"
            modelo = e.get("modelo") or "sin_modelo"
            lineas.append(f"- `{caso_id}` × `{modelo}`: {e.get('error')}")
    else:
        lineas.append("Ninguno.")

    lineas.extend(
        [
            "",
            "## Siguiente paso",
            "",
            "1. Revisad las respuestas en el CSV y puntuad con `entregables/rubrica_benchmark.md` (escala 1–3) por consenso del equipo.",
            "2. Completad `entregables/matriz_decision.md` y `entregables/recomendacion.md` (incluyendo el análisis si se duplica el tráfico).",
            "",
        ]
    )

    path.write_text("\n".join(lineas), encoding="utf-8")
    return path


def generar_informes(
    filas: list[dict],
) -> tuple[Path, Path]:
    """Atajo para guardar el CSV y el informe Markdown en output/."""
    csv_path = guardar_csv(filas)
    md_path = generar_reporte_md(filas, csv_path)
    return csv_path, md_path