#!/usr/bin/env python3
"""Tire les photos (img/*.jpg référencées par index.html) en sépia, avec grain et bords irréguliers.
L'effet est cuit dans un .webp transparent : aucun filtre ni mode de fusion dans la page, sinon Safari
laisse voir au travers des pages qui tournent. Lancer depuis la racine du dépôt, après avoir ajouté les photos."""
import os, re
import numpy as np
from PIL import Image, ImageOps

grain = np.asarray(Image.open('tools/grain.png').convert('L').resize((230, 230), Image.LANCZOS), np.float32) / 255
bords = Image.open('tools/bords.png').getchannel('A')

def tirage(source, sortie, force_grain=.44, marge=0):
    im = Image.open(source).convert('RGB')
    if marge:  # un liseré de la couleur du fond, pour que les bords ne mordent pas sur la signature
        im = im.crop((0, 0, im.width - 3, im.height))  # sans le liseré sombre de la capture
        im = ImageOps.expand(im, marge, im.getpixel((3, 3)))
    w, h = im.size
    c = np.asarray(im, np.float32) / 255
    gris = c @ np.array([.2126, .7152, .0722], np.float32)
    sepia = gris[..., None] * np.array([1.351, 1.203, .937], np.float32)
    c = gris[..., None] + (np.minimum(sepia, 1) - gris[..., None]) * .48
    c = np.clip(((c - .5) * 1.02 + .5) * 1.03, 0, 1)
    g = np.tile(grain, (h // 230 + 1, w // 230 + 1))[:h, :w, None]
    fusion = np.where(c < .5, 2 * c * g, 1 - 2 * (1 - c) * (1 - g))
    c = c + (fusion - c) * force_grain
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
# les BD reçoivent le même effet (grain plus léger pour que les bulles restent lisibles) ;
# la licence CC BY-SA demande de signaler la retouche dans la légende
def bd(m):
    figure = m.group(0)
    src = re.search(r'src="(img/[^"]+\.webp)"', figure).group(1)
    if src.endswith('-sepia.webp'):
        return figure
    sortie = src[:-5] + '-sepia.webp'
    tirage(src, sortie, .28, 18)
    os.remove(src)
    print(src, '->', sortie)
    return figure.replace(f'"{src}"', f'"{sortie}"').replace('</figcaption>', ' · teinte sépia et bords retouchés</figcaption>')

page = re.sub(r'<figure class="bd">.*?</figure>', bd, page, flags=re.S)
open('index.html', 'w').write(page)
