"""Génère le France Chrono 2027 d'Enedril (un seul onglet).
Usage : python3 generer_chrono.py <dossier_sortie>"""
import sys, os, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L

OUTDIR = sys.argv[1]
VIDE = len(sys.argv) > 2 and sys.argv[2] == 'vide'   # 'vide' : sans les lignes d'exemple (pour reprendre des données réelles)
NAVY, BLUE, CYAN, RED = '08203F', '0A4FA0', '00AEEF', 'E2231A'
INK, MUTED, LINE, INPUT = '0B1B2E', '51647A', 'D5DEE8', 'EAF6FD'
F = 'Calibri'
font = lambda sz=10, b=False, c=INK, i=False: Font(name=F, size=sz, bold=b, color=c, italic=i)
fill = lambda c: PatternFill('solid', start_color=c, end_color=c)
thin = lambda c=LINE: Side(style='thin', color=c)

H = 13                      # ligne des en-têtes
R1, R2 = H + 1, H + 500     # lignes de saisie (formules déjà en place : ne jamais insérer de lignes, écrire dans la première ligne vide)
COLS = [  # (lettre, titre, largeur, type, groupe)
    ('A', 'Réf', 11, 'in', 'D'), ('B', 'Date\ndemande', 10.5, 'date', 'D'), ('C', 'Date\nenvoi', 10.5, 'date', 'D'), ('D', 'Délai\n(j)', 6, 'calc', 'D'),
    ('E', 'Client', 26, 'in', 'C'), ('F', 'Prospect /\nclient', 11, 'list', 'C'), ('G', 'Contact', 20, 'in', 'C'), ('H', 'Puits / rig', 18, 'in', 'C'),
    ('I', 'Job', 17, 'list', 'A'), ('J', 'Prestation', 11, 'list', 'A'), ('K', 'Description', 40, 'in', 'A'), ('L', 'Offre\npar', 8, 'in', 'A'),
    ('M', 'Statut', 13, 'list', 'S'), ('N', 'Date\nrelance', 10.5, 'date', 'S'), ('O', 'À relancer', 11, 'calc', 'S'), ('P', 'Commentaires', 36, 'in', 'S'),
    ('Q', 'Devis', 8, 'link', 'L'), ('R', 'Tool list', 9, 'link', 'L'),
    ('S', 'Nb\nBL', 5, 'in', 'L'), ('T', 'BL 1', 6, 'link', 'L'), ('U', 'BL 2', 6, 'link', 'L'), ('V', 'BL 3', 6, 'link', 'L'), ('W', 'BL 4', 6, 'link', 'L'),
    ('X', 'BL 5', 6, 'link', 'L'), ('Y', 'BL 6', 6, 'link', 'L'), ('Z', 'BL 7', 6, 'link', 'L'), ('AA', 'BL 8', 6, 'link', 'L'),
    ('AB', 'Service\nticket', 9, 'link', 'L'), ('AC', 'Dossier', 9, 'link', 'L')]
# groupes de colonnes : couleur de l'en-tête (palette Enedril : marine, bleu, ciel, ambre, vert)
GROUPS = {'D': ('DEMANDE', '08203F'), 'C': ('CLIENT', '0A4FA0'), 'A': ('AFFAIRE', '0083CB'), 'S': ('SUIVI', 'B7791F'), 'L': ('DOCUMENTS', '2E8B57')}
GBG = {'08203F': 'E3E8EF', '0A4FA0': 'DCE8F5', '0083CB': 'D6EEFB', 'B7791F': 'FBEFD3', '2E8B57': 'DDF3E4'}
PATH = 'Z:\\MUSTANG SERVICES\\12-Clients\\2027\\'   # dossier des affaires sur le serveur : Ctrl + H pour le remplacer dans les formules
LINKS = {'Q': '_Devis.xlsx', 'R': '_ToolList.xlsx', 'AB': '_ServiceTicket.xlsx'}
BLS = {'T': 1, 'U': 2, 'V': 3, 'W': 4, 'X': 5, 'Y': 6, 'Z': 7, 'AA': 8}   # BL n : Réf_BL.xlsx (n = 1), Réf_BL2.xlsx… Réf_BL8.xlsx, visible si « Nb BL » ≥ n
STATUTS = ['A faire', 'En validation', 'Envoyé', 'En attente', 'Gagné', 'Terminé', 'Perdu', 'Annulé']
JOBS = ['Fishing', 'Directional Drilling', 'Opérateurs', 'Serrage / desserrage', 'Fishing + DD', 'Machines', 'Autres']
PREST = ['Rental', 'Sales']

wb = Workbook(); ws = wb.active; ws.title = 'Chrono 2027'; ws.sheet_properties.tabColor = BLUE; ws.sheet_view.showGridLines = False
for l, t, w, k, g in COLS: ws.column_dimensions[l].width = w
LAST = len(COLS)
for r in (1, 2, 3):
    for c in range(1, LAST + 1): ws.cell(r, c).fill = fill(NAVY if r < 3 else CYAN)
ws.row_dimensions[1].height = 32; ws.row_dimensions[2].height = 20; ws.row_dimensions[3].height = 5
ws['A1'] = 'FRANCE CHRONO 2027 · ENEDRIL'; ws['A1'].font = font(18, True, 'FFFFFF'); ws['A1'].alignment = Alignment(vertical='center')
ws['A2'] = 'Un devis = une ligne. Écrire dans la première ligne vide du tableau (ne pas insérer de lignes : toutes les formules sont déjà en place).'
ws['A2'].font = font(10, c='9FD8F5'); ws['A2'].alignment = Alignment(vertical='center')

# --- indicateurs
KPC = {  # accent par indicateur : (fond, texte)
    'Demandes': ('DCE8F5', '0A4FA0'), 'Devis faits': ('DCE8F5', '0A4FA0'), 'À faire / en validation': ('E7E9EE', '4A5668'),
    'En attente': ('FFF1CC', '8A5A00'), 'Gagnés': ('DDF3E4', '0B5A2A'), 'Perdus / annulés': ('FBE3E1', '8A1710'),
    "Durée moy. d'envoi (j)": ('DCE8F5', '0A4FA0'), 'À relancer': ('FFF1CC', '8A5A00'), '% Rental': ('D6EEFB', '0083CB'), '% Sales': ('DDF3E4', '0B5A2A')}
def kpi(col, row, label, formula, fmt='0'):
    taux = label.startswith('Taux')
    bg, fg = ('0A4FA0', 'FFFFFF') if taux else KPC[label]
    ws[f'{col}{row}'] = label; ws[f'{col}{row}'].font = font(8, True, '9FD8F5' if taux else MUTED); ws[f'{col}{row}'].alignment = Alignment(indent=1, vertical='bottom', wrap_text=True)
    ws[f'{col}{row+1}'] = formula; ws[f'{col}{row+1}'].font = font(15, True, fg); ws[f'{col}{row+1}'].number_format = fmt; ws[f'{col}{row+1}'].alignment = Alignment(horizontal='left', indent=1, vertical='center')
    ws[f'{col}{row+1}'].fill = fill(bg); ws[f'{col}{row}'].fill = fill(bg)
    ws[f'{col}{row+1}'].border = Border(bottom=Side(style='medium', color=CYAN if taux else fg))
ST = f'$M${R1}:$M${R2}'
cn = lambda s: f'COUNTIF({ST},"{s}")'
ws.row_dimensions[4].height = 30; ws.row_dimensions[5].height = 26
for c1, c2, lab, f, fmt in (('A', 'A', 'Demandes', f'=COUNTA($A${R1}:$A${R2})', '0'), ('B', 'B', 'Devis faits', f'=COUNT($C${R1}:$C${R2})', '0'),
                            ('C', 'C', 'À faire / en validation', '=' + cn('A faire') + '+' + cn('En validation'), '0'),
                            ('E', 'E', 'En attente', '=' + cn('Envoyé') + '+' + cn('En attente'), '0'), ('F', 'F', 'Gagnés', '=' + cn('Gagné') + '+' + cn('Terminé'), '0'),
                            ('G', 'G', 'Perdus / annulés', '=' + cn('Perdu') + '+' + cn('Annulé'), '0'),
                            ('H', 'H', 'Taux de transformation (gagnés ÷ gagnés + perdus)', f'=IF(({cn("Gagné")}+{cn("Terminé")}+{cn("Perdu")})=0,"",({cn("Gagné")}+{cn("Terminé")})/({cn("Gagné")}+{cn("Terminé")}+{cn("Perdu")}))', '0%'),
                            ('I', 'I', "Durée moy. d'envoi (j)", f'=IFERROR(AVERAGE($D${R1}:$D${R2}),"")', '0.0'),
                            ('J', 'J', 'À relancer', f'=COUNTIF($O${R1}:$O${R2},"⚠*")', '0'),
                            ('K', 'K', '% Rental', f'=IF(COUNTA($J${R1}:$J${R2})=0,"",COUNTIF($J${R1}:$J${R2},"Rental")/COUNTA($J${R1}:$J${R2}))', '0%'),
                            ('L', 'L', '% Sales', f'=IF(COUNTA($J${R1}:$J${R2})=0,"",COUNTIF($J${R1}:$J${R2},"Sales")/COUNTA($J${R1}:$J${R2}))', '0%')):
    kpi(c1, 4, lab, f, fmt)
# --- répartition par type de job
JB = f'$I${R1}:$I${R2}'
WON = lambda: f'(COUNTIFS({ST},"Gagné")+COUNTIFS({ST},"Terminé"))'
ws['A7'] = 'RÉPARTITION PAR TYPE DE JOB'; ws['A7'].font = font(8.5, True, MUTED)
for r, lab in ((8, 'Job'), (9, '% des devis'), (10, '% des gagnés'), (11, 'Taux de transfo.')):
    ws.merge_cells(f'A{r}:D{r}'); ws[f'A{r}'] = lab; ws[f'A{r}'].font = font(8.5, True, NAVY)
    for cc in 'ABCD': ws[f'{cc}{r}'].fill = fill('DCE8F5')
    ws[f'A{r}'].alignment = Alignment(wrap_text=True, vertical='center', indent=1)
for i, job in enumerate(JOBS):
    col = L(5 + i)
    ws[f'{col}8'] = job; ws[f'{col}8'].font = font(8, True, 'FFFFFF'); ws[f'{col}8'].fill = fill(BLUE); ws[f'{col}8'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws[f'{col}9'] = f'=IF(COUNTA({JB})=0,"",COUNTIF({JB},{col}$8)/COUNTA({JB}))'
    ws[f'{col}10'] = f'=IF({WON()}=0,"",(COUNTIFS({JB},{col}$8,{ST},"Gagné")+COUNTIFS({JB},{col}$8,{ST},"Terminé"))/{WON()})'
    ws[f'{col}11'] = f'=IF(COUNTIFS({JB},{col}$8,{ST},"Gagné")+COUNTIFS({JB},{col}$8,{ST},"Terminé")+COUNTIFS({JB},{col}$8,{ST},"Perdu")=0,"",(COUNTIFS({JB},{col}$8,{ST},"Gagné")+COUNTIFS({JB},{col}$8,{ST},"Terminé"))/(COUNTIFS({JB},{col}$8,{ST},"Gagné")+COUNTIFS({JB},{col}$8,{ST},"Terminé")+COUNTIFS({JB},{col}$8,{ST},"Perdu")))'
    for r in (9, 10, 11):
        ws[f'{col}{r}'].number_format = '0%'; ws[f'{col}{r}'].font = font(10, True, BLUE); ws[f'{col}{r}'].fill = fill(INPUT); ws[f'{col}{r}'].alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[7].height = 16; ws.row_dimensions[8].height = 36
for r in (9, 10, 11): ws.row_dimensions[r].height = 18
ws.row_dimensions[6].height = 8
# --- en-têtes (couleur par groupe) + bandeau de groupes
for l, t, w, k, g in COLS:
    c = ws[f'{l}{H}']; c.value = t; c.font = font(8.5, True, 'FFFFFF'); c.fill = fill(GROUPS[g][1])
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = Border(left=thin('FFFFFF'), right=thin('FFFFFF'))
ws.row_dimensions[H].height = 34
for g, (nom, colr) in GROUPS.items():
    cs = [l for l, t, w, k, gg in COLS if gg == g]
    ws.merge_cells(f'{cs[0]}{H-1}:{cs[-1]}{H-1}'); c = ws[f'{cs[0]}{H-1}']; c.value = nom; c.font = font(8, True, colr); c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
    for l in cs: ws[f'{l}{H-1}'].fill = fill(GBG[colr]); ws[f'{l}{H-1}'].border = Border(bottom=Side(style='medium', color=colr))
ws.row_dimensions[H-1].height = 16
# --- lignes
for r in range(R1, R2 + 1):
    ws.row_dimensions[r].height = 18
    for l, t, w, k, g in COLS:
        c = ws[f'{l}{r}']; c.border = Border(bottom=thin('E6ECF3'), left=thin('F0F3F7'), right=thin('F0F3F7'))
        c.font = font(10, c=BLUE if k in ('in', 'date', 'list', 'eur') else INK); c.alignment = Alignment(vertical='center', horizontal='center' if k in ('date', 'calc', 'list', 'link') else None, indent=1 if l in ('E', 'G', 'H', 'K', 'P') else 0)
        if k in ('date',): c.number_format = 'dd/mm/yy'
        if k == 'eur': c.number_format = '#,##0'; c.alignment = Alignment(horizontal='right', vertical='center', indent=1)
    ws[f'D{r}'] = f'=IF(AND(ISNUMBER($B{r}),ISNUMBER($C{r})),$C{r}-$B{r},"")'
    ws[f'O{r}'] = f'=IF(AND(OR($M{r}="Envoyé",$M{r}="En attente"),ISNUMBER($C{r}),NOT(ISNUMBER($N{r}))),IF(TODAY()-$C{r}>=7,"⚠ relancer",""),"")'
    for l, suf in LINKS.items():
        ws[f'{l}{r}'] = f'=IF($A{r}="","",HYPERLINK("{PATH}"&$A{r}&"\\"&$A{r}&"{suf}","Ouvrir"))'
        ws[f'{l}{r}'].font = Font(name=F, size=9.5, color='0563C1', underline='single')
    for l, n in BLS.items():
        suf = '_BL' + ('' if n == 1 else str(n)) + '.xlsx'
        ws[f'{l}{r}'] = f'=IF(OR($A{r}="",N($S{r})<{n}),"",HYPERLINK("{PATH}"&$A{r}&"\\"&$A{r}&"{suf}","BL {n}"))'
        ws[f'{l}{r}'].font = Font(name=F, size=9.5, color='0563C1', underline='single')
    ws[f'AC{r}'] = f'=IF($A{r}="","",HYPERLINK("{PATH}"&$A{r}&"\\","Dossier"))'; ws[f'AC{r}'].font = Font(name=F, size=9.5, color='0563C1', underline='single')
# listes déroulantes
def dv(col, items, strict=False):
    d = DataValidation(type='list', formula1='"' + ','.join(items) + '"', allow_blank=True, showErrorMessage=strict); ws.add_data_validation(d); d.add(f'{col}{R1}:{col}{R2}')
dv('F', ['Prospect', 'Client']); dv('I', JOBS); dv('J', PREST); dv('M', STATUTS, True)
# couleurs de statut
rng = f'M{R1}:M{R2}'
for s, bg, fg in (('A faire', 'E3E6EA', '4A5668'), ('Envoyé', 'B9D8F5', '0A4FA0'), ('En validation', 'E3D5F5', '4B2A7A'), ('En attente', 'FFE9A8', '7A5B00'), ('Gagné', '9EDDB0', '0B5A2A'), ('Terminé', 'CFE9D6', '0B5A2A'), ('Perdu', 'F6B3AE', '8A1710'), ('Annulé', 'D5DBE3', '4A5668')):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'$M{R1}="{s}"'], fill=fill(bg), font=Font(name=F, bold=True, color=fg)))
ws.conditional_formatting.add(f'J{R1}:J{R2}', FormulaRule(formula=[f'$J{R1}="Rental"'], fill=fill('D6EEFB'), font=Font(name=F, color='0A4FA0')))
ws.conditional_formatting.add(f'J{R1}:J{R2}', FormulaRule(formula=[f'$J{R1}="Sales"'], fill=fill('DDF3E4'), font=Font(name=F, color='0B5A2A')))
ws.conditional_formatting.add(f'F{R1}:F{R2}', FormulaRule(formula=[f'$F{R1}="Prospect"'], fill=fill('FFF1CC'), font=Font(name=F, color='8A5A00')))
ws.conditional_formatting.add(f'A{R1}:AC{R2}', FormulaRule(formula=[f'AND($A{R1}<>"",MOD(ROW(),2)=0)'], fill=fill('F6F9FC')))
ws.conditional_formatting.add(f'O{R1}:O{R2}', FormulaRule(formula=[f'LEFT($O{R1},1)="⚠"'], font=Font(name=F, bold=True, color=RED)))
# exemples fictifs
EX = [('27-001-FR', datetime.date(2027, 1, 5), datetime.date(2027, 1, 7), 'Client exemple A', 'Client', 'Contact A', 'Rig CLU108', 'Fishing', 'Rental', 'Exemple · Stab 5-7/8 + XO', 'PH', 'Gagné'),
      ('27-002-CM', datetime.date(2027, 1, 8), datetime.date(2027, 1, 8), 'Client exemple B', 'Prospect', 'Contact B', 'Rig PAU-3', 'Autres', 'Sales', 'Exemple · Whipstock 10-3/4"', 'FJ/PH', 'Envoyé'),
      ('27-003-DE', datetime.date(2027, 1, 12), None, 'Client exemple C', 'Client', 'Contact C', 'Rig LAC-12', 'Fishing', 'Rental', 'Exemple · Casing scraper', 'PH', 'A faire')]
for i, row in enumerate([] if VIDE else EX):
    r = R1 + i
    for l, v in zip('ABCEFGHIJKLM', row):
        if v is not None: ws[f'{l}{r}'] = v
if not VIDE: ws[f'S{R1}'] = 2; ws[f'S{R1+1}'] = 1   # exemple : 2 BL sur la 1re affaire, 1 sur la 2e
if not VIDE:
    ws['P' + str(R1)] = "LIGNES D'EXEMPLE (fictives) : à effacer"
    ws['P' + str(R1)].font = font(9, True, RED)
ws.freeze_panes = f'B{H+1}'; ws.auto_filter.ref = f'A{H}:{L(LAST)}{R2}'
ws.print_title_rows = f'{H}:{H}'; ws.print_area = f'A1:{L(LAST)}{R1 + 99}'
ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_margins.left = ws.page_margins.right = .3; ws.page_margins.top = .4; ws.page_margins.bottom = .4
wb.calculation.fullCalcOnLoad = True
out = os.path.join(OUTDIR, 'France_Chrono_2027.xlsx'); wb.save(out); print('ok', out)
