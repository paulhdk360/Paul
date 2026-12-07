# Ajoute les deux visuels du Scraper en haut des fiches EN et FR : python3 -I ajouter_images_scraper.py
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Emu
def detourer(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    bg = np.median(np.concatenate([a[:5].reshape(-1, 3), a[-5:].reshape(-1, 3), a[:, :5].reshape(-1, 3), a[:, -5:].reshape(-1, 3)]), axis=0)
    alpha = np.clip((np.sqrt(((a - bg) ** 2).sum(2)) - 14) / 40, 0, 1)
    alpha = np.where((a.mean(2) > 150) & ((a.max(2) - a.min(2)) < 25), 0, alpha)       # sol et ombre grise
    img = Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), 'RGBA'); return img.crop(img.getbbox()).rotate(90, expand=True)
imgs = []
for i, f in enumerate(('scraper_images/vue_3_4.webp', 'scraper_images/vue_face.png')):
    out = f'scraper_images/_h{i}.png'; detourer(f).save(out); imgs.append(out)
for src in ('Fiche_technique_Scraper.pptx', 'Fiche_technique_Scraper_FR.pptx'):
    P = Presentation(src); s = P.slides[0]; L, X, y = 4700000, 711200, 620000
    for out in imgs:
        w, h = Image.open(out).size; H = int(L * h / w); s.shapes.add_picture(out, Emu(X), Emu(y), Emu(L), Emu(H)); y += H + 120000
    P.save(src)
