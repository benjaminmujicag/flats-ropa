"""Zoom into an image (PNG or SVG) with a labeled coordinate grid, to find exact pixel positions.

    python tools/ver.py imagen.png salida.png [x0 y0 x1 y1] [--zoom 3] [--grilla 50]

Grid labels are coordinates of the ORIGINAL image, so they can go straight into ediciones.json.
"""
import argparse

import cv2

from comun import caja, cargar, guardar

ap = argparse.ArgumentParser()
ap.add_argument("imagen")
ap.add_argument("salida")
ap.add_argument("caja", nargs="*", type=int, help="x0 y0 x1 y1 (default: whole image)")
ap.add_argument("--zoom", type=float, default=0, help="default: fit to ~1400 px wide")
ap.add_argument("--grilla", type=int, default=50, help="grid step in original pixels, 0 = none")
a = ap.parse_args()

im = cargar(a.imagen)
H, W = im.shape[:2]
print(f"tamano: {W}x{H}")
if len(a.caja) not in (0, 4):
    ap.error("la caja son 4 numeros: x0 y0 x1 y1")
x0, y0, x1, y1 = caja(a.caja, W, H) if a.caja else (0, 0, W, H)
crop = im[y0:y1, x0:x1]
z = a.zoom or min(4.0, 1400 / max(1, x1 - x0))
out = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST if z >= 1 else cv2.INTER_AREA)
if a.grilla:
    color = (255, 120, 0)
    for gx in range((x0 // a.grilla + 1) * a.grilla, x1, a.grilla):
        px = int((gx - x0) * z)
        cv2.line(out, (px, 0), (px, out.shape[0]), color, 1)
        cv2.putText(out, str(gx), (px + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    for gy in range((y0 // a.grilla + 1) * a.grilla, y1, a.grilla):
        py = int((gy - y0) * z)
        cv2.line(out, (0, py), (out.shape[1], py), color, 1)
        cv2.putText(out, str(gy), (2, py - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
guardar(a.salida, out)
