#!/usr/bin/env python3
"""Tire les photos (img/*.jpg référencées par index.html) façon photocopie de fanzine : noir et blanc
contrasté, grain léger. L'effet est cuit dans un .webp : aucun filtre ni mode de fusion dans la page,
sinon Safari laisse voir au travers des pages qui tournent. Le cadre blanc et le ruban adhésif sont posés
par la feuille de style. Lancer depuis la racine du dépôt, après avoir ajouté les photos."""
import os, re
import numpy as np
from PIL import Image

grain = np.asarray(Image.open('tools/grain.png').convert('L').resize((230, 230), Image.LANCZOS), np.float32) / 255

def tirage(source, sortie, contraste=1.35, force_grain=.3):
    im = Image.open(source).convert('L')
    w, h = im.size
    c = np.asarray(im, np.float32) / 255
    c = np.clip((c - .5) * contraste + .5, 0, 1)
    g = np.tile(grain, (h // 230 + 1, w // 230 + 1))[:h, :w]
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
    # les BD passent aussi en noir et blanc (contraste et grain plus doux pour que les bulles restent lisibles) ;
    # la licence CC BY-SA demande de signaler la retouche dans la légende
    def bd(m):
        figure = m.group(0)
        src = re.search(r'src="(img/[^"]+\.webp)"', figure).group(1)
        if src.endswith('-nb.webp'):
            return figure
        sortie = src[:-5] + '-nb.webp'
        tirage(src, sortie, 1.12, .15)
        os.remove(src)
        print(src, '->', sortie)
        return figure.replace(f'"{src}"', f'"{sortie}"').replace('</figcaption>', ' · passée en noir et blanc</figcaption>')
    page = re.sub(r'<figure class="bd">.*?</figure>', bd, page, flags=re.S)
    open('index.html', 'w').write(page)
