# Arquitectura de Licit-IQ

Sistema multiagente en **IBM watsonx Orchestrate** que ayuda a MiPyMEs mexicanas a participar en
licitaciones públicas bajo la LAASSP y la plataforma **Compras MX**.

---

## 1. Diagrama de componentes

```mermaid
graph TD
    %% Persona usuaria
    U([👤 Persona usuaria])

    %% Orquestador
    subgraph Orquestador
        O[licitiq_orquestador]
    end

    %% Agentes colaboradores
    subgraph Agentes["Agentes colaboradores"]
        V[licitiq_vigia]
        AN[licitiq_analista]
        C[licitiq_cumplimiento]
        P[licitiq_precios]
        E[licitiq_estratega]
        R[licitiq_redactor]
    end

    %% Herramientas
    subgraph Tools["tools/licitiq_tools.py"]
        T1["buscar_convocatorias"]
        T2["obtener_bases"]
        T3["extraer_requisitos"]
        T4["evaluar_cumplimiento"]
        T5["evaluar_participacion"]
        T6["analizar_precios"]
        T7["generar_borrador_escrito"]
        T8["generar_preguntas_aclaraciones"]
    end

    %% Datos
    subgraph Data["data/"]
        D1[("convocatorias.json")]
        D2[("fallos_historicos.json")]
        D3[("bases/*.txt")]
        D4[("empresas/*.json")]
    end

    %% Flujo usuario → orquestador → agentes
    U -- "lenguaje natural" --> O
    O -- "delega" --> V
    O -- "delega" --> AN
    O -- "delega" --> C
    O -- "delega" --> P
    O -- "delega" --> E
    O -- "delega" --> R

    %% Agentes → herramientas
    V --> T1
    AN --> T2
    AN --> T3
    C --> T4
    E --> T5
    P --> T6
    R --> T7
    R --> T8

    %% Herramientas → datos
    T1 --> D1
    T1 --> D4
    T2 --> D3
    T3 --> D3
    T4 --> D3
    T4 --> D4
    T5 --> D3
    T5 --> D4
    T5 --> D2
    T6 --> D2
    T7 --> D4
    T8 --> D3
```

---

## 2. Diagrama de secuencia — "¿Nos conviene participar en LA-GTO-2026-0142?"

```mermaid
sequenceDiagram
    actor U as 👤 Persona usuaria
    participant O as licitiq_orquestador
    participant E as licitiq_estratega
    participant T as evaluar_participacion()
    participant D1 as data/bases/
    participant D2 as data/fallos_historicos.json
    participant D3 as data/empresas/

    U->>O: "¿Nos conviene participar en LA-GTO-2026-0142?"

    note over O: Identifica empresa (p. ej. papelera_bajio)<br/>Ruta: "decisión / plan de acción" → licitiq_estratega

    O->>E: delega(convocatoria_id="LA-GTO-2026-0142",<br/>empresa_id="papelera_bajio")

    note over E: Invoca herramienta evaluar_participacion

    E->>T: evaluar_participacion("LA-GTO-2026-0142", "papelera_bajio")

    T->>D1: lee bases/LA-GTO-2026-0142.txt<br/>(requisitos y fechas clave)
    D1-->>T: texto de cláusulas

    T->>D3: lee empresas/papelera_bajio.json<br/>(expediente documental y capacidad financiera)
    D3-->>T: perfil de la empresa

    T->>D2: consulta fallos_historicos.json<br/>(competencia y descuentos históricos)
    D2-->>T: antecedentes de licitaciones similares

    note over T: Calcula puntaje 0-100 por factor:<br/>ajuste al giro · cumplimiento · tiempo · capacidad · competencia · ventaja MiPyME<br/>Determina: PARTICIPAR / PARTICIPAR CON CONDICIONES / NO PARTICIPAR

    T-->>E: {decision, puntaje, bloqueos, alertas, plan_accion}

    note over E: Formatea respuesta:<br/>decisión en negritas · tabla de factores · bloqueos · plan con fechas

    E-->>O: respuesta estructurada

    O-->>U: Decisión + puntaje + plan de acción fechado<br/>Sugiere siguiente paso: "¿Redactamos los escritos?"
```

---

## Mapa rápido: agente → herramienta(s) → dato(s)

| Agente | Herramienta(s) | Dato(s) principal(es) |
|---|---|---|
| `licitiq_vigia` | `buscar_convocatorias` | `convocatorias.json`, `empresas/*.json` |
| `licitiq_analista` | `obtener_bases`, `extraer_requisitos` | `bases/*.txt` |
| `licitiq_cumplimiento` | `evaluar_cumplimiento` | `bases/*.txt`, `empresas/*.json` |
| `licitiq_precios` | `analizar_precios` | `fallos_historicos.json` |
| `licitiq_estratega` | `evaluar_participacion` | `bases/*.txt`, `empresas/*.json`, `fallos_historicos.json` |
| `licitiq_redactor` | `generar_borrador_escrito`, `generar_preguntas_aclaraciones` | `bases/*.txt`, `empresas/*.json` |
