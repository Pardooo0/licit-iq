import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
os.environ["LICITIQ_HOY"] = "2026-11-29"
os.environ.pop("WATSONX_APIKEY", None)  # las pruebas usan el método heurístico, deterministas
