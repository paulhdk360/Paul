# Trame de devis VENTE (outils / pièces) Enedril : python3 -I generer_devis_vente.py [exemple]  ->  Devis_Vente_Enedril_FR.xlsx
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image
from openpyxl.worksheet.datavalidation import DataValidation
EX = len(sys.argv) > 1
NAVY, BLUE, LIGHT, GREY = '08203F', '194E9A', 'EAF1FA', '5A6B7F'
F = lambda s=10, b=False, c=NAVY, i=False: Font(name='Ubuntu Mono', size=s, bold=b, color=c, italic=i)
fill = lambda c: PatternFill('solid', fgColor=c)
th = Side(style='thin', color='C8D3E0'); box = Border(top=th, bottom=th, left=th, right=th)
wb = Workbook(); ws = wb.active; ws.title = 'Devis vente'
for col, w in zip('ABCDEFG', (6, 16, 52, 8, 14, 10, 16)): ws.column_dimensions[col].width = w
ws.sheet_view.showGridLines = False
try:
    im = Image('../certifications/logo_officiel_couleur_avec_baseline.png'); im.width, im.height = 210, 60; ws.add_image(im, 'A1')
except Exception: pass
ws.merge_cells('E1:G1'); ws['E1'] = 'DEVIS DE VENTE'; ws['E1'].font = F(16, True, BLUE); ws['E1'].alignment = Alignment(horizontal='right')
for r, t in zip((2, 3, 4, 5), ('ENEDRIL · 3 avenue des Lacs · 64140 Lons (France)', '+33 (0)5 59 04 50 45 · info@enedril.fr · www.enedril.com', 'SIRET 794 642 462 00020 · TVA FR11794642462', '')):
    ws.merge_cells(f'D{r}:G{r}'); ws[f'D{r}'] = t; ws[f'D{r}'].font = F(8, c=GREY); ws[f'D{r}'].alignment = Alignment(horizontal='right')
ws.row_dimensions[1].height = 46
def lab(cell, t): ws[cell] = t; ws[cell].font = F(9, True, GREY)
def inp(rng, v='', fmt=None):
    c = rng.split(':')[0]
    if ':' in rng: ws.merge_cells(rng)
    ws[c] = v; ws[c].font = F(10); ws[c].fill = fill(LIGHT); ws[c].alignment = Alignment(vertical='center', wrap_text=True)
    if fmt: ws[c].number_format = fmt
ws.merge_cells('A7:G7'); ws['A7'] = 'INFORMATIONS'; ws['A7'].font = F(10, True, 'FFFFFF'); ws['A7'].fill = fill(BLUE)
rows = [(8, 'Client', 'SOCIÉTÉ EXEMPLE' if EX else '', 'N° de devis', '26-000-VE' if EX else ''),
        (9, 'À l\'attention de', 'M. Dupont' if EX else '', 'Date', '=TODAY()' if EX else ''),
        (10, 'Adresse', '', 'Validité (jours)', 30),
        (11, 'Réf. client', '', 'Établi par', 'PH' if EX else '')]
for r, a, b, c, d in rows:
    ws.merge_cells(f'A{r}:B{r}'); lab(f'A{r}', a); inp(f'C{r}:D{r}', b); lab(f'E{r}', c); inp(f'F{r}:G{r}', d, 'dd/mm/yyyy' if c == 'Date' else None)
ws.merge_cells('A13:G13'); ws['A13'] = 'ARTICLES'; ws['A13'].font = F(10, True, 'FFFFFF'); ws['A13'].fill = fill(BLUE)
for i, h in enumerate(['#', 'Référence', 'Désignation', 'Qté', 'PU HT (€)', 'Remise %', 'Total HT (€)'], 1):
    c = ws.cell(14, i, h); c.font = F(9, True, 'FFFFFF'); c.fill = fill(NAVY); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
N = 12; R1, R2 = 15, 14 + N
ex = [('XO-REG65-IF45', 'Crossover 6-5/8" REG Pin x 4-1/2" IF Box', 2, 1850, 0), ('SM-11700', 'Section Mill 11 700, Pin 6-5/8" REG', 1, 14200, 5)]
for k in range(N):
    r = R1 + k; ws[f'A{r}'] = f'=IF(C{r}="","",COUNTA(C${R1}:C{r}))'
    for col in 'BCDEF': ws[f'{col}{r}'].fill = fill(LIGHT)
    if EX and k < len(ex):
        for col, v in zip('BCDEF', ex[k]): ws[f'{col}{r}'] = v
    ws[f'G{r}'] = f'=IF(OR(C{r}="",E{r}=""),"",ROUND(N(D{r})*E{r}*(1-N(F{r})/100),2))'
    for col in 'ABCDEFG':
        c = ws[f'{col}{r}']; c.border = box; c.font = F(10)
        c.alignment = Alignment(vertical='top', wrap_text=col == 'C', horizontal='center' if col in 'AD' else None)
    ws[f'D{r}'].number_format = '0'; ws[f'E{r}'].number_format = ws[f'G{r}'].number_format = '#,##0.00'; ws[f'F{r}'].number_format = '0.0'
    ws.row_dimensions[r].height = 28
t = R2 + 2
ws.merge_cells(f'D{t}:F{t}'); ws[f'D{t}'] = 'Total HT'; ws[f'G{t}'] = f'=SUM(G{R1}:G{R2})'
ws.merge_cells(f'D{t+1}:E{t+1}'); ws[f'D{t+1}'] = 'Remise globale %'; ws[f'F{t+1}'] = 0 ; ws[f'G{t+1}'] = f'=-ROUND(G{t}*N(F{t+1})/100,2)'
ws.merge_cells(f'D{t+2}:E{t+2}'); ws[f'D{t+2}'] = 'Transport / emballage'; ws[f'G{t+2}'] = 0
ws.merge_cells(f'D{t+3}:F{t+3}'); ws[f'D{t+3}'] = 'Total HT net'; ws[f'G{t+3}'] = f'=SUM(G{t}:G{t+2})'
ws.merge_cells(f'D{t+4}:E{t+4}'); ws[f'D{t+4}'] = 'TVA %'; ws[f'F{t+4}'] = 20; ws[f'G{t+4}'] = f'=ROUND(G{t+3}*N(F{t+4})/100,2)'
ws.merge_cells(f'D{t+5}:F{t+5}'); ws[f'D{t+5}'] = 'TOTAL TTC'; ws[f'G{t+5}'] = f'=G{t+3}+G{t+4}'
for r in range(t, t + 6):
    ws[f'D{r}'].font = F(10, r in (t + 3, t + 5)); ws[f'G{r}'].font = F(10, r in (t + 3, t + 5)); ws[f'G{r}'].number_format = '#,##0.00 "€"'
    if r in (t + 1, t + 2, t + 4): ws[f'F{r}' if r != t + 2 else f'G{r}'].fill = fill(LIGHT)
    ws[f'D{r}'].alignment = Alignment(horizontal='right')
for r in (t + 3, t + 5):
    for col in 'DEFG': ws[f'{col}{r}'].fill = fill(NAVY); ws[f'{col}{r}'].font = F(10, True, 'FFFFFF')
ws[f'A{t}'] = 'Prix en euros, hors taxes sauf mention contraire.'; ws[f'A{t}'].font = F(8, c=GREY, i=True)
c0 = t + 7
ws.merge_cells(f'A{c0}:G{c0}'); ws[f'A{c0}'] = 'CONDITIONS DE VENTE'; ws[f'A{c0}'].font = F(10, True, 'FFFFFF'); ws[f'A{c0}'].fill = fill(BLUE)
cond = [('Délai de livraison', 'à préciser (ex. 6 semaines après commande)'), ('Incoterm', 'EXW Lons'), ('Conditions de paiement', 'à préciser (ex. 30 jours date de facture)'),
        ('Garantie', 'à préciser'), ('Validité de l\'offre', '=F10&" jours à compter de la date du devis"'), ('Remarques', '')]
for i, (a, b) in enumerate(cond):
    r = c0 + 1 + i; ws.merge_cells(f'A{r}:B{r}'); lab(f'A{r}', a); inp(f'C{r}:G{r}', b); ws.row_dimensions[r].height = 22
dv = DataValidation(type='list', formula1='"EXW Lons,FCA Lons,CPT,DAP,DDP"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'C{c0+2}')
s0 = c0 + 8
ws.merge_cells(f'A{s0}:C{s0}'); ws[f'A{s0}'] = 'Bon pour accord (date, nom, signature, cachet) :'; ws[f'A{s0}'].font = F(9, True)
ws.merge_cells(f'A{s0+1}:C{s0+5}'); ws[f'A{s0+1}'].border = box
ws.merge_cells(f'E{s0}:G{s0}'); ws[f'E{s0}'] = 'Pour Enedril :'; ws[f'E{s0}'].font = F(9, True)
ws.merge_cells(f'E{s0+1}:G{s0+5}'); ws[f'E{s0+1}'].border = box
ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_margins.left = ws.page_margins.right = 0.5; ws.print_area = f'A1:G{s0+5}'
wb.save('Devis_Vente_Enedril_FR_exemple.xlsx' if EX else 'Devis_Vente_Enedril_FR.xlsx')
