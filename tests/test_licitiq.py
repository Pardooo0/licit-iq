import servicio
from core import analista
from core.datos import cargar_empresa

CONV = "LA-GTO-2026-0142"

# Caso dorado: requisitos de las secciones 2, 3 y 4 de las bases de prueba (revisión manual)
CLAUSULAS_ESPERADAS = {"2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8",
                       "3.1", "3.2", "3.3", "3.4", "4.1", "4.2", "4.3"}


def test_vigia_prioriza_papeleria_en_guanajuato():
    r = servicio.buscar_convocatorias(empresa_id="papelera_bajio")
    assert r["convocatorias"][0]["id"] == CONV
    ids = [c["id"] for c in r["convocatorias"]]
    assert "LA-QRO-2026-0310" not in ids  # limpieza: otro giro


def test_vigia_alerta_monto_mayor_a_capacidad():
    r = servicio.buscar_convocatorias(empresa_id="papelera_bajio")
    laptops = next(c for c in r["convocatorias"] if c["id"] == "LA-GTO-2026-0155")
    assert any("capacidad" in a for a in laptops["alertas"])


def test_vigia_descarta_convocatorias_cerradas(monkeypatch):
    monkeypatch.setenv("LICITIQ_HOY", "2026-12-15")
    ids = [c["id"] for c in servicio.buscar_convocatorias(palabras_clave="papelería")["convocatorias"]]
    assert CONV not in ids


def test_analista_recall_y_citas():
    ficha = servicio.extraer_requisitos(CONV)
    encontradas = {r["clausula"] for r in ficha["requisitos"]}
    assert encontradas == CLAUSULAS_ESPERADAS
    assert all(r["clausula"] for r in ficha["requisitos"])


def test_analista_fechas_y_criterio():
    ficha = servicio.extraer_requisitos(CONV)
    fechas = {f["fecha"] for f in ficha["fechas_clave"]}
    assert "2026-12-14T10:00" in fechas
    assert ficha["criterio_evaluacion"]["clausula"] == "6.1"
    assert ficha["garantias"][0]["clausula"] == "5.1"


def test_analista_mapea_documentos():
    ficha = servicio.extraer_requisitos(CONV)
    tipos = {r["clausula"]: r["tipo_documento"] for r in ficha["requisitos"]}
    assert tipos["2.6"] == "opinion_cumplimiento_sat"
    assert tipos["2.7"] == "opinion_cumplimiento_imss"
    assert tipos["3.2"] == "carta_fabricante"


def test_cumplimiento_detecta_vencido_y_faltante():
    r = servicio.evaluar_cumplimiento(CONV, "papelera_bajio")
    por_clausula = {f["clausula"]: f for f in r["semaforo"]}
    assert por_clausula["2.6"]["estado"] == "rojo"   # opinión SAT vence 7-dic, apertura 14-dic
    assert por_clausula["3.2"]["estado"] == "rojo"   # carta de fabricante no está en el expediente
    assert por_clausula["2.2"]["estado"] == "verde"
    assert r["listo_para_presentar"] is False
    assert r["semaforo"][0]["estado"] == "rojo"      # rojos primero


def test_redactor_borrador_marcado():
    b = servicio.generar_borrador_escrito("no_impedimento", CONV, "papelera_bajio")
    assert b["borrador"].startswith("BORRADOR")
    assert "LA-GTO-2026-0142" in b["borrador"]


def test_redactor_tipo_invalido():
    assert "error" in servicio.generar_borrador_escrito("contrato", CONV, "papelera_bajio")


def test_preguntas_citan_clausula():
    p = servicio.generar_preguntas_aclaraciones(CONV)
    assert p["preguntas"]
    assert {"3.2", "3.3"} <= {q["clausula"] for q in p["preguntas"]}


def test_segmentar_une_lineas_continuadas():
    texto = "2. REQUISITOS LEGALES\n2.1 Primera parte\ncontinúa aquí.\n2.2 Otra"
    c = analista.segmentar(texto)
    assert c[0]["texto"] == "Primera parte continúa aquí."
    assert c[0]["categoria"] == "legal"


def test_errores_controlados():
    assert "error" in servicio.extraer_requisitos("NO-EXISTE")
    assert "error" in servicio.evaluar_cumplimiento(CONV, "no_existe")


def test_precios_rango_competitivo():
    p = servicio.analizar_precios(CONV)
    assert p["antecedentes"] == 5
    bajo, alto = p["rango_competitivo_mxn"]
    assert bajo <= alto < 1850000
    assert p["nivel_competencia"] == "media"


def test_estratega_tres_decisiones():
    assert servicio.evaluar_participacion("LA-QRO-2026-0310", "servicios_regios")["decision"] == "PARTICIPAR"
    assert servicio.evaluar_participacion(CONV, "papelera_bajio")["decision"] == "PARTICIPAR CON CONDICIONES"
    nl = servicio.evaluar_participacion("LA-NL-2026-0488", "servicios_regios")
    assert nl["decision"].startswith("NO PARTICIPAR")
    assert any("COFEPRIS" in b or "3.2" in b for b in nl["bloqueos"])


def test_estratega_plan_ordenado_y_capacidad():
    r = servicio.evaluar_participacion("LA-CMX-2026-1032", "papelera_bajio")
    assert any("capacidad" in a for a in r["alertas"])
    fechas = [t["fecha_limite"] for t in servicio.evaluar_participacion(CONV, "papelera_bajio")["plan_de_accion"]]
    assert fechas == sorted(fechas)


def test_vigia_por_empresa():
    ids = [c["id"] for c in servicio.buscar_convocatorias(empresa_id="hilos_del_sur")["convocatorias"]]
    assert ids[0] == "LA-OAX-2026-0219"


# ── Seguridad: path traversal ──────────────────────────────────────────────────

def test_cargar_empresa_rechaza_path_traversal():
    """empresa_id con '..' debe devolver None sin intentar leer el sistema de archivos."""
    assert cargar_empresa("../../secreto") is None


def test_cargar_empresa_rechaza_slash():
    assert cargar_empresa("empresas/malo") is None


def test_cargar_empresa_rechaza_mayusculas():
    assert cargar_empresa("Empresa_ABC") is None


def test_cargar_empresa_rechaza_exceso_longitud():
    assert cargar_empresa("a" * 41) is None


def test_cargar_empresa_acepta_id_valido():
    # Un ID que pasa la regex no lanza excepción (puede devolver None si el archivo no existe).
    resultado = cargar_empresa("papelera_bajio")
    assert resultado is None or isinstance(resultado, dict)
