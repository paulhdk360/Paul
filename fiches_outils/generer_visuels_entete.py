"""Visuels illustratifs d'outils (rendu bleu acier, style des fiches Enedril) pour l'en-tête des fiches du catalogue.
Usage : python3 -I generer_visuels_entete.py <dossier_sortie>
Chaque outil = un profil de révolution (segments rayon/longueur) + éléments (lames, buses, couteaux…). Visuels ILLUSTRATIFS, pas des photos."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
S = 4                                   # sur-échantillonnage
PAL = {  # nuance : (ombre, base, lumière)
    'steel': ((12, 40, 96), (24, 92, 176), (170, 220, 250)),
    'light': ((30, 80, 150), (70, 150, 220), (225, 244, 255)),
    'dark':  ((8, 20, 40), (24, 44, 78), (120, 150, 190)),
    'carb':  ((30, 30, 34), (84, 88, 96), (200, 205, 215)),
}
def shade(u, pal, spec=1.0):
    sh, ba, li = [np.array(c, float) for c in PAL[pal]]
    nz = np.sqrt(np.clip(1 - u * u, 0, 1)); d = np.clip(-0.55 * u + 0.85 * nz, 0, 1)
    t = d[..., None]; col = np.where(t < .55, sh + (ba - sh) * (t / .55), ba + (li - ba) * ((t - .55) / .45) * .7)
    sp = np.clip(-0.9 * u + 0.4 * nz, 0, 1) ** 14 * 140 * spec
    return np.clip(col + sp[..., None], 0, 255)
class Tool:
    def __init__(s, L=1000, H=330):
        s.W, s.H, s.L = L * S, H * S, L * S; s.cy = s.H // 2
        s.img = np.zeros((s.H, s.W, 4), float); s.parts = []
    def seg(s, x0, x1, r0, r1=None, pal='steel', ridges=0, cy=None, tilt=0):
        r1 = r0 if r1 is None else r1; x0, x1 = int(x0 * S), int(x1 * S); cy = s.cy if cy is None else cy * S
        xs = np.arange(x0, x1); r = (r0 + (r1 - r0) * (xs - x0) / max(1, x1 - x0 - 1)) * S
        ys = np.arange(s.H)[:, None]; u = (ys - cy) / r[None, :]; m = np.abs(u) <= 1
        col = shade(np.clip(u, -1, 1), pal)
        if ridges: col = col * (0.78 + 0.22 * np.sin(xs[None, :] / S * ridges))[..., None]
        a = np.clip((1 - np.abs(u)) * r[None, :] * 0.6, 0, 1) * m           # bord anti-aliasé
        blk = s.img[:, x0:x1]; blk[..., :3] = np.where(m[..., None], col, blk[..., :3]); blk[..., 3] = np.maximum(blk[..., 3], a * 255)
        # joint sombre
        s.img[:, x0:x0 + 2 * S, :3] *= 0.6
    def ring(s, x, r, w=3, dark=.5):
        x = int(x * S); r = int(r * S); w *= S
        s.img[s.cy - r:s.cy + r, x:x + w, :3] *= dark
    def poly(s, pts, pal='light', alpha=255):
        im = Image.fromarray(np.clip(s.img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
        sh, ba, li = PAL[pal]; P = [(x * S, y * S) for x, y in pts]
        d.polygon(P, fill=ba + (alpha,)); d.line(P + [P[0]], fill=li + (255,), width=2 * S // 2)
        s.img = np.array(im, float)
    def ell(s, cx, cy, rx, ry, fill=(6, 14, 30, 255), ring=(150, 200, 240, 255)):
        im = Image.fromarray(np.clip(s.img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill, outline=ring, width=S)
        s.img = np.array(im, float)
    def dots(s, x0, x1, ry, n, r=2.2, col=(210, 215, 225, 255)):
        im = Image.fromarray(np.clip(s.img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
        for i in range(n):
            x = x0 + (x1 - x0) * i / max(1, n - 1)
            for sg in (-1, 1):
                y = s.cy / S + sg * ry * (0.55 + 0.3 * ((i % 2)))
                d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col)
        s.img = np.array(im, float)
    def save(s, name, rot=-14, w=1100):
        im = Image.fromarray(np.clip(s.img, 0, 255).astype(np.uint8), 'RGBA')
        bb = im.getbbox(); im = im.crop(bb)
        sh = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(10 * S / 2))
        shadow = Image.new('RGBA', im.size, (10, 30, 70, 0)); shadow.putalpha(a.point(lambda v: int(v * .28)))
        sh.alpha_composite(shadow, (46, 56)); sh.alpha_composite(im, (30, 30))
        sh = sh.rotate(-rot, expand=True, resample=Image.BICUBIC)
        sh = sh.crop(sh.getbbox()); r = w / sh.width
        sh = sh.resize((w, max(1, int(sh.height * r))), Image.LANCZOS); sh.save(os.path.join(OUT, name + '.png'))
        return sh.size
def box(t, x, h=64, L=70):             # raccord femelle (box) : corps plus large + filetage
    t.seg(x, x + L, h, ridges=0); t.ring(x + L, h)
def pin(t, x, r=34, L=70, d=1):         # raccord mâle (pin) : filetage conique
    t.seg(x, x + L, r, r - 8 * d, pal='light', ridges=1.9 * S / S * 7)

def circ_sub():
    t = Tool(); pin(t, 0, 36, 90); t.seg(90, 150, 66); t.seg(150, 760, 78); t.ring(150, 66)
    for x in (300, 420, 540): t.ell(x, t.cy / S + 4, 14, 22)
    t.ring(160, 78); t.ring(750, 78, 4); t.seg(760, 880, 66); pin(t, 880, 38, 120); t.seg(880, 920, 66)
    return t.save('circulating-sub')
def venturi():
    t = Tool(); pin(t, 0, 38, 100); t.seg(100, 170, 70); t.seg(170, 780, 92, pal='steel'); t.ring(170, 92, 4)
    t.seg(780, 960, 92, pal='dark'); t.poly([(780 + i * 36, 165 - 92) for i in (0, 1, 2)] + [(780 + 0 * 36, 73)], pal='light', alpha=0)
    for i in range(7):                                               # dents du sabot
        x = 790 + i * 24; t.poly([(x, 165 - 92), (x + 12, 165 - 120), (x + 24, 165 - 92)], 'light')
        t.poly([(x, 165 + 92), (x + 12, 165 + 120), (x + 24, 165 + 92)], 'light')
    t.ring(600, 92, 3, .6); return t.save('venturi-basket')
def section_mill():
    t = Tool(); pin(t, 0, 36, 100); t.seg(100, 200, 70); t.seg(200, 760, 84); t.ring(200, 84)
    for x0 in (330, 520):                                            # couteaux déployés
        t.poly([(x0, 165 - 84), (x0 + 40, 165 - 160), (x0 + 120, 165 - 160), (x0 + 150, 165 - 84)], 'steel')
        t.poly([(x0, 165 + 84), (x0 + 40, 165 + 160), (x0 + 120, 165 + 160), (x0 + 150, 165 + 84)], 'steel')
        for k in range(6): t.ell(x0 + 50 + k * 14, 165 - 150, 4.5, 4.5, (200, 205, 215, 255), (60, 60, 70, 255)); t.ell(x0 + 50 + k * 14, 165 + 150, 4.5, 4.5, (200, 205, 215, 255), (60, 60, 70, 255))
    t.seg(760, 880, 70); t.seg(880, 940, 36, 28, pal='light', ridges=14); return t.save('section-mill')
def economill():
    t = Tool(); pin(t, 0, 36, 100); t.seg(100, 190, 70); t.seg(190, 700, 86); t.ring(190, 86)
    t.seg(700, 830, 86, 92, pal='carb'); t.seg(830, 880, 92, 70, pal='carb'); t.dots(700, 880, 66, 9, 3.4)
    t.ring(700, 86, 4); return t.save('economill')
def junk_mill():
    t = Tool(); pin(t, 0, 36, 100); t.seg(100, 190, 70); t.seg(190, 640, 90, pal='dark'); t.ring(190, 90)
    t.seg(640, 700, 90, 96, pal='steel'); t.seg(700, 860, 96, pal='carb'); t.dots(700, 860, 70, 10, 3.6); t.ring(640, 90, 4); return t.save('junk-mill')
def pilot_mill():
    t = Tool(); pin(t, 0, 36, 100); t.seg(100, 190, 70); t.seg(190, 560, 80); t.ring(190, 80)
    t.seg(560, 700, 80, 96, pal='steel', ridges=0); t.seg(700, 760, 96, 80, pal='carb'); t.dots(560, 760, 64, 8, 3.4)
    t.seg(760, 940, 28, 18, pal='carb'); t.dots(780, 920, 14, 6, 2.2); return t.save('pilot-mill')
def taper_mill():
    t = Tool(); pin(t, 0, 34, 100); t.seg(100, 190, 66); t.seg(190, 760, 44, 90, pal='steel'); t.seg(190, 760, 44, 90, pal='carb')
    t.img[:, int(190 * S):int(760 * S), 3] *= 1; t.dots(200, 750, 60, 22, 3.0); t.seg(760, 900, 90, 74, pal='steel'); return t.save('taper-mill')
def dtu():
    t = Tool(); pin(t, 0, 36, 100); t.seg(100, 190, 68); t.seg(190, 700, 82); t.ring(190, 82)
    for sg in (-1, 1):
        t.poly([(520, 165 + sg * 82), (560, 165 + sg * 150), (680, 165 + sg * 150), (720, 165 + sg * 82)], 'steel')
        for k in range(5): t.ell(570 + k * 26, 165 + sg * 140, 9, 9, (90, 110, 150, 255), (190, 220, 245, 255))
    t.seg(700, 880, 70, 40, pal='steel'); t.seg(880, 940, 40, 24, pal='carb'); return t.save('dtu')
def intensifier():
    t = Tool(); pin(t, 0, 34, 90); t.seg(90, 170, 60); t.seg(170, 300, 74); t.seg(300, 620, 86, pal='steel'); t.seg(620, 840, 74)
    for x in (320, 600): t.ring(x, 86, 4); t.ring(210, 74, 3); t.seg(840, 940, 60); pin(t, 930, 34, 70); return t.save('intensifier')
def jar_z():
    t = Tool(); pin(t, 0, 34, 90); t.seg(90, 160, 58); t.seg(160, 330, 72); t.seg(330, 700, 90); t.ring(330, 90, 5)
    t.seg(700, 830, 72); t.ring(450, 90, 3); t.ring(560, 90, 3); t.seg(830, 930, 58); pin(t, 925, 34, 75); return t.save('jar-z')
def bumper_sub():
    t = Tool(); pin(t, 0, 34, 90); t.seg(90, 180, 62); t.seg(180, 520, 76); t.seg(520, 780, 54, pal='light'); t.ring(520, 76, 5)
    t.seg(780, 900, 76); t.ring(780, 76, 5); pin(t, 900, 34, 70); return t.save('bumper-sub')
def drilling_jar():
    t = Tool(); pin(t, 0, 34, 90); t.seg(90, 170, 60); t.seg(170, 420, 68); t.seg(420, 600, 84); t.ring(420, 84, 4)
    t.seg(600, 820, 68); t.seg(820, 930, 60); pin(t, 925, 34, 75); return t.save('drilling-jar')
def pdm():
    t = Tool(); pin(t, 0, 36, 90); t.seg(90, 180, 66); t.seg(180, 440, 80, pal='steel'); t.seg(440, 560, 86, pal='dark')
    t.seg(560, 860, 80, pal='steel', cy=165); t.ring(560, 80, 5)
    for x in (620, 760): t.poly([(x, 165 - 80), (x + 24, 165 - 96), (x + 90, 165 - 96), (x + 114, 165 - 80)], 'light')
    t.seg(860, 920, 70); t.seg(920, 960, 36, 30, pal='light', ridges=14); return t.save('pdm')
def whipstock():
    t = Tool(); pin(t, 0, 36, 90); t.seg(90, 170, 64); t.seg(170, 420, 80)
    t.poly([(420, 165 - 80), (940, 165 - 4), (940, 165 + 80), (420, 165 + 80)], 'steel')
    t.poly([(420, 165 - 80), (940, 165 - 4), (940, 165 + 14), (440, 165 - 40)], 'light')   # face concave
    t.poly([(440, 165 + 20), (940, 165 + 40), (940, 165 + 80), (430, 165 + 80)], 'dark', alpha=170)
    t.ell(300, 165, 12, 16); return t.save('whipstock')
for f in (circ_sub, venturi, section_mill, economill, junk_mill, pilot_mill, taper_mill, dtu, intensifier, jar_z, bumper_sub, drilling_jar, pdm, whipstock):
    print(f.__name__, f())
