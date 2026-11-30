"""Agente Inteligencia de Precios: aprende de fallos históricos de procedimientos similares.

En el criterio binario gana la proposición solvente más barata; conocer a qué porcentaje del
monto estimado se han adjudicado contratos parecidos es la información más valiosa para ofertar.
"""
from __future__ import annotations

import statistics

_MIPYME = {"Micro", "Pequeña", "Mediana", "Cooperativa"}


def _nivel_competencia(prom_licitantes: float) -> str:
    if prom_licitantes >= 8:
        return "alta"
    if prom_licitantes >= 5:
        return "media"
    return "baja"


def analizar(conv: dict, fallos: list[dict]) -> dict:
    similares = [f for f in fallos if f["categoria"] == conv.get("categoria")]
    if not similares:
        return {"convocatoria": conv["id"], "antecedentes": 0,
                "mensaje": "Sin fallos históricos comparables; usar estudio de mercado propio."}
    misma_entidad = [f for f in similares if f["entidad"] == conv["entidad"]]
    ratios = sorted(f["monto_adjudicado_mxn"] / f["monto_estimado_mxn"] for f in similares)
    mediana = statistics.median(ratios)
    p25 = statistics.quantiles(ratios, n=4)[0] if len(ratios) >= 2 else ratios[0]
    prom_lic = statistics.mean(f["licitantes"] for f in similares)
    est = conv["monto_estimado_mxn"]
    return {
        "convocatoria": conv["id"],
        "categoria": conv.get("categoria"),
        "antecedentes": len(similares),
        "antecedentes_misma_entidad": len(misma_entidad),
        "descuento_tipico_vs_estimado": f"{(1 - mediana):.1%}",
        "rango_adjudicacion_historico": f"{min(ratios):.1%} – {max(ratios):.1%} del monto estimado",
        "precio_objetivo_mxn": round(est * mediana, -3),
        "rango_competitivo_mxn": [round(est * p25, -3), round(est * mediana, -3)],
        "licitantes_promedio": round(prom_lic, 1),
        "nivel_competencia": _nivel_competencia(prom_lic),
        "ganadores_mipyme": f"{sum(f['ganador_estrato'] in _MIPYME for f in similares)}/{len(similares)}",
        "recomendacion": (
            f"Para ser competitivo, ofertar entre {p25:.0%} y {mediana:.0%} del monto estimado "
            f"(≈ ${est * p25:,.0f} – ${est * mediana:,.0f} MXN), verificando que el margen cubra "
            "costos, fianza del 10% y logística. Nunca ofertar por debajo del costo: se considera "
            "precio no aceptable."),
        "detalle": [{"id": f["id"], "entidad": f["entidad"], "anio": f["anio"],
                     "adjudicado_vs_estimado": f"{f['monto_adjudicado_mxn'] / f['monto_estimado_mxn']:.1%}",
                     "licitantes": f["licitantes"], "ganador": f["ganador_estrato"]} for f in similares],
    }
