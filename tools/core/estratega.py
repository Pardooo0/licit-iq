"""Agente Estratega: decide si conviene participar (go / no-go) y arma un plan de acción fechado.

Combina las salidas de los demás agentes: ajuste al giro (Vigía), requisitos (Analista),
semáforo (Cumplimiento) y competencia/precio (Inteligencia de Precios), más la capacidad
financiera de la empresa y el tiempo real disponible para corregir faltantes.
"""
from __future__ import annotations

import re
from datetime import timedelta

from .datos import a_fecha, normalizar
from .vigia import _similitud, _tokens

# Días hábiles típicos para obtener/renovar cada documento (supuestos del prototipo)
DIAS_TRAMITE = {
    "opinion_cumplimiento_sat": 1, "opinion_cumplimiento_imss": 1, "constancia_situacion_fiscal": 1,
    "identificacion_representante": 15, "carta_fabricante": 7, "certificado_calidad": 10,
    "registro_repse": 20, "registro_sanitario_productos": 90, "plantilla_personal": 30,
    "curriculum_empresa": 2, "estados_financieros": 5,
}
_NUM = {"un": 1, "una": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5}


def _experiencia_requerida(requisitos: list[dict]) -> tuple[int, str] | None:
    for r in requisitos:
        n = normalizar(r["descripcion"])
        if "curriculum" in n and (m := re.search(r"al menos (\w+)", n)):
            v = m.group(1)
            cant = int(v) if v.isdigit() else _NUM.get(v)
            if cant:
                return cant, r["clausula"]
    return None


def evaluar(conv: dict, empresa: dict, ficha: dict | None, semaforo: dict | None,
            precios: dict, hoy) -> dict:
    apertura, junta = a_fecha(conv["apertura_proposiciones"]), a_fecha(conv["junta_aclaraciones"])
    dias_disp = (apertura - hoy).days
    factores, alertas, bloqueos, plan = {}, [], [], []

    sim = _similitud(_tokens(" ".join(empresa["palabras_clave"])), conv)
    factores["ajuste_al_giro"] = round(min(1, sim / 0.6) * 25, 1)

    # Cumplimiento documental
    rojos = [f for f in (semaforo or {}).get("semaforo", []) if f["estado"] == "rojo"]
    amarillos = [f for f in (semaforo or {}).get("semaforo", []) if f["estado"] == "amarillo"]
    if semaforo is None:
        factores["cumplimiento_documental"] = 15
        alertas.append("Bases no cargadas: evaluación preliminar sin revisión documental")
    else:
        factores["cumplimiento_documental"] = max(0, 30 - 8 * len(rojos) - len(amarillos))
    for r in rojos:
        dias = DIAS_TRAMITE.get(r["tipo_documento"], 10)
        limite = apertura - timedelta(days=2)
        tarea = {"fecha_limite": limite.isoformat(), "clausula": r["clausula"],
                 "tarea": f"Resolver: {r['requisito'][:90]}", "motivo": r["detalle"],
                 "dias_tramite_estimados": dias}
        if dias > dias_disp - 2:
            bloqueos.append(f"[{r['clausula']}] {r['detalle']} — el trámite toma ~{dias} días y faltan {dias_disp}")
            tarea["riesgo"] = "NO alcanza a tiempo"
        plan.append(tarea)
    for a in amarillos:
        plan.append({"fecha_limite": (apertura - timedelta(days=3)).isoformat(), "clausula": a["clausula"],
                     "tarea": a["detalle"]})

    # Experiencia
    if ficha and (req := _experiencia_requerida(ficha["requisitos"])):
        cant, cl = req
        tiene = empresa.get("contratos_similares_3_anios", 0)
        if tiene < cant:
            bloqueos.append(f"[{cl}] Se exigen {cant} contrato(s) similar(es); la empresa acredita {tiene}")

    # Capacidad financiera
    monto, fianza = conv["monto_estimado_mxn"], conv["monto_estimado_mxn"] * 0.10
    fin = 0
    if monto <= empresa["capacidad_max_contrato_mxn"]:
        fin += 10
    else:
        alertas.append(f"Monto estimado (${monto:,.0f}) supera la capacidad de contrato (${empresa['capacidad_max_contrato_mxn']:,.0f}); considerar propuesta conjunta")
    if fianza <= empresa.get("capacidad_fianza_mxn", 0):
        fin += 10
    else:
        alertas.append(f"Fianza de cumplimiento ≈ ${fianza:,.0f} supera la capacidad de afianzamiento (${empresa.get('capacidad_fianza_mxn', 0):,.0f})")
    factores["capacidad_financiera"] = fin

    nivel = precios.get("nivel_competencia")
    factores["competencia"] = {"baja": 15, "media": 10, "alta": 5}.get(nivel, 8)
    factores["ventaja_mipyme"] = 10 if conv.get("exclusiva_mipyme") else 4

    puntaje = round(sum(factores.values()), 1)
    if bloqueos or factores["ajuste_al_giro"] < 8:
        decision = "NO PARTICIPAR (por ahora)"
    elif not rojos and puntaje >= 70:
        decision = "PARTICIPAR"
    elif puntaje >= 50:
        decision = "PARTICIPAR CON CONDICIONES"
    else:
        decision = "NO PARTICIPAR (por ahora)"

    if junta >= hoy:
        plan.append({"fecha_limite": (junta - timedelta(days=1)).isoformat(), "clausula": "junta",
                     "tarea": "Enviar preguntas a la junta de aclaraciones (agente Redactor)"})
    if precios.get("precio_objetivo_mxn"):
        plan.append({"fecha_limite": (apertura - timedelta(days=2)).isoformat(), "clausula": "4.x",
                     "tarea": f"Cerrar propuesta económica en el rango ${precios['rango_competitivo_mxn'][0]:,.0f} – ${precios['rango_competitivo_mxn'][1]:,.0f}"})
    plan.append({"fecha_limite": apertura.isoformat(), "clausula": "apertura",
                 "tarea": "Firmar electrónicamente y presentar la proposición en Compras MX (lo hace la empresa)"})
    plan.sort(key=lambda t: t["fecha_limite"])

    return {"convocatoria": conv["id"], "empresa": empresa["razon_social"],
            "decision": decision, "puntaje": puntaje, "factores": factores,
            "dias_para_apertura": dias_disp, "bloqueos": bloqueos, "alertas": alertas,
            "rojos": len(rojos), "amarillos": len(amarillos), "plan_de_accion": plan}
