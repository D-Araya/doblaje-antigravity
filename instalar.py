#!/usr/bin/env python3
"""Instala el complemento «doblaje» en Antigravity.

    python instalar.py --ver              # muestra qué haría
    python instalar.py                    # copia a ~/.gemini/config/plugins/doblaje
    python instalar.py --destino CARPETA  # otra ubicación

Si ya existe una versión, se mueve a la carpeta plugin-backups. No se elimina nada.
"""
import argparse
import shutil
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PARTES = ["plugin.json", "README.md", "motor", "plantillas", "skills"]

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--destino", type=Path, default=Path.home() / ".gemini" / "config" / "plugins" / "doblaje")
ap.add_argument("--ver", action="store_true")
a = ap.parse_args()
destino = a.destino.expanduser().resolve()
if destino == AQUI or destino.is_relative_to(AQUI) or AQUI.is_relative_to(destino):
    raise SystemExit("el destino no puede ser esta misma carpeta")
if destino.exists() and '"doblaje"' not in ((destino / "plugin.json").read_text(encoding="utf-8")
                                            if (destino / "plugin.json").is_file() else ""):
    raise SystemExit(f"{destino} existe y no es este complemento; elige otro destino")
respaldo = destino.parent.parent / "plugin-backups" / f"doblaje-{time.strftime('%Y%m%d-%H%M%S')}"
print(f"Destino: {destino}")
if destino.exists():
    print(f"La versión actual se moverá a: {respaldo}")
if a.ver:
    print("No se escribió nada.")
    raise SystemExit
if destino.exists():
    respaldo.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(destino), str(respaldo))
destino.mkdir(parents=True)
for p in PARTES:
    if (AQUI / p).is_dir():
        shutil.copytree(AQUI / p, destino / p, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        shutil.copy2(AQUI / p, destino / p)
print("Instalado. Reinicia Antigravity para usarlo.")
