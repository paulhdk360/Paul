# Ajoute les deux visuels du Scraper aux fiches EN et FR : python3 -I ajouter_images_scraper.py
# Vue 3/4 couchée en haut de page ; vue de face debout en bas, à côté du tableau (à la place de l'ancien visuel).
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Emu
def detourer(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    bg = np.median(np.concatenate([a[:5].reshape(-1, 3), a[-5:].reshape(-1, 3), a[:, :5].reshape(-1, 3), a[:, -5:].reshape(-1, 3)]), axis=0)
    alpha = np.clip((np.sqrt(((a - bg) ** 2).sum(2)) - 14) / 40, 0, 1)
    alpha = np.where((a.mean(2) > 150) & ((a.max(2) - a.min(2)) < 25), 0, alpha)       # sol et ombre grise
    img = Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), 'RGBA'); return img.crop(img.getbbox())
haut = detourer('scraper_images/vue_3_4.webp').rotate(90, expand=True); haut.save('scraper_images/_haut.png')
bas = detourer('scraper_images/vue_face.png'); bas.save('scraper_images/_bas.png')
for src in ('Fiche_technique_Scraper.pptx', 'Fiche_technique_Scraper_FR.pptx'):
    P = Presentation(src); s = P.slides[0]
    old = [sh for sh in s.shapes if sh.shape_type == 13][0]; top, H = old.top, old.height; old._element.getparent().remove(old._element)
    L = 4700000; s.shapes.add_picture('scraper_images/_haut.png', Emu(711200), Emu(900000), Emu(L), Emu(int(L * haut.size[1] / haut.size[0])))
    W = int(H * bas.size[0] / bas.size[1]); s.shapes.add_picture('scraper_images/_bas.png', Emu(711200 + (900000 - W) // 2), Emu(top), Emu(W), Emu(H))
    P.save(src)
