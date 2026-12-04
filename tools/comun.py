"""Shared helpers: read/write images (non-ASCII paths safe) and render SVG with Inkscape."""
import os
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

INKSCAPE_PATHS = (
    "/Applications/Inkscape.app/Contents/MacOS/inkscape",
    os.path.expanduser("~/Applications/Inkscape.app/Contents/MacOS/inkscape"),
    r"C:\Program Files\Inkscape\bin\inkscape.exe",
)


def inkscape():
    for c in (shutil.which("inkscape"), *INKSCAPE_PATHS):
        if c and os.path.exists(c):
            return c
    sys.exit("Falta Inkscape. Ver INSTALAR.md.")


def correr(cmd):
    """Run an external program; on failure exit showing its stderr (so the cause can be explained)."""
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        sys.exit(f"Fallo: {os.path.basename(cmd[0])} (codigo {r.returncode})\n{r.stderr[-2000:]}")


def caja(c, W, H):
    """Clip a box x0 y0 x1 y1 to the image; exit with a clear message if it is empty."""
    x0, y0, x1, y1 = max(0, c[0]), max(0, c[1]), min(W, c[2]), min(H, c[3])
    if x1 <= x0 or y1 <= y0:
        sys.exit(f"Caja {c} vacia o fuera de la imagen ({W}x{H})")
    return x0, y0, x1, y1


def cargar(ruta, ancho=None):
    """Load PNG/JPG as BGR uint8. SVG files are rendered with Inkscape (white background)."""
    if ruta.lower().endswith(".svg"):
        out = os.path.join(tempfile.mkdtemp(), "render.png")
        cmd = [inkscape(), ruta, "--export-type=png", f"--export-filename={out}",
               "--export-background=white", "--export-background-opacity=1"]
        if ancho:
            cmd.append(f"--export-width={ancho}")
        correr(cmd)
        ruta = out
    data = np.fromfile(ruta, np.uint8)
    im = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
    if im is None:
        sys.exit(f"No pude leer {ruta}")
    return im


def guardar(ruta, im):
    ext = os.path.splitext(ruta)[1] or ".png"
    ok, buf = cv2.imencode(ext, im)
    if not ok:
        sys.exit(f"No pude guardar {ruta}")
    buf.tofile(ruta)
