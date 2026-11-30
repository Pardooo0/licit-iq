# Entregables — Licit-IQ

## 1. Problema y solución (≤ 500 palabras)

Licit-IQ: agentes de IA para que MiPyMEs y cooperativas compitan por contratos públicos

El reto. Entre 2018 y 2024, el gobierno mexicano destinó 2.6 billones de pesos a compras públicas, y más del 90 % de los contratos se asignaron por adjudicación directa (IMCO). La nueva Ley de Adquisiciones (abril de 2025), su Reglamento (diciembre de 2025) y la migración de CompraNet a Compras MX buscan más competencia y reservan procedimientos para MiPyMEs y cooperativas. Pero competir exige leer bases extensas, reunir decenas de documentos vigentes, calcular un precio ganador y cumplir fechas rígidas. Un solo documento vencido desecha la propuesta. Quien no puede pagar un despacho especializado queda fuera: menos competencia y precios más altos para el Estado.

Tres escenarios de nuestro prototipo (datos sintéticos):
- Papelera del Bajío (Guanajuato) quiere una licitación de papelería de 1.85 millones de pesos. Su opinión de cumplimiento del SAT vence siete días antes de la apertura y le falta la carta del fabricante: dos causas de desechamiento que nadie había visto.
- La Cooperativa Hilos del Sur (Oaxaca), con 38 socias artesanas, puede proveer 2.6 millones de pesos en uniformes escolares, pero su informe de laboratorio de la tela vence antes de la apertura.
- Servicios Integrales Regios (Nuevo León) evalúa dos contratos de limpieza: uno conviene y otro, en un hospital, exige un registro sanitario que tarda 90 días. Saberlo hoy le ahorra semanas de trabajo perdido.

La solución. Licit-IQ es un sistema de siete agentes en IBM watsonx Orchestrate, construido y probado con IBM Bob. Un orquestador entiende preguntas en lenguaje natural y coordina a seis especialistas:
1. Vigía: encuentra y prioriza convocatorias según el giro, el estado y la capacidad de la empresa.
2. Analista: convierte las bases en una ficha de requisitos, fechas, garantías y causas de desechamiento, citando cada cláusula.
3. Cumplimiento: cruza los requisitos con el expediente y entrega un semáforo de documentos vigentes, por vencer y faltantes.
4. Inteligencia de Precios: aprende de fallos históricos similares y sugiere un rango de precio competitivo.
5. Estratega: decide PARTICIPAR, PARTICIPAR CON CONDICIONES o NO PARTICIPAR con un puntaje transparente (giro, documentos, tiempo para corregir faltantes, capacidad financiera y de fianza, competencia y ventaja MiPyME) y genera un plan de acción con fechas límite.
6. Redactor: prepara borradores de escritos y preguntas para la junta de aclaraciones.

En minutos, la empresa sabe qué licitación conviene, qué le falta, a qué precio ofertar y qué hacer cada día hasta la apertura.

Uso responsable. Licit-IQ prepara y advierte; la empresa decide, firma y presenta. Cada afirmación cita su cláusula, cada borrador exige revisión humana y el prototipo usa solo datos sintéticos, sin información personal. Las reglas de negocio están en código probado (16 pruebas automatizadas), no en suposiciones del modelo.

Impacto medible. Para un piloto con cámaras empresariales mediremos la precisión de requisitos frente a revisión experta, el tiempo por convocatoria, las causas de desechamiento evitadas y la tasa de propuestas presentadas y ganadas por MiPyMEs.


Fuente de cifras: IMCO, "Compras públicas: una mirada al cierre del sexenio" (2024).

## 2. Tecnología

IBM Bob y watsonx Orchestrate en Licit-IQ

1. IBM Bob (IDE): el entorno donde construimos, probamos y desplegamos todo
Desarrollamos Licit-IQ dentro de Bob IDE, en el equipo ibm-skillsbuild-ell. Bob trabajó con contexto persistente del proyecto: un archivo AGENTS.md describe los siete agentes, sus herramientas, las convenciones de código y las reglas de negocio (semáforo de cumplimiento, citas obligatorias de cláusulas, nunca firmar ni enviar propuestas, solo datos sintéticos). El archivo .bobignore mantiene las credenciales fuera del contexto del modelo. Usamos Bob para:
- Modo Ask: analizar la arquitectura (orquestador → colaboradores → herramientas → datos) y revisar la lógica de decisión del agente Estratega y del modelo de precios.
- Entorno de desarrollo: el código de las ocho herramientas Python de tools/core (búsqueda y priorización de convocatorias, segmentación de bases en cláusulas, extracción de requisitos, semáforo documental, análisis de fallos históricos, decisión go/no-go con plan de acción fechado y borradores) se integró, ejecutó y validó en Bob IDE, corriendo su suite de 16 pruebas con pytest desde la terminal de Bob.
- Revisión de seguridad: Bob detectó que el identificador de empresa que llega desde el chat se usaba para construir rutas de archivo (riesgo de path traversal); aplicamos la validación y agregamos una prueba.
- Despliegue con el ADK: desde la terminal de Bob conectamos el entorno de Orchestrate, validamos los modelos disponibles (orchestrate models list), migramos los agentes al estilo react_core y los importamos y desplegamos.
- Documentación y entrega: diagrama de arquitectura en Mermaid, /review del código y mensajes de commit.
Los reportes de consumo de cada tarea de Bob de los tres integrantes están en la carpeta bob_sessions/ del repositorio.

2. IBM watsonx Orchestrate: la plataforma donde viven los agentes
- Sistema multiagente: un agente orquestador (licitiq_orquestador, estilo react_core) recibe preguntas en lenguaje natural y delega en seis colaboradores especializados: Vigía, Analista, Cumplimiento, Inteligencia de Precios, Estratega y Redactor. Cada uno tiene una descripción que Orchestrate usa para el enrutamiento y sus propias instrucciones de comportamiento.
- Agent Development Kit (ADK): los siete agentes están definidos como código (YAML versionado en agents/) y se importan y despliegan con orchestrate agents import y orchestrate agents deploy, lo que hace el sistema reproducible.
- Herramientas: ocho herramientas Python con el decorador @tool del ADK (permiso de solo lectura), con docstrings en español que Orchestrate usa como descripción para que cada agente sepa cuándo llamarlas. Un script (build_bundle.py) empaqueta el código y los datos en un solo archivo sin dependencias para importarlo con orchestrate tools import.
- Modelo: groq/openai/gpt-oss-120b, el modelo abierto predeterminado y recomendado en nuestra instancia (IBM Granite instruct no estaba disponible en nuestra región).
- Observabilidad: usamos las trazas de Orchestrate (Show Reasoning) para verificar la delegación entre agentes y diagnosticar fallas.
- Interfaz: el Chat de Orchestrate es la experiencia de la persona usuaria.

- Depuración del despliegue: en nuestra primera instancia de prueba, el runtime de herramientas Python no lograba iniciar ("Error getting Python tool status"). Con las trazas de Orchestrate (Show Reasoning) confirmamos que la delegación entre agentes funcionaba y que la falla era del runtime, no del código. Empaquetamos las herramientas en un solo archivo sin dependencias (build_bundle.py) y migramos a la instancia watsonx-Hackathon Orchestrate en IBM Cloud, donde las ocho herramientas se ejecutan correctamente.

## Guion del video (3:00)

Graba la pantalla con Clipchamp (viene en Windows 11) y tu voz con el micrófono. Haz antes las preguntas en el
chat (las respuestas tardan 30–60 s); durante la grabación solo desplázate por las respuestas mientras narras.

| Tiempo | Pantalla | Narración |
|---|---|---|
| 0:00–0:30 | Bob IDE con README.md abierto en vista previa (diagrama de arquitectura) | "Entre 2018 y 2024 el gobierno mexicano gastó 2.6 billones de pesos en compras públicas, y más del 90 % de los contratos se dieron por adjudicación directa. La nueva Ley de Adquisiciones abre licitaciones exclusivas para MiPyMEs y cooperativas, pero competir exige leer bases enormes, reunir decenas de documentos y no equivocarse en ninguno: un solo papel vencido te descalifica." |
| 0:30–0:45 | Mismo diagrama | "Somos TriNeural del ITSUR y creamos Licit-IQ: siete agentes de IA en IBM watsonx Orchestrate, construidos con IBM Bob, que acompañan a la empresa desde encontrar la licitación hasta decidir si le conviene participar." |
| 0:45–1:05 | Chat 1, pregunta 1 y su respuesta | "Papelera del Bajío, una pequeña empresa de Guanajuato, pregunta qué licitaciones le convienen. El agente Vigía las prioriza por giro, estado y capacidad, y le advierte que el contrato federal de 9.8 millones supera lo que puede atender." |
| 1:05–1:30 | Pregunta 2 (cumplimiento) | "Ahora: ¿cumplimos? El agente de Cumplimiento cruza cada requisito de las bases con su expediente. Encuentra dos rojos: la opinión del SAT vence el 7 de diciembre, una semana antes de la apertura, y falta la carta del fabricante que pide la cláusula 3.2. Dos causas de desechamiento detectadas en segundos, citando la cláusula." |
| 1:30–1:50 | Pregunta 3 (precio) | "¿A qué precio ofertar? El agente de Precios analiza cinco licitaciones similares ya adjudicadas y recomienda ofertar entre 1.52 y 1.59 millones, el rango en que históricamente se gana." |
| 1:50–2:15 | Pregunta 4 (decisión y plan) | "Y la pregunta clave: ¿nos conviene? El Estratega combina todo y responde: participar con condiciones, 71 de 100, con un plan de acción con fechas límite: renovar el SAT y conseguir la carta antes del 12 de diciembre." |
| 2:15–2:30 | Chat 2, Servicios Integrales Regios / hospital | "No siempre la respuesta es sí. Para esta empresa de limpieza en Nuevo León, el contrato del hospital exige un registro sanitario de COFEPRIS que tarda unos 90 días y faltan 16. Licit-IQ recomienda no participar: saber decir que no también ahorra dinero." |
| 2:30–2:50 | Bob IDE: panel de Tareas, luego terminal con `pytest -q` (16 passed) | "Todo lo construimos y probamos en IBM Bob: con su contexto de proyecto, revisión de código y de seguridad, 16 pruebas automatizadas, y el despliegue de agentes y herramientas con el ADK de watsonx Orchestrate desde su terminal." |
| 2:50–3:00 | Regreso al chat | "Licit-IQ prepara y advierte; la empresa decide, firma y presenta. Más MiPyMEs compitiendo significa mejores precios para el país." |