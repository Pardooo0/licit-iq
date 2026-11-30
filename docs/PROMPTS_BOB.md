# Guía de trabajo con IBM Bob IDE — Licit-IQ

Bob es **componente obligatorio y central**. Este repo ya trae una base que funciona; el trabajo con Bob es
entenderla, completarla, conectarla a watsonx y endurecerla. Cada bloque de abajo es **una tarea nueva** en Bob
(eso genera un resumen de sesión limpio para `bob_sessions/` y gasta menos bobcoins).

## Reglas para cuidar las 150 bobcoins de cada quien
- Una tarea = un objetivo. Abre **New Task** al cambiar de tema (contexto corto = más barato).
- Usa `@archivo` en lugar de pedirle que "revise todo el repo".
- Primero **Ask/Plan** (barato, no escribe), luego **Code**.
- Revisa el consumo en Settings → General. Al terminar cada tarea: captura del resumen → `bob_sessions/`.
- No pongas credenciales en el chat; `.bobignore` ya excluye `.env`.

## Reparto sugerido
| Integrante | Rol | Tareas de Bob |
|---|---|---|
| Rafael | Líder técnico | T1, T2, T5, T9 |
| Diego | Diseñador de soluciones / datos | T3, T4, T6 |
| Gael | Comunicación / calidad | T7, T8, T10 |

---

### T1 · Onboarding del repo (modo **Ask**) — Rafael
```
Lee @AGENTS.md y @README.md. Explícame la arquitectura de Licit-IQ, cómo fluye una solicitud desde
licitiq_orquestador hasta las tools en @tools/servicio.py, y qué partes son heurísticas y cuáles usan Granite.
Lista los 5 riesgos técnicos principales para la demo.
```

### T2 · Reglas del proyecto (modo **Code**) — Rafael
```
Crea reglas a nivel de proyecto para Bob a partir de las "Convenciones de código" y "Reglas de negocio" de
@AGENTS.md: español, docstrings Args/Returns, toda salida con cláusula de origen, nunca firmar/enviar,
solo datos sintéticos, credenciales solo por variables de entorno.
```

### T3 · Datos de prueba más realistas (modo **Code**) — Diego
```
En @data/ agrega 2 convocatorias sintéticas más con bases en .txt siguiendo el formato de
@data/bases/LA-GTO-2026-0142.txt: una de servicios de impresión (IA-GTO-2026-0061) y una de uniformes.
Incluye al menos un requisito ambiguo y un documento con "antigüedad no mayor a". Marca todo como FICTICIO.
Agrega un segundo expediente en @data/empresas/ para una cooperativa textil. Actualiza las pruebas.
```

### T4 · Lectura de PDF reales (modo **Plan** → **Code**) — Diego
```
Plan: las bases reales vienen en PDF con encabezados, tablas y numeración irregular (2.1., II.1, a)).
Diseña cómo mejorar core/analista.segmentar() para soportar esas variantes sin romper las pruebas actuales.
```
Luego en **Code**: `Implementa el plan y agrega pruebas con fixtures de texto que imiten esas variantes.`

### T5 · Granite en watsonx.ai (modo **Code**) — Rafael
```
Revisa @tools/granite_client.py. Verifica contra la documentación de ibm-watsonx-ai la forma correcta de
crear ModelInference y pedir salida JSON. Agrega reintento si el JSON viene mal formado y una prueba con
el modelo simulado (mock). Mantén el respaldo heurístico y el filtro anti-alucinación por cláusula.
```

### T6 · Búsqueda semántica con embeddings (modo **Code**) — Diego
```
En @tools/core/vigia.py la similitud es por palabras y falla con sinónimos ("hojas bond" vs "papel").
Agrega una función opcional que use embeddings de watsonx.ai cuando haya credenciales y conserve la
actual como respaldo. Agrega una prueba que demuestre el caso de sinónimos con un embedding simulado.
```

### T7 · Revisión de seguridad (modo **Advanced**, flujo actor-crítico) — Gael
```
Actúa como revisor de seguridad (OWASP ASVS nivel 1) sobre @tools/. Busca: path traversal en
cargar_empresa/cargar_bases (empresa_id viene del usuario), fuga de credenciales, inyección de prompt desde
el texto de las bases hacia Granite. Propón y aplica correcciones con pruebas.
```
> Pista: `empresa_id="../../etc/passwd"` hoy no se valida. Es un hallazgo real para mostrar en el video.

### T8 · Diagramas y documentación (modo **Ask** → **Code**) — Gael
```
Genera en docs/arquitectura.md un diagrama Mermaid de componentes y un diagrama de secuencia del flujo
"¿Cumplimos con LA-GTO-2026-0142?" desde la persona usuaria hasta evaluar_cumplimiento.
```

### T9 · Despliegue en watsonx Orchestrate (modo **Code**) — Rafael
```
Ayúdame a desplegar con @scripts/import_all.sh. Verifica con la documentación del ADK la sintaxis de
`orchestrate tools import` con -p, el formato de los YAML en @agents/ y el nombre del modelo Granite
disponible (orchestrate models list). Corrige lo que no coincida y explícame cada error que salga.
```

### T10 · Revisión final y PR (`/review`, commit y PR) — Gael
```
/review
```
Luego: `Genera el mensaje de commit (conventional commits) y la descripción del PR de la entrega final.`

---

### Extra para destacar en "Creatividad e innovación"
- **Modo personalizado** `licitacion-reviewer`: rol = abogado de compras públicas que revisa que todo borrador
  cite cláusula y no prometa nada que la empresa no pueda cumplir.
- **Skill de Bob** `nueva-convocatoria`: dado un PDF de bases, genera el `.txt` normalizado, la entrada en
  `convocatorias.json` y la prueba de recall. Úsala en vivo en el video.
