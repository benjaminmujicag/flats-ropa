"""Build trabajos/catalogo.html: one card per garment (latest image, name and status), to see all her designs.

    python tools/catalogo.py [--abrir]

Image per garment, first that exists: final.png, 1-corregida.png, newest gemini*.png, boceto.*
Status comes from the "Estado:" line of prenda.md.
"""
import argparse
import glob
import html
import os
import re
import subprocess
import sys
from urllib.parse import quote

RAIZ = "trabajos"
IMAGENES = ("final.png", "1-corregida.png")

ap = argparse.ArgumentParser()
ap.add_argument("--abrir", action="store_true", help="open the catalog in the browser")
a = ap.parse_args()


def imagen(d):
    for n in IMAGENES:
        if os.path.exists(os.path.join(d, n)):
            return n
    gem = sorted(glob.glob(os.path.join(d, "gemini*.png")), key=os.path.getmtime)
    if gem:
        return os.path.basename(gem[-1])
    bos = glob.glob(os.path.join(d, "boceto.*"))
    return os.path.basename(bos[0]) if bos else None


def datos(d):
    nombre, estado = os.path.basename(d), "sin ficha"
    p = os.path.join(d, "prenda.md")
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        m = re.search(r"^# (.+)$", txt, re.M)
        nombre = m.group(1).strip() if m else nombre
        m = re.search(r"^Estado:\s*(.+)$", txt, re.M)
        estado = m.group(1).strip() if m else estado
    return nombre, estado


dirs = sorted((d for d in glob.glob(os.path.join(RAIZ, "*")) if os.path.isdir(d)), key=os.path.getmtime, reverse=True)
if not dirs:
    sys.exit("Todavia no hay prendas en trabajos/")
cards = []
for d in dirs:
    nombre, estado = datos(d)
    img = imagen(d)
    rel = f"{os.path.basename(d)}/{img}" if img else ""
    url = html.escape(quote(rel))
    tag = f'<a href="{url}"><img src="{url}"></a>' if img else '<div class="vacio">sin imagen</div>'
    cards.append(f'<div class="card">{tag}<h2>{html.escape(nombre)}</h2><p>{html.escape(estado)}</p></div>')
    print(f"- {nombre}: {estado} ({rel or 'sin imagen'})")

out = os.path.join(RAIZ, "catalogo.html")
with open(out, "w", encoding="utf-8") as f:
    f.write("""<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Mis prendas</title>
<style>body{font-family:-apple-system,Helvetica,sans-serif;margin:24px;background:#fafafa}
h1{font-weight:600}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}
.card{background:#fff;border:1px solid #e5e5e5;border-radius:8px;padding:12px}
.card img{width:100%;height:220px;object-fit:contain;background:#fff}
.card h2{font-size:17px;margin:10px 0 4px}.card p{margin:0;color:#666;font-size:14px}
.vacio{height:220px;display:flex;align-items:center;justify-content:center;color:#aaa}</style>
<h1>Mis prendas</h1><div class="grid">""" + "".join(cards) + "</div></html>")
print("catalogo:", out)
if a.abrir:
    opener = {"darwin": ["open"], "win32": ["cmd", "/c", "start", ""]}.get(sys.platform, ["xdg-open"])
    subprocess.run(opener + [out])
