"""Side-by-side before/after of two images (PNG or SVG), optionally zoomed into a box.

    python tools/comparar.py antes.png despues.svg salida.png [x0 y0 x1 y1]

The box is in coordinates of "antes"; "despues" is scaled to the same size first (so an x4 upscale works).
"""
import argparse

import cv2
import numpy as np

from comun import caja, cargar, guardar

ap = argparse.ArgumentParser()
ap.add_argument("antes")
ap.add_argument("despues")
ap.add_argument("salida")
ap.add_argument("caja", nargs="*", type=int)
a = ap.parse_args()

A = cargar(a.antes)
H, W = A.shape[:2]
B = cv2.resize(cargar(a.despues, ancho=W * 4 if a.despues.lower().endswith(".svg") else None), (W, H),
               interpolation=cv2.INTER_AREA)
if len(a.caja) not in (0, 4):
    ap.error("la caja son 4 numeros: x0 y0 x1 y1")
x0, y0, x1, y1 = caja(a.caja, W, H) if a.caja else (0, 0, W, H)
z = 700 / (x1 - x0)
pa, pb = (cv2.resize(im[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4) for im in (A, B))
gap = np.full((pa.shape[0], 20, 3), 255, np.uint8)
out = np.hstack([pa, gap, pb])
bar = np.full((40, out.shape[1], 3), 255, np.uint8)
cv2.putText(bar, "ANTES", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
cv2.putText(bar, "DESPUES", (pa.shape[1] + 30, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
guardar(a.salida, np.vstack([bar, out]))
