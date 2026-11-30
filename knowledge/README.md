# Base de conocimiento (RAG)

Coloca aquí los PDF oficiales y públicos (no se suben a git):

1. **Ley de Adquisiciones, Arrendamientos y Servicios del Sector Público (LAASSP)** — DOF 16-abr-2025.
   Descárgala del portal de Leyes Federales Vigentes de la Cámara de Diputados o del DOF.
2. **Reglamento de la LAASSP** — DOF 18-dic-2025.
3. (Opcional) Guías públicas de Compras MX.

Registra cada URL en `docs/fuentes_datos.md` (lo pide el laboratorio).

Luego impórtalos como base de conocimiento de watsonx Orchestrate:

```bash
orchestrate knowledge-bases import -f knowledge/kb_laassp.yaml
```

Y descomenta `knowledge_base: [kb_laassp]` en `agents/licitiq_orquestador.yaml`.
