"""Genera dist/licitiq_tools_bundle.py: UN solo archivo con el código de tools/ y los datos de data/.

Así watsonx Orchestrate no depende de subir carpetas ni de instalar librerías.
Uso:
    python scripts/build_bundle.py
    orchestrate tools import -k python -f dist/licitiq_tools_bundle.py
Vuelve a correrlo cada vez que cambies algo en tools/ o data/.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TOOLS, DATA, DIST = RAIZ / "tools", RAIZ / "data", RAIZ / "dist"

# (nombre de módulo, archivo, es_paquete) en orden de dependencia
MODULOS = [
    ("core", "core/__init__.py", True),
    ("core.datos", "core/datos.py", False),
    ("core.validacion", "core/validacion.py", False),
    ("core.vigia", "core/vigia.py", False),
    ("core.analista", "core/analista.py", False),
    ("core.cumplimiento", "core/cumplimiento.py", False),
    ("core.redactor", "core/redactor.py", False),
    ("core.precios", "core/precios.py", False),
    ("core.estratega", "core/estratega.py", False),
    ("granite_client", "granite_client.py", False),
    ("servicio", "servicio.py", False),
]


def main():
    archivos = {p.relative_to(DATA).as_posix(): p.read_text(encoding="utf-8")
                for p in sorted(DATA.rglob("*")) if p.is_file() and p.suffix in (".json", ".txt")}
    fuentes = {nombre: (TOOLS / ruta).read_text(encoding="utf-8") for nombre, ruta, _ in MODULOS}
    paquetes = [n for n, _, es_paq in MODULOS if es_paq]

    tools_src = (TOOLS / "licitiq_tools.py").read_text(encoding="utf-8")
    cuerpo_tools = tools_src.split("import servicio", 1)[1]
    cabecera_tools = tools_src.split("import servicio", 1)[0]

    out = [
        '"""ARCHIVO GENERADO por scripts/build_bundle.py — no editar a mano.',
        'Edita tools/ o data/ y vuelve a generarlo."""',
        "import sys as _sys",
        "import types as _types",
        "",
        f"_ARCHIVOS = {archivos!r}",
        f"_FUENTES = {[(n, fuentes[n]) for n, _, _ in MODULOS]!r}",
        f"_PAQUETES = {paquetes!r}",
        "",
        "_emb = _types.ModuleType('_datos_embebidos')",
        "_emb.ARCHIVOS = _ARCHIVOS",
        "_sys.modules['_datos_embebidos'] = _emb",
        "for _nombre, _src in _FUENTES:",
        "    _m = _types.ModuleType(_nombre)",
        "    _m.__file__ = '<licitiq:' + _nombre + '>'",
        "    if _nombre in _PAQUETES:",
        "        _m.__path__ = []",
        "        _m.__package__ = _nombre",
        "    else:",
        "        _m.__package__ = _nombre.rpartition('.')[0]",
        "    _sys.modules[_nombre] = _m",
        "    exec(compile(_src, _m.__file__, 'exec'), _m.__dict__)",
        "    if '.' in _nombre:",
        "        _padre, _, _hijo = _nombre.rpartition('.')",
        "        setattr(_sys.modules[_padre], _hijo, _m)",
        "",
        "servicio = _sys.modules['servicio']",
        "",
        cabecera_tools.split('"""', 2)[2].strip(),  # imports del ADK
        cuerpo_tools,
    ]
    DIST.mkdir(exist_ok=True)
    destino = DIST / "licitiq_tools_bundle.py"
    destino.write_text("\n".join(out), encoding="utf-8")
    print(f"OK -> {destino} ({len(archivos)} archivos de datos embebidos)")


if __name__ == "__main__":
    main()
