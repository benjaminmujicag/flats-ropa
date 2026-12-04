# Ejemplo: corregir errores típicos de Gemini

`gemini.png` es un flat genérico, dibujado con código, que trae dos errores típicos de Gemini:
- tiene **4 botones** cuando el diseño pedía 3;
- tiene una **costura en el centro de la espalda** que el diseño no lleva.

`ediciones.json` corrige los dos:
- `periodo: 4`: el cotelé se repite cada 4 px (medido con `--medir`), así que lo borrado se rellena copiando la misma tela;
- `borrar` → `linea`: borra la costura de la espalda, cortando antes del cuello y del ruedo para no dañarlos;
- `copiar`: tapa los botones 2 y 3 con un parche limpio de la misma columna de tela, y después pega una copia del botón 1 en el centro.

Resultado: `final.png`. Comparación: `antes-despues.png`.

Lecciones de casos reales:
- Corta las costuras antes de que toquen bolsillos, cuello o ruedo; si no, los dañan.
- Para sacar un botón, tápalo con `copiar` desde una zona limpia de la misma tela, en las mismas columnas (así la textura calza). `borrar` con LaMa deja una mancha gris.
- Donde la costura borrada cruza otra línea, `corregir.py` deja ese tramo a LaMa, que reconstruye el cruce.
