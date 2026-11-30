"""Herramientas de Licit-IQ para IBM watsonx Orchestrate (ADK).

Importar con:
    orchestrate tools import -k python -f tools/licitiq_tools.py -p tools -r tools/requirements.txt

Las docstrings son la descripción que ve el agente: mantenlas claras y en español.
"""
from ibm_watsonx_orchestrate.agent_builder.tools import ToolPermission, tool

import servicio


@tool(permission=ToolPermission.READ_ONLY)
def buscar_convocatorias(empresa_id: str = "", palabras_clave: str = "", entidad: str = "",
                         capacidad_max_mxn: float = 0) -> dict:
    """Busca y prioriza licitaciones vigentes en Compras MX compatibles con el perfil de la empresa.

    Args:
        empresa_id (str): Identificador del expediente de la empresa (p. ej. "papelera_bajio"). Opcional.
        palabras_clave (str): Giro o productos separados por comas (p. ej. "papelería, tóner"). Opcional si hay empresa_id.
        entidad (str): Estado de la república donde opera la empresa. Opcional.
        capacidad_max_mxn (float): Monto máximo de contrato que la empresa puede atender, en pesos. Opcional.

    Returns:
        dict: Lista priorizada de convocatorias con puntaje, motivos y alertas de fechas.
    """
    return servicio.buscar_convocatorias(empresa_id, palabras_clave, entidad, capacidad_max_mxn)


@tool(permission=ToolPermission.READ_ONLY)
def obtener_bases(convocatoria_id: str) -> dict:
    """Devuelve el texto de las bases de una convocatoria dividido en cláusulas numeradas.

    Args:
        convocatoria_id (str): Número de procedimiento, p. ej. "LA-GTO-2026-0142".

    Returns:
        dict: Cláusulas con su número, sección, categoría y texto, para citarlas.
    """
    return servicio.obtener_bases(convocatoria_id)


@tool(permission=ToolPermission.READ_ONLY)
def extraer_requisitos(convocatoria_id: str) -> dict:
    """Extrae de las bases los requisitos legales, técnicos y económicos, fechas clave, garantías,
    criterio de evaluación y causas de desechamiento, cada uno con la cláusula de origen.

    Args:
        convocatoria_id (str): Número de procedimiento, p. ej. "LA-GTO-2026-0142".

    Returns:
        dict: Ficha estructurada de la convocatoria. El campo "metodo" indica si se usó Granite o el respaldo heurístico.
    """
    return servicio.extraer_requisitos(convocatoria_id)


@tool(permission=ToolPermission.READ_ONLY)
def evaluar_cumplimiento(convocatoria_id: str, empresa_id: str) -> dict:
    """Cruza cada requisito de la convocatoria con el expediente documental de la empresa y
    devuelve un semáforo: verde (cumple), amarillo (revisar o generar) y rojo (falta o vencido).

    Args:
        convocatoria_id (str): Número de procedimiento.
        empresa_id (str): Identificador del expediente de la empresa.

    Returns:
        dict: Resumen por color, si está lista para presentar y el detalle por cláusula.
    """
    return servicio.evaluar_cumplimiento(convocatoria_id, empresa_id)


@tool(permission=ToolPermission.READ_ONLY)
def generar_borrador_escrito(tipo: str, convocatoria_id: str, empresa_id: str,
                             representante: str = "[NOMBRE DEL REPRESENTANTE LEGAL]") -> dict:
    """Genera el BORRADOR de un escrito para la propuesta. Nunca lo firma ni lo envía.

    Args:
        tipo (str): Uno de "facultades", "no_impedimento", "integridad", "estratificacion".
        convocatoria_id (str): Número de procedimiento.
        empresa_id (str): Identificador del expediente de la empresa.
        representante (str): Nombre del representante legal. Opcional.

    Returns:
        dict: Texto del borrador listo para revisión humana.
    """
    return servicio.generar_borrador_escrito(tipo, convocatoria_id, empresa_id, representante)


@tool(permission=ToolPermission.READ_ONLY)
def generar_preguntas_aclaraciones(convocatoria_id: str) -> dict:
    """Propone preguntas para la junta de aclaraciones sobre requisitos ambiguos, citando la cláusula.

    Args:
        convocatoria_id (str): Número de procedimiento.

    Returns:
        dict: Fecha de la junta y lista de preguntas con su cláusula.
    """
    return servicio.generar_preguntas_aclaraciones(convocatoria_id)


@tool(permission=ToolPermission.READ_ONLY)
def analizar_precios(convocatoria_id: str) -> dict:
    """Analiza fallos históricos de licitaciones similares y sugiere un rango de precio competitivo.

    Args:
        convocatoria_id (str): Número de procedimiento, p. ej. "LA-GTO-2026-0142".

    Returns:
        dict: Descuento típico vs. monto estimado, rango competitivo en pesos, nivel de competencia y antecedentes.
    """
    return servicio.analizar_precios(convocatoria_id)


@tool(permission=ToolPermission.READ_ONLY)
def evaluar_participacion(convocatoria_id: str, empresa_id: str) -> dict:
    """Decide si a la empresa le conviene participar (go / no-go) y genera un plan de acción con fechas.
    Combina ajuste al giro, cumplimiento documental, tiempo para corregir faltantes, capacidad
    financiera (monto y fianza), competencia histórica y ventaja MiPyME.

    Args:
        convocatoria_id (str): Número de procedimiento.
        empresa_id (str): Identificador del expediente de la empresa.

    Returns:
        dict: Decisión, puntaje 0-100 por factor, bloqueos, alertas y plan de acción ordenado por fecha.
    """
    return servicio.evaluar_participacion(convocatoria_id, empresa_id)
