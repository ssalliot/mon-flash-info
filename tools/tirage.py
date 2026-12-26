#!/usr/bin/env python3
"""Tire les photos (img/*.jpg référencées par index.html) en sépia, avec grain et bords irréguliers.
L'effet est cuit dans un .webp transparent : aucun filtre ni mode de fusion dans la page, sinon Safari
laisse voir au travers des pages qui tournent. Lancer depuis la racine du dépôt, après avoir ajouté les photos."""
import os, re
import numpy as np
from PIL import Image

grain = np.asarray(Image.open('tools/grain.png').convert('L').resize((230, 230), Image.LANCZOS), np.float32) / 255
bords = Image.open('tools/bords.png').getchannel('A')

def tirage(source, sortie):
    im = Image.open(source).convert('RGB')
    w, h = im.size
    c = np.asarray(im, np.float32) / 255
    gris = c @ np.array([.2126, .7152, .0722], np.float32)
    sepia = gris[..., None] * np.array([1.351, 1.203, .937], np.float32)
    c = gris[..., None] + (np.minimum(sepia, 1) - gris[..., None]) * .48
    c = np.clip(((c - .5) * 1.02 + .5) * 1.03, 0, 1)
    g = np.tile(grain, (h // 230 + 1, w // 230 + 1))[:h, :w, None]
    fusion = np.where(c < .5, 2 * c * g, 1 - 2 * (1 - c) * (1 - g))
    c = c + (fusion - c) * .44
    c *= np.array([247, 242, 230], np.float32) / 255  # les blancs prennent la teinte du papier
    out = Image.fromarray((c * 255 + .5).astype('uint8'))
    out.putalpha(bords.resize((w, h), Image.LANCZOS))
    out.save(sortie, quality=82, method=5)

page = open('index.html').read()
for src in sorted(set(re.findall(r'src="(img/[^"]+\.jpe?g)"', page))):
    sortie = os.path.splitext(src)[0] + '.webp'
    tirage(src, sortie)
    page = page.replace(f'"{src}"', f'"{sortie}"')
    os.remove(src)
    print(src, '->', sortie)
open('index.html', 'w').write(page)
