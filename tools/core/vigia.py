"""Agente Vigía: prioriza convocatorias según el perfil de la empresa.

La puntuación base usa coincidencia de términos normalizados. En el piloto se puede
sustituir `_similitud` por embeddings de watsonx.ai (p. ej. un modelo slate/granite de
embeddings) sin cambiar la interfaz.
"""
from __future__ import annotations

import re

from .datos import a_fecha, cargar_convocatorias, hoy, normalizar

UMBRAL_SIMILITUD = 0.2
_STOP = {"de", "y", "la", "el", "los", "las", "para", "en", "a", "del", "con", "por", "e"}


def _tokens(texto: str) -> set[str]:
    palabras = re.findall(r"[a-z0-9]+", normalizar(texto))
    # recorte simple de plurales para que "cartuchos" coincida con "cartucho"
    return {p.rstrip("s") for p in palabras if p not in _STOP and len(p) > 2}


def _similitud(perfil: set[str], conv: dict) -> float:
    texto = conv["titulo"] + " " + " ".join(conv.get("partidas", []))
    t = _tokens(texto)
    if not perfil or not t:
        return 0.0
    return len(perfil & t) / len(perfil)


def buscar(palabras_clave: list[str], entidad: str | None = None,
           capacidad_max_mxn: float | None = None, es_mipyme: bool = True,
           limite: int = 5) -> dict:
    perfil = _tokens(" ".join(palabras_clave))
    fecha_hoy = hoy()
    resultados = []
    for conv in cargar_convocatorias():
        apertura = a_fecha(conv["apertura_proposiciones"])
        if apertura < fecha_hoy:
            continue
        sim = _similitud(perfil, conv)
        if sim < UMBRAL_SIMILITUD:  # evita falsos positivos como "oficinas" en un servicio de limpieza
            continue
        puntaje = sim * 70
        motivos = [f"coincidencia temática {sim:.0%}"]
        if entidad and normalizar(conv["entidad"]) == normalizar(entidad):
            puntaje += 15
            motivos.append("misma entidad")
        if es_mipyme and conv.get("exclusiva_mipyme"):
            puntaje += 15
            motivos.append("exclusiva para MiPyMEs")
        alertas = []
        if capacidad_max_mxn and conv["monto_estimado_mxn"] > capacidad_max_mxn:
            puntaje -= 25
            alertas.append("El monto estimado supera la capacidad declarada de la empresa")
        dias_junta = (a_fecha(conv["junta_aclaraciones"]) - fecha_hoy).days
        dias_apertura = (apertura - fecha_hoy).days
        if 0 <= dias_junta <= 7:
            alertas.append(f"La junta de aclaraciones es en {dias_junta} día(s)")
        elif dias_junta < 0:
            alertas.append("La junta de aclaraciones ya pasó")
        if dias_apertura <= 10:
            alertas.append(f"Apertura de proposiciones en {dias_apertura} día(s)")
        resultados.append({
            "id": conv["id"],
            "titulo": conv["titulo"],
            "dependencia": conv["dependencia"],
            "entidad": conv["entidad"],
            "monto_estimado_mxn": conv["monto_estimado_mxn"],
            "exclusiva_mipyme": conv.get("exclusiva_mipyme", False),
            "junta_aclaraciones": conv["junta_aclaraciones"],
            "apertura_proposiciones": conv["apertura_proposiciones"],
            "puntaje": round(max(puntaje, 0), 1),
            "motivos": motivos,
            "alertas": alertas,
            "bases_disponibles": bool(conv.get("bases")),
        })
    resultados.sort(key=lambda r: r["puntaje"], reverse=True)
    return {"fecha_consulta": fecha_hoy.isoformat(), "total": len(resultados),
            "convocatorias": resultados[:limite]}
