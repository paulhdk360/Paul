"""Ajoute, sur chaque fiche du catalogue outils, un visuel de l'outil AU-DESSUS de la bande bleue.
Usage : python3 -I appliquer_visuels_entete.py <catalogue.pptx> <catalogue.pdf> <dossier_visuels_generes> <dossier_images_extraites> <sortie_sans_extension>
 - images existantes des fiches (corps de page) : remises à l'horizontale et remontées dans l'en-tête ;
 - outils sans image : visuels illustratifs de generer_visuels_entete.py.
Le PDF est complété par superposition (mise en page d'origine inchangée) ; le PPTX reçoit le même visuel (image déplaçable)."""
import sys, io, os
from PIL import Image
from pptx import Presentation
from pptx.util import Pt
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
PPTX, PDF, GEN, EXT, OUT = sys.argv[1:6]
GENMAP = {5: 'circulating-sub', 8: 'venturi-basket', 13: 'section-mill', 14: 'economill', 15: 'junk-mill', 18: 'pilot-mill', 20: 'taper-mill',
          23: 'dtu', 26: 'intensifier', 27: 'jar-z', 28: 'bumper-sub', 29: 'drilling-jar', 40: 'pdm', 42: 'whipstock'}
EXTMAP = {3: 's03_0', 6: 's06_0', 7: 's07_0', 9: 's09_0', 10: 's10_0', 11: 's11_0', 12: 's12_0', 17: 's17_0', 22: 's22_0', 24: 's24_0', 25: 's25_0', 33: 's33_0', 35: 's35_0', 41: 's41_0'}
def load(n):
    if n in GENMAP: return Image.open(os.path.join(GEN, GENMAP[n] + '.png')).convert('RGBA')
    im = Image.open(glob_ext(EXTMAP[n])).convert('RGBA')
    if im.height > im.width * 1.3: im = im.rotate(90, expand=True)      # outil vertical -> horizontal, raccord haut à gauche
    im.thumbnail((900, 900), Image.LANCZOS)
    return im
def glob_ext(stem):
    for e in ('png', 'jpg', 'jpeg'):
        p = os.path.join(EXT, stem + '.' + e)
        if os.path.exists(p): return p
    raise FileNotFoundError(stem)
def place(im):
    """position (x, y, w, h) en points : bas aligné juste au-dessus de la bande (y<=190), logo en haut à droite de la bande libre."""
    ar = im.width / im.height
    w = min(370, 150 * ar); h = w / ar
    if h > 150: h = 150; w = h * ar
    return 60, 188 - h, w, h
specs = {n: place(load(n)) for n in list(GENMAP) + list(EXTMAP)}
prs = Presentation(PPTX); rd = PdfReader(PDF); wr = PdfWriter()
for i, page in enumerate(rd.pages, 1):
    if i in specs:
        im = load(i); x, y, w, h = specs[i]
        buf = io.BytesIO(); im.save(buf, 'PNG'); buf.seek(0)
        ov = io.BytesIO(); c = canvas.Canvas(ov, pagesize=(595, 842))
        c.drawImage(ImageReader(buf), x, 842 - y - h, w, h, mask='auto'); c.save(); ov.seek(0)
        page.merge_page(PdfReader(ov).pages[0])
        buf.seek(0); pic = prs.slides[i - 1].shapes.add_picture(buf, Pt(x), Pt(y), Pt(w), Pt(h)); pic.name = 'Visuel outil (en-tête)'
    wr.add_page(page)
# conserve sommaire cliquable / signets
try:
    wr.append_outline_of(rd)
except Exception: pass
wr.write(OUT + '.pdf'); prs.save(OUT + '.pptx'); print('ok', len(specs), 'visuels')
