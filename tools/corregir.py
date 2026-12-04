"""Fix a flat image: erase elements (texture copy + LaMa inpainting) and paste copies of elements.

    python tools/corregir.py entrada.png ediciones.json salida.png [--mascara mascara.png]
    python tools/corregir.py entrada.png --medir x0 y0 x1 y1      # print the texture period of a clean area

ediciones.json (coordinates in pixels of entrada.png, find them with tools/ver.py):
{
  "periodo": 4,                     # optional: horizontal repeat of a regular texture (corduroy wales).
                                    # When set, erased pixels are first filled by copying the same row
                                    # shifted by 2-5 periods; only what can't be copied goes to LaMa.
  "borrar": [
    {"rect": [x0, y0, x1, y1]},                         # erase a box (x1, y1 included)
    {"linea": [[x, y], [x, y], ...], "ancho": 7}        # erase along a polyline (a seam)
  ],
  "copiar": [
    {"desde": [x0, y0, x1, y1], "hacia": [x, y]}        # paste a box of the ORIGINAL image (x1, y1 excluded), top-left at x,y
  ]
}
Order: erase first, then paste. Pasting is how you add/move buttons or any element that already exists.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

import cv2
import numpy as np

from comun import caja, cargar, correr, guardar


def medir(g, x0, y0, x1, y1):
    """Horizontal period of a light texture: first autocorrelation peak, with dark lines clipped out."""
    reg = np.clip(g[y0:y1, x0:x1].astype(np.float32), 150, 255)
    reg -= reg.mean(axis=1, keepdims=True)
    ac = np.array([float((reg[:, :-k] * reg[:, k:]).mean()) for k in range(1, min(40, reg.shape[1] // 2))])
    for i in range(1, len(ac) - 1):  # ac[i] is lag i+1
        if ac[i] > ac[i - 1] and ac[i] >= ac[i + 1]:
            return i + 1
    return None


def copiar_textura(im, g, mask, periodo):
    """Fill masked row runs with the same row shifted by n*periodo where the source is clean."""
    H, W = mask.shape
    rest = mask.copy()
    offs = [s * n * periodo for n in (2, 3, 4, 5) for s in (1, -1)]
    for y in range(H):
        xs = np.flatnonzero(mask[y])
        if xs.size == 0:
            continue
        cuts = np.flatnonzero(np.diff(xs) > 1)
        for a, b in zip(np.r_[xs[0], xs[cuts + 1]], np.r_[xs[cuts], xs[-1]]):
            # a dark line leaving the run sideways crosses the erased element: LaMa redraws the junction
            if (a > 0 and g[y, a - 1] < 150) or (b + 1 < W and g[y, b + 1] < 150):
                continue
            for k in offs:
                if 0 <= a + k and b + k < W and not mask[y, a + k:b + k + 1].any() \
                        and (g[y, a + k:b + k + 1] > 195).all():
                    im[y, a:b + 1] = im[y, a + k:b + k + 1]
                    rest[y, a:b + 1] = 0
                    break
    return rest


def lama(im, mask, device):
    exe = shutil.which("iopaint") or os.path.join(os.path.dirname(sys.executable), "iopaint")
    tmp = tempfile.mkdtemp()
    for d in ("in", "mask", "out"):
        os.makedirs(os.path.join(tmp, d))
    guardar(os.path.join(tmp, "in", "img.png"), im)
    guardar(os.path.join(tmp, "mask", "img.png"), mask)
    correr([exe, "run", "--model=lama", f"--device={device}",
            f"--image={os.path.join(tmp, 'in', 'img.png')}",
            f"--mask={os.path.join(tmp, 'mask', 'img.png')}",
            f"--output={os.path.join(tmp, 'out')}"])
    return cargar(os.path.join(tmp, "out", "img.png"))


ap = argparse.ArgumentParser()
ap.add_argument("entrada")
ap.add_argument("ediciones", nargs="?")
ap.add_argument("salida", nargs="?")
ap.add_argument("--mascara", help="save the erase mask here (for checking)")
ap.add_argument("--medir", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"))
ap.add_argument("--device", default="cpu", help="cpu (default) or mps")
a = ap.parse_args()

orig = cargar(a.entrada)
gray = cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY)
if a.medir:
    print("periodo:", medir(gray, *a.medir))
    sys.exit()
if not (a.ediciones and a.salida):
    ap.error("faltan ediciones.json y salida.png")

with open(a.ediciones, encoding="utf-8") as f:
    ed = json.load(f)
H, W = gray.shape
mask = np.zeros((H, W), np.uint8)
for b in ed.get("borrar", []):
    if "rect" in b:
        x0, y0, x1, y1 = caja([b["rect"][0], b["rect"][1], b["rect"][2] + 1, b["rect"][3] + 1], W, H)
        mask[y0:y1, x0:x1] = 255
    elif "linea" in b:
        pts = np.array(b["linea"], np.int32).reshape(-1, 1, 2)
        cv2.polylines(mask, [pts], False, 255, int(b.get("ancho", 7)))

out = orig.copy()
rest = mask
if ed.get("periodo"):
    rest = copiar_textura(out, gray, mask, int(ed["periodo"]))
n_lama = int((rest > 0).sum())
if n_lama:
    rest = cv2.dilate(rest, np.ones((5, 5), np.uint8))
    out = lama(out, rest, a.device)
for c in ed.get("copiar", []):
    x0, y0, x1, y1 = c["desde"]
    x, y = c["hacia"]
    if min(x0, y0, x, y) < 0 or x1 > W or y1 > H or x + x1 - x0 > W or y + y1 - y0 > H or x1 <= x0 or y1 <= y0:
        sys.exit(f"copiar {c}: la caja o el destino se salen de la imagen ({W}x{H})")
    out[y:y + y1 - y0, x:x + x1 - x0] = orig[y0:y1, x0:x1]
guardar(a.salida, out)
if a.mascara:
    guardar(a.mascara, mask)
print(f"borrado: {int((mask > 0).sum())} px, por textura: {int((mask > 0).sum()) - n_lama}, "
      f"con LaMa: {n_lama}, copias: {len(ed.get('copiar', []))}")
