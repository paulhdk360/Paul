"""Génère les deux classeurs Excel 2027 d'Enedril :
  - Devis (onglets 1 Affaire, 2 Matériel, 3 Options, 4 Devis)       -> avec les prix
  - Tool List (onglets 1 Matériel à coller, 2 Tool List + colisage) -> SANS prix, pour l'atelier
Usage : python3 generer_devis_2027.py <dossier_sortie> [exemple]"""
import sys, os, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.drawing.image import Image as XLImage
from openpyxl.worksheet.pagebreak import Break
from openpyxl.utils import get_column_letter as L

OUTDIR = sys.argv[1]; EXEMPLE = len(sys.argv) > 2
SUF = '_exemple' if EXEMPLE else ''
LOGO = '/home/user/Paul/public/logo-enedril-white.png'
NAVY, BLUE, CYAN, RED = '08203F', '0A4FA0', '00AEEF', 'E2231A'
INK, MUTED, LINE, INPUT = '0B1B2E', '51647A', 'D5DEE8', 'EAF6FD'
F = 'Calibri'
CALC = 'Forfait calculé (S + O + UC)'
def font(sz=10, b=False, c=INK, i=False): return Font(name=F, size=sz, bold=b, color=c, italic=i)
def fill(c): return PatternFill('solid', start_color=c, end_color=c)
thin = lambda c=LINE: Side(style='thin', color=c)

# ------------------------------------------------------------------ données communes
LISTS = {
 'A': ('Contact Enedril', ['Fabien JACQUOT', 'Alexis ESTINES', 'Paul HYNDERICK', 'Céline CARDONA', 'Koen MONDELAERS', 'Luigi LIBERATORE']),
 'B': ('E-mail', ['fjacquot@enedril.fr', 'aestines@enedril.fr', 'phynderick@enedril.fr', 'ccardona@enedril.fr', 'kmondelaers@enedril.fr', 'lliberatore@enedril.fr']),
 'D': ('Incoterm', ['EXW', 'FCA', 'DAP', 'DDP', 'FOB', 'CPT', 'CIP', 'CIF']),
 'E': ('Validité', ['15 jours / 15 days', '30 jours / 30 days', '60 jours / 60 days', '90 jours / 90 days']),
 'F': ('Règlement', ['30 jours date de facture / 30 days invoice date', '30 jours fin de mois / 30 days end of month', '45 jours fin de mois / 45 days end of month', 'À la commande / Upon order']),
 'G': ('Oui / Non', ['Oui', 'Non']),
 'J': ('Support de colisage', ['Palette', 'Fishing basket', 'Caisse', 'Vrac']),
 'K': ('N° de colis', ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10', 'Vrac']),
 'L': ('Unité', ['forfait', '€/jour', '€/jour/pers', '€/pers', '€/unité']),
 'M': ('Mode transport', ['Coût réel +15 %', 'Forfait']),
 'N': ('Mode forfait', [CALC, 'Forfait global', 'Forfait par jour']),
 'S': ('Inclus au forfait', ['Oui', 'Sans UC', 'Stand-by seul']),
 'R': ('Prix du forfait affichés', ['Non', 'Oui', 'LIH seulement', 'LIH + Redress']),
 'P': ('Statut', ['Oui', 'En cours']),
 'Q': ('Test / Taille', ['Taille OK', 'Test OK', 'Taille + test OK', 'À contrôler']),
}
SOCIETE = "ENEDRIL · Z-Induspal · 3 Av. des Lacs · 64140 LONS (France) · SIRET 79464246200020 · TVA FR11794642462"
# Conditions particulières complètes (7 articles), reprises du devis 26-182-CH ; (titre, texte)
CONDS_FR = [
 ("1. Période de location", "La période de location débute le jour du départ des équipements de leur base d'origine et prend fin à leur retour effectif dans cette même base, y compris les périodes de transport, d'immobilisation et d'attente."),
 ("2. Usure et dommages des équipements", "Les frais d'usure (Wear Charge) s'appliquent à toute usure résultant d'une utilisation normale des équipements.\nEn cas de dommages liés à une utilisation anormale, les frais de réparation ou la valeur de remplacement des équipements seront facturés au client sur présentation des justificatifs correspondants.\nToute perte, destruction ou détérioration irréparable des équipements, y compris les équipements perdus ou abandonnés dans le puits (LIH/DBR), sera facturée conformément aux tarifs prévus dans l'offre commerciale, selon les responsabilités contractuellement établies.\nLa préparation de charge est facturée dans tous les cas, en plus de l'utilisation de charge."),
 ("3. Transport et retour des équipements", "Les modalités de transport aller et retour sont définies conformément aux Incoterms® 2020 et aux conditions précisées dans l'offre commerciale.\nLorsque le transport retour est à la charge du client, celui-ci est responsable de son organisation et des frais associés jusqu'à la base d'origine des équipements.\nLa location reste facturable jusqu'à la réception effective des équipements à leur base d'origine."),
 ("4. Frais de douane et frais annexes", "Tous les frais liés aux opérations de transport, d'importation, d'exportation, de réexportation et de dédouanement, notamment les frais de transit, inspections et contrôles douaniers, manutention, magasinage, stockage, immobilisation, surestaries, ainsi que tous frais supplémentaires engagés par ENEDRIL et non expressément inclus dans l'offre commerciale, seront refacturés au client à leur coût réel majoré de 15 % au titre des frais de gestion et d'administration.\nLes droits et taxes non récupérables supportés par ENEDRIL seront également refacturés selon les mêmes modalités, sous réserve des dispositions légales applicables."),
 ("5. Retards et immobilisations", "Tout retard lié au transport, aux formalités douanières, aux inspections ou à toute autre circonstance non imputable à ENEDRIL ne suspend pas la période de location ni la facturation correspondante.\nLes frais supplémentaires résultant de ces retards seront refacturés conformément aux conditions définies ci-dessus."),
 ("6. Emballage et conditionnement", "Des frais supplémentaires pourront être appliqués pour tout emballage ou conditionnement spécifique des équipements, notamment dans le cadre d'expéditions aériennes ou maritimes."),
 ("7. Conditions générales de vente", "Les conditions générales de vente d'ENEDRIL sont disponibles sur demande ou sur notre site internet : www.enedril.com."),
]
CONDS_EN = [
 ("1. Rental period", "The rental period starts on the day the equipment leaves its base of origin and ends when it is actually returned to that same base, including periods of transport, immobilisation and waiting."),
 ("2. Wear and damage to equipment", "Wear Charge applies to all wear resulting from normal use of the equipment.\nIn case of damage due to abnormal use, repair costs or the replacement value of the equipment will be charged to the customer on presentation of the corresponding supporting documents.\nAny loss, destruction or irreparable damage to the equipment, including equipment lost or abandoned in the well (LIH/DBR), will be invoiced in accordance with the rates stated in the commercial offer, according to the responsibilities established by contract.\nLoad preparation is invoiced in all cases, in addition to the load usage charge."),
 ("3. Transport and return of equipment", "Outbound and return transport terms are defined in accordance with Incoterms® 2020 and the conditions stated in the commercial offer.\nWhere return transport is the customer's responsibility, the customer is responsible for organising it and for the associated costs up to the equipment's base of origin.\nThe rental remains chargeable until the equipment is actually received at its base of origin."),
 ("4. Customs and ancillary costs", "All costs related to transport, import, export, re-export and customs clearance operations, in particular forwarding fees, customs inspections and controls, handling, warehousing, storage, immobilisation, demurrage, as well as any additional costs incurred by ENEDRIL and not expressly included in the commercial offer, will be re-invoiced to the customer at actual cost plus 15% for management and administration fees.\nNon-recoverable duties and taxes borne by ENEDRIL will also be re-invoiced on the same terms, subject to applicable legal provisions."),
 ("5. Delays and immobilisation", "Any delay related to transport, customs formalities, inspections or any other circumstance not attributable to ENEDRIL does not suspend the rental period or the corresponding invoicing.\nAdditional costs resulting from such delays will be re-invoiced in accordance with the conditions defined above."),
 ("6. Packing and packaging", "Additional charges may apply for any specific packing or packaging of the equipment, in particular for air or sea shipments."),
 ("7. General conditions of sale", "ENEDRIL's general conditions of sale are available on request or on our website: www.enedril.com."),
]
# ------------------------------------------------------------------ aides
def new_sheet(wb, title, tab, first=False):
    ws = wb.active if first else wb.create_sheet(); ws.title = title
    ws.sheet_properties.tabColor = tab; ws.sheet_view.showGridLines = False; return ws
def build_listes(wb, lang=1):
    ws = new_sheet(wb, 'Listes', '9FB6CE')
    for col, (h, vals) in LISTS.items():
        ws[f'{col}1'] = h; ws[f'{col}1'].font = font(9, True, 'FFFFFF'); ws[f'{col}1'].fill = fill(NAVY)
        for i, v in enumerate(vals): ws[f'{col}{i+2}'] = v; ws[f'{col}{i+2}'].font = font(10)
        ws.column_dimensions[col].width = 30
    ws['H1'] = lang; ws['H1'].font = font(9, c=MUTED)
    ws['H2'] = '← langue du devis : 1 = français, 2 = anglais'; ws['H2'].font = font(8, i=True, c=MUTED)
    ws['A10'] = 'Pour ajouter un contact, une validité, etc. : écrire à la suite dans la colonne (les listes déroulantes lisent les 12 premières lignes).'
    ws['A10'].font = font(9, i=True, c=MUTED)
    return ws
def lst(col, n=12): return f'=Listes!${col}$2:${col}${n}'
def dv_list(ws, rng, col, strict=True):
    d = DataValidation(type='list', formula1=lst(col), allow_blank=True, showErrorMessage=True)
    d.errorStyle = 'stop' if strict else 'warning'; d.errorTitle = 'Valeur'; d.error = 'Choisir une valeur de la liste.'
    ws.add_data_validation(d); d.add(rng)
def label(ws, ref, text):
    ws[ref] = text; ws[ref].font = font(9, True, MUTED); ws[ref].alignment = Alignment(vertical='center', indent=1)
def inp(ws, ref, value=None, fmt=None, align='left'):
    c = ws[ref]
    if value is not None: c.value = value
    c.font = font(10.5, False, BLUE); c.fill = fill(INPUT)
    c.alignment = Alignment(horizontal=align, vertical='center', indent=1 if align == 'left' else 0, wrap_text=True)
    c.border = Border(bottom=Side(style='thin', color=CYAN))
    if fmt: c.number_format = fmt
def banner(ws, title, sub, last_col):
    for r in (1, 2, 3):
        for c in range(1, last_col + 1): ws.cell(r, c).fill = fill(NAVY if r < 3 else CYAN)
    ws.row_dimensions[1].height = 30; ws.row_dimensions[2].height = 20; ws.row_dimensions[3].height = 6
    ws['B1'] = title; ws['B1'].font = font(18, True, 'FFFFFF'); ws['B1'].alignment = Alignment(vertical='center')
    ws['B2'] = sub; ws['B2'].font = font(10, c='9FD8F5'); ws['B2'].alignment = Alignment(vertical='center')
def section(ws, r, c1, c2, text, color=NAVY):
    ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
    c = ws.cell(r, c1); c.value = text; c.font = font(10, True, 'FFFFFF'); c.alignment = Alignment(vertical='center', indent=1)
    for k in range(c1, c2 + 1): ws.cell(r, k).fill = fill(color)
    ws.row_dimensions[r].height = 20
def page(ws, orient='landscape', fit_h=0, area=None):
    ws.page_setup.orientation = orient; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = fit_h
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    if area: ws.print_area = area

# ------------------------------------------------------------------ colonnes de la feuille Matériel (devis) / Matériel à coller (tool list)
NM = 96                                                # nombre de lignes de matériel (bannières comprises)
M1, M2 = 6, 6 + NM - 1                                 # lignes de saisie

# ================================================================== TOOL LIST (fonction partagée)
def build_tool_list(wb, ws, mt, mc, USED, T1=15, TN=40):
    """mt = nom de la feuille source (entre apostrophes) ; mc = colonnes : ban, desc, qty, lines, cum
    Colonnes : A item, B référence / n° de série (écrits à la main), C description, D OD, E ID, F ouverture blades, G ouverture max couteaux, H taille/test, I commentaire"""
    for i, w in enumerate((7, 30, 52, 11, 11, 14, 16, 16, 38), 1): ws.column_dimensions[L(i)].width = w
    LC = 9
    for r in (1, 2, 3):
        for c in range(1, LC + 1): ws.cell(r, c).fill = fill(NAVY if r < 3 else CYAN)
    ws.row_dimensions[1].height = 34; ws.row_dimensions[2].height = 22; ws.row_dimensions[3].height = 5
    img = XLImage(LOGO); img.width, img.height = 150, 34; ws.add_image(img, 'A1')
    ws.merge_cells('E1:I1'); ws['E1'] = 'LISTE DE MATÉRIEL'; ws['E1'].font = font(20, True, 'FFFFFF'); ws['E1'].alignment = Alignment(horizontal='right', vertical='center')
    ws.merge_cells('E2:I2'); ws['E2'] = '="N° "&D8&IF(D6="","","   ·   "&D6)'; ws['E2'].font = font(12, c='9FD8F5'); ws['E2'].alignment = Alignment(horizontal='right', vertical='center')
    ws.row_dimensions[4].height = 8
    def tin(r, c1, c2, text, fmt=None):
        if c2 > c1: ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2); ws.merge_cells(start_row=r+1, start_column=c1, end_row=r+1, end_column=c2)
        a = ws.cell(r, c1); a.value = text.upper(); a.font = font(9, True, MUTED); a.alignment = Alignment(vertical='bottom', indent=1)
        for k in range(c1, c2 + 1): ws.cell(r+1, k).fill = fill(INPUT); ws.cell(r+1, k).border = Border(bottom=Side(style='thin', color=CYAN))
        b = ws.cell(r+1, c1); b.font = font(13, True, BLUE); b.alignment = Alignment(horizontal='left', vertical='center', indent=1, wrap_text=True)
        if fmt: b.number_format = fmt
    tin(5, 1, 2, 'Client'); tin(5, 3, 3, 'Puits / chantier'); tin(5, 4, 7, 'Dossier N° · Rig'); tin(5, 8, 9, 'Destination')
    tin(7, 1, 2, 'Date de départ', 'dd/mm/yyyy'); tin(7, 3, 3, 'Faite le', 'dd/mm/yyyy'); tin(7, 4, 7, 'N° de liste'); tin(7, 8, 9, 'Préparée par')
    tin(9, 1, 3, 'Description générale'); tin(9, 4, 7, 'Colisage'); tin(9, 8, 9, 'Validée par')
    ws['D10'] = 'A communiquer dès que possible'
    for r in (5, 7, 9): ws.row_dimensions[r].height = 16; ws.row_dimensions[r+1].height = 26
    ws.merge_cells('A11:I11'); ws['A11'] = 'Toute modification par rapport à la liste ci-dessous doit être évitée, et impérativement signalée si pas le choix.'
    ws['A11'].font = font(10.5, True, RED); ws['A11'].alignment = Alignment(indent=1, vertical='center'); ws.row_dimensions[11].height = 22; ws.row_dimensions[12].height = 4
    def thead(r, c1, c2, text, color):
        if c1 != c2: ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
        c = ws.cell(r, c1); c.value = text; c.font = font(10, True, 'FFFFFF'); c.alignment = Alignment(horizontal='center', vertical='center')
        for k in range(c1, c2 + 1): ws.cell(r, k).fill = fill(color)
        ws.row_dimensions[r].height = 22
    thead(13, 1, 3, 'ÉQUIPEMENT', NAVY); thead(13, 4, 8, 'RELEVÉS (pouces)', BLUE); thead(13, 9, 9, 'REMARQUES', NAVY)
    TH = ['Item', 'Référence / N° de série\n(à écrire)', 'Description', 'OD', 'ID', 'Ouverture\nblades', 'Ouverture max\ncouteaux', 'Taille / test\nconfirmé', 'Commentaire']
    for i, h in enumerate(TH, 1):
        c = ws.cell(14, i); c.value = h; c.font = font(10, True, NAVY); c.fill = fill('DCE8F5'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[14].height = 40
    for col, t in (('T', 'ligne'), ('U', 'réf.'), ('V', 'bannière')): ws[f'{col}14'] = t; ws[f'{col}14'].font = font(7, c='7A8CA3')
    S = lambda col: f'{mt}${mc[col]}${M1}:${mc[col]}${M2}'
    TOT = f'SUM({S("lines")})'
    for i in range(TN):
        r = T1 + i; ws.row_dimensions[r].height = 40
        ws[f'T{r}'] = f'=IF({i+1}<={TOT},{i+1},0)'
        ws[f'U{r}'] = f'=IF(T{r}=0,"",COUNTIF({S("cum")},"<"&T{r})+1)'
        ws[f'V{r}'] = f'=IF(U{r}="","",IF(INDEX({S("ban")},U{r})="Oui",1,0))'
        ws[f'A{r}'] = f'=IF(OR(T{r}=0,V{r}=1),"",T{r}-COUNTIF(V${T1}:V{r},1))'
        q = f'INDEX({S("lines")},U{r})'
        ws[f'C{r}'] = (f'=IF(T{r}=0,"",IF(V{r}=1,UPPER(INDEX({S("desc")},U{r})),INDEX({S("desc")},U{r})&IF({q}>1,"  ("&(T{r}-INDEX({S("cum")},U{r})+{q})&"/"&{q}&")","")))')
        for col in 'TUV': ws[f'{col}{r}'].font = font(7, c='B8C4D2')
        ws[f'A{r}'].font = font(14, True, MUTED); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        ws[f'C{r}'].font = font(13, False, INK); ws[f'C{r}'].alignment = Alignment(vertical='center', wrap_text=True, indent=1)
        for col in 'BDEFGHI':
            c = ws[f'{col}{r}']; c.font = font(13, False, BLUE)
            c.number_format = '0.000' if col in 'DEFG' else 'General'
            c.alignment = Alignment(horizontal='left' if col in 'BI' else 'center', vertical='center', indent=1 if col in 'BI' else 0, wrap_text=True)
    last = T1 + TN - 1
    dv_list(ws, f'H{T1}:H{last}', 'Q', False)
    ws.conditional_formatting.add(f'A{T1}:I{last}', FormulaRule(formula=[f'$V{T1}=1'], fill=fill(BLUE), font=Font(name=F, bold=True, color='FFFFFF'), stopIfTrue=True))
    ws.conditional_formatting.add(f'A{T1}:I{last}', FormulaRule(formula=[f'$T{T1}>0'], fill=fill(INPUT), border=Border(bottom=thin('B7DDF2'))))
    # lignes vides masquées par un filtre ; Ctrl+Alt+L (Réappliquer) le met à jour
    from openpyxl.worksheet.filters import FilterColumn, CustomFilters, CustomFilter
    ws.auto_filter.ref = f'A14:V{last}'
    for cid in range(22):
        ws.auto_filter.filterColumn.append(FilterColumn(colId=cid, hiddenButton=True, showButton=False, customFilters=CustomFilters(customFilter=[CustomFilter(operator='greaterThan', val='0')]) if cid == 19 else None))
    for i in range(USED, TN): ws.row_dimensions[T1 + i].hidden = True
    ws.merge_cells('A12:I12'); ws['A12'] = f'=IF(SUBTOTAL(103,A{T1}:A{last})<MIN({TOT},{TN}),"⚠  Appuyer sur Ctrl + Alt + L pour afficher toutes les lignes de la liste.","")'
    ws['A12'].font = font(10, True, RED); ws['A12'].alignment = Alignment(indent=1, vertical='center'); ws.row_dimensions[12].height = 16
    # serrages effectués (au-dessus du colisage)
    rs = last + 3
    ws.row_dimensions[last + 1].height = 18; ws.row_dimensions[last + 2].height = 18
    ws.merge_cells(start_row=rs, start_column=1, end_row=rs, end_column=3); ws[f'A{rs}'] = 'NOMBRE DE SERRAGES EFFECTUÉS'
    ws[f'A{rs}'].font = font(14, True, NAVY); ws[f'A{rs}'].alignment = Alignment(vertical='center', indent=1)
    ws.merge_cells(start_row=rs, start_column=4, end_row=rs, end_column=5); inp(ws, f'D{rs}', None, '0', 'center'); inp(ws, f'E{rs}'); ws[f'D{rs}'].font = font(18, True, BLUE)
    ws.row_dimensions[rs].height = 38
    for k in range(1, 6): ws.cell(rs, k).border = Border(bottom=thin('B7DDF2'))
    ws.row_dimensions[rs + 1].height = 18
    # colisage : pour l'ensemble des items
    P0 = rs + 2
    thead(P0, 1, 9, 'COLISAGE (ensemble des items)', NAVY)
    for c1, c2, h in [(1, 2, 'Colis'), (3, 3, 'Type de colisage'), (4, 4, 'Longueur\n(cm)'), (5, 5, 'Largeur\n(cm)'), (6, 6, 'Hauteur\n(cm)'), (7, 7, 'Poids\n(kg)'), (8, 8, 'Volume\n(m³)'), (9, 9, 'Remarques')]:
        if c1 != c2: ws.merge_cells(start_row=P0+1, start_column=c1, end_row=P0+1, end_column=c2)
        c = ws.cell(P0+1, c1); c.value = h; c.font = font(10, True, NAVY); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        for k in range(c1, c2 + 1): ws.cell(P0+1, k).fill = fill('DCE8F5')
    ws.row_dimensions[P0+1].height = 34
    NP = 3
    for i in range(NP):
        r = P0 + 2 + i; ws.row_dimensions[r].height = 36
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        ws[f'A{r}'] = f'Colis {i+1}'; ws[f'A{r}'].font = font(13, True, NAVY); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        inp(ws, f'C{r}', None, None, 'center'); ws[f'C{r}'].font = font(13, False, BLUE); dv_list(ws, f'C{r}', 'J', False)
        for col in 'DEFG': inp(ws, f'{col}{r}', None, '#,##0.0' if col == 'G' else '0', 'center'); ws[f'{col}{r}'].font = font(13, False, BLUE)
        ws[f'H{r}'] = f'=IF(COUNT(D{r}:F{r})=3,D{r}*E{r}*F{r}/1000000,"")'; ws[f'H{r}'].number_format = '0.000'; ws[f'H{r}'].font = font(13); ws[f'H{r}'].alignment = Alignment(horizontal='center', vertical='center')
        inp(ws, f'I{r}'); ws[f'I{r}'].font = font(12, False, BLUE)
        for k in range(1, 10): ws.cell(r, k).border = Border(bottom=thin())
    rt = P0 + 2 + NP
    ws.merge_cells(start_row=rt, start_column=1, end_row=rt, end_column=3)
    ws[f'A{rt}'] = f'="TOTAL  ·  "&COUNTA(C{P0+2}:C{rt-1})&" colis"'
    ws[f'G{rt}'] = f'=SUM(G{P0+2}:G{rt-1})'; ws[f'G{rt}'].number_format = '#,##0.0 "kg"'; ws[f'H{rt}'] = f'=SUM(H{P0+2}:H{rt-1})'; ws[f'H{rt}'].number_format = '0.000 "m³"'
    for k in range(1, 10): ws.cell(rt, k).fill = fill(NAVY); ws.cell(rt, k).font = font(12, True, 'FFFFFF'); ws.cell(rt, k).alignment = Alignment(horizontal='center' if k > 3 else 'left', vertical='center', indent=1 if k == 1 else 0)
    ws.row_dimensions[rt].height = 28
    page(ws, 'landscape', 0, f'A1:I{rt}')
    ws.page_margins.left = ws.page_margins.right = .3; ws.page_margins.top = .3; ws.page_margins.bottom = .4
    ws.row_breaks.append(Break(id=rs + 1))
    ws.freeze_panes = 'A15'; ws.sheet_view.zoomScale = 90
    ws.oddFooter.center.text = 'Enedril · Liste de matériel &P / &N'; ws.oddFooter.center.size = 8
    return T1, P0, rs

# ================================================================== CLASSEUR DEVIS
def build_devis(USED, LANG):
    wb = Workbook()
    wsA = new_sheet(wb, '1 Affaire', CYAN, True); wsM = new_sheet(wb, '2 Matériel', CYAN); wsO = new_sheet(wb, '3 Options', CYAN); wsV = new_sheet(wb, '3b Vente', CYAN); wsD = new_sheet(wb, '4 Devis', BLUE)
    build_listes(wb, LANG)
    wsX = new_sheet(wb, 'Textes', '9FB6CE')
    AF, MT, OP, VS = "'1 Affaire'!", "'2 Matériel'!", "'3 Options'!", "'3b Vente'!"
    NV = 20; V1, V2 = 8, 8 + NV - 1                  # articles en vente (facultatif) : lignes de saisie de l'onglet 3b
    # ---- textes FR / EN
    TXT = {
     'title': ('OFFRE DE LOCATION', 'EQUIPMENT RENTAL QUOTATION'), 'client': ('Client', 'Company'), 'attn': ("À l'attention de", 'Attention'),
     'well': ('Puits / Chantier', 'Well / Location'), 'rig': ('Rig', 'Rig'), 'offer': ("N° d'offre", 'Offer N°'), 'date': ('Date', 'Date'),
     'valid': ("Validité de l'offre", 'Validity'), 'inco': ('Incoterm', 'Incoterm'), 'lead': ('Délai de mise à dispo', 'Lead time'),
     'pay': ('Conditions de règlement', 'Payment terms'), 'we': ('Facturation des week-ends et jours fériés', 'Weekend and public holiday billing'), 'we_line': ('Week-ends et jours fériés facturés en sus', 'Weekends and public holidays invoiced in addition'),
     'by': ('Établi par', 'Established by'), 'mail': ('E-mail', 'E-mail'), 'tel': ('Téléphone', 'Phone'),
     'sec_eq': ('MATÉRIEL', 'EQUIPMENT'), 'h_n': ('#', '#'), 'h_desc': ('Description', 'Description'), 'h_qty': ('Qté', 'Qty'),
     'h_s': ('Stand-by (S)\n€ / jour / item', 'Stand-by (S)\ndaily rate / item'), 'h_o': ('Opérations (O)\n€ / jour / item', 'Operations (O)\ndaily rate / item'),
     'h_uc': ("Utilisation\nCharge (UC)\n€ / item", 'Utilisation\nCharge (UC)\nper item'), 'h_lih': ('Valeur de remplacement\n(LIH / DBR) € / item', 'Replacement value\n(LIH / DBR) per item'),
     'h_insp': ('Inspection\n€ / item', 'Inspection\nper item'), 'h_rest': ('Restocking\n€', 'Restocking\ncharge'), 'h_ref': ('Remarques', 'Remarks'),
     'incl': ('incl.', 'incl.'), 'incl_long': ('Inclus au forfait', 'Included in lump sum'),
     'sec_opt': ('PRESTATIONS ET OPTIONS', 'SERVICES AND OPTIONS'), 'h_label': ('Prestation', 'Service'), 'h_unit': ('Unité', 'Unit'),
     'h_pu': ('Prix unitaire €', 'Unit price €'), 'h_tot': ('Total €', 'Total €'), 'h_det': ('Détail', 'Details'),
     'op_day': ('Opérateur · tarif journalier', 'Operator · daily rate'), 'op_mob': ('Opérateur · Mob / Demob', 'Operator · Mob / Demob'),
     'tight': ('Serrage · prix par serrage', 'Tong & make-up service · price per make-up'), 'tr_mob': ('Transport MOB (Lons → chantier)', 'Transport MOB (Lons → site)'),
     'tr_dem': ('Transport DEMOB (chantier → Lons)', 'Transport DEMOB (site → Lons)'), 'free': ('Option', 'Option'), 'forfait': ('Forfait', 'Lump sum'),
     'at_cost': ('au coût réel +15 %', 'at cost +15%'), 'tr_note': ('Transport organisé par Enedril', 'Transport organised by Enedril'),
     'ht': ('€ HT', '€ excl. VAT'), 'calc_det': ('j stand-by + %s j opérations + utilisations de charge (UC)', 'stand-by days + %s operation days + utilisation charges (UC)'),
     'sec_cond': ('CONDITIONS PARTICULIÈRES', 'SPECIFIC CONDITIONS'), 'inco_out': ('Aller :', 'Outbound:'), 'inco_ret': ('Retour :', 'Return:'),
     'accept': ('BON POUR ACCORD', 'ACCEPTED BY'), 'sig_name': ('Nom et qualité', 'Name and title'), 'sig_date': ('Date', 'Date'), 'sig_sig': ('Signature et cachet', 'Signature and stamp'),
     'lump': ('forfait', 'lump sum'), 'days': ('JOURS', 'DAYS'), 'in_tight': ('serrage compris', 'make-up included'), 'p_tight': ('serrage', 'make-up'), 'p_tr': ('transport', 'transport'), 'p_op': ('opérateur', 'operator'), 'incl_pfx': ('inclus :', 'included:'), 'in_tr': ('transport compris', 'transport included'), 'in_both': ('serrage et transport compris', 'make-up and transport included'),
     'sec_sale': ('ARTICLES EN VENTE', 'ITEMS FOR SALE'), 'h_disc': ('Remise', 'Discount'), 'sale_tot': ('Total articles en vente', 'Total items for sale'), 'pn': ('Réf.', 'P/N'),
     'sec_tight': ('SERRAGE · TONG & MAKE-UP', 'TONG & MAKE-UP SERVICE'), 'sec_tr': ('TRANSPORT', 'TRANSPORT'), 'sec_op': ('OPÉRATEURS', 'OPERATORS'),
    }
    for i, ((tf, xf), (te, xe)) in enumerate(zip(CONDS_FR, CONDS_EN), 1): TXT[f'c{i}t'] = (tf, te); TXT[f'c{i}'] = (xf, xe)
    wsX['A1'], wsX['B1'], wsX['C1'] = 'Clé', 'Français', 'English'
    for c in 'ABC': wsX[f'{c}1'].font = font(9, True, 'FFFFFF'); wsX[f'{c}1'].fill = fill(NAVY)
    for i, (k, (fr, en)) in enumerate(TXT.items(), start=2):
        wsX[f'A{i}'], wsX[f'B{i}'], wsX[f'C{i}'] = k, fr, en
        for c in 'ABC': wsX[f'{c}{i}'].alignment = Alignment(wrap_text=True, vertical='top')
    for c, w in zip('ABC', (14, 60, 60)): wsX.column_dimensions[c].width = w
    XEND = len(TXT) + 1
    T = lambda k: f'INDEX(Textes!$B$2:$C${XEND},MATCH("{k}",Textes!$A$2:$A${XEND},0),Listes!$H$1)'

    # ================= 1 AFFAIRE
    ws = wsA
    for col, w in zip('ABCDEFG', (2, 28, 38, 3, 30, 46, 2)): ws.column_dimensions[col].width = w
    banner(ws, 'DEVIS 2027', "Remplir les onglets 1, 2 et 3 : le devis (4) se complète tout seul. Cases bleues = à saisir.", 7)
    if EXEMPLE:
        ws['F1'] = 'EXEMPLE · tarifs fictifs'; ws['F1'].font = font(11, True, 'FFFFFF'); ws['F1'].fill = fill(RED); ws['F1'].alignment = Alignment(horizontal='center', vertical='center')
    section(ws, 5, 2, 3, "L'AFFAIRE"); section(ws, 5, 5, 6, "L'OFFRE")
    for r, t in [(6, "N° d'offre"), (7, 'Date'), (8, 'Client'), (9, "À l'attention de"), (10, 'Puits / Chantier')]: label(ws, f'B{r}', t)
    for r, t in [(6, 'Établi par'), (7, 'E-mail'), (8, 'Téléphone'), (9, "Validité de l'offre"), (10, 'Incoterm aller (ou unique)'), (11, 'Conditions de règlement'), (12, 'Incoterm retour (si différent)'), (13, 'Lieu / puits / projet aller'), (14, 'Lieu / puits / projet retour')]: label(ws, f'E{r}', t)
    for ref in ('C6', 'C8', 'C9', 'C10'): inp(ws, ref)
    inp(ws, 'C7', None, 'dd/mm/yyyy')
    inp(ws, 'F6'); dv_list(ws, 'F6', 'A', False)
    for r in (7, 8): ws[f'F{r}'].font = font(10.5, c=MUTED); ws[f'F{r}'].alignment = Alignment(vertical='center', indent=1); ws[f'F{r}'].border = Border(bottom=thin())
    ws['F7'] = '=IFERROR(VLOOKUP(F6,Listes!$A$2:$B$12,2,FALSE),"")'; ws['F8'] = '+33 (0)5 59 04 50 45'
    for ref, col, v in (('F9', 'E', '15 jours / 15 days'), ('F10', 'D', 'EXW'), ('F11', 'F', '30 jours date de facture / 30 days invoice date')):
        inp(ws, ref, v); dv_list(ws, ref, col, col == 'G')
    inp(ws, 'F12'); dv_list(ws, 'F12', 'D', False)   # facultatif : laisser vide si l'incoterm est le même à l'aller et au retour
    inp(ws, 'F13', 'Lons' if not EXEMPLE else 'Puits Lacq-12'); inp(ws, 'F14')   # lieu nommé de l'incoterm (ville, puits, projet) ; retour vide = pas de lieu
    for r in range(6, 15): ws.row_dimensions[r].height = 22
    ws['B17'] = '➜ Étape suivante : onglet « 2 Matériel »'; ws['B17'].font = font(11, True, BLUE)
    if EXEMPLE:
        ws['C6'] = '26-OFF-0123'; ws['C7'] = datetime.date(2026, 10, 28); ws['C8'] = 'Geopetrol'; ws['C9'] = 'M. Dupont'; ws['C10'] = 'Puits Lacq-12 · CLU108'
        ws['F6'] = 'Paul HYNDERICK'

    # ================= 2 MATÉRIEL
    ws = wsM
    for col, w in zip('ABCDEFGHIJKLMN', (5, 10, 56, 7, 13, 13, 11, 14, 12, 11, 11, 8, 8, 12)): ws.column_dimensions[col].width = w
    banner(ws, 'MATÉRIEL DU DEVIS', "Une ligne par référence (quantité 2 = 2 lignes sur la tool list). Pour un titre de groupe (ex. BHA #1), mettre « Oui » dans Bannière et écrire le titre en Description.", 14)
    heads = ['#', 'Bannière ?', 'Description  (ou titre de bannière)', 'Qté', 'Stand-by (S)\n€ / jour', 'Opérations (O)\n€ / jour', 'UC\n€ / item', 'LIH / DBR\n€ / item', 'Inspection\n€ / item', 'Restocking\n€', 'Inclus au\nforfait ?', 'Lignes\ntool list', 'Cumul', 'Forfait\n€ (calc.)']
    for i, h in enumerate(heads, 1):
        c = ws.cell(5, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE if i <= 11 else '7A8CA3')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 34
    for r in range(M1, M2 + 1):
        ws.row_dimensions[r].height = 21
        ws[f'A{r}'] = f'=IF(AND(L{r}>0,B{r}<>"Oui"),COUNTIFS(L${M1}:L{r},">0",B${M1}:B{r},"<>Oui"),"")'
        ws[f'A{r}'].font = font(10, True, MUTED); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        for col in 'BCDEFGHIJK':
            inp(ws, f'{col}{r}', None, '#,##0.00' if col in 'EFGHIJ' else ('0' if col == 'D' else None), 'center' if col != 'C' else 'left')
        inp(ws, f'K{r}', None, None, 'center')
        ws[f'L{r}'] = f'=IF($C{r}="",0,IF($B{r}="Oui",1,IF(N($D{r})>0,INT($D{r}),1)))'
        ws[f'M{r}'] = f'=SUM(L${M1}:L{r})'
        ws[f'N{r}'] = f'=IF(AND(L{r}>0,B{r}<>"Oui",OR(K{r}="Oui",K{r}="Sans UC",K{r}="Stand-by seul")),L{r}*(N(E{r})*N({OP}$C$18)+IF(K{r}="Stand-by seul",0,N(F{r})*N({OP}$C$19))+IF(OR(K{r}="Sans UC",K{r}="Stand-by seul"),0,N(G{r}))),0)'
        ws[f'L{r}'].number_format = '0;-0;;@'; ws[f'N{r}'].number_format = '#,##0;-#,##0;;@'
        for col in 'LMN': ws[f'{col}{r}'].font = font(9, c='7A8CA3'); ws[f'{col}{r}'].alignment = Alignment(horizontal='center', vertical='center')
    dv_list(ws, f'K{M1}:K{M2}', 'S'); dv_list(ws, f'B{M1}:B{M2}', 'G')
    dvq = DataValidation(type='whole', operator='between', formula1='1', formula2='99', allow_blank=True, showErrorMessage=True, error='Quantité entière entre 1 et 99.')
    ws.add_data_validation(dvq); dvq.add(f'D{M1}:D{M2}')
    ws.conditional_formatting.add(f'A{M1}:K{M2}', FormulaRule(formula=[f'$B{M1}="Oui"'], fill=fill('C9DAF0'), font=Font(name=F, bold=True, color=NAVY)))
    ws.cell(M2 + 2, 3).value = f'=SUM(L{M1}:L{M2})&" ligne(s) sur la tool list  ·  "&COUNTIFS(L{M1}:L{M2},">0",B{M1}:B{M2},"<>Oui")&" outil(s) au devis"'
    ws.cell(M2 + 2, 3).font = font(10, True, BLUE)
    ws.cell(M2 + 3, 3).value = 'Pour la liste de matériel : copier les colonnes B à D (Bannière, Description, Qté) et les coller dans le classeur « Tool List » (sans les prix).'
    ws.cell(M2 + 3, 3).font = font(9, i=True, c=MUTED)
    ws.cell(M2 + 4, 3).value = f'Capacité : {NM} lignes (bannières comprises). L’onglet 4 les affiche toutes ; si des lignes manquent, appuyer sur Ctrl + Alt + L. Colonnes grises (L à N) : calculs, ne pas modifier.'
    ws.cell(M2 + 4, 3).font = font(9, i=True, c=MUTED)
    ws.freeze_panes = 'D6'
    if EXEMPLE:
        rows = [('Oui', 'BHA #1', None, None, None, None, None, None, None, ''),
                ('', 'Stab 5-7/8 OD, 2-1/4" ID - 3-1/2" IF Pin x Box', 1, 85, 120, 40, 4200, 150, 600, 'Oui'),
                ('', 'XO 3-1/2" IF Pin x 2-7/8" EU Box', 2, 20, 30, 10, 900, 60, 150, 'Oui'),
                ('Oui', 'BHA #2', None, None, None, None, None, None, None, ''),
                ('', 'XO 3-1/2" IF Box x 2-7/8" EU Pin', 1, 20, 30, 10, 900, 60, 150, 'Non')]
        for i, row in enumerate(rows):
            r = M1 + i
            for col, v in zip('BCDEFGHIJK', row):
                if v not in (None, ''): ws[f'{col}{r}'] = v

    # ================= 3 OPTIONS
    ws = wsO
    for col, w in zip('ABCDEFGH', (2, 52, 12, 40, 9, 14, 28, 14)): ws.column_dimensions[col].width = w
    banner(ws, 'OPTIONS ET FORFAIT', "Une option sur « Non » disparaît du devis. Serrage, transport et opérateurs s'affichent chacun dans leur bloc ; le forfait dans un bandeau final.", 8)
    for i, h in enumerate(['', 'Option', 'Inclure ?', 'Intitulé affiché (facultatif)', 'Qté', 'Prix €', 'Unité / mode', 'Total €'], 1):
        if i == 1: continue
        c = ws.cell(5, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 28
    def optrow(r, nom, inc, unit, listcol, strict, qtylabel=None):
        ws.row_dimensions[r].height = 26
        ws[f'B{r}'] = nom; ws[f'B{r}'].font = font(10.5, True, NAVY); ws[f'B{r}'].alignment = Alignment(vertical='center', indent=1)
        inp(ws, f'C{r}', inc, None, 'center'); inp(ws, f'D{r}'); inp(ws, f'E{r}', 1, '0', 'center'); inp(ws, f'F{r}', None, '#,##0.00', 'center'); inp(ws, f'G{r}', unit, None, 'center')
        ws[f'H{r}'] = f'=IF(C{r}="Oui",IF(AND(G{r}="Coût réel +15 %",F{r}=""),0,N(E{r})*N(F{r})),0)'
        ws[f'H{r}'].number_format = '#,##0.00'; ws[f'H{r}'].font = font(10.5, True); ws[f'H{r}'].alignment = Alignment(horizontal='center', vertical='center')
        dv_list(ws, f'C{r}', 'G'); dv_list(ws, f'G{r}', listcol, strict)
    optrow(6, '👷  Opérateur 1 · tarif journalier', 'Non', '€/jour/pers', 'L', False); ws['D6'] = 'Directional Driller'
    for r, nom, titre in [(7, '👷  Opérateur 2 · tarif journalier', 'MWD'), (8, '👷  Opérateur 3 · tarif journalier', 'Fishing Operator'), (9, '👷  Opérateur 4 · tarif journalier', 'Whipstock Operator')]:
        optrow(r, nom, 'Non', '€/jour/pers', 'L', False); ws[f'D{r}'] = titre
    optrow(10, '👷  Opérateurs · Mob / Demob (Qté = nombre de personnes)', 'Non', '€/pers', 'L', False)
    optrow(11, '🔧  Serrage · prix par serrage (Qté = nombre de serrages)', 'Non', '€/serrage', 'L', False)
    optrow(12, '🚚  Transport MOB', 'Oui', 'Coût réel +15 %', 'M', True)
    optrow(13, '🚚  Transport DEMOB', 'Oui', 'Coût réel +15 %', 'M', True)
    ws.row_dimensions[14].height = 26
    ws['B14'] = '📅  Facturation des week-ends et jours fériés'; ws['B14'].font = font(10.5, True, NAVY); ws['B14'].alignment = Alignment(vertical='center', indent=1)
    inp(ws, 'C14', 'Non', None, 'center'); inp(ws, 'D14'); dv_list(ws, 'C14', 'G')
    ws['E14'] = "Oui : une ligne « week-ends et jours fériés facturés » s'ajoute au devis, avant le forfait. L'intitulé (colonne D) complète la ligne si besoin (ex. majoration)."
    ws['E14'].font = font(8.5, c=MUTED); ws['E14'].alignment = Alignment(vertical='center', wrap_text=True); ws.merge_cells('E14:H14')
    section(ws, 15, 2, 8, '📦  FORFAIT · bandeau final du devis, avec son coût')
    optrow(16, 'Forfait', 'Non', CALC, 'N', True)
    ws['H16'] = f'=IF(C16="Oui",IF(C26<>"",C26,IF(G16="{CALC}",IF(F16<>"",F16,C25),N(E16)*N(F16))),0)'
    label(ws, 'B17', 'Périmètre affiché sous le forfait'); inp(ws, 'D17'); ws.merge_cells('D17:H17'); ws.row_dimensions[17].height = 30
    label(ws, 'B18', 'Forfait calculé · jours de stand-by (S)'); inp(ws, 'C18', 3, '0', 'center')
    label(ws, 'B19', 'Forfait calculé · jours d’opérations (O)'); inp(ws, 'C19', 2, '0', 'center')
    label(ws, 'B20', 'Montant calculé des lignes « Inclus au forfait »'); ws['C20'] = f'=SUM({MT}$N${M1}:$N${M2})'
    ws['C20'].number_format = '#,##0.00 "€"'; ws['C20'].font = font(10.5, True); ws['C20'].alignment = Alignment(horizontal='center', vertical='center')
    ws['D18'] = ('Forfait habituel : 3 jours de stand-by + 2 jours d’opérations + toutes les utilisations de charge (UC), sur les lignes « Inclus au forfait » de l’onglet 2. '
                 'Laisser « Montant du forfait retenu » (ligne 26) vide pour utiliser ce calcul (plus serrage, transport et opérateur si cochés), ou y saisir le montant à facturer. Qté sert pour le mode « par jour » (nombre de jours).')
    ws['D18'].font = font(9, i=True, c=MUTED); ws['D18'].alignment = Alignment(wrap_text=True, vertical='top', indent=1); ws.merge_cells('D18:H20')
    for r, t, v, note in [(21, 'Afficher les prix des lignes du forfait sur le devis', 'Non', 'Oui : chaque ligne garde ses tarifs ; Non : « incl. » ; LIH seulement : « incl. » partout sauf la colonne LIH / DBR, qui garde sa valeur ; LIH + Redress : idem plus la colonne UC (redress). Dans tous les cas le prix final du forfait apparaît dans le bandeau.'),
                          (22, 'Inclure le serrage dans le forfait', 'Oui', 'Le prix du serrage s’ajoute au montant calculé du forfait.'),
                          (23, 'Inclure le transport dans le forfait', 'Oui', 'Le transport MOB et DEMOB (s’ils ont un prix forfaitaire) s’ajoute au montant calculé.'),
                          (24, 'Inclure l’opérateur dans le forfait', 'Oui', 'Les lignes opérateur (4 tarifs journaliers et mob / demob, si « Oui » dans l’option) s’ajoutent au montant calculé.')]:
        label(ws, f'B{r}', t); inp(ws, f'C{r}', v, None, 'center'); dv_list(ws, f'C{r}', 'R' if r == 21 else 'G'); ws.row_dimensions[r].height = 36 if r == 21 else 22
        ws[f'D{r}'] = note; ws[f'D{r}'].font = font(9, i=True, c=MUTED); ws[f'D{r}'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells(f'D{r}:H{r}')
    label(ws, 'B25', 'Montant calculé du forfait (lignes + serrage + transport + opérateur)')
    ws['C25'] = 'C20+IF(AND(C22="Oui",C11="Oui"),H11,0)+IF(C23="Oui",IF(C12="Oui",H12,0)+IF(C13="Oui",H13,0),0)+IF(C24="Oui",H6+H7+H8+H9+H10,0)'; ws['C25'] = '=' + ws['C25'].value
    ws['C25'].number_format = '#,##0.00 "€"'; ws['C25'].font = font(10.5, True); ws['C25'].alignment = Alignment(horizontal='center', vertical='center')
    label(ws, 'B26', 'Montant du forfait retenu : saisir pour remplacer le calcul'); inp(ws, 'C26', None, '#,##0.00', 'center'); ws['C26'].font = font(11, True, BLUE)
    ws['D26'] = 'Laisser vide = montant calculé. Saisir un montant (remise, prix négocié) : les lignes de calcul et leurs tarifs ne changent pas, seul le montant du forfait facturé change.'
    ws['D26'].font = font(9, i=True, c=MUTED); ws['D26'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('D26:H26'); ws.row_dimensions[26].height = 30
    label(ws, 'B27', 'Écart du montant retenu par rapport au calcul'); ws['C27'] = '=IF(OR(C26="",C25=0),"",C26/C25-1)'; ws['C27'].number_format = '0.0%'; ws['C27'].font = font(10, c=MUTED); ws['C27'].alignment = Alignment(horizontal='center', vertical='center')
    section(ws, 28, 2, 8, '📑  COLONNES FACULTATIVES DU DEVIS')
    for r, t, note in [(29, 'Colonne Inspection (€ / item)', 'Oui : la colonne Inspection s\'affiche sur le devis (valeurs saisies ligne par ligne dans l\'onglet 2).'),
                       (30, 'Colonne Restocking charge (€)', 'Oui : la colonne Restocking s\'affiche sur le devis (valeurs saisies ligne par ligne dans l\'onglet 2).')]:
        label(ws, f'B{r}', t); inp(ws, f'C{r}', 'Non', None, 'center'); dv_list(ws, f'C{r}', 'G'); ws.row_dimensions[r].height = 22
        ws[f'D{r}'] = note; ws[f'D{r}'].font = font(9, i=True, c=MUTED); ws[f'D{r}'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells(f'D{r}:H{r}')
    ws['D31'] = 'Puis, sur l\'onglet 4 Devis, cliquer sur le [+] au-dessus des colonnes (ou sélectionner H:K, clic droit > Afficher) : par défaut les deux colonnes sont repliées.'
    ws['D31'].font = font(9, i=True, c=RED); ws['D31'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('D31:H31'); ws.row_dimensions[31].height = 28
    ws['B33'] = 'Rappels'; ws['B33'].font = font(10, True, BLUE)
    for i, t in enumerate(["Transport « Coût réel +15 % » : aucun montant affiché. Choisir « Forfait » pour imposer un prix.",
                           "Lignes couvertes par le forfait : mettre « Oui » dans « Inclus au forfait » (onglet 2). « Sans UC » : stand-by + opérations sans l'UC (ex. grapple sans redressage) ; « Stand-by seul » : stand-by uniquement. Elles s’affichent « incl. » sur le devis."]):
        ws[f'B{34+i}'] = t; ws[f'B{34+i}'].font = font(9.5, c=MUTED)
    if EXEMPLE:
        ws['C14'] = 'Oui'; ws['C6'] = 'Oui'; ws['F6'] = 750; ws['C10'] = 'Oui'; ws['F10'] = 300; ws['C11'] = 'Oui'; ws['E11'] = 4; ws['F11'] = 180
        ws['C16'] = 'Oui'; ws['D17'] = 'Location du stabilisateur et des 3 XO'
    ws.freeze_panes = 'A6'


    # ================= 3b VENTE (facultatif) : articles vendus en plus de la location, affichés dans un bloc du devis
    ws = wsV
    for col, w in zip('ABCDEFGHI', (5, 11, 18, 52, 8, 16, 10, 16, 2)): ws.column_dimensions[col].width = w
    banner(ws, 'ARTICLES EN VENTE (FACULTATIF)', "Pour ajouter à l'offre de location des articles vendus (pièces, consommables, outils). « Non » = aucun bloc vente sur le devis.", 9)
    ws.merge_cells('B5:C5'); label(ws, 'B5', 'Ajouter les articles en vente au devis ?'); inp(ws, 'D5', 'Non', None, 'center'); dv_list(ws, 'D5', 'G')
    ws['E5'] = 'Oui : un bloc « ARTICLES EN VENTE » (avec son total € HT) s\'affiche sur le devis, juste après le matériel en location, au-dessus du serrage. Il n\'entre pas dans le forfait.'
    ws['E5'].font = font(9, i=True, c=MUTED); ws['E5'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('E5:H5'); ws.row_dimensions[5].height = 30
    for i, h in enumerate(['#', 'Bannière ?', 'Référence\n(facultatif)', 'Description  (ou titre de bannière)', 'Qté', 'Prix unitaire\n€ HT', 'Remise\n%', 'Total\n€ HT'], 1):
        c = ws.cell(7, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE if i < 8 else '7A8CA3'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[7].height = 32
    for r in range(V1, V2 + 1):
        ws.row_dimensions[r].height = 21
        ws[f'A{r}'] = f'=IF(AND(D{r}<>"",B{r}<>"Oui",N(E{r})>0),COUNTIFS(D${V1}:D{r},"<>",B${V1}:B{r},"<>Oui",E${V1}:E{r},">0"),"")'; ws[f'A{r}'].font = font(10, True, MUTED); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        inp(ws, f'B{r}', None, None, 'center'); inp(ws, f'C{r}', None, None, 'center'); inp(ws, f'D{r}'); inp(ws, f'E{r}', None, '0', 'center'); inp(ws, f'F{r}', None, '#,##0.00', 'center'); inp(ws, f'G{r}', None, '0%', 'center')
        ws[f'H{r}'] = f'=IF(AND(D{r}<>"",B{r}<>"Oui",N(E{r})>0),N(E{r})*N(F{r})*(1-N(G{r})),0)'; ws[f'H{r}'].number_format = '#,##0.00;-#,##0.00;;@'; ws[f'H{r}'].font = font(10, True); ws[f'H{r}'].alignment = Alignment(horizontal='center', vertical='center')
    dv_list(ws, f'B{V1}:B{V2}', 'G')
    dvr = DataValidation(type='decimal', operator='between', formula1='0', formula2='1', allow_blank=True, showErrorMessage=True, error='Remise entre 0 % et 100 %.'); ws.add_data_validation(dvr); dvr.add(f'G{V1}:G{V2}')
    ws.conditional_formatting.add(f'A{V1}:G{V2}', FormulaRule(formula=[f'$B{V1}="Oui"'], fill=fill('C9DAF0'), font=Font(name=F, bold=True, color=NAVY)))
    ws.cell(V2 + 2, 4).value = 'TOTAL ARTICLES EN VENTE (€ HT)'; ws.cell(V2 + 2, 4).font = font(10.5, True, NAVY); ws.cell(V2 + 2, 4).alignment = Alignment(horizontal='right', vertical='center')
    ws.cell(V2 + 2, 8).value = f'=SUM(H{V1}:H{V2})'; ws.cell(V2 + 2, 8).number_format = '#,##0.00 "€"'; ws.cell(V2 + 2, 8).font = font(11, True, BLUE); ws.cell(V2 + 2, 8).alignment = Alignment(horizontal='center', vertical='center')
    ws.cell(V2 + 3, 4).value = f'Capacité : {NV} lignes (bannières comprises). Bannière : « Oui » dans la colonne Bannière, titre dans Description (bandeau sur le devis, ex. « Pièces de rechange »). Un article compte s\'il a une description et une quantité. Prix HT ; la remise s\'applique au prix unitaire.'
    ws.cell(V2 + 3, 4).font = font(9, i=True, c=MUTED)
    ws.cell(V2 + 4, 4).value = 'Après modification, appuyer sur Ctrl + Alt + L sur l\'onglet 4 Devis pour actualiser les lignes.'; ws.cell(V2 + 4, 4).font = font(9, i=True, c=MUTED)
    ws.freeze_panes = 'A8'
    if EXEMPLE:
        ws['D5'] = 'Oui'
        for i, (ban, ref, d, q, pu, rem) in enumerate([('Oui', '', 'Pièces de rechange', None, None, 0), ('', 'KIT-JT-01', 'Kit de joints et filetages de rechange (jeu complet)', 2, 180, 0), ('', 'BK-5875', 'Panier de repêchage 5-7/8" (basket catcher), remplacement', 1, 950, 0.05),
                                                       ('Oui', '', 'Consommables', None, None, 0), ('', 'CONSO-FSH', 'Lot de consommables fishing (graisse, fil de sécurité…)', 1, 320, 0)]):
            r = V1 + i
            for col, v in zip('BCDEF', (ban, ref, d, q, pu)):
                if v not in (None, ''): ws[f'{col}{r}'] = v
            if rem: ws[f'G{r}'] = rem

    # ================= 4 DEVIS (portrait A4) : flux dynamique, sans lignes vides entre matériel et prestations
    # --- feuille de calcul masquée « Flux » : liste compactée des lignes à afficher
    wsF = new_sheet(wb, 'Flux', '9FB6CE'); wsF.sheet_state = 'hidden'
    for i, h in enumerate(['actif', 'rang', 'type', '#', 'libellé', 'qté', 'v1', 'v2', 'v3', 'v4', 'v5', 'v6'], 1): wsF.cell(1, i).value = h
    FR0 = 2; B0 = FR0 + NM; B0T = B0 + 2 + NV + 2          # le bloc « articles en vente » (NV + 2 lignes) s'insère juste après le matériel, au-dessus du serrage
    FR1 = B0T + 13       # lignes matériel puis blocs serrage / transport / opérateurs / forfait
    for i in range(NM):
        r = 2 + i; m = M1 + i
        forfd = f'AND(OR({MT}$K{m}="Oui",{MT}$K{m}="Sans UC",{MT}$K{m}="Stand-by seul"),{OP}$C$16="Oui")'; forf = f'AND({forfd},{OP}$C$21<>"Oui")'; lihm = f'OR({OP}$C$21="LIH seulement",{OP}$C$21="LIH + Redress")'; redm = f'{OP}$C$21="LIH + Redress"'
        wsF[f'A{r}'] = f'=IF({MT}$L{m}>0,1,0)'
        wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'
        wsF[f'C{r}'] = f'=IF(A{r}=1,IF({MT}$B{m}="Oui","BAN","ITM"),"")'
        wsF[f'D{r}'] = f'=IF(C{r}="ITM",{MT}$A{m},"")'
        wsF[f'E{r}'] = f'=IF(C{r}="BAN",UPPER({MT}$C{m}),IF(C{r}="ITM",{MT}$C{m}&IF({forfd},"  ·  "&{T("incl_long")},""),""))'
        wsF[f'F{r}'] = f'=IF(C{r}="ITM",{MT}$L{m},"")'
        for col, mc in zip('GHIJKL', 'EFGHIJ'):
            core = f'IF({forf},{T("incl")},IF({MT}${mc}{m}="","",{MT}${mc}{m}))'
            if col == 'I': core = f'IF(AND({forf},NOT({redm})),{T("incl")},IF({MT}${mc}{m}="","",{MT}${mc}{m}))'      # UC (redress) : visible en mode « LIH + Redress »
            if col == 'J': core = f'IF(AND({forf},NOT({lihm})),{T("incl")},IF({MT}${mc}{m}="","",{MT}${mc}{m}))'      # LIH : visible en mode « LIH seulement"
            if col in 'KL': core = f'IF({OP}$C${29 if col == "K" else 30}<>"Oui","",{core})'      # colonnes facultatives (onglet 3)
            wsF[f'{col}{r}'] = f'=IF(C{r}="ITM",{core},"")'
    def f_head(r, flag, hkey):
        wsF[f'A{r}'] = f'=IF({flag},1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,"HDR","")'
        wsF[f'E{r}'] = f'={T(hkey)}'; wsF[f'F{r}'] = f'={T("h_qty")}'; wsF[f'G{r}'] = f'={T("h_unit")}'; wsF[f'H{r}'] = f'={T("h_pu")}'; wsF[f'I{r}'] = f'={T("h_tot")}'
    def f_line(r, o, defkey, note=None, fi='FALSE'):
        inc = f'{OP}$C${o}="Oui"'; cost = f'{OP}$G${o}="Coût réel +15 %"'; masked = f'AND({fi},{OP}$C$21<>"Oui")'
        wsF[f'A{r}'] = f'=IF({inc},1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,"LIN","")'
        wsF[f'E{r}'] = (f'=IF({OP}$D${o}<>"",{OP}$D${o},{T(defkey)})' + (f'&"  ·  "&{T(note)}' if note else '') + f'&IF({fi},"  ·  "&{T("incl_long")},"")')
        wsF[f'F{r}'] = f'=IF({cost},"",{OP}$E${o})'
        wsF[f'G{r}'] = f'=IF({cost},"",IF(Listes!$H$1=2,SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({OP}$G${o},"jour","day"),"serrage","make-up"),"unité","unit"),"forfait","lump sum"),{OP}$G${o}))'
        wsF[f'H{r}'] = f'=IF({masked},{T("incl")},IF({cost},{T("at_cost")},IF({OP}$F${o}="","",{OP}$F${o})))'
        wsF[f'I{r}'] = f'=IF({masked},{T("incl")},IF({cost},"—",{OP}$H${o}))'
    fo = f'AND({OP}$C$16="Oui",{OP}$C$22="Oui")'; ft = f'AND({OP}$C$16="Oui",{OP}$C$23="Oui")'
    B0S = B0 + NV + 2       # le serrage vient après le bloc « articles en vente »
    f_head(B0S, f'{OP}$C$11="Oui"', 'sec_tight'); f_line(B0S + 1, 11, 'tight', None, fo)
    f_head(B0T + 2, f'OR({OP}$C$12="Oui",{OP}$C$13="Oui")', 'sec_tr'); f_line(B0T + 3, 12, 'tr_mob', None, ft); f_line(B0T + 4, 13, 'tr_dem', None, ft)
    fp = f'AND({OP}$C$16="Oui",{OP}$C$24="Oui")'
    OPR = (6, 7, 8, 9)
    f_head(B0T + 5, 'OR(' + ','.join(f'{OP}$C${o}="Oui"' for o in OPR + (10,)) + ')', 'sec_op')
    for k, o in enumerate(OPR): f_line(B0T + 6 + k, o, 'op_day', None, fp)
    f_line(B0T + 10, 10, 'op_mob', None, fp)
    inc = f'{OP}$C$16="Oui"'
    wsF[f'A{B0T+11}'] = f'=IF({OP}$C$14="Oui",1,0)'; wsF[f'B{B0T+11}'] = f'=IF(A{B0T+11}=1,COUNTIF(A$2:A{B0T+11},1),"")'; wsF[f'C{B0T+11}'] = f'=IF(A{B0T+11}=1,"FD","")'
    wsF[f'E{B0T+11}'] = f'={T("we_line")}&IF({OP}$D$14<>"","  ·  "&{OP}$D$14,"")'
    wsF[f'A{B0T+12}'] = f'=IF({inc},1,0)'; wsF[f'B{B0T+12}'] = f'=IF(A{B0T+12}=1,COUNTIF(A$2:A{B0T+12},1),"")'; wsF[f'C{B0T+12}'] = f'=IF(A{B0T+12}=1,"FB","")'
    days = f'IF({OP}$G$16="{CALC}",{OP}$C$18+{OP}$C$19,IF({OP}$G$16="Forfait par jour",{OP}$E$16,""))'
    sin = f'AND({OP}$C$11="Oui",{OP}$C$22="Oui")'; tin = f'AND(OR({OP}$C$12="Oui",{OP}$C$13="Oui"),{OP}$C$23="Oui")'
    oin = 'AND(OR(' + ','.join(f'{OP}$C${o}="Oui"' for o in OPR + (10,)) + f'),{OP}$C$24="Oui")'
    parts = f'IF({sin},", "&{T("p_tight")},"")&IF({tin},", "&{T("p_tr")},"")&IF({oin},", "&{T("p_op")},"")'
    incl = f'IF(({parts})="","",{T("incl_pfx")}&" "&MID({parts},3,99))'
    wsF[f'E{B0T+12}'] = f'=UPPER({T("forfait")})&IF({days}<>"","  "&{days}&" "&{T("days")},"")&IF({incl}<>"","   ·   "&{incl},"")&IF({OP}$D$16<>"","   ·   "&{OP}$D$16,"")'
    wsF[f'J{B0T+12}'] = f'=FIXED({OP}$H$16,2)&" € HT"'      # montant du forfait dans la colonne H du devis (toujours visible)
    wsF[f'E{B0T+13}'] = f'=IF({OP}$D$17="","",{OP}$D$17)'
    wsF[f'A{B0T+13}'] = f'=IF(AND({inc},E{B0T+13}<>""),1,0)'; wsF[f'B{B0T+13}'] = f'=IF(A{B0T+13}=1,COUNTIF(A$2:A{B0T+13},1),"")'; wsF[f'C{B0T+13}'] = f'=IF(A{B0T+13}=1,"FD","")'
    # ---- bloc « ARTICLES EN VENTE » (onglet 3b) : en-tête, une ligne par article ou bannière, total
    V0 = B0; vinc = f'{VS}$D$5="Oui"'; vany = f'{VS}$H${V2+2}>0'
    wsF[f'A{V0}'] = f'=IF(AND({vinc},{vany}),1,0)'; wsF[f'B{V0}'] = f'=IF(A{V0}=1,COUNTIF(A$2:A{V0},1),"")'; wsF[f'C{V0}'] = f'=IF(A{V0}=1,"HDR","")'
    wsF[f'E{V0}'] = f'={T("sec_sale")}'; wsF[f'F{V0}'] = f'={T("h_qty")}'; wsF[f'G{V0}'] = f'={T("h_disc")}'; wsF[f'H{V0}'] = f'={T("h_pu")}'; wsF[f'I{V0}'] = f'={T("h_tot")}'
    for i in range(NV):
        r = V0 + 1 + i; m = V1 + i
        ban = f'{VS}$B{m}="Oui"'
        wsF[f'A{r}'] = f'=IF(AND({vinc},{vany},{VS}$D{m}<>"",OR({ban},N({VS}$E{m})>0)),1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,IF({ban},"BAN","LIN"),"")'
        wsF[f'E{r}'] = f'=IF(A{r}=1,IF({ban},UPPER({VS}$D{m}),{VS}$D{m}&IF({VS}$C{m}<>"","  ·  "&{T("pn")}&" "&{VS}$C{m},"")),"")'
        wsF[f'F{r}'] = f'=IF(AND(A{r}=1,NOT({ban})),{VS}$E{m},"")'; wsF[f'G{r}'] = f'=IF(AND(A{r}=1,NOT({ban}),N({VS}$G{m})>0),TEXT({VS}$G{m},"0%"),"")'
        wsF[f'H{r}'] = f'=IF(AND(A{r}=1,NOT({ban}),{VS}$F{m}<>""),{VS}$F{m},"")'; wsF[f'I{r}'] = f'=IF(AND(A{r}=1,NOT({ban})),{VS}$H{m},"")'
    rT = V0 + NV + 1
    wsF[f'A{rT}'] = f'=A{V0}'; wsF[f'B{rT}'] = f'=IF(A{rT}=1,COUNTIF(A$2:A{rT},1),"")'; wsF[f'C{rT}'] = f'=IF(A{rT}=1,"TOT","")'
    wsF[f'E{rT}'] = f'=UPPER({T("sale_tot")})&"  ("&{T("ht")}&")"'; wsF[f'I{rT}'] = f'={VS}$H${V2+2}'
    for rr in range(FR0, FR1 + 1):
        for cc in 'DEFGHIJKL':
            if wsF[f'{cc}{rr}'].value is None: wsF[f'{cc}{rr}'] = '=""'
    FL = lambda col: f'Flux!${col}${FR0}:${col}${FR1}'

    ws = wsD
    for col, w in zip('ABCDEFGHIJK', (1.5, 4.5, 45, 5, 10, 10, 10, 14, 9.5, 9.5, 1.5)): ws.column_dimensions[col].width = w
    for r in (1, 2, 3):
        for c in range(1, 12): ws.cell(r, c).fill = fill(NAVY if r < 3 else CYAN)
    ws.row_dimensions[1].height = 40; ws.row_dimensions[2].height = 26; ws.row_dimensions[3].height = 5
    img = XLImage(LOGO); img.width, img.height = 250, 57; ws.add_image(img, 'B1')
    ws.merge_cells('D1:J1'); ws['D1'] = '=' + T('title'); ws['D1'].font = font(14, True, 'FFFFFF'); ws['D1'].alignment = Alignment(horizontal='right', vertical='center')
    ws.merge_cells('D2:J2'); DT = f'IF({AF}$C$7="","",IF(ISNUMBER({AF}$C$7),TEXT(DAY({AF}$C$7),"00")&"/"&TEXT(MONTH({AF}$C$7),"00")&"/"&YEAR({AF}$C$7),{AF}$C$7&""))'   # date saisie en vraie date ou en texte
    ws['D2'] = f'=IF({AF}$C$6="","","N° "&{AF}$C$6)&IF(AND({AF}$C$6<>"",{AF}$C$7<>"")," · ","")&{DT}'
    ws['D2'].font = font(11, c='9FD8F5'); ws['D2'].alignment = Alignment(horizontal='right', vertical='center')
    ws.row_dimensions[4].height = 8
    txt0 = lambda f: f'=""&{f[1:]}' if f.count('!') == 1 and '&' not in f and 'IF(' not in f else f
    def info(r, c1, c2, key, formula):
        ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2); ws.merge_cells(start_row=r+1, start_column=c1, end_row=r+1, end_column=c2)
        x, y = ws.cell(r, c1), ws.cell(r+1, c1)
        x.value = '=UPPER(' + T(key) + ')'; x.font = font(7.5, True, MUTED); x.alignment = Alignment(vertical='bottom', indent=1)
        y.value = txt0(formula); y.font = font(10.5, True); y.alignment = Alignment(vertical='top', indent=1, wrap_text=True)
        for k in range(c1, c2 + 1): ws.cell(r+1, k).border = Border(bottom=thin())
    GR = [(2, 3), (4, 6), (7, 8)]; a = lambda c: AF + c      # blocs d'infos : jamais dans les colonnes I:J (repliées par défaut)
    for r, items in [(5, [('client', '=' + a('$C$8')), ('offer', '=' + a('$C$6')), ('date', '=' + DT)]),
                     (7, [('attn', '=' + a('$C$9')), ('well', '=' + a('$C$10')), ('by', '=' + a('$F$6'))]),
                     (9, [('inco', f'=IF({a("$F$12")}="",TRIM({a("$F$10")}&" "&{a("$F$13")}),{T("inco_out")}&" "&TRIM({a("$F$10")}&" "&{a("$F$13")})&"   ·   "&{T("inco_ret")}&" "&TRIM({a("$F$12")}&" "&{a("$F$14")}))'), ('valid', '=' + a('$F$9')), ('mail', '=' + a('$F$7'))]),
                     (11, [('pay', '=' + a('$F$11')), ('tel', '=' + a('$F$8'))])]:
        for (c1, c2), it in zip(GR, items):
            if it: info(r, c1, c2, it[0], it[1])
        ws.row_dimensions[r].height = 15; ws.row_dimensions[r+1].height = 19
    ws.row_dimensions[13].height = 8
    def dsec(r, key):
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=10)
        c = ws.cell(r, 2); c.value = '=' + T(key); c.font = font(10, True, 'FFFFFF'); c.alignment = Alignment(vertical='center', indent=1)
        for k in range(2, 11): ws.cell(r, k).fill = fill(BLUE)
        ws.row_dimensions[r].height = 20
    dsec(14, 'sec_eq')
    ws['K14'] = None
    for k, col in [('h_n', 'B'), ('h_desc', 'C'), ('h_qty', 'D'), ('h_s', 'E'), ('h_o', 'F'), ('h_uc', 'G'), ('h_lih', 'H'), ('h_insp', 'I'), ('h_rest', 'J')]:
        c = ws[f'{col}15']; c.value = '=' + T(k) if col not in 'IJ' else f'=IF({OP}$C${29 if col == "I" else 30}="Oui",{T(k)},"")'; c.font = font(7.5, True, NAVY); c.fill = fill('DCE8F5')
        c.alignment = Alignment(horizontal='center' if col != 'C' else 'left', vertical='center', wrap_text=True, indent=1 if col == 'C' else 0)
    ws.row_dimensions[15].height = 46
    D1, SCAP, SVIS = 16, 112 + NV + 2, 26
    for i in range(SCAP):
        r = D1 + i; ws.row_dimensions[r].height = 22
        ws[f'L{r}'] = f'=IFERROR(MATCH({i+1},{FL("B")},0),0)'; ws[f'M{r}'] = f'=IF(L{r}=0,"",INDEX({FL("C")},L{r}))'; ws[f'N{r}'] = f'=IF(L{r}>0,1,0)'
        for col, fc in zip('BCDEFGHIJ', 'DEFGHIJKL'):
            ws[f'{col}{r}'] = f'=IF($L{r}=0,"",INDEX({FL(fc)},$L{r}))'
            ws[f'{col}{r}'].font = font(9.5, col == 'B', MUTED if col == 'B' else INK)
            ws[f'{col}{r}'].number_format = '#,##0.00' if col in 'EFGHIJ' else 'General'
            ws[f'{col}{r}'].alignment = Alignment(horizontal='left' if col == 'C' else 'center', vertical='center', indent=1 if col == 'C' else 0, wrap_text=(col == 'C'), shrink_to_fit=(col in 'EFGHIJ'))
        for hc in 'LMN': ws[f'{hc}{r}'].font = font(7, c='B8C4D2')
    LAST = D1 + SCAP - 1; rng = f'B{D1}:J{LAST}'
    # le filtre masque les lignes vides ; Ctrl+Alt+L (Réappliquer) le met à jour après une modification
    from openpyxl.worksheet.filters import FilterColumn, CustomFilters, CustomFilter
    for hc, t in (('L', 'pos'), ('M', 'type'), ('N', 'actif')): ws[f'{hc}15'] = t; ws[f'{hc}15'].font = font(7, c='B8C4D2')
    ws.auto_filter.ref = f'B15:N{LAST}'
    for cid in range(13):
        ws.auto_filter.filterColumn.append(FilterColumn(colId=cid, hiddenButton=True, showButton=False, customFilters=CustomFilters(customFilter=[CustomFilter(operator='greaterThan', val='0')]) if cid == 10 else None))
    for i in range(USED, SCAP): ws.row_dimensions[D1 + i].hidden = True
    ws.merge_cells('B13:J13'); ws['B13'] = (f'=IF(SUBTOTAL(103,B{D1}:B{LAST})<>SUM(N{D1}:N{LAST}),"⚠  Appuyer sur Ctrl + Alt + L pour mettre à jour les lignes du devis (matériel ou options modifiés).",'
                 f'IF(AND(OR({OP}$C$29="Oui",{OP}$C$30="Oui"),CELL("width",I15)=0),"⚠  Colonnes Inspection / Restocking repliées : cliquer sur le [+] au-dessus des colonnes pour les afficher.",""))')
    ws['B13'].font = font(9, True, RED); ws['B13'].alignment = Alignment(indent=1, vertical='center'); ws.row_dimensions[13].height = 14
    cf = ws.conditional_formatting
    cf.add(rng, FormulaRule(formula=[f'OR($M{D1}="BAN",$M{D1}="FB")'], fill=fill(NAVY), font=Font(name=F, bold=True, color='FFFFFF'), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="TOT"'], fill=fill('DCE8F5'), font=Font(name=F, bold=True, color=NAVY), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="HDR"'], fill=fill(BLUE), font=Font(name=F, bold=True, color='FFFFFF'), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="FD"'], fill=fill('EAF6FD'), font=Font(name=F, italic=True, color=NAVY), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'OR($M{D1}="ITM",$M{D1}="LIN")'], border=Border(bottom=thin(LINE))))
    cf.add(rng, FormulaRule(formula=[f'AND($M{D1}="ITM",MOD(ROW(),2)=0)'], fill=fill('F6F9FC')))
    cf.add(f'E{D1}:J{LAST}', FormulaRule(formula=[f'E{D1}="incl."'], font=Font(name=F, italic=True, color=CYAN)))
    # ---- page 2 : conditions et signature
    r4 = LAST + 3
    ws.row_dimensions[LAST + 1].height = 22; ws.row_dimensions[LAST + 2].height = 22
    dsec(r4, 'sec_cond')
    rr = r4 + 1
    for i, ((tf, xf), (te, xe)) in enumerate(zip(CONDS_FR, CONDS_EN), 1):
        ws.merge_cells(f'B{rr}:J{rr}'); ws[f'B{rr}'] = '=' + T(f'c{i}t'); ws[f'B{rr}'].font = font(8.5, True, NAVY); ws[f'B{rr}'].alignment = Alignment(vertical='bottom', indent=1); ws.row_dimensions[rr].height = 14
        rr += 1
        ws.merge_cells(f'B{rr}:J{rr}'); ws[f'B{rr}'] = '=' + T(f'c{i}'); ws[f'B{rr}'].font = font(8, c=MUTED); ws[f'B{rr}'].alignment = Alignment(wrap_text=True, vertical='top', indent=1)
        nl = sum(-(-len(p) // 118) for p in max(xf, xe, key=len).split('\n'))      # lignes estimées (colonnes I:J masquées = cas le plus étroit)
        ws.row_dimensions[rr].height = 11.2 * nl + 3
        rr += 1
    r4 = rr - 2
    ws.row_dimensions[r4 + 2].height = 10
    r5 = r4 + 3
    ws.merge_cells(f'B{r5}:J{r5}'); ws[f'B{r5}'] = '=' + T('accept'); ws[f'B{r5}'].font = font(9, True, NAVY); ws[f'B{r5}'].alignment = Alignment(indent=1)
    for c1, c2, key in [(2, 3, 'sig_name'), (4, 6, 'sig_date'), (7, 8, 'sig_sig')]:
        ws.merge_cells(start_row=r5 + 1, start_column=c1, end_row=r5 + 4, end_column=c2)
        ws.cell(r5 + 1, c1).value = '=' + T(key); ws.cell(r5 + 1, c1).font = font(8, c=MUTED); ws.cell(r5 + 1, c1).alignment = Alignment(vertical='top', indent=1)
        for rr in range(r5 + 1, r5 + 5):
            for cc in range(c1, c2 + 1): ws.cell(rr, cc).border = Border(left=thin() if cc == c1 else None, right=thin() if cc == c2 else None, top=thin() if rr == r5 + 1 else None, bottom=thin() if rr == r5 + 4 else None)
    for rr in range(r5 + 1, r5 + 5): ws.row_dimensions[rr].height = 17
    rf = r5 + 6
    ws.merge_cells(f'B{rf}:J{rf}'); ws[f'B{rf}'] = SOCIETE; ws[f'B{rf}'].font = font(7.5, c=MUTED); ws[f'B{rf}'].alignment = Alignment(horizontal='center', wrap_text=True); ws.row_dimensions[rf].height = 26
    ws.column_dimensions['L'].hidden = True; ws.column_dimensions['M'].hidden = True
    ws.column_dimensions.group('I', 'J', outline_level=1, hidden=True)      # colonnes Inspection / Restocking repliées par défaut ([+] pour les afficher)
    page(ws, 'portrait', 0, f'A1:K{rf}'); ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = .35; ws.page_margins.top = .4; ws.page_margins.bottom = .5
    ws.oddFooter.center.text = 'Enedril · Devis &P / &N'; ws.oddFooter.center.size = 8
    for w in (wsA, wsM, wsO, wsV): page(w)
    wb.calculation.fullCalcOnLoad = True; wb.active = 0
    out = os.path.join(OUTDIR, f'Devis_Enedril_2027_{"FR" if LANG == 1 else "EN"}{SUF}.xlsx'); wb.save(out); print('ok', out)

# ================================================================== CLASSEUR TOOL LIST
def build_tl():
    wb = Workbook()
    wsM = new_sheet(wb, '1 Matériel', CYAN, True); wsT = new_sheet(wb, '2 Tool List', BLUE); build_listes(wb)
    ws = wsM
    for col, w in zip('ABCDEF', (6, 10, 66, 7, 8, 8)): ws.column_dimensions[col].width = w
    banner(ws, 'MATÉRIEL À COLLER', f"Dans le classeur Devis, onglet « 2 Matériel » : copier B6:D{M2} (Bannière, Description, Qté) et coller ici en B6. Aucun prix ici.", 6)
    for i, h in enumerate(['#', 'Bannière ?', 'Description  (ou titre de bannière)', 'Qté', 'Lignes', 'Cumul'], 1):
        c = ws.cell(5, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE if i <= 4 else '7A8CA3'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 30
    for r in range(M1, M2 + 1):
        ws.row_dimensions[r].height = 21
        ws[f'A{r}'] = f'=IF(AND(E{r}>0,B{r}<>"Oui"),COUNTIFS(E${M1}:E{r},">0",B${M1}:B{r},"<>Oui"),"")'
        ws[f'A{r}'].font = font(10, True, MUTED); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        for col in 'BCD': inp(ws, f'{col}{r}', None, '0' if col == 'D' else None, 'center' if col in 'BD' else 'left')
        ws[f'E{r}'] = f'=IF($C{r}="",0,IF($B{r}="Oui",1,IF(N($D{r})>0,INT($D{r}),1)))'; ws[f'F{r}'] = f'=SUM(E${M1}:E{r})'
        ws[f'E{r}'].number_format = '0;-0;;@'
        for col in 'EF': ws[f'{col}{r}'].font = font(9, c='7A8CA3'); ws[f'{col}{r}'].alignment = Alignment(horizontal='center', vertical='center')
    dv_list(ws, f'B{M1}:B{M2}', 'G')
    ws.conditional_formatting.add(f'A{M1}:D{M2}', FormulaRule(formula=[f'$B{M1}="Oui"'], fill=fill('C9DAF0'), font=Font(name=F, bold=True, color=NAVY)))
    ws.cell(M2 + 2, 3).value = f'=SUM(E{M1}:E{M2})&" ligne(s) sur la tool list"'; ws.cell(M2 + 2, 3).font = font(10, True, BLUE)
    ws.cell(M2 + 3, 3).value = '➜ Étape suivante : onglet « 2 Tool List ». Une quantité de 2 donne 2 lignes ; une bannière donne une ligne de titre.'; ws.cell(M2 + 3, 3).font = font(9, i=True, c=MUTED)
    if EXEMPLE:
        ws['F1'] = 'EXEMPLE'; ws['F1'].font = font(11, True, 'FFFFFF'); ws['F1'].fill = fill(RED); ws['F1'].alignment = Alignment(horizontal='center')
        for i, row in enumerate([('Oui', 'BHA #1', None), ('', 'Stab 5-7/8 OD, 2-1/4" ID - 3-1/2" IF Pin x Box', 1), ('', 'XO 3-1/2" IF Pin x 2-7/8" EU Box', 2),
                                 ('Oui', 'BHA #2', None), ('', 'XO 3-1/2" IF Box x 2-7/8" EU Pin', 1)]):
            for col, v in zip('BCD', row):
                if v not in (None, ''): ws[f'{col}{M1+i}'] = v
    mc = dict(ban='B', desc='C', qty='D', lines='E', cum='F')
    T1, P0, RS = build_tool_list(wb, wsT, "'1 Matériel'!", mc, 6 if EXEMPLE else 5)
    page(wsM)
    if EXEMPLE:
        t = wsT
        t['A6'] = 'Geopetrol'; t['C6'] = 'Puits Lacq-12'; t['D6'] = '26-82-FR · CLU108'; t['H6'] = 'Geopetrol · Lacq'
        t['A8'] = datetime.date(2026, 11, 9); t['C8'] = datetime.date(2026, 10, 28); t['D8'] = 'TL-26-058'; t['H8'] = 'Paul HYNDERICK'; t['H10'] = 'Fabien JACQUOT'; t['A10'] = 'Stab + XO'
        data = {T1 + 1: ('PL-0412', 5.875, 2.25, 'Taille OK'), T1 + 2: ('PL-0377', 3.5, 2.0, 'Taille OK'), T1 + 3: ('PL-0377', 3.5, 2.0, 'Taille OK')}
        for r, (ref, od, idd, tt) in data.items():
            t[f'B{r}'] = ref; t[f'D{r}'] = od; t[f'E{r}'] = idd; t[f'H{r}'] = tt
        t[f'I{T1+1}'] = 'Blades à tester avant départ'
        t[f'C{P0+2}'] = 'Fishing basket'; t[f'D{P0+2}'] = 120; t[f'E{P0+2}'] = 80; t[f'F{P0+2}'] = 60; t[f'G{P0+2}'] = 145
        t[f'D{RS}'] = 4
    wb.calculation.fullCalcOnLoad = True; wb.active = 0
    out = os.path.join(OUTDIR, f'Tool_List_Enedril_2027{SUF}.xlsx'); wb.save(out); print('ok', out)

build_devis(22 if EXEMPLE else 3, 1); build_devis(22 if EXEMPLE else 3, 2); build_tl()
