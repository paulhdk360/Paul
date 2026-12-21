"""Catalogue outils Enedril (sans sommaire) : couverture + fiches techniques choisies.
Usage : python3 fiches_outils/generer_catalogue_outils.py   (depuis la racine du dépôt)"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, io
from pypdf import PdfReader, PdfWriter

W, H = 2480, 3508
F = 'fiches_outils/Police_Ubuntu_Mono/'
ORDRE = ['Overshot', 'TaperTap', 'FishingMagnet', 'RCJB', 'SuperJunkMill', 'Scraper',
         'StringMagnet', 'BumperSub', 'JarZ', 'Intensifier', 'PipeCutter', 'Spear']

def couverture():
    yy = np.linspace(0, 1, H)[:, None, None]
    a = np.array([8, 28, 64]) * (1 - yy) + np.array([0, 92, 184]) * yy
    img = Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = W - 300, H - 1000
    for i, r in enumerate(range(260, 2200, 220)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(120, 200, 255, 34 + (i % 2) * 12), width=6)
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    bd.polygon([(0, 2350), (W, 1750), (W, 2010), (0, 2610)], fill=(0, 194, 255, 46))
    bd.polygon([(0, 2620), (W, 2020), (W, 2060), (0, 2660)], fill=(0, 194, 255, 120))
    img = Image.alpha_composite(img, band)
    lg = Image.open('trames_presentation/v2/logo_blanc_avec_baseline.png').convert('RGBA')
    lw = 1700; lh = int(lg.size[1] * lw / lg.size[0])
    img.alpha_composite(lg.resize((lw, lh), Image.LANCZOS), ((W - lw) // 2, 720))
    d = ImageDraw.Draw(img, 'RGBA')
    fb = ImageFont.truetype(F + 'UbuntuMono-Bold.ttf', 150)
    fr = ImageFont.truetype(F + 'UbuntuMono-Regular.ttf', 74)
    fs = ImageFont.truetype(F + 'UbuntuMono-Regular.ttf', 62)
    def c(y, t, f, fill):
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    d.rectangle([W // 2 - 160, 1350, W // 2 + 160, 1362], fill=(0, 194, 255, 255))
    c(1470, 'TOOL CATALOGUE', fb, (255, 255, 255, 255))
    c(1680, 'Catalogue outils', fr, (190, 225, 255, 255))
    c(1810, 'FISHING · MILLING · JARRING · MAGNETS', fr, (120, 200, 255, 255))
    c(3140, '3 avenue des Lacs, 64140 Lons (France)', fs, (255, 255, 255, 235))
    c(3240, 'info@enedril.fr  ·  +33 (0)5 59 04 50 45  ·  www.enedril.com', fs, (255, 255, 255, 235))
    buf = io.BytesIO(); img.convert('RGB').save(buf, 'PDF', resolution=300); buf.seek(0)
    return PdfReader(buf)

w = PdfWriter()
w.append(couverture())
for k in ORDRE:
    w.append(PdfReader(f'fiches_outils/Fiche_technique_{k}.pdf'))
w.add_metadata({'/Title': 'Catalogue outils Enedril'})
with open('fiches_outils/Catalogue_outils_Enedril.pdf', 'wb') as f:
    w.write(f)
print('ok', len(w.pages), 'pages')
