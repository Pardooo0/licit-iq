"""Validación de entradas para las herramientas de Licit-IQ.

Criterios: OWASP ASVS nivel 1.
Todas las funciones devuelven el valor limpio o lanzan ValueError con un mensaje
genérico (sin reflejar el valor recibido) para evitar fuga de información.
"""
from __future__ import annotations

import math
import re

# ── Patrones aceptables ────────────────────────────────────────────────────────

# convocatoria_id: letras, números y guiones, 5-30 chars  (p. ej. "LA-GTO-2026-0142")
_RE_CONV_ID = re.compile(r"^[A-Za-z0-9\-]{5,30}$")

# empresa_id: ya validado en datos.py, pero lo repetimos aquí para la capa de servicio
_RE_EMPRESA_ID = re.compile(r"^[a-z0-9_]{1,40}$")

# tipo de escrito: solo caracteres de palabra (sin espacios ni símbolos)
_RE_TIPO = re.compile(r"^[a-z_]{1,40}$")

# Longitudes máximas para campos de texto libre
_MAX_PALABRAS_CLAVE = 200
_MAX_ENTIDAD = 100
_MAX_REPRESENTANTE = 200

# Patrones de inyección de prompt: instrucciones meta dirigidas al modelo.
# Se usa una ventana de hasta 5 palabras entre el verbo y el sustantivo objetivo
# para capturar variantes como "ignora tus instrucciones" o "ignore all my previous rules".
_PATRONES_INYECCION = re.compile(
    r"(ignore(\s+\S+){0,4}\s+(previous|prior|above|instructions|rules)|"
    r"ignora(\s+\S+){0,4}\s+(instrucciones|reglas)|"
    r"olvida(\s+\S+){0,3}\s+anterior|"
    r"act\s+as\s+|"
    r"you\s+are\s+now|"
    r"system\s*:\s*|"
    r"<\s*system\s*>|"
    r"\[INST\]|"
    r"###\s*instruccion|"
    r"prompt\s*injection)",
    re.IGNORECASE,
)


def _contiene_inyeccion(texto: str) -> bool:
    return bool(_PATRONES_INYECCION.search(texto))


# ── Validadores públicos ───────────────────────────────────────────────────────

def validar_convocatoria_id(valor: str) -> str:
    """Acepta sólo IDs de procedimiento con formato estándar de Compras MX."""
    if not isinstance(valor, str) or not _RE_CONV_ID.match(valor.strip()):
        raise ValueError("convocatoria_id inválido")
    return valor.strip().upper()


def validar_empresa_id(valor: str) -> str:
    """Acepta sólo identificadores de expediente de empresa."""
    if not isinstance(valor, str) or not _RE_EMPRESA_ID.match(valor.strip()):
        raise ValueError("empresa_id inválido")
    return valor.strip()


def validar_tipo_escrito(valor: str) -> str:
    """Acepta sólo nombres de tipo de escrito (alfanumérico/guión_bajo)."""
    if not isinstance(valor, str) or not _RE_TIPO.match(valor.strip()):
        raise ValueError("tipo inválido")
    return valor.strip()


def validar_palabras_clave(valor: str) -> str:
    """Limpia y limita la longitud de palabras_clave."""
    if not isinstance(valor, str):
        raise ValueError("palabras_clave inválido")
    if len(valor) > _MAX_PALABRAS_CLAVE:
        raise ValueError("palabras_clave excede la longitud máxima")
    return valor


def validar_entidad(valor: str) -> str:
    """Limpia y limita la longitud del campo entidad."""
    if not isinstance(valor, str):
        raise ValueError("entidad inválido")
    if len(valor) > _MAX_ENTIDAD:
        raise ValueError("entidad excede la longitud máxima")
    return valor


def validar_representante(valor: str) -> str:
    """Sanitiza el nombre del representante legal.

    - Limita longitud.
    - Rechaza patrones de inyección de prompt.
    """
    if not isinstance(valor, str):
        raise ValueError("representante inválido")
    if len(valor) > _MAX_REPRESENTANTE:
        raise ValueError("representante excede la longitud máxima")
    if _contiene_inyeccion(valor):
        raise ValueError("representante contiene contenido no permitido")
    return valor


def validar_capacidad_mxn(valor: float) -> float:
    """Acepta sólo números finitos no negativos."""
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        raise ValueError("capacidad_max_mxn inválido")
    if math.isnan(valor) or math.isinf(valor) or valor < 0:
        raise ValueError("capacidad_max_mxn debe ser un número no negativo")
    return valor
