#!/usr/bin/env python3
"""Pone a trabajar a Antigravity (comando agy) en el curso, por turnos, hasta que la auditoría dé OK.

    python herramientas/lanzar.py                    # muestra qué ejecutaría y no inicia nada
    python herramientas/lanzar.py --ejecutar [--modelo NOMBRE] [--turnos 40] [--sin-permisos]

Quien decide si terminó no es el agente: después de cada turno se comprueban los archivos y, si están todos, se
ejecuta auditar.py. Modelos disponibles: agy models.
Por defecto usa el modo «auto» de Antigravity. --sin-permisos usa --dangerously-skip-permissions: nada se
revisa. Úsalo solo si aceptas ese riesgo.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

from comun import APUNTES, CONFIG, CURSO, LOGS, VERIFICACION, VIDEOS, lecciones

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--ejecutar", action="store_true")
ap.add_argument("--modelo", help="uno de los que muestra «agy models»")
ap.add_argument("--turnos", type=int, default=40, help="máximo de turnos (por defecto 40)")
ap.add_argument("--sin-permisos", action="store_true")
a = ap.parse_args()
claves = [k for k, _ in lecciones()]
n = len(claves)
if not n:
    raise SystemExit("primero ejecuta preparar.py en este curso")
HERR = str(Path(__file__).with_name("doblaje.py"))
FINAL = f"AUDITORIA: {n}/{n} OK, originales intactos o liberados con copia verificada"
INFORME = APUNTES / "INFORME_FINAL.md"
borrado = ("Autorizo eliminar cada original ya doblado y comprobado, solo con la orden «cerrar»."
           if CONFIG["borrar_originales"] else "No se elimina ningún original.")
inicio = (
    f"Lee PLAN_DOBLAJE.md completo y ejecútalo, sin hacerme preguntas: hay que doblar al español las {n} lecciones de "
    f"esta carpeta. {borrado} La traducción la escribes tú, sin API de pago. Los servicios de fondo ya están iniciados. "
    f"Continúa desde lo ya terminado y avanza todo lo que puedas en este turno. El trabajo termina cuando la auditoría "
    f"completa da «{FINAL}» y existe apuntes/INFORME_FINAL.md. No relajes las comprobaciones.")
seguir = ("Todavía no está terminado. Vuelve a leer PLAN_DOBLAJE.md y apuntes/CRITERIOS_TRADUCCION.md, mira el estado con "
          "«python herramientas/doblaje.py estado» y continúa con lo que falta. Situación actual: ")
base = [shutil.which("agy") or "agy"]
base += ["--dangerously-skip-permissions"] if a.sin_permisos else ["--mode", "auto"]
if a.modelo:
    base += ["--model", a.modelo]
print(f"Carpeta: {CURSO}\nOrden: {' '.join(base)} -p \"…\"   (hasta {a.turnos} turnos)\n\n{inicio}\n")
if not a.ejecutar:
    print("No se inició nada. Agrega --ejecutar para comenzar.")
    raise SystemExit
if not shutil.which("agy"):
    raise SystemExit("no se encontró el comando agy; instala la línea de comandos de Antigravity")


def herramienta(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, HERR, *args], cwd=CURSO, capture_output=True, text=True, encoding="utf-8")


def situacion() -> str:
    """'' si todo está terminado y auditado; si no, qué falta."""
    faltan = [k for k in claves if not (VIDEOS / f"{k}_es.mp4").is_file() or not (VERIFICACION / f"{k}.txt").is_file()]
    if faltan:
        return f"faltan {len(faltan)} de {n} lecciones por montar o verificar: {' '.join(faltan[:15])}"
    r = herramienta("auditar")
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / "auditoria_final.log").write_text(r.stdout, encoding="utf-8")
    if r.returncode or FINAL not in r.stdout:
        return "la auditoría falla: " + " | ".join(l for l in r.stdout.splitlines() if "FALLA" in l)[:1500]
    return "" if INFORME.is_file() else "la auditoría da OK; falta escribir apuntes/INFORME_FINAL.md"


estado, iguales = situacion(), 0
for turno in range(1, a.turnos + 1):
    if not estado:
        break
    herramienta("servicios", "iniciar")
    print(f"--- turno {turno} · {time.strftime('%H:%M')} · {estado[:200]}")
    orden = [*base, *(["--continue"] if turno > 1 else []), "-p", inicio if turno == 1 else seguir + estado]
    r = subprocess.run(orden, cwd=CURSO)
    nuevo = situacion()
    iguales = iguales + 1 if nuevo == estado else 0
    estado = nuevo
    if r.returncode or iguales:  # límite de uso, red o turno sin avance: esperar cada vez más
        if iguales >= 8:
            print("Ocho turnos seguidos sin avanzar; me detengo.")
            break
        time.sleep(min(1800, 30 * 2 ** iguales))
herramienta("servicios", "detener")
print("TERMINADO: " + FINAL if not estado else "SIN TERMINAR: " + estado)
raise SystemExit(bool(estado))
