# Sprint final con IBM Bob (≈ 20 min, una tarea por integrante)

Cada tarea es real, deja un cambio en el repo y genera el reporte para `bob_sessions/`.
Al terminar cada una: icono **Tareas** → clic en el encabezado → captura → `bob_sessions/<nombre>_<NN>_<tema>.png`.

## Rafael — Revisión de la lógica de decisión (modo **Ask**)
```
Lee @AGENTS.md, @tools/core/estratega.py y @tools/core/precios.py. Explica cómo se calcula la decisión
PARTICIPAR / PARTICIPAR CON CONDICIONES / NO PARTICIPAR y el rango de precio competitivo. Revisa si hay
casos borde (sin antecedentes, bases no cargadas, junta ya pasada) que produzcan resultados engañosos
y propón 3 mejoras concretas priorizadas.
```

## Diego — Corrección de seguridad (modo **Code**)
```
Revisa @tools/core/datos.py como revisor de seguridad. El parámetro empresa_id llega desde el chat y se
usa para construir una ruta de archivo en cargar_empresa (riesgo de path traversal, p. ej.
"../../secreto"). Valida que empresa_id solo contenga [a-z0-9_] (máx. 40 caracteres) y devuelve None si no.
Agrega una prueba en @tests/test_licitiq.py y corre pytest -q para confirmar que todo pasa.
```
Después, en la terminal: `python scripts/build_bundle.py` (para que el cambio llegue al paquete de Orchestrate).

## Gael — Documentación y revisión final (modo **Code**, luego `/review`)
```
Crea docs/arquitectura.md con dos diagramas Mermaid: (1) componentes: orquestador, los 6 agentes
colaboradores, las 8 herramientas de @tools/licitiq_tools.py y los datos de data/; (2) diagrama de
secuencia de la pregunta "¿Nos conviene participar en LA-GTO-2026-0142?" desde la persona usuaria hasta
evaluar_participacion y de regreso.
```
Luego escribe `/review` y, al final: `Genera el mensaje de commit (conventional commits) para la entrega final.`
