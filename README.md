# Licit-IQ — Agente para optimizar licitaciones públicas

**Equipo TriNeural · ITSUR** — Rafael Castro Tinoco, Diego Jesús Maya Ortega, Gael Kaleb Uribe Magaña
**Reto:** Gobierno y servicios públicos · IBM SkillsBuild AI Experiential Learning Lab

Licit-IQ es un sistema multiagente en **IBM watsonx Orchestrate**, construido con **IBM Bob**, que acompaña a las
MiPyMEs proveedoras del gobierno durante todo el ciclo de una licitación pública: detectar la convocatoria adecuada,
convertir las bases en requisitos, verificar el expediente, estimar un precio competitivo, decidir si conviene participar y redactar borradores para revisión humana.

> El sistema prepara y advierte; **la empresa decide, firma y presenta**. Licit-IQ nunca envía una propuesta por su cuenta.

---

## Arquitectura

```
                         Persona usuaria (MiPyME / cooperativa)
                                   │ pregunta / aprueba
                                   ▼
                    ┌─────────────────────────────────┐       IBM Bob (IDE)
                    │ licitiq_orquestador (react_core)│ ◄──── construye, prueba
                    │     watsonx Orchestrate         │       y despliega
                    └───────────────┬─────────────────┘
   ┌──────────┬───────────┬─────────┼──────────┬────────────┬───────────┐
   ▼          ▼           ▼                    ▼            ▼           ▼
 Vigía     Analista   Cumplimiento          Precios     Estratega    Redactor
 (busca)   (bases→    (semáforo vs        (fallos      (go/no-go +   (borradores
           requisitos) expediente)         históricos)  plan fechado) y preguntas)
   │          │           │                    │            │           │
   └──────────┴─── tools/ (Python, 8 herramientas @tool) ───┴───────────┘
                               │
              data/: 8 convocatorias · 4 bases · 3 empresas · 13 fallos (sintéticos)
```

| Componente | Tecnología IBM | Carpeta |
|---|---|---|
| Orquestador + 6 agentes colaboradores | watsonx Orchestrate (ADK, YAML) | `agents/` |
| Herramientas en Python | watsonx Orchestrate ADK `@tool` | `tools/` |
| LLM de los agentes | `groq/openai/gpt-oss-120b` (modelo abierto, predeterminado de la instancia) | `agents/*.yaml` |
| Extracción con IBM Granite (opcional, si hay credenciales de watsonx.ai) | watsonx.ai | `tools/granite_client.py` |
| RAG sobre LAASSP y Reglamento (siguiente fase) | Base de conocimiento de Orchestrate | `knowledge/` |
| Desarrollo, pruebas, documentación, revisión de seguridad | **IBM Bob IDE** (obligatorio) | `bob_sessions/`, `docs/PROMPTS_BOB.md` |

## Estructura

```
licit-iq/
├── AGENTS.md                 # Contexto persistente para Bob (léelo primero)
├── agents/                   # YAML de agentes para el ADK
├── tools/                    # Herramientas Python que invocan los agentes
├── data/                     # Datos SINTÉTICOS (sin PII, sin datos de clientes)
├── knowledge/                # Aquí van la LAASSP y su Reglamento (descárgalos tú)
├── tests/                    # pytest
├── scripts/import_all.sh     # Importa todo a watsonx Orchestrate
├── docs/                     # Prompts para Bob, entregables, guion del video
└── bob_sessions/             # Capturas de los resúmenes de tareas de Bob (OBLIGATORIO)
```

## Cómo correrlo

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
$env:PYTHONUTF8="1"                  # Windows: evita errores de acentos/emojis

# 1) Pruebas y demo locales (no requieren IBM Cloud)
pytest -q
python scripts/demo_local.py

# 2) Conectar el ADK a watsonx Orchestrate (Settings → API details)
orchestrate env add -n lab -u "<SERVICE_INSTANCE_URL>"
orchestrate env activate lab --api-key "<API_KEY>"
```

### Opción A — Agentes con herramientas Python (arquitectura completa)
```powershell
python scripts/build_bundle.py                                   # código + datos en un solo archivo
orchestrate tools import -k python -f dist/licitiq_tools_bundle.py
foreach ($a in "vigia","analista","cumplimiento","precios","estratega","redactor","orquestador") {
  orchestrate agents import -f agents/licitiq_$a.yaml
  orchestrate agents deploy --name licitiq_$a
}
```

### Opción B — Agentes con datos integrados (sin runtime de herramientas Python)
En nuestra instancia de prueba el runtime de herramientas Python respondía
`Error getting Python tool status.`; esta opción mantiene el mismo sistema multiagente
pero entrega los datos sintéticos dentro de las instrucciones de cada especialista.
```powershell
python scripts/build_agentes_sin_tools.py
foreach ($a in "vigia","analista","cumplimiento","precios","estratega","redactor","orquestador") {
  orchestrate agents import -f agents_sin_tools/licitiq_$a.yaml
  orchestrate agents deploy --name licitiq_$a
}
```

Después: watsonx Orchestrate → **Chat** → **licitiq_orquestador**.

### Preguntas de demo
1. *"Somos Papelera del Bajío, vendemos papelería y consumibles de cómputo en Guanajuato. ¿Qué licitaciones nos convienen?"*
2. *"Analiza las bases de LA-GTO-2026-0142."*
3. *"¿Cumplimos con los requisitos de esa convocatoria?"*
4. *"¿A qué precio deberíamos ofertar?"*
5. *"¿Nos conviene participar? Dame el plan de acción."*
6. *"Redacta las preguntas para la junta de aclaraciones."*
7. *"Soy la Cooperativa Hilos del Sur de Oaxaca, ¿qué nos conviene?"* y *"Somos Servicios Integrales Regios, ¿entramos a la del hospital de Nuevo León?"* (decisión NO PARTICIPAR)

## Datos y cumplimiento de las reglas del laboratorio
- Todos los archivos en `data/` son **ficticios** (empresa, RFC, convocatorias, montos). No hay PII ni datos de clientes.
- La LAASSP y su Reglamento son textos públicos; descárgalos de fuentes oficiales (ver `knowledge/README.md`) y registra las URL en `docs/fuentes_datos.md`.
- No se usan datos de redes sociales.

## Métricas del piloto
- Precisión de requisitos extraídos vs. revisión manual (`tests/` incluye un caso dorado).
- Tiempo por convocatoria con y sin Licit-IQ.
- Faltantes detectados por Cumplimiento que la revisión manual no encontró.
