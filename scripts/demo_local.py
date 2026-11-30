"""Demo del flujo completo sin IBM Cloud: python scripts/demo_local.py"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
os.environ.setdefault("LICITIQ_HOY", "2026-11-29")

import servicio  # noqa: E402


def mostrar(titulo, datos):
    print(f"\n{'=' * 70}\n{titulo}\n{'=' * 70}")
    print(json.dumps(datos, ensure_ascii=False, indent=2)[:2500])


mostrar("1. VIGÍA — convocatorias para Papelera del Bajío",
        servicio.buscar_convocatorias(empresa_id="papelera_bajio"))
mostrar("2. ANALISTA — ficha de LA-GTO-2026-0142",
        servicio.extraer_requisitos("LA-GTO-2026-0142"))
mostrar("3. CUMPLIMIENTO — semáforo",
        servicio.evaluar_cumplimiento("LA-GTO-2026-0142", "papelera_bajio"))
mostrar("4. REDACTOR — preguntas para la junta",
        servicio.generar_preguntas_aclaraciones("LA-GTO-2026-0142"))
print(servicio.generar_borrador_escrito("no_impedimento", "LA-GTO-2026-0142", "papelera_bajio")["borrador"])
