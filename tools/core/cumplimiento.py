"""Agente Cumplimiento: cruza requisitos con el expediente y arma el semáforo."""
from __future__ import annotations

from datetime import date

from .datos import a_fecha

# Documentos que no viven en el expediente: se generan para cada convocatoria
_SE_GENERAN = {
    "escrito_facultades": "Generar con el agente Redactor (escrito bajo protesta de decir verdad)",
    "escrito_no_impedimento": "Generar con el agente Redactor",
    "declaracion_integridad": "Generar con el agente Redactor",
    "propuesta_tecnica": "Generar borrador con el agente Redactor conforme al anexo técnico",
    "propuesta_economica": "Elaborar con precios de la empresa conforme al anexo económico",
    "muestras_fisicas": "Preparar y entregar muestras físicas antes de la fecha límite",
    "carta_capacidad": "Generar carta compromiso con el agente Redactor",
    "programa_trabajo": "Generar borrador con el agente Redactor",
}
DIAS_AVISO = 30


def evaluar(requisitos: list[dict], expediente: list[dict], fecha_apertura: str | date) -> dict:
    apertura = a_fecha(fecha_apertura)
    por_tipo = {d["tipo"]: d for d in expediente}
    filas = []
    for r in requisitos:
        tipo = r.get("tipo_documento")
        fila = {"clausula": r["clausula"], "requisito": r["descripcion"], "tipo_documento": tipo}
        if tipo is None:
            fila |= {"estado": "amarillo", "detalle": "No se identificó el documento; revisar manualmente"}
        elif tipo in _SE_GENERAN:
            fila |= {"estado": "amarillo", "detalle": _SE_GENERAN[tipo]}
        elif tipo not in por_tipo:
            fila |= {"estado": "rojo", "detalle": "Falta en el expediente de la empresa"}
        else:
            doc = por_tipo[tipo]
            vig = a_fecha(doc.get("vigencia"))
            fila["documento"] = doc["nombre"]
            if vig is None:
                fila |= {"estado": "verde", "detalle": "Presente (sin fecha de vencimiento)"}
            elif vig < apertura:
                fila |= {"estado": "rojo",
                         "detalle": f"Vence el {vig.isoformat()}, antes de la apertura ({apertura.isoformat()}). Renovar."}
            elif (vig - apertura).days <= DIAS_AVISO:
                fila |= {"estado": "amarillo",
                         "detalle": f"Vigente en la apertura pero vence el {vig.isoformat()}"}
            else:
                fila |= {"estado": "verde", "detalle": f"Vigente hasta {vig.isoformat()}"}
        filas.append(fila)
    resumen = {e: sum(1 for f in filas if f["estado"] == e) for e in ("verde", "amarillo", "rojo")}
    return {
        "fecha_apertura": apertura.isoformat(),
        "resumen": resumen,
        "listo_para_presentar": resumen["rojo"] == 0,
        "semaforo": sorted(filas, key=lambda f: {"rojo": 0, "amarillo": 1, "verde": 2}[f["estado"]]),
    }
