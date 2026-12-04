"""Centerline vectorizer for flats: every line becomes a real stroke (editable width), not a filled shape.

    python tools/vectorizar.py entrada.png salida.svg [--sin-textura] [--umbral-linea 140] [--umbral-textura 225]

Output SVG groups:
  <g id="textura">  light gray strokes (corduroy wales, knit lines)
  <g id="lineas">   black strokes, grouped by stroke-width
Best input: the x4 upscaled image (tools/upscale.py). Also writes salida-preview.png to check the result.
"""
import argparse
import os

import cv2
import numpy as np
from skimage.morphology import skeletonize

from comun import cargar, guardar

ap = argparse.ArgumentParser()
ap.add_argument("entrada")
ap.add_argument("salida")
ap.add_argument("--sin-textura", action="store_true", help="skip the light texture layer")
ap.add_argument("--umbral-linea", type=int, default=140, help="gray < this = black line")
ap.add_argument("--umbral-textura", type=int, default=225, help="gray < this = texture line")
a = ap.parse_args()

g = cv2.cvtColor(cargar(a.entrada), cv2.COLOR_BGR2GRAY)
H, W = g.shape
s = max(0.25, W / 5504)  # parameters were tuned on a 5504 px wide image
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def trazos(mask, minlen):
    """Skeleton -> list of (points Nx2 as x,y, stroke width)."""
    sk = skeletonize(mask > 0).astype(np.uint8)
    dt = cv2.distanceTransform((mask > 0).astype(np.uint8), cv2.DIST_L2, 3)
    nb = cv2.filter2D(sk, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
    deg = np.where(sk > 0, nb, 0)
    pts = set(zip(*np.nonzero(sk)))
    seen = set()

    def vecinos(p):
        y, x = p
        return [(y + dy, x + dx) for dy, dx in N8 if (y + dy, x + dx) in pts]

    def caminar(a0, b0):
        path = [a0, b0]
        seen.update({(a0, b0), (b0, a0)})
        while deg[path[-1]] == 2:
            nx = [q for q in vecinos(path[-1]) if q != path[-2] and (path[-1], q) not in seen]
            if not nx:
                break
            q = nx[0]
            seen.update({(path[-1], q), (q, path[-1])})
            path.append(q)
            if q == path[0]:
                break
        return path

    paths = []
    for n in [p for p in pts if deg[p] != 2]:
        for q in vecinos(n):
            if (n, q) not in seen:
                paths.append(caminar(n, q))
    for p in pts:  # closed loops (no endpoints or junctions)
        if deg[p] == 2 and not any((p, q) in seen for q in vecinos(p)):
            paths.append(caminar(p, vecinos(p)[0]))
    res = []
    for pth in paths:
        f0, f1 = deg[pth[0]] == 1, deg[pth[-1]] == 1
        if f0 and f1:
            if len(pth) < 4:  # isolated piece (a dash): keep unless tiny
                continue
        elif (f0 or f1) and len(pth) < minlen:  # spur hanging off a junction
            continue
        arr = np.array(pth, np.float32)[:, ::-1]
        res.append((arr, float(np.median([dt[y, x] for y, x in pth])) * 2))
    return res


def simplificar(arr, eps):
    return cv2.approxPolyDP(arr.reshape(-1, 1, 2), eps, False).reshape(-1, 2)


def bezier(p):
    if len(p) < 3:
        return "M%.1f %.1f L%.1f %.1f" % (*p[0], *p[-1])
    P = np.vstack([p[0], p, p[-1]])
    d = "M%.1f %.1f" % tuple(p[0])
    def unit(v):
        n = float(np.hypot(*v))
        return v / n if n else v

    for i in range(1, len(P) - 2):  # Catmull-Rom tangents, handles capped at 1/3 of the segment (no overshoot)
        L = float(np.hypot(*(P[i + 1] - P[i]))) / 3
        c1 = P[i] + unit(P[i + 1] - P[i - 1]) * L
        c2 = P[i + 1] - unit(P[i + 2] - P[i]) * L
        d += " C%.1f %.1f %.1f %.1f %.1f %.1f" % (*c1, *c2, *P[i + 1])
    return d


oscuro = (g < a.umbral_linea).astype(np.uint8)
lineas = trazos(oscuro, int(12 * s))
textura = []
if not a.sin_textura:
    claro = ((g < a.umbral_textura) & (cv2.dilate(oscuro, np.ones((5, 5), np.uint8)) == 0)).astype(np.uint8)
    claro = cv2.morphologyEx(claro, cv2.MORPH_CLOSE, np.ones((max(3, int(15 * s)), 1), np.uint8))
    textura = trazos(claro, int(25 * s))

wmin = 2.0 * s
grupos = {}
preview = np.full((H, W, 3), 255, np.uint8)
tex_w = max(1.0, 2 * s)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       f'<g id="textura" fill="none" stroke="#c8c8c8" stroke-width="{tex_w:.1f}" stroke-linecap="round">']
for arr, _ in textura:
    p = simplificar(arr, 1.5 * s)
    svg.append(f'<path d="{bezier(p)}"/>')
    cv2.polylines(preview, [p.astype(np.int32)], False, (200, 200, 200), max(1, round(tex_w)))
svg.append('</g>')
for arr, w in lineas:
    w = max(wmin, round(w * 2) / 2)
    p = simplificar(arr, 1.2 * s)
    grupos.setdefault(w, []).append(bezier(p))
    cv2.polylines(preview, [p.astype(np.int32)], False, (0, 0, 0), max(1, round(w)), cv2.LINE_AA)
svg.append('<g id="lineas" fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">')
for w, ds in sorted(grupos.items()):
    svg.append(f'<g stroke-width="{w:.1f}">' + "".join(f'<path d="{d}"/>' for d in ds) + '</g>')
svg.append('</g>\n<g id="agregados"></g>\n</svg>')
with open(a.salida, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
guardar(os.path.splitext(a.salida)[0] + "-preview.png", preview)
print(f"lineas: {len(lineas)}, textura: {len(textura)}, grosores: {len(grupos)}")
if not lineas:
    print("AVISO: no se encontraron lineas. Revisa --umbral-linea o si la imagen viene invertida.")
