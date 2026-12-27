#!/usr/bin/env python3
"""Prépare les photos (img/*.jpg référencées par index.html) : en couleur, avec un grain léger.
L'effet est cuit dans un .webp : aucun filtre ni mode de fusion dans la page, sinon Safari laisse voir
au travers des pages. Les BD (figure.bd) restent telles quelles. Lancer depuis la racine du dépôt."""
import os, re
import numpy as np
from PIL import Image

grain = np.asarray(Image.open('tools/grain.png').convert('L').resize((230, 230), Image.LANCZOS), np.float32) / 255

def tirage(source, sortie, force_grain=.3):
    c = np.asarray(Image.open(source).convert('RGB'), np.float32) / 255
    h, w = c.shape[:2]
    g = np.tile(grain, (h // 230 + 1, w // 230 + 1))[:h, :w, None]
    fusion = np.where(c < .5, 2 * c * g, 1 - 2 * (1 - c) * (1 - g))
    c = c + (fusion - c) * force_grain
    Image.fromarray((c * 255 + .5).astype('uint8')).save(sortie, quality=82, method=5)

if __name__ == '__main__':
    page = open('index.html').read()
    for src in sorted(set(re.findall(r'src="(img/[^"]+\.jpe?g)"', page))):
        sortie = os.path.splitext(src)[0] + '.webp'
        tirage(src, sortie)
        page = page.replace(f'"{src}"', f'"{sortie}"')
        os.remove(src)
        print(src, '->', sortie)
    open('index.html', 'w').write(page)
