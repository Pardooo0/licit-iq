"""Capa de servicio: une datos + lógica. Las tools del ADK y la demo local llaman aquí."""
from __future__ import annotations

from core import analista, cumplimiento, estratega, precios, redactor, vigia
from core.analista import _MAPA_DOCUMENTOS
from core.datos import cargar_bases, cargar_empresa, cargar_fallos, hoy, obtener_convocatoria
from core.validacion import (
    validar_capacidad_mxn,
    validar_convocatoria_id,
    validar_empresa_id,
    validar_entidad,
    validar_palabras_clave,
    validar_representante,
    validar_tipo_escrito,
)

import granite_client

TIPOS_DOCUMENTO = sorted({t for _, t in _MAPA_DOCUMENTOS})

# Mensaje genérico para evitar fuga de información sobre recursos internos
_ERR_CONV = "No se encontró la convocatoria indicada"
_ERR_EMPRESA = "No se encontró el expediente de empresa indicado"
_ERR_CONV_O_EMPRESA = "Convocatoria o empresa no encontrada"


def buscar_convocatorias(empresa_id: str = "", palabras_clave: str = "", entidad: str = "",
                         capacidad_max_mxn: float = 0) -> dict:
    try:
        if empresa_id:
            empresa_id = validar_empresa_id(empresa_id)
        if palabras_clave:
            palabras_clave = validar_palabras_clave(palabras_clave)
        if entidad:
            entidad = validar_entidad(entidad)
        capacidad_max_mxn = validar_capacidad_mxn(capacidad_max_mxn)
    except ValueError as exc:
        return {"error": str(exc)}

    empresa = cargar_empresa(empresa_id) if empresa_id else None
    claves = [p.strip() for p in palabras_clave.split(",") if p.strip()]
    if empresa:
        claves = claves or empresa["palabras_clave"]
        entidad = entidad or empresa["entidad"]
        capacidad_max_mxn = capacidad_max_mxn or empresa["capacidad_max_contrato_mxn"]
    if not claves:
        return {"error": "Indica el giro o palabras clave de la empresa"}
    return vigia.buscar(claves, entidad or None, capacidad_max_mxn or None)


def obtener_bases(convocatoria_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
    except ValueError as exc:
        return {"error": str(exc)}

    texto = cargar_bases(convocatoria_id)
    if texto is None:
        return {"error": _ERR_CONV}
    return {"convocatoria": convocatoria_id, "clausulas": analista.segmentar(texto)}


def extraer_requisitos(convocatoria_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
    except ValueError as exc:
        return {"error": str(exc)}

    conv = obtener_convocatoria(convocatoria_id)
    texto = cargar_bases(convocatoria_id)
    if not conv or texto is None:
        return {"error": _ERR_CONV}
    ficha = granite_client.extraer_requisitos_llm(analista.segmentar(texto), TIPOS_DOCUMENTO)
    if not ficha:
        ficha = analista.extraer_requisitos_heuristico(texto)
    ficha["convocatoria"] = conv["id"]
    ficha["titulo"] = conv["titulo"]
    ficha["apertura_proposiciones"] = conv["apertura_proposiciones"]
    return ficha


def evaluar_cumplimiento(convocatoria_id: str, empresa_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
        empresa_id = validar_empresa_id(empresa_id)
    except ValueError as exc:
        return {"error": str(exc)}

    ficha = extraer_requisitos(convocatoria_id)
    if "error" in ficha:
        return ficha
    empresa = cargar_empresa(empresa_id)
    if not empresa:
        return {"error": _ERR_EMPRESA}
    resultado = cumplimiento.evaluar(ficha["requisitos"], empresa["expediente"],
                                     ficha["apertura_proposiciones"])
    resultado |= {"convocatoria": convocatoria_id, "empresa": empresa["razon_social"],
                  "metodo_extraccion": ficha["metodo"]}
    return resultado


def generar_borrador_escrito(tipo: str, convocatoria_id: str, empresa_id: str,
                             representante: str = "[NOMBRE DEL REPRESENTANTE LEGAL]") -> dict:
    try:
        tipo = validar_tipo_escrito(tipo)
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
        empresa_id = validar_empresa_id(empresa_id)
        representante = validar_representante(representante)
    except ValueError as exc:
        return {"error": str(exc)}

    conv, empresa = obtener_convocatoria(convocatoria_id), cargar_empresa(empresa_id)
    if not conv or not empresa:
        return {"error": _ERR_CONV_O_EMPRESA}
    return redactor.borrador_escrito(tipo, empresa, conv, representante)


def generar_preguntas_aclaraciones(convocatoria_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
    except ValueError as exc:
        return {"error": str(exc)}

    ficha = extraer_requisitos(convocatoria_id)
    if "error" in ficha:
        return ficha
    return redactor.preguntas_aclaraciones(ficha["requisitos"], obtener_convocatoria(convocatoria_id))


def analizar_precios(convocatoria_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
    except ValueError as exc:
        return {"error": str(exc)}

    conv = obtener_convocatoria(convocatoria_id)
    if not conv:
        return {"error": _ERR_CONV}
    return precios.analizar(conv, cargar_fallos())


def evaluar_participacion(convocatoria_id: str, empresa_id: str) -> dict:
    try:
        convocatoria_id = validar_convocatoria_id(convocatoria_id)
        empresa_id = validar_empresa_id(empresa_id)
    except ValueError as exc:
        return {"error": str(exc)}

    conv, empresa = obtener_convocatoria(convocatoria_id), cargar_empresa(empresa_id)
    if not conv or not empresa:
        return {"error": _ERR_CONV_O_EMPRESA}
    ficha = extraer_requisitos(convocatoria_id)
    ficha = None if "error" in ficha else ficha
    semaforo = evaluar_cumplimiento(convocatoria_id, empresa_id) if ficha else None
    return estratega.evaluar(conv, empresa, ficha, semaforo, precios.analizar(conv, cargar_fallos()), hoy())
