# -*- coding: utf-8 -*-
"""Mejora clásica (sin descargar modelos) de la foto aeronáutica de 788x524 para usarla a pantalla completa.

1) deja en blanco el cartel con la denominación del programa; 2) limpia el bloqueo y los halos del JPEG con un
filtro guiado (conserva bordes); 3) amplía x2 con Lanczos; 4) enfoque a dos escalas y un punto de contraste
local; 5) grano fino monocromo, que disimula la falta de detalle real. Guarda también un antes/después.
"""
import statistics
import numpy as np
from PIL import Image, ImageFilter

R = 'C:/Users/JaviJ/Documents/twinsol-web/'
S = 'C:/Users/JaviJ/AppData/Local/Temp/claude/C--Users-JaviJ-Documents-liquidaciones-asotrans/4075cc51-ffed-45dc-a682-42ae67bd5ae0/scratchpad/'

a = Image.open(R + '.notas/originales/industria-aeronautica-original.jpg').convert('RGB')
caja = (176, 114, 205, 151)
px = [a.getpixel((x, y)) for x in range(caja[0], caja[2]) for y in range(caja[1], caja[3])]
claros = [p for p in px if sum(p) / 3 > 195] or px
fondo = tuple(int(statistics.median(c[i] for c in claros)) for i in range(3))
a.paste(Image.new('RGB', (caja[2] - caja[0], caja[3] - caja[1]), fondo), caja[:2])
zona = (caja[0] - 3, caja[1] - 3, caja[2] + 3, caja[3] + 3)
a.paste(a.crop(zona).filter(ImageFilter.GaussianBlur(0.6)), zona[:2])


def caja_media(x, r):
    """Media en ventana (2r+1)^2 con sumas acumuladas; bordes replicados."""
    p = np.pad(x, ((r + 1, r), (r + 1, r)), mode='edge')
    c = p.cumsum(0).cumsum(1)
    n = 2 * r + 1
    return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / (n * n)


def guiado(guia, src, r, eps):
    mI, mp = caja_media(guia, r), caja_media(src, r)
    cov = caja_media(guia * src, r) - mI * mp
    var = caja_media(guia * guia, r) - mI * mI
    k = cov / (var + eps)
    b = mp - k * mI
    return caja_media(k, r) * guia + caja_media(b, r)


im = np.asarray(a, dtype=np.float64) / 255.0
luma = im @ np.array([0.299, 0.587, 0.114])
limpio = np.stack([guiado(luma, im[..., c], 2, 0.0012) for c in range(3)], axis=-1)
limpio = np.clip(limpio, 0, 1)

grande = Image.fromarray((limpio * 255 + 0.5).astype(np.uint8)).resize((1600, round(524 * 1600 / 788)), Image.LANCZOS)
g = np.asarray(grande, dtype=np.float64)


def desenfoque(arr, radio):
    return np.asarray(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radio)), dtype=np.float64)


fino, medio, amplio = desenfoque(g, 1.1), desenfoque(g, 3.0), desenfoque(g, 36)
res = g + 0.85 * (g - fino) + 0.30 * (g - medio) + 0.10 * (g - amplio)
rng = np.random.default_rng(20261223)
grano = rng.normal(0, 2.4, size=res.shape[:2])
grano = np.asarray(Image.fromarray(np.clip(grano * 12 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float64)
res = res + ((grano - 128) / 12 * 1.6)[..., None]
final = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8))
final.save(R + 'img/industria-aeronautica.jpg', quality=82, optimize=True, progressive=True)
import os
print('industria-aeronautica.jpg', final.size, os.path.getsize(R + 'img/industria-aeronautica.jpg') // 1024, 'KB')

# antes/después: ampliación simple frente al resultado, dos zonas
simple = a.resize(final.size, Image.LANCZOS)
hoja = Image.new('RGB', (1500, 1010), '#222')
for n, (x, y) in enumerate(((520, 420), (980, 300))):
    cajita = (x, y, x + 740, y + 495)
    hoja.paste(simple.crop(cajita), (5, 5 + n * 505))
    hoja.paste(final.crop(cajita), (755, 5 + n * 505))
hoja.save(S + 'aero-antes-despues.png')
print('comparativa lista')
