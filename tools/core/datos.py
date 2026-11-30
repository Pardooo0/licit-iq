"""Acceso a datos: convocatorias, bases y expedientes.

Busca la carpeta de datos en este orden:
1. Variable de entorno LICITIQ_DATA_DIR
2. tools/_data   (copia que scripts/import_all.sh empaqueta junto con las tools)
3. <repo>/data   (desarrollo local)
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path

_AQUI = Path(__file__).resolve().parent


def data_dir() -> Path:
    candidatos = [
        os.environ.get("LICITIQ_DATA_DIR"),
        _AQUI.parent / "_data",
        _AQUI.parent.parent / "data",
    ]
    for c in candidatos:
        if c and Path(c).is_dir():
            return Path(c)
    raise FileNotFoundError("No se encontró la carpeta de datos de Licit-IQ")


def _embebidos() -> dict | None:
    """En el paquete de una sola pieza (dist/) los datos viajan dentro del código."""
    try:
        from _datos_embebidos import ARCHIVOS
        return ARCHIVOS
    except ImportError:
        return None


def leer_texto(ruta_relativa: str) -> str | None:
    emb = _embebidos()
    if emb is not None:
        return emb.get(ruta_relativa)
    ruta = data_dir() / ruta_relativa
    return ruta.read_text(encoding="utf-8") if ruta.exists() else None


def cargar_fallos() -> list[dict]:
    texto = leer_texto("fallos_historicos.json")
    return json.loads(texto) if texto else []


def cargar_convocatorias() -> list[dict]:
    return json.loads(leer_texto("convocatorias.json"))


def obtener_convocatoria(convocatoria_id: str) -> dict | None:
    cid = convocatoria_id.strip().upper()
    return next((c for c in cargar_convocatorias() if c["id"].upper() == cid), None)


def cargar_bases(convocatoria_id: str) -> str | None:
    conv = obtener_convocatoria(convocatoria_id)
    if not conv or not conv.get("bases"):
        return None
    if conv["bases"].lower().endswith(".pdf"):
        ruta = data_dir() / conv["bases"]
        if not ruta.exists():
            return None
        from pypdf import PdfReader  # import perezoso: solo si hay PDF

        return "\n".join(p.extract_text() or "" for p in PdfReader(ruta).pages)
    return leer_texto(conv["bases"])


_EMPRESA_ID_RE = re.compile(r"^[a-z0-9_]{1,40}$")


def cargar_empresa(empresa_id: str) -> dict | None:
    if not _EMPRESA_ID_RE.match(empresa_id):
        return None
    texto = leer_texto(f"empresas/{empresa_id}.json")
    return json.loads(texto) if texto else None


def normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparar texto en español."""
    sin_acentos = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sin_acentos if not unicodedata.combining(c)).lower()


def a_fecha(valor: str | date | None) -> date | None:
    if valor is None or isinstance(valor, date) and not isinstance(valor, datetime):
        return valor
    if isinstance(valor, datetime):
        return valor.date()
    return datetime.fromisoformat(valor).date()


def hoy() -> date:
    """Permite fijar la fecha en pruebas/demos con LICITIQ_HOY=AAAA-MM-DD."""
    forzada = os.environ.get("LICITIQ_HOY")
    return a_fecha(forzada) if forzada else date.today()
