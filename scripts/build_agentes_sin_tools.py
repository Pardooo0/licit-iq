"""PLAN B — genera agents_sin_tools/*.yaml para cuando el runtime de herramientas Python de
watsonx Orchestrate no está disponible ("Error getting Python tool status").

En lugar de pedirle al modelo que calcule, ejecuta AQUÍ el mismo código de tools/ y pega sus
RESULTADOS PRECALCULADOS en las instrucciones de cada especialista. Así las respuestas en
Orchestrate coinciden exactamente con lo que devolverían las herramientas.

Uso:
    python scripts/build_agentes_sin_tools.py
    orchestrate agents import -f agents_sin_tools/<agente>.yaml   (los 7)
Para volver a la versión con herramientas: importa otra vez los YAML de agents/.
"""
import json
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
import servicio  # noqa: E402
from core.datos import cargar_convocatorias, cargar_empresa, hoy  # noqa: E402
from core.redactor import LEYENDA, _PLANTILLAS  # noqa: E402

DATA, ORIGEN, DESTINO = RAIZ / "data", RAIZ / "agents", RAIZ / "agents_sin_tools"
CONVS = cargar_convocatorias()
EMPRESAS = sorted(p.stem for p in (DATA / "empresas").glob("*.json"))
CON_BASES = [c["id"] for c in CONVS if c.get("bases")]
m = lambda x: f"${x:,.0f}"  # noqa: E731


def bloque(titulo, cuerpo):
    return f"### {titulo}\n{cuerpo}"


def t_vigia():
    out = []
    for e in EMPRESAS:
        r = servicio.buscar_convocatorias(empresa_id=e)
        filas = [f"- {c['id']} | {c['titulo']} | {c['dependencia']} | {c['entidad']} | {m(c['monto_estimado_mxn'])} | "
                 f"junta {c['junta_aclaraciones'][:16]} | apertura {c['apertura_proposiciones'][:16]} | "
                 f"puntaje {c['puntaje']} | MiPyME: {'sí' if c['exclusiva_mipyme'] else 'no'} | "
                 f"motivos: {', '.join(c['motivos'])} | alertas: {'; '.join(c['alertas']) or 'ninguna'}"
                 for c in r["convocatorias"]]
        out.append(bloque(f"Resultado de buscar_convocatorias para {e} (fecha {r['fecha_consulta']})",
                          "\n".join(filas) or "Sin convocatorias compatibles."))
    out.append(bloque("Todas las convocatorias (para perfiles no registrados)",
                      json.dumps(CONVS, ensure_ascii=False, separators=(",", ":"))))
    return out


def t_cumplimiento():
    out = []
    for e in EMPRESAS:
        compatibles = {c["id"] for c in servicio.buscar_convocatorias(empresa_id=e)["convocatorias"]}
        for c in [x for x in CON_BASES if x in compatibles]:
            r = servicio.evaluar_cumplimiento(c, e)
            filas = [f"- {'🔴' if f['estado']=='rojo' else '🟡' if f['estado']=='amarillo' else '🟢'} [{f['clausula']}] "
                     f"{f['requisito'][:110]} → {f['detalle']}" for f in r["semaforo"]]
            out.append(bloque(f"evaluar_cumplimiento({c}, {e}) — apertura {r['fecha_apertura']} — "
                              f"resumen {r['resumen']} — listo_para_presentar={r['listo_para_presentar']}",
                              "\n".join(filas)))
    out.append("Si piden otra combinación empresa-convocatoria, explica que esa convocatoria no corresponde "
               "al giro de la empresa o que sus bases aún no están cargadas en el prototipo.")
    return out


def t_precios():
    out = []
    for c in CONVS:
        p = servicio.analizar_precios(c["id"])
        if not p.get("antecedentes"):
            out.append(bloque(f"analizar_precios({c['id']})", p.get("mensaje", "")))
            continue
        det = "\n".join(f"  · {d['id']} ({d['entidad']} {d['anio']}): {d['adjudicado_vs_estimado']} del estimado, "
                        f"{d['licitantes']} licitantes, ganó {d['ganador']}" for d in p["detalle"])
        out.append(bloque(f"analizar_precios({c['id']}) — monto estimado {m(c['monto_estimado_mxn'])}",
                          f"rango competitivo {m(p['rango_competitivo_mxn'][0])} – {m(p['rango_competitivo_mxn'][1])}; "
                          f"precio objetivo {m(p['precio_objetivo_mxn'])}; descuento típico {p['descuento_tipico_vs_estimado']}; "
                          f"rango histórico {p['rango_adjudicacion_historico']}; competencia {p['nivel_competencia']} "
                          f"({p['licitantes_promedio']} licitantes promedio); ganadores MiPyME {p['ganadores_mipyme']}; "
                          f"{p['antecedentes']} antecedentes ({p['antecedentes_misma_entidad']} en la misma entidad).\n"
                          f"Recomendación: {p['recomendacion']}\nAntecedentes:\n{det}"))
    return out


def t_estratega():
    out = []
    for e in EMPRESAS:
        compatibles = [c["id"] for c in servicio.buscar_convocatorias(empresa_id=e)["convocatorias"]]
        for c in compatibles:
            r = servicio.evaluar_participacion(c, e)
            plan = "\n".join(f"  · {t['fecha_limite']} [{t['clausula']}] {t['tarea']}"
                             + (f" — {t['motivo']}" if t.get("motivo") else "")
                             + (f" (⚠ {t['riesgo']})" if t.get("riesgo") else "") for t in r["plan_de_accion"])
            out.append(bloque(
                f"evaluar_participacion({c}, {e})",
                f"DECISIÓN: {r['decision']} — puntaje {r['puntaje']}/100 — faltan {r['dias_para_apertura']} días para la apertura\n"
                f"Factores (máx.): ajuste al giro {r['factores']['ajuste_al_giro']}/25, cumplimiento documental "
                f"{r['factores']['cumplimiento_documental']}/30, capacidad financiera {r['factores']['capacidad_financiera']}/20, "
                f"competencia {r['factores']['competencia']}/15, ventaja MiPyME {r['factores']['ventaja_mipyme']}/10\n"
                f"Bloqueos: {'; '.join(r['bloqueos']) or 'ninguno'}\nAlertas: {'; '.join(r['alertas']) or 'ninguna'}\n"
                f"Plan de acción:\n{plan}"))
    out.append("Si piden una combinación empresa-convocatoria que no aparece arriba, explica que la convocatoria "
               "no coincide con el giro de esa empresa y que la recomendación es NO PARTICIPAR.")
    return out


def t_redactor():
    out = [bloque("Plantillas de escritos", "\n\n".join(f"[{k}] {t}\n{c}" for k, (t, c) in _PLANTILLAS.items()))]
    for c in CON_BASES:
        p = servicio.generar_preguntas_aclaraciones(c)
        out.append(bloque(f"generar_preguntas_aclaraciones({c}) — junta {p['fecha_junta']}",
                          "\n".join(f"- [{q['clausula']}] {q['pregunta']}" for q in p["preguntas"])))
    emp = [cargar_empresa(e) for e in EMPRESAS]
    out.append(bloque("Empresas", json.dumps([{k: x[k] for k in ("id", "razon_social", "estratificacion", "entidad", "giro")}
                                             for x in emp], ensure_ascii=False)))
    out.append(bloque("Convocatorias", json.dumps([{k: c[k] for k in ("id", "titulo", "dependencia", "entidad")}
                                                   for c in CONVS], ensure_ascii=False)))
    return out


def t_analista():
    bases = [bloque(f"BASES DE {c['id']}", (DATA / c["bases"]).read_text(encoding="utf-8"))
             for c in CONVS if c.get("bases")]
    return bases + [f"Solo hay bases cargadas para: {', '.join(CON_BASES)}. Para cualquier otra convocatoria di "
                    "que sus bases aún no están cargadas en el prototipo."]


GENERADORES = {
    "licitiq_vigia": t_vigia, "licitiq_analista": t_analista, "licitiq_cumplimiento": t_cumplimiento,
    "licitiq_precios": t_precios, "licitiq_estratega": t_estratega, "licitiq_redactor": t_redactor,
}

COMUN = ("\n\nMODO DATOS INTEGRADOS: en este despliegue no tienes herramientas. Abajo están los RESULTADOS "
         "que esas herramientas devuelven, calculados con el código de Licit-IQ. Cuando las instrucciones "
         "digan que uses una herramienta, toma su resultado de esta sección y preséntalo tal cual (no "
         "recalcules ni cambies cifras, fechas, colores o decisiones). Nunca pidas al usuario documentos "
         "que ya están aquí. No inventes convocatorias, cláusulas ni datos que no aparezcan abajo. "
         f"Todo borrador empieza con: {LEYENDA}.\n\n=== RESULTADOS Y DATOS ===\n")


def main():
    DESTINO.mkdir(exist_ok=True)
    for viejo in DESTINO.glob("*.yaml"):
        viejo.unlink()
    print("Fecha de cálculo:", hoy().isoformat())
    for archivo in sorted(ORIGEN.glob("*.yaml")):
        agente = yaml.safe_load(archivo.read_text(encoding="utf-8"))
        if agente["name"] in GENERADORES:
            agente["instructions"] = (agente["instructions"].strip() + COMUN +
                                      "\n\n".join(GENERADORES[agente["name"]]()))
            agente["tools"] = []
        (DESTINO / archivo.name).write_text(
            yaml.safe_dump(agente, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
        print(f"OK {archivo.name}: {len(agente['instructions']):,} caracteres de instrucciones")


if __name__ == "__main__":
    main()
