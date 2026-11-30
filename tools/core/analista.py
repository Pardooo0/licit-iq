"""Agente Analista de bases.

`segmentar` divide las bases en cláusulas numeradas para que el modelo cite su origen.
`extraer_requisitos_heuristico` es la línea base determinista (y respaldo si watsonx.ai
no está disponible); `granite_client.extraer_requisitos_llm` es la vía principal con IA.
"""
from __future__ import annotations

import re

from .datos import normalizar

_RE_SECCION = re.compile(r"^(\d+)\.\s+(.+)$")
_RE_CLAUSULA = re.compile(r"^(\d+\.\d+)\s+(.+)$")

_CATEGORIAS = {
    "legal": ["legal", "administrativ"],
    "tecnico": ["tecnic"],
    "economico": ["economic"],
    "garantia": ["garantia"],
    "evaluacion": ["evaluacion"],
    "calendario": ["calendario", "datos generales"],
    "desechamiento": ["desechamiento"],
}

# palabra clave en la cláusula -> tipo de documento del expediente
_MAPA_DOCUMENTOS = [
    ("repse", "registro_repse"),
    ("plantilla minima", "plantilla_personal"),
    ("cofepris", "registro_sanitario_productos"),
    ("laboratorio acreditado", "certificado_calidad"),
    ("muestras fisicas", "muestras_fisicas"),
    ("capacidad de produccion", "carta_capacidad"),
    ("programa de trabajo", "programa_trabajo"),
    ("responsabilidad civil", "poliza_responsabilidad"),
    ("identificacion oficial", "identificacion_representante"),
    ("facultades suficientes", "escrito_facultades"),
    ("supuestos de impedimento", "escrito_no_impedimento"),
    ("declaracion de integridad", "declaracion_integridad"),
    ("estratificacion", "estratificacion_mipyme"),
    ("infonavit", "opinion_cumplimiento_imss"),
    ("imss", "opinion_cumplimiento_imss"),
    ("sat", "opinion_cumplimiento_sat"),
    ("constancia de situacion fiscal", "constancia_situacion_fiscal"),
    ("propuesta tecnica", "propuesta_tecnica"),
    ("carta del fabricante", "carta_fabricante"),
    ("curriculum", "curriculum_empresa"),
    ("propuesta economica", "propuesta_economica"),
    ("estados financieros", "estados_financieros"),
]

_MESES = {m: i for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
     "septiembre", "octubre", "noviembre", "diciembre"], start=1)}
_RE_FECHA = re.compile(
    r"(\d{1,2}) de (" + "|".join(_MESES) + r") de (\d{4})(?:,? a las (\d{1,2}):(\d{2}))?")


def segmentar(texto: str) -> list[dict]:
    """Devuelve [{clausula, seccion, categoria, texto}] a partir del texto de las bases."""
    clausulas, seccion, categoria = [], "", "otro"
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        if m := _RE_CLAUSULA.match(linea):
            clausulas.append({"clausula": m.group(1), "seccion": seccion,
                              "categoria": categoria, "texto": m.group(2)})
        elif m := _RE_SECCION.match(linea):
            seccion = m.group(2).strip()
            n = normalizar(seccion)
            categoria = next((c for c, claves in _CATEGORIAS.items()
                              if any(k in n for k in claves)), "otro")
        elif clausulas:  # línea que continúa la cláusula anterior
            clausulas[-1]["texto"] += " " + linea
    return clausulas


def _fechas(texto: str) -> list[str]:
    out = []
    for d, mes, a, hh, mm in _RE_FECHA.findall(normalizar(texto)):
        iso = f"{a}-{_MESES[mes]:02d}-{int(d):02d}"
        out.append(f"{iso}T{int(hh):02d}:{mm}" if hh else iso)
    return out


def extraer_requisitos_heuristico(texto: str) -> dict:
    clausulas = segmentar(texto)
    requisitos, fechas, garantias, criterio, desechamiento = [], [], [], None, []
    for c in clausulas:
        n = normalizar(c["texto"])
        if c["categoria"] in ("legal", "tecnico", "economico"):
            tipo = next((t for clave, t in _MAPA_DOCUMENTOS
                         if re.search(rf"\b{clave}\b", n)), None)
            requisitos.append({
                "clausula": c["clausula"],
                "categoria": c["categoria"],
                "descripcion": c["texto"],
                "tipo_documento": tipo,
                "requiere_vigencia": "vigente" in n or "antiguedad" in n,
            })
        for f in _fechas(c["texto"]):
            fechas.append({"clausula": c["clausula"], "fecha": f, "evento": c["texto"][:90]})
        if c["categoria"] == "garantia":
            garantias.append({"clausula": c["clausula"], "descripcion": c["texto"]})
        if c["categoria"] == "evaluacion":
            criterio = {"clausula": c["clausula"], "descripcion": c["texto"]}
        if c["categoria"] == "desechamiento":
            desechamiento.append({"clausula": c["clausula"], "descripcion": c["texto"]})
    return {
        "metodo": "heuristico",
        "requisitos": requisitos,
        "fechas_clave": fechas,
        "garantias": garantias,
        "criterio_evaluacion": criterio,
        "causas_desechamiento": desechamiento,
    }
