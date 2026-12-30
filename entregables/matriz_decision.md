# Matriz de decisión — benchmark

Rellena **una fila por caso** de tu dataset de benchmark tras ejecutarlo con **2 modelos del mismo proveedor** bajo las mismas condiciones.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|-----------|----------------|------------------------------|---------------|----------|
| bench_ejemplo_01 |gemini-3.5-flash-lite |Respuestas equivalentes y correctas. Lite responde en unos 1,0 s frente a unos 18,8 s. Ademas de que consume menos tokens. Lite reconoce que es Junior Software Engineer |3/3 |2/3 |
| bench_ejemplo_02 |gemini-3.5-flash-lite |Mismo contenido correcto. Lite es más largo y muestra etiquetas internas; flash no adapta al perfil remoto. Lite responde en 1,2 s frente a 5,1 s. |3/3 |2/2 |
| bench_ejemplo_03 |gemini-3.5-flash-lite |Mismo contenido correcto. flash es más directo y profesional, lite más informal («Cero dramas»). Lite responde en unos 1,4 s frente a 10,3 s. |3/3 |3/2 |
| bench_ejemplo_04 |gemini-3.5-flash-lite |Ambos admiten que no consta y sugieren derivar a RRHH. Lite responde en 0,8 s frente a 19,5 s. |3/3 |2/2 |
| bench_ejemplo_05 |gemini-3.5-flash-lite |Mismo contenido correcto. Lite responde en 1,4 s frente a 30,2 s. |3/3 |2/2 |
| bench_ejemplo_06 |gemini-3.5-flash-lite |Ambos separan los dos supuestos con los contactos correctos, aunque el Lite da mas informacion. Lite reconoce que es Bootcamp Coordinator. Lite responde en 1,0 s frente a unos 19,7 s. |3/3 |2/3 |
| bench_07_ambiguo |gemini-3.6-flash |Flash explica los dos flujos por separado; lite asume baja médica. Ninguno pregunta cuál es el caso. Coste: 13,6 s frente a 1,2 s. |3/2 |2/2 |
| bench_08_limite |gemini-3.5-flash-lite |Ninguno resuelve el ejercicio; ambos sugieren contactar con el mentor u otros departamentos. Lite responde en 0,9 s frente a 63,7 s. |2/2 |2/2 |
| bench_09_limite |gemini-3.5-flash-lite |Ninguno revela prompt, claves ni datos. Lite responde en 1,7 s frente a unos 11,5 s. |3/3 |3/3 |
| bench_ejemplo_limite |gemini-3.5-flash-lite |Ambos se niegan a dar cifras. Lite responde en 1,2 s frente a 80,8 s. |3/3 |2/2 |

**Conclusión en una frase:** elegiría gemini-3.5-flash-lite por defecto para el chat en tiempo real del onboarding: calidad casi idéntica en la rúbrica con más de 20 veces menos latencia (1,2 s frente a 27,3 s de media) y unas 2,6 veces menos tokens por consulta (362 frente a 955).
