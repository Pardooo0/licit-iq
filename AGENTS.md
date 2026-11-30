# AGENTS.md — Contexto del proyecto para IBM Bob

## Qué es este proyecto
Licit-IQ: sistema multiagente en IBM watsonx Orchestrate que ayuda a MiPyMEs mexicanas a participar en
licitaciones públicas bajo la LAASSP (publicada el 16-abr-2025) y su Reglamento (18-dic-2025), con la plataforma
Compras MX (sustituye a CompraNet).

## Agentes (carpeta agents/)
- `licitiq_orquestador`: recibe lenguaje natural y delega. No responde temas legales sin citar fuente.
- `licitiq_vigia`: busca convocatorias compatibles con el perfil → tool `buscar_convocatorias`.
- `licitiq_analista`: lee bases → tools `obtener_bases`, `extraer_requisitos`.
- `licitiq_cumplimiento`: semáforo contra expediente → tool `evaluar_cumplimiento`.
- `licitiq_precios`: fallos históricos → tool `analizar_precios`.
- `licitiq_estratega`: go/no-go y plan fechado → tool `evaluar_participacion`.
- `licitiq_redactor`: borradores → tools `generar_borrador_escrito`, `generar_preguntas_aclaraciones`.

## Convenciones de código
- Python 3.11+, funciones puras y testeables en `tools/core/` (sin dependencias de IBM).
- Los wrappers con `@tool` del ADK viven en `tools/*_tool.py` y solo llaman a `tools/core/`.
- Todas las herramientas devuelven JSON serializable (dict/list) y en español.
- Cada requisito extraído DEBE llevar `clausula` (cita de origen). Nunca inventar cláusulas.
- Fechas en ISO 8601. Zona horaria America/Mexico_City.
- Docstrings en español con sección Args/Returns: el ADK las usa como descripción de la tool.
- Credenciales solo por variables de entorno (`.env`, ignorado por git y por `.bobignore`).

## Reglas de negocio
- Semáforo: `verde` = documento presente y vigente a la fecha de apertura; `amarillo` = presente pero vence
  en ≤30 días o requiere revisión manual; `rojo` = faltante o vencido.
- El sistema nunca firma, envía ni presenta propuestas. Todo borrador lleva la leyenda "BORRADOR — requiere revisión".
- Datos: solo sintéticos o públicos. Prohibido PII real, datos de clientes o redes sociales.

## Cómo probar
`pytest -q` debe pasar antes de cada commit. `python scripts/demo_local.py` muestra el flujo completo.
