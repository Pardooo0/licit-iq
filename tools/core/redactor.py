"""Agente Redactor: borradores de escritos y preguntas para la junta de aclaraciones.

Las plantillas son genéricas y SIEMPRE se marcan como borrador. El modelo Granite las
adapta y la persona usuaria las revisa, corrige y firma.
"""
from __future__ import annotations

from .datos import normalizar

LEYENDA = "BORRADOR GENERADO POR LICIT-IQ — REQUIERE REVISIÓN Y FIRMA DE LA EMPRESA"

_PLANTILLAS = {
    "facultades": (
        "MANIFIESTO DE FACULTADES SUFICIENTES",
        "Yo, {representante}, en mi carácter de representante legal de {razon_social}, "
        "manifiesto bajo protesta de decir verdad que cuento con facultades suficientes para "
        "comprometerme por mi representada en el procedimiento {convocatoria} ({titulo})."),
    "no_impedimento": (
        "ESCRITO DE NO ENCONTRARSE EN SUPUESTOS DE IMPEDIMENTO",
        "{razon_social}, por conducto de su representante legal, manifiesta bajo protesta de decir "
        "verdad que no se encuentra en alguno de los supuestos de impedimento establecidos en la Ley "
        "de Adquisiciones, Arrendamientos y Servicios del Sector Público, para participar en el "
        "procedimiento {convocatoria}. [Verificar y citar el artículo aplicable de la LAASSP vigente]"),
    "integridad": (
        "DECLARACIÓN DE INTEGRIDAD",
        "{razon_social} declara que por sí misma o a través de interpósita persona se abstendrá de "
        "adoptar conductas para que los servidores públicos de {dependencia} induzcan o alteren las "
        "evaluaciones de las proposiciones, el resultado del procedimiento {convocatoria} u otros "
        "aspectos que le otorguen condiciones más ventajosas respecto de los demás participantes."),
    "estratificacion": (
        "MANIFIESTO DE ESTRATIFICACIÓN MIPYME",
        "{razon_social} manifiesta bajo protesta de decir verdad que su estratificación es de "
        "empresa {estratificacion}, para efectos del procedimiento {convocatoria}."),
}


def tipos_disponibles() -> list[str]:
    return list(_PLANTILLAS)


def borrador_escrito(tipo: str, empresa: dict, convocatoria: dict,
                     representante: str = "[NOMBRE DEL REPRESENTANTE LEGAL]") -> dict:
    # La validación de `tipo` y `representante` se realiza en servicio.py antes de llegar aquí.
    # La comprobación interna es un segundo nivel de defensa.
    if tipo not in _PLANTILLAS:
        return {"error": "Tipo de escrito no soportado"}
    titulo, cuerpo = _PLANTILLAS[tipo]
    texto = cuerpo.format(
        representante=representante,
        razon_social=empresa["razon_social"],
        estratificacion=empresa.get("estratificacion", "[ESTRATIFICACIÓN]").lower(),
        convocatoria=convocatoria["id"],
        titulo=convocatoria["titulo"],
        dependencia=convocatoria["dependencia"],
    )
    documento = (f"{LEYENDA}\n\n{convocatoria['dependencia']}\nPresente.\n\n{titulo}\n\n{texto}\n\n"
                 f"[Lugar y fecha]\n\n____________________________\n{representante}\n"
                 f"Representante legal de {empresa['razon_social']}")
    return {"tipo": tipo, "titulo": titulo, "borrador": documento, "requiere_revision": True}


def preguntas_aclaraciones(requisitos: list[dict], convocatoria: dict) -> dict:
    """Detecta requisitos ambiguos y propone preguntas citando la cláusula."""
    reglas = [
        (["similar"], "¿Qué características debe tener un contrato para considerarse 'similar'? "
                      "¿Se aceptan contratos con particulares o solo con entes públicos?"),
        (["fabricante", "distribuidor"], "¿Se acepta carta de distribuidor mayorista o debe ser "
                                         "directamente del fabricante? ¿Debe estar dirigida a la convocante?"),
        (["anexo"], "¿Pueden publicar el anexo referido en formato editable y aclarar las "
                    "especificaciones mínimas de cada partida?"),
        (["garantia de los bienes", "garantia"], "¿La garantía corre a partir de la entrega o de la "
                                                 "aceptación de los bienes?"),
        (["antiguedad no mayor"], "¿La antigüedad del documento se cuenta a la fecha de apertura o "
                                  "a la de publicación?"),
    ]
    preguntas = []
    for r in requisitos:
        n = normalizar(r["descripcion"])
        for claves, pregunta in reglas:
            if any(k in n for k in claves):
                preguntas.append({"clausula": r["clausula"], "pregunta": pregunta})
                break
    return {"convocatoria": convocatoria["id"],
            "fecha_junta": convocatoria.get("junta_aclaraciones"),
            "leyenda": LEYENDA,
            "preguntas": preguntas}
