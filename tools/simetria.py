"""Make one view of a flat perfectly symmetrical: mirror one half onto the other.

    python tools/simetria.py entrada.png salida.png x0 y0 x1 y1 [--eje auto|X] [--lado izq|der]

x0 y0 x1 y1: box around ONE view (front or back). --eje auto finds the symmetry axis.
--lado: which half is the good one (default izq). Asymmetric details (buttons, overlap, buttonholes)
get mirrored too: restore them afterwards with "copiar" in tools/corregir.py, or mirror only a smaller box.
"""
import argparse

import cv2
import numpy as np

from comun import caja, cargar, guardar

ap = argparse.ArgumentParser()
ap.add_argument("entrada")
ap.add_argument("salida")
ap.add_argument("caja", nargs=4, type=int)
ap.add_argument("--eje", default="auto")
ap.add_argument("--lado", choices=("izq", "der"), default="izq")
a = ap.parse_args()

im = cargar(a.entrada)
x0, y0, x1, y1 = caja(a.caja, im.shape[1], im.shape[0])
if x1 - x0 < 30:
    ap.error("la caja es muy angosta")
dark = (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1] < 140).astype(np.float32)


def score(d, e):
    n = min(e, d.shape[1] - e - 1)
    if n < 10:
        return -1
    return float((d[:, e - n:e] * d[:, e + 1:e + 1 + n][:, ::-1]).sum())


if a.eje == "auto":
    f = min(1.0, 600 / dark.shape[1])
    small = cv2.resize(dark, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    w = small.shape[1]
    e = max(range(w // 3, 2 * w // 3), key=lambda e: score(small, e))
    e = int(e / f)
    eje = x0 + max(range(e - 4, e + 5), key=lambda c: score(dark, c))
    print("eje:", eje)
else:
    eje = int(a.eje)
    if not x0 < eje < x1 - 1:
        ap.error(f"el eje {eje} debe quedar dentro de la caja ({x0}-{x1})")

n = min(eje - x0, x1 - eje - 1)
if a.lado == "izq":
    im[y0:y1, eje + 1:eje + 1 + n] = im[y0:y1, eje - n:eje][:, ::-1]
else:
    im[y0:y1, eje - n:eje] = im[y0:y1, eje + 1:eje + 1 + n][:, ::-1]
guardar(a.salida, im)
