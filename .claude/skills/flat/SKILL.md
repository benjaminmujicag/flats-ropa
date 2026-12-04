---
name: flat
description: Convierte un boceto de ropa hecho a mano en un flat técnico (delantero y espalda en línea negra) y su ficha técnica para el taller; guarda cada prenda por separado y muestra el catálogo. Úsala cuando ella traiga un boceto, una imagen de Gemini para corregir, quiera retomar una prenda, pida "muéstrame mis prendas", "pasar a flat", "arreglar el dibujo", "vectorizar" o "ficha técnica".
---

# Boceto → flat técnico

Antes de corregir una imagen por primera vez, mira `ejemplos/demo/`: imagen con errores, `ediciones.json` que los corrige y resultado.

Activa el entorno con `source .venv/bin/activate`.

**Orden de la carpeta de la prenda:** en `$T/` solo van los entregables y las fuentes: `boceto.png`, `referencia.jpg`, `prompt.md`, `gemini*.png`, `ediciones.json`, `final.png`, `antes-despues.png`, `prenda.md`, `ficha-tecnica.md` y, si se vectoriza, `3-final.svg`. Todo lo intermedio (zooms, máscaras, comparaciones de prueba, `1-corregida.png`, `2-x4.png`) va en `$T/tmp/` (`mkdir -p $T/tmp`). Corre los comandos **siempre desde la raíz del proyecto**. En los ejemplos, `T` es la carpeta de la prenda: `T=trabajos/<prenda>`.

**Prioridad:** que el diseño quede lo mejor posible. El flat final es un PNG corregido; vectorizar es opcional (paso 6).

## 0. Cada prenda por separado
Ella abre una conversación nueva por prenda. Todo lo de una prenda vive en su carpeta, así cualquier conversación puede retomarla.
- **Prenda nueva:** crea `trabajos/<nombre-corto>/` (minúsculas y guiones, p. ej. `chaqueta-cotele`). Guarda ahí el boceto como `boceto.png` (y la referencia como `referencia.jpg`). Copia `plantillas/prenda.md` como `$T/prenda.md`.
- **Prenda existente** ("sigamos con la chaqueta"): corre `python tools/catalogo.py` para ver las que hay, lee su `prenda.md` y dile en una línea dónde quedó y qué sigue.
- **Mantén `prenda.md` al día** al cerrar cada paso: checklist confirmado, cada intento de Gemini con su decisión, decisiones de ella y estado (`en diseño` → `flat aprobado` → `ficha lista`). Es la memoria de la prenda: lo que no esté ahí se pierde al cambiar de conversación.
- **"Muéstrame mis prendas"** (o similar): corre `python tools/catalogo.py --abrir`. Se abre en su navegador una página con todas sus prendas, su imagen más reciente y su estado. Resume la lista también en el chat.

## Cómo la guías
Ella no es diseñadora ni técnica. Tú llevas la conversación de principio a fin.
- En cada paso dile qué viene y qué tiene que hacer ella.
- Recomienda siempre una opción, con una línea de por qué. Ella confirma o elige otra.
- **Toda pregunta con opciones va con la herramienta `AskUserQuestion`**, que le muestra botones para hacer clic. No escribas opciones (a)/(b) en el texto.
  - Máximo 4 preguntas por llamada, con 2 a 4 opciones cada una. Siempre puede escribir otra respuesta.
  - Pon primero la opción que recomiendas y agrégale " (Recomendado)" al final; explica el porqué en la descripción de la opción, en una línea.
  - `header`: una etiqueta corta (máx. 12 caracteres), por ejemplo "Cuello", "Botones", "Ruedo".
  - Cada pregunta debe entenderse sola: nombra la parte de la prenda ("¿Cuántos botones lleva el delantero del cárdigan?").
  - Si la herramienta no está disponible, haz la pregunta en texto con opciones numeradas.
- Muéstrale imágenes, no descripciones largas.

## 1. Entender el diseño (todavía no generas nada)
- Ella sube el boceto, con o sin descripción. Mira el boceto y devuélvele lo que entendiste en una lista corta: silueta, largo, cuello, cierre (con cuántos botones), mangas, puños, bolsillos, costuras, tela, colores.
  > "Entendí esto: chaqueta recta a la cadera, cuello redondo, 3 botones, dos bolsillos de ribete, espalda lisa, tela de cotelé. ¿Correcto?"
- Pregúntale solo lo que falte o sea ambiguo, con `AskUserQuestion` (botones), por ejemplo:
  > Pregunta: "¿Los bolsillos de la chaqueta llevan tapa?" · header "Bolsillos" · opciones: "Sin tapa, solo ribete (Recomendado)" (descripción: "Es lo que se ve en tu boceto") / "Con tapa".
- Si trae foto de referencia, pregunta qué atributo toma de ella (el punto, el forro, el color). Solo ese atributo, nunca el diseño.
- No sigas hasta que ella confirme la lista. Esa lista es el **checklist** que usarás después.

## 2. Prompt para Gemini
- Llena `plantillas/prompt-flat.md` con el checklist confirmado. El prompt va en inglés; todo lo que le explicas a ella, en español.
- Avísale antes de que vaya a Gemini: el flat técnico sale en **línea negra, sin color**, porque así lo pide un taller; los colores van en la ficha técnica (y, si quiere, en una versión a color aparte).
- Guarda el prompt en `$T/prompt.md` y pásaselo listo para copiar, con los pasos exactos:
  1. abrir gemini.google.com en una conversación **nueva**;
  2. activar "Crear imagen";
  3. adjuntar el boceto (y la referencia, si hay);
  4. pegar el prompt y enviar;
  5. descargar la imagen en el tamaño más grande y subírtela aquí.
- **No** le ofrezcas todavía un segundo prompt: aún no sabes qué va a fallar.
- Guarda lo que ella sube como `$T/gemini.png` (si hay varios intentos: `gemini-2.png`, `gemini-3.png`). Si la imagen es idéntica a una anterior, no la guardes de nuevo ni la cuentes como intento: díselo ("es la misma imagen de antes; ¿la descargaste de la conversación nueva?").

## 3. Revisar y decidir
Compara la imagen con el checklist, punto por punto, haciendo zoom con `tools/ver.py`. Muéstrale el resultado así:
> ✓ cuello · ✓ mangas · ✗ 4 botones (deben ser 3) · ✗ costura en la espalda
> **Recomiendo:** lo arreglo yo, porque son cosas que se cuentan o se borran. ¿Sigo?

Clasifica cada ✗ con esta tabla:

| Tipo de error | Quién lo arregla | Por qué |
|---|---|---|
| **Forma**: silueta, largo, tipo de manga o cuello, proporciones, falta una vista o la prenda es otra | **Gemini**: prompt corregido en conversación nueva | Redibujar una forma desde los píxeles sale mal |
| **Tela dibujada como estampado** | **Gemini** | La tela cubre toda la prenda; no se puede parchar |
| **Conteo o sobras**: botones, costuras, pinzas o texto de más | **Tú**, en la imagen (paso 4) | Gemini cuenta mal: insistirle mete errores nuevos |
| **Falta de simetría** | **Tú** (paso 4) | Es mecánico |
| **Agregar algo chico**: tapa de bolsillo, pespunte, un botón que falta | **Tú**, en la imagen (paso 4) | Gemini cambia otras cosas al agregar |

Reglas de decisión:
- **Silueta que se ve entallada o con forma rara:** antes de llamarlo error de forma, mira si son pinzas o costuras (princesa, laterales) las que la marcan. Si es así, es un error de **sobras**: bórralas tú y vuelve a evaluar. Solo es error de forma si, sin esas líneas, el **contorno exterior** sigue mal.
- **Si hay errores de forma y de conteo mezclados:** primero Gemini (forma), después tú (conteo). Si editas antes, el trabajo se pierde cuando Gemini regenera.
- **Prompt corregido:** parte del prompt anterior y refuerza solo lo que falló, con frases explícitas ("exactly THREE", "NO seam at center back"). Siempre en conversación **nueva**: nunca "arréglalo" en la misma, porque Gemini se desvía.
- **Límite de 2 reintentos en Gemini** por errores de forma. Si al tercer intento sigue mal, cambia de estrategia y explícale por qué. Opciones, en este orden:
  1. simplificar el prompt (menos detalles; los chicos los agregas tú después);
  2. pedir solo el delantero y después la espalda por separado;
  3. tomar el intento más cercano y corregir la forma tú (paso 4; si es mucho redibujo, en el vector, paso 6).
- **Si todo sale ✓ (o después de corregir):** muéstrale la imagen y pregúntale si es lo que imaginaba antes de pasar al paso 5. Puede haber cosas que ella no dijo y que recién al verla quiera cambiar. Clasifícalas con la misma tabla.

## 4. Corregir la imagen
Encuentra coordenadas exactas con zoom y grilla:
`python tools/ver.py $T/gemini.png $T/tmp/ver.png x0 y0 x1 y1 --grilla 10`.
Nunca adivines coordenadas: mira primero.

| Necesito | Herramienta |
|---|---|
| Borrar algo (botón de más, costura que no va) | `corregir.py` → `borrar` (`rect` o `linea`) |
| Tapar con tela limpia | `corregir.py` → `copiar` desde una zona limpia de la misma tela |
| Agregar o mover algo que ya existe en el dibujo (otro botón igual) | `corregir.py` → `copiar` |
| Dejar simétrica una vista | `python tools/simetria.py $T/in.png $T/out.png x0 y0 x1 y1 [--eje auto] [--lado izq\|der]`, con la caja de UNA vista; después restaura lo asimétrico (botones, cruce) con `copiar` |
| Agregar algo **nuevo y simple** (tapa de bolsillo, pespunte) | Dibújalo con OpenCV sobre `tmp/1-corregida.png` (`cv2.line`, `cv2.polylines`, `cv2.circle`), con el mismo grosor y color de las líneas vecinas (míralos con `ver.py`); pespunte = segmentos cortos. LaMa no sirve para agregar |
| Cambiar una forma grande (otro cuello, otra silueta de manga) | Gemini; si ya se agotaron los intentos, vectoriza y redibuja en el SVG (paso 6) |

- Si la tela tiene textura regular (cotelé, canalé), mide el período con `python tools/corregir.py $T/gemini.png --medir x0 y0 x1 y1`, eligiendo una zona limpia. Ponlo en `"periodo"`: así lo borrado se rellena copiando la misma textura y solo los cruces de líneas van a LaMa.
- Para borrar una costura, sigue su recorrido con puntos de `linea` cada 20–40 px y usa `"ancho"` de 7 (en una imagen de unos 1400 px). Corta la línea **antes** de que toque bolsillos o el ruedo; si no, los daña.
- En `borrar.rect` el borde x1, y1 queda incluido; en `copiar.desde`, excluido.
- Corre la corrección:
  `python tools/corregir.py $T/gemini.png $T/ediciones.json $T/tmp/1-corregida.png --mascara $T/tmp/mascara.png`
- Revisa con `python tools/comparar.py $T/gemini.png $T/tmp/1-corregida.png $T/tmp/comp.png x0 y0 x1 y1`, haciendo zoom en cada zona tocada. Itera sobre `ediciones.json` hasta que no queden restos ni cortes.

## 5. Flat final
- **Revisión final obligatoria antes de mostrarle nada:** recorre con `ver.py` (zoom ×3 o más) cada zona que tocaste y además cuello, hombros, sisas, puños, bolsillos y ruedo de ambas vistas. Busca puntos sueltos, manchas grises, restos de costuras borradas y líneas cortadas. Si encuentras algo, corrígelo (agrega a `ediciones.json` y vuelve a correr). Un defecto "casi invisible" también se corrige: el taller lo va a ver impreso.
- Copia la mejor versión como `$T/final.png`: `tmp/1-corregida.png` si hubo correcciones, o la imagen de Gemini si salió perfecta.
- Muéstrale el antes y el después (`python tools/comparar.py $T/gemini.png $T/final.png $T/antes-despues.png`) y pídele su aprobación. Si aprueba, actualiza `prenda.md` a `Estado: flat aprobado`.

## 6. Vectorizar (opcional, solo si hace falta)
No es parte del flujo normal: puede perder algún detalle fino. Hazlo solo si:
- el taller pide un archivo vectorial (SVG, AI, PDF escalable);
- se necesita más resolución (imprimir grande, ampliar detalles);
- hay que redibujar una forma grande que no se resolvió en Gemini.

Si se hace:
```bash
python tools/upscale.py $T/final.png $T/tmp/2-x4.png
python tools/vectorizar.py $T/tmp/2-x4.png $T/3-final.svg
python tools/comparar.py $T/final.png $T/3-final.svg $T/tmp/vector-check.png
```
- Mueve `3-final-preview.png` a `tmp/`. Revisa `tmp/vector-check.png` con zoom. Si se perdió algún detalle que importa, avísale y entrega el PNG.
- `vectorizar.py` deja cada línea como trazo real, con grosor editable, en dos grupos: `textura` (gris) y `lineas` (negro). Si la textura queda cortada o sucia, ajusta `--umbral-textura`; sin textura, usa `--sin-textura`.
- Si solo se necesita más resolución, sin vector, entrega `tmp/2-x4.png` copiado como `$T/final-x4.png`.

Editar el SVG (es texto, lo editas tú). Las coordenadas son ×4 las de `final.png`.
- Piezas nuevas dentro de `<g id="agregados">`: botón `<circle cx cy r fill="#fff" stroke="#000" stroke-width="..."/>`; tapa de bolsillo, un `<path>`.
- Usa los grosores del dibujo: mira los `stroke-width` de `<g id="lineas">`. El más grueso es la silueta; los delgados, las costuras.
- Para borrar un trazo, elimina su `<path>` (ubícalo por coordenadas cercanas). Pespuntes: `stroke-dasharray="12 8"`.
- Revisa cada cambio: `python tools/ver.py $T/3-final.svg $T/tmp/ver.png x0 y0 x1 y1` (caja en coordenadas del SVG).
- PDF para mandar: `/Applications/Inkscape.app/Contents/MacOS/inkscape $T/3-final.svg --export-type=pdf --export-filename=$T/flat.pdf`

## 7. Ficha técnica
- Recién con el flat aprobado ofrece la ficha técnica:
  > "¿Armamos la ficha para el taller? Te voy preguntando las medidas."

  Llena `plantillas/ficha-tecnica.md` preguntándole por bloques (materiales, avíos, medidas, terminaciones), con `AskUserQuestion` cuando haya opciones. Guárdala como `$T/ficha-tecnica.md`. El taller la necesita tanto como el dibujo.
- Al terminar, actualiza `prenda.md` a `Estado: ficha lista`.

## Lo que ya se probó y NO sirve (no lo repitas)
- Real-ESRGAN **anime_6B**: borra el cotelé como si fuera ruido. Usa solo el modelo general (`upscale.py`).
- **ZITS** en vez de LaMa: deja fantasmas de las costuras borradas.
- LaMa para **agregar** cosas: no puede, solo rellena con lo que ve alrededor.
- Corregir en Gemini con varios prompts dentro de la misma conversación: cada vuelta mete errores nuevos.
- potrace: convierte las líneas en formas rellenas y engruesa todo. Si hay que vectorizar, usa `vectorizar.py`.
