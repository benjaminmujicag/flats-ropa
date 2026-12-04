# Plantilla de prompt para Gemini

Reemplaza lo que está entre `[ ]`. Borra las líneas que no apliquen. Cada detalle va en una línea propia, con números exactos ("exactly THREE buttons"), porque Gemini cuenta mal.

Si no hay foto de referencia, borra la frase de la referencia.

```
Turn the first attached hand-drawn sketch (a [garment], [front and back / front and side] view on a figure) into a professional technical flat drawing for a tech pack. Draw ONLY the [garment], no other garments. The second attached photo is ONLY a reference for [the single attribute, e.g. "how the lining peeks out at the collar" / "the stitch type"]; ignore its colors, its design and any other garment in it.

STYLE
- Black line art on a plain white background. No color, no shading, no human body, no hanger, no text.
- Thicker outer silhouette, thinner internal seams, fine dashed lines for visible topstitching.
- Garment laid perfectly flat and symmetrical.

LAYOUT
- Three items side by side at the same scale: [garment] FRONT, [garment] BACK, and a circular close-up swatch of the fabric.

GARMENT
- [Fit and length, e.g. "Straight fit, hip length"].
- [Neckline / collar].
- [Closure, with exact count, e.g. "Single-breasted closure with exactly THREE round buttons (chest, mid-front, waist)"].
- [Sleeves and cuffs].
- [Pockets, with type and count].
- [Hem].
- Back: [describe it; if plain, say "one single plain panel with no seams"].
- No seams, darts, pockets or details other than the ones listed.

FABRIC
- [Fabric], drawn only as light, evenly spaced [wale lines / knit stitches] so it reads as fabric, not as a print.
- [Parts in a contrast fabric, e.g. "Collar and cuffs are smooth satin, with no lines"].
- The swatch circle shows a close-up of [fabric].
```

## Versión en color (opcional, en la misma conversación)
```
Now make a color version of the same drawing: [main color and fabric], [contrast parts and color], [buttons/trims]. Keep the line art and everything else identical.
```
