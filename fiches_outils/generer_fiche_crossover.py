# Fiche technique Crossover (XO) : python3 -I generer_fiche_crossover.py  (part de la fiche Scraper pour le gabarit)
import copy, json, re, collections
from pptx import Presentation
from pptx.util import Emu
d = json.load(open('../bl_2027/registre_outils.json'))
g = collections.defaultdict(list)
for r in d:
    if isinstance(r[1], str) and r[1].startswith('XO\n'): g[r[1].split('\n')[1].strip()].append((r[3], r[4]))
rows = []
for k, v in g.items():
    m = re.fullmatch(r'([\d\-/]+)" (REG|IF|EU) Pin x ([\d\-/]+)" (REG|IF|EU) Box', k)
    od = [o for o, l in v if o]; ln = [l for o, l in v if isinstance(l, (int, float)) and l > 0]
    if m and od and ln and len(v) >= 3: rows.append((m, min(od), max(od), min(ln), max(ln)))
fr = lambda s: eval(s.replace('-', '+')) if '-' in s else eval(s)
rows.sort(key=lambda r: (fr(r[0].group(1)), r[0].group(2), fr(r[0].group(3))))
def x(o): return ('%g' % o)
P = Presentation('Fiche_technique_Scraper.pptx'); s = P.slides[0]; S = {sh.shape_id: sh for sh in s.shapes}
for i in (33, 34, 29, 30): S[i]._element.getparent().remove(S[i]._element)
def settext(sh, txt):
    ps = sh.text_frame.paragraphs; lines = txt.split('\n')
    for p in ps[len(lines):]: p._p.getparent().remove(p._p)
    for p, l in zip(ps, lines):
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
        p.runs[0].text = l
S[16].text_frame.paragraphs[0].runs[0].text = 'CROSSOVER'
for r in S[16].text_frame.paragraphs[0].runs[1:]: r._r.getparent().remove(r._r)
settext(S[17], 'CONNECTIONS'); settext(S[18], 'CROSSOVER SUB (XO)')
settext(S[20], 'THREADED SUB THAT JOINS TWO DIFFERENT CONNECTIONS IN THE STRING (E.G. TOOL JOINT TO DRILL PIPE, OR TOOL TO BHA). PIN X BOX OR PIN X PIN VERSIONS, AVAILABLE IN API REG, API IF AND EU THREADS FROM 1-1/4" TO 7-5/8".')
settext(S[21], 'COMMON CONFIGURATIONS (PIN X BOX)')
# table
t = S[22].table; tbl = t._tbl; trs = tbl.tr_lst; tmpl = trs[1]
for tr in trs[1:]: tbl.remove(tr)
ncol = len(t.columns)
for r in rows:
    tr = copy.deepcopy(tmpl); tbl.append(tr)
vals = [[r[0].group(1) + '" ' + r[0].group(2) + ' Pin', r[0].group(3) + '" ' + r[0].group(4) + ' Box', x(r[1]) + ('' if r[1] == r[2] else ' - ' + x(r[2])), '%d - %d' % (r[3], r[4]) if r[3] != r[4] else '%d' % r[3]] for r in rows]
W = [1750000, 1750000, 1300000, 1334095]
t2 = S[22].table
for c, w in zip(t2.columns, W + [0] * 8): c.width = Emu(w)
for c in list(t2.columns)[4:]: c._gridCol.getparent().remove(c._gridCol)
for tr in tbl.tr_lst:
    for tc in tr.tc_lst[4:]: tr.remove(tc)
hdr = ['Pin connection', 'Box connection', 'OD (in)', 'Length (mm)']
def put(cell, v):
    p = cell.text_frame.paragraphs[0]; p.runs[0].text = v
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
for j, h in enumerate(hdr): put(t2.cell(0, j), h)
for i, row in enumerate(vals, 1):
    t2.rows[i].height = Emu(152400)
    for j, v in enumerate(row): put(t2.cell(i, j), v)
end = S[22].top + t2.rows[0].height + 152400 * len(vals)
S[23].top = Emu(end + 60000)
settext(S[23], 'Dimensions in inches (OD) and millimetres (length). Other configurations (EU, HT, PH6, FJWP, FH, FS...) available on request: ID and length depend on the connection pair; ask us for the exact value.')
y = end + 330000
for a, b, txt_h, txt in ((25, 26, 'DESIGN FEATURES', '■ One-piece machined body: no weak joint between the two connections.\n■ Thread and shoulders inspected and gauged before delivery.\n■ Pin x Box, Pin x Pin and Box x Box versions to match any string layout.\n■ Smooth bore for free passage of fluid and balls.'),
                         (27, 28, 'APPLICATIONS', '■ Connect tools and BHA to a drill string with a different connection.\n■ Adapt fishing tools, jars, bumper subs and mills to the pipe in the hole.\n■ Adapt PDM, MWD and directional tools to the string.')):
    pass
S[25].left = Emu(711200); S[25].top = Emu(y); settext(S[25], 'DESIGN FEATURES')
S[26].left = Emu(711200); S[26].top = Emu(y + 200000); S[26].width = Emu(2900000)
settext(S[26], '■ One-piece machined body: no weak joint between the two connections.\n■ Threads and shoulders checked before each job.\n■ Pin x Box, Pin x Pin and Box x Box versions to match any string layout.')
S[27].left = Emu(4089400); S[27].top = Emu(y); settext(S[27], 'APPLICATIONS')
S[28].left = Emu(4089400); S[28].top = Emu(y + 200000)
settext(S[28], '■ Connect tools and BHA to a string with a different connection.\n■ Adapt fishing tools, jars, bumper subs and mills to the pipe in the hole.\n■ Adapt PDM, MWD and directional tools to the string.')
# textes en 2 colonnes, puis les 3 visuels (fond détouré, voir crossover_images/) sur une ligne
for i in (31, 32): S[i]._element.getparent().remove(S[i]._element)
from pptx.util import Pt
from pptx.dml.color import RGBColor
from PIL import Image as _I
GAP = 700000; sc = 0.72 * (6134100 - GAP) / (1021 + 1438); x = 711200 + 1100000; yy = y + 950000
im = _I.open('crossover_images/xo_2.png'); W = 4200000      # Pin x Box en haut de page, au-dessus des bandes bleues
s.shapes.add_picture('crossover_images/xo_2.png', Emu(711200), Emu(900000), Emu(W), Emu(int(W * im.size[1] / im.size[0])))
for k, lab in ((1, 'BOX x BOX'), (3, 'PIN x PIN')):
    im = _I.open('crossover_images/xo_%d.png' % k); w, h = int(im.size[0] * sc), int(im.size[1] * sc)
    tb = s.shapes.add_textbox(Emu(x), Emu(yy), Emu(w), Emu(130000)); tf = tb.text_frame; tf.margin_left = tf.margin_top = tf.margin_bottom = 0
    r = tf.paragraphs[0].add_run(); r.text = lab; r.font.size = Pt(7); r.font.name = 'Ubuntu Mono'; r.font.bold = True; r.font.color.rgb = RGBColor(0x19, 0x4E, 0x9A)
    s.shapes.add_picture('crossover_images/xo_%d.png' % k, Emu(x), Emu(yy + 150000), Emu(w), Emu(h)); x += w + GAP
P.save('Fiche_technique_Crossover.pptx')
print(len(rows), 'lignes', end, y)
