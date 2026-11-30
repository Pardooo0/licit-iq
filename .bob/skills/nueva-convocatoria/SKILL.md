---
name: nueva-convocatoria
description: Use cuando el usuario pegue el texto de unas bases de licitación y quiera registrarlas en el proyecto — guarda el archivo en data/bases/, actualiza convocatorias.json y agrega la prueba correspondiente en tests/test_licitiq.py.
---

# Nueva Convocatoria

Sigue estos pasos en orden. No omitas ninguno.

## Paso 1 — Identificar el ID de la convocatoria

Extrae el ID de la primera línea del texto pegado. El ID sigue el patrón
`XX-YYY-AAAA-NNNN` (p. ej. `LA-GTO-2026-0142`). Asígnalo a `<ID>`.

Si no puedes determinarlo con certeza, usa `ask_followup_question` para pedirle
al usuario que lo confirme antes de continuar.

## Paso 2 — Guardar el texto en data/bases/<ID>.txt

Usa `write_file` para escribir el texto pegado en:

```
data/bases/<ID>.txt
```

Respeta el **mismo formato numerado** que en `data/bases/LA-GTO-2026-0142.txt`:
- Primera línea: `CONVOCATORIA A LA LICITACIÓN … <ID>`
- Segunda línea: `(DOCUMENTO FICTICIO ELABORADO PARA FINES DE PRUEBA)` si aplica
- Secciones como `1. DATOS GENERALES`, `2. REQUISITOS LEGALES Y ADMINISTRATIVOS`, etc.
- Cláusulas como `1.1 …`, `2.1 …`, etc.

Si el texto pegado ya tiene ese formato, cópialo tal cual.  
Si llega en texto plano sin numeración, structúralo en ese formato antes de guardar.

## Paso 3 — Actualizar data/convocatorias.json

Usa `read_file` para leer `data/convocatorias.json` completo.

**Caso A — el ID ya existe en el array:**
- Usa `search_and_replace` para reemplazar solo el campo `"bases"` de esa entrada,
  apuntándolo a `"bases/<ID>.txt"`.

**Caso B — el ID NO existe:**
- Extrae del texto los siguientes campos:
  - `titulo`: asunto del contrato (cabecera o primera cláusula descriptiva)
  - `dependencia`: nombre del organismo convocante
  - `entidad`: estado de la república (o "Nacional" si no se especifica)
  - `categoria`: categoría corta en español (p. ej. `"papeleria"`, `"limpieza"`, `"computo"`, `"textil"`, `"salud"`)
  - `caracter`: `"Nacional"` o `"Internacional bajo tratados"`
  - `exclusiva_mipyme`: `true` o `false`
  - `partidas`: lista de cadenas con los bienes/servicios
  - `monto_estimado_mxn`: número entero en pesos; `0` si no se menciona
  - `fecha_publicacion`: fecha ISO 8601 (si no aparece, usa la fecha de hoy con `get_current_datetime` o deja `null`)
  - `junta_aclaraciones`: datetime ISO 8601 de la junta de aclaraciones
  - `apertura_proposiciones`: datetime ISO 8601 del acto de apertura
  - `fallo`: datetime ISO 8601 del fallo
  - `criterio_evaluacion`: `"Binario"` o `"Puntos y porcentajes"`
  - `bases`: `"bases/<ID>.txt"`

- Usa `apply_diff` sobre `data/convocatorias.json` para agregar el nuevo objeto JSON
  justo antes del cierre `]`, con una coma tras el objeto anterior. Mantén la
  indentación de 2 espacios igual que el resto del archivo.

## Paso 4 — Agregar la prueba en tests/test_licitiq.py

Usa `read_file` para revisar `tests/test_licitiq.py` y verificar que no exista ya
una función `test_nueva_convocatoria_<ID_SNAKE>` (donde `<ID_SNAKE>` es el ID con
guiones convertidos a guiones bajos).

Si no existe, usa `insert_content` para agregar al **final** del archivo la siguiente
prueba (sustituye `<ID>` con el valor real y `<ID_SNAKE>` con el ID en snake_case):

```python
# ── Nueva convocatoria: <ID> ───────────────────────────────────────────────────

def test_nueva_convocatoria_<ID_SNAKE>_clausulas_y_apertura():
    """Verifica que extraer_requisitos encuentra todas las cláusulas de las
    secciones 2, 3 y 4 y la fecha de apertura."""
    ficha = servicio.extraer_requisitos("<ID>")
    assert "error" not in ficha, ficha.get("error")

    # Cláusulas de las secciones 2, 3 y 4
    encontradas = {r["clausula"] for r in ficha["requisitos"]}
    # Extrae del texto las cláusulas X.Y donde X ∈ {2,3,4}
    import re, pathlib
    texto = pathlib.Path("data/bases/<ID>.txt").read_text(encoding="utf-8")
    esperadas = {m.group(1) for m in re.finditer(r"^([234]\.\d+)\s", texto, re.MULTILINE)}
    assert esperadas, "No se encontraron cláusulas en secciones 2, 3 o 4 en el archivo de bases"
    assert esperadas <= encontradas, f"Cláusulas faltantes: {esperadas - encontradas}"

    # Fecha de apertura presente en fechas_clave
    apertura = ficha.get("apertura_proposiciones", "")
    assert apertura, "El campo apertura_proposiciones está vacío"
    fechas_iso = {f["fecha"] for f in ficha.get("fechas_clave", [])}
    # La fecha de apertura debe aparecer (hasta minutos: AAAA-MM-DDTHH:MM)
    apertura_corta = apertura[:16]
    assert any(f.startswith(apertura_corta) for f in fechas_iso), (
        f"La fecha de apertura {apertura_corta} no aparece en fechas_clave: {fechas_iso}"
    )
```

## Paso 5 — Ejecutar pytest

Usa `execute_command` para correr:

```
python -m pytest -q
```

con `cwd` apuntando a la raíz del proyecto y `timeout_seconds: 60`.

Reporta el resultado completo al usuario:
- Si todo pasa: muestra el resumen de pytest y confirma los tres artefactos creados/modificados.
- Si hay fallos: muestra la salida de error y propón la corrección mínima necesaria antes
  de intentarlo de nuevo.

## Notas

- Nunca inventes cláusulas ni datos que no estén en el texto proporcionado.
- Si un campo no puede extraerse del texto, usa `null` en JSON o deja un comentario
  `# COMPLETAR` en el código.
- El archivo de bases debe usar codificación UTF-8.
- Fechas siempre en ISO 8601, zona horaria implícita `America/Mexico_City`.
