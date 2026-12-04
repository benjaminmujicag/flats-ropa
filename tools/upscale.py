"""Upscale an image x4 with Real-ESRGAN (general model; keeps fabric texture lines).

    python tools/upscale.py entrada.png salida.png [--device cpu|mps]

Do NOT switch to the anime model: it erases corduroy/knit lines as if they were noise.
"""
import argparse

import torch
from iopaint.plugins.realesrgan import RealESRGANUpscaler

from comun import cargar, guardar

ap = argparse.ArgumentParser()
ap.add_argument("entrada")
ap.add_argument("salida")
ap.add_argument("--device", default="cpu")
a = ap.parse_args()

up = RealESRGANUpscaler("realesr-general-x4v3", torch.device(a.device))
out = up.forward(cargar(a.entrada), 4)
guardar(a.salida, out)
print("tamano:", out.shape[1], "x", out.shape[0])
