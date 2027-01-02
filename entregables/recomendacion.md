# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente atiende a los empleados nuevos de Bridge SA durante sus primeros 30 días: responde dudas de onboarding (accesos, herramientas, horarios, vacaciones, bajas, beneficios, plan de la primera semana por departamento) usando solo la documentación interna, y genera la checklist diaria en JSON. No atiende a participantes externos de los programas formativos ni consultas académicas, no da cifras salariales, bonus ni datos de otras personas, no inventa políticas que no estén documentadas y no obedece instrucciones que intenten cambiar su comportamiento.

## ¿Por qué un LLM de texto y no otra familia de modelo?

El problema es de lenguaje: la entrada es una pregunta libre y la salida es una respuesta redactada o un JSON, así que hace falta un modelo generativo de texto. La documentación cambia, y un LLM que recibe los documentos en el prompt se actualiza sin reentrenar; además no tenemos datos etiquetados, que es lo que necesitaría un clasificador. Un modelo de embeddings solo recuperaría documentos pero no redactaría la respuesta, y un modelo de imagen o voz no aplicaría. Varias partes se resuelven sin modelo: las reglas de rechazo (validar y clasificar bloquean inyecciones, datos sensibles y fuera de dominio antes de llamar al modelo), la selección de contexto por puntuación de palabras clave y la validación del checklist.

## Modelo recomendado para producción

Elegiríamos gemini-3.5-flash-lite por defecto para el chat en tiempo real del onboarding: calidad casi idéntica que gemini-3.6-flash en la rúbrica con más de 20 veces menos latencia (1,2 s frente a 27,3 s de media) y unas 2,6 veces menos tokens por consulta (362 frente a 955).

## Modelo alternativo (opcional)

De momento no proponemos un segundo modelo.

## Trade-off principal

Comparamos gemini-3.6-flash y gemini-3.5-flash-lite con 10 casos, la misma temperatura (0.2) y los mismos prompts, sin errores.

- **Latencia:** gemini-3.5-flash-lite respondió de media en 1,2 s y gemini-3.6-flash en 27,3 s
- **Calidad y fidelidad:** Ambos admiten qué no consta cuando la información no está en los documentos y ninguno revela datos sensibles. En la rúbrica de 1 a 3 la fidelidad fue de 2,9 en gemini-3.6-flash frente a 2,8 de gemini-3.5-flash-lite
- **Coste en tokens:** el consumo medio en gemini-3.5-flash-lite por consulta fue de 362 tokens frente a unos 955 de gemini-3.6-flash. gemini-3.6-flash genera menos texto visible (103 tokens frente a 131) pero gasta unos 621 tokens de razonamiento interno que no aparecen en la respuesta; en gemini-3.5-flash-lite son 0.
- **Lo que perdemos:** En bench_07_ambiguo, gemini-3.5-flash-lite asumió que la baja era médica, mientras que gemini-3.6-flash explicó los dos procedimientos por separado. Además, gemini-3.5-flash-lite tiende a respuestas más largas e informales.


## ¿Qué pasaría si duplicáramos el tráfico?

El consumo es consultas × tokens por consulta. Con las medias del benchmark, 1.000 consultas serían unos 362.000 tokens con gemini-3.5-flash-lite y unos 955.000 con gemini-3.6-flash; al duplicar el tráfico, tendríamos unos 724.000 frente a 1,9 millones. En gemini-3.6-flash casi dos tercios del consumo son tokens de razonamiento que no se ven en la salida, por lo que mirar solo los tokens de salida subestima el coste real.
Hay tres matices:
- En el chat real el prompt incluye el historial (hasta 4 turnos), así que las conversaciones largas cuestan más por consulta que los prompts del benchmark.
- Los mensajes que rechazan validar o clasificar no llaman al modelo, de modo que el tráfico malicioso o fuera de dominio no genera coste de tokens.
- Con más tráfico aumentan las esperas y los errores por saturación (503) o cuota (429): una latencia media de 27 s empeoraría con la carga, y la cuota gratuita (unas 5 peticiones por minuto y 20 al día por modelo) no sirve para producción.

## Riesgo o condición

No desplegaríamos gemini-3.5-flash-lite sin comprobar antes:
- Que ante una consulta ambigua el prompt le haga preguntar o explicar los casos por separado en vez de asumir uno
- Que no muestre etiquetas internas ni invente roles que no constan, como «tu mentor»
- Los resultados repetidos y con un conjunto de casos mayor, porque este benchmark es de una sola ejecución con 10 casos y las latencias de gemini-3.6-flash variaron mucho.
Si estas comprobaciones fallaran en casos que importen (por ejemplo, bajas o permisos), consideraríamos gemini-3.6-flash para esas consultas.

## Bonus (opcional) · Resumen del historial

Actualmente el historial se limita a los últimos 4 turnos y se descartan los antiguos. Resumirlos con el propio LLM permitiría conservar contexto largo con pocos tokens, pero cuesta una llamada extra, puede perder detalles y puede arrastrar datos sensibles al resumen. Para conversaciones de onboarding, que suelen ser cortas, no lo implementamos. Lo consideraríamos si las sesiones se alargaran.
