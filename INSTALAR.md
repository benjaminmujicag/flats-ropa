# Instalación (Mac)

Instrucciones para Claude Code. Ella no es técnica:
- Antes de cada paso, dile en una línea qué vas a hacer y cuánto tarda.
- Hazlo tú. No le pidas comandos ni que abra la Terminal.
- Si algo falla, explícale el problema en simple y pregúntale antes de probar otra cosa.

Nada de esto pide la contraseña del Mac. Todo es gratis y ocupa unos 3 GB (Python, PyTorch y los modelos). Ella **no** necesita tener Python instalado: uv trae el suyo.

## 1. uv (instala Python y las librerías)
```bash
command -v uv || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

## 2. Entorno con IOPaint y scikit-image
Tarda unos 5 minutos según la conexión.
```bash
export PATH="$HOME/.local/bin:$PATH"   # each Bash call starts fresh: repeat it
uv venv --python 3.12 .venv
uv pip install --python .venv iopaint scikit-image
```
IOPaint trae PyTorch, OpenCV y los modelos LaMa (para borrar) y Real-ESRGAN (para agrandar).

## 3. Verificación
La primera vez descarga los modelos (unos 200 MB).
```bash
source .venv/bin/activate
mkdir -p trabajos/prueba
python tools/corregir.py ejemplos/demo/gemini.png ejemplos/demo/ediciones.json trabajos/prueba/final.png
python tools/comparar.py ejemplos/demo/final.png trabajos/prueba/final.png trabajos/prueba/check.png
python tools/upscale.py trabajos/prueba/final.png trabajos/prueba/x4.png
python tools/vectorizar.py trabajos/prueba/x4.png trabajos/prueba/final.svg
```
- Termina bien si los cuatro comandos corren sin error.
- `trabajos/prueba/check.png` debe mostrar dos chaquetas iguales: 3 botones y espalda sin costura.
- Cada paso tarda menos de 30 segundos en CPU. Usa siempre la CPU (la opción por defecto).

Después, borra `trabajos/prueba/` y dile que quedó listo. Explícale que, para cada diseño nuevo, abre una conversación nueva y escribe "Tengo un boceto nuevo".

## Inkscape (opcional, solo si se va a vectorizar)
Inkscape solo se usa para ver o convertir a PDF los SVG del paso opcional de vectorizar. No lo instales al principio; instálalo la primera vez que haga falta:
1. Pídele que lo descargue desde https://inkscape.org/release/ (versión macOS, el archivo `.dmg` que corresponda a su Mac: Apple Silicon o Intel; revísalo tú con `uname -m`).
2. Ella abre el `.dmg` y arrastra Inkscape a Aplicaciones.
3. Que lo abra una vez desde Aplicaciones. Si macOS avisa que es una app descargada de internet, que apriete "Abrir".

Los scripts lo buscan en `/Applications/Inkscape.app` y `~/Applications/Inkscape.app`.
