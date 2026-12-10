"""Génère le classeur Excel « Devis de VENTE » 2027 d'Enedril (même fonctionnement que le devis de location) :
  onglets 1 Affaire, 2 Articles, 3 Options, 4 Devis (+ Listes, Textes, Flux masqué), versions FR et EN.
Usage : python3 generer_devis_vente_2027.py <dossier_sortie> [exemple]"""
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
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'logo-enedril-white.png')
NAVY, BLUE, CYAN, RED = '08203F', '0A4FA0', '00AEEF', 'E2231A'
INK, MUTED, LINE, INPUT = '0B1B2E', '51647A', 'D5DEE8', 'EAF6FD'
F = 'Calibri'
def font(sz=10, b=False, c=INK, i=False): return Font(name=F, size=sz, bold=b, color=c, italic=i)
def fill(c): return PatternFill('solid', start_color=c, end_color=c)
thin = lambda c=LINE: Side(style='thin', color=c)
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

# ------------------------------------------------------------------ données communes
LISTS = {
 'A': ('Contact Enedril', ['Fabien JACQUOT', 'Alexis ESTINES', 'Paul HYNDERICK', 'Céline CARDONA', 'Koen MONDELAERS', 'Luigi LIBERATORE']),
 'B': ('E-mail', ['fjacquot@enedril.fr', 'aestines@enedril.fr', 'phynderick@enedril.fr', 'ccardona@enedril.fr', 'kmondelaers@enedril.fr', 'lliberatore@enedril.fr']),
 'D': ('Incoterm', ['EXW', 'FCA', 'DAP', 'DDP', 'FOB', 'CPT', 'CIP', 'CIF']),
 'E': ('Validité', ['15 jours / 15 days', '30 jours / 30 days', '60 jours / 60 days', '90 jours / 90 days']),
 'F': ('Règlement', ['30 jours date de facture / 30 days invoice date', '30 jours fin de mois / 30 days end of month', '45 jours fin de mois / 45 days end of month', 'À la commande / Upon order', '30 % à la commande, solde à la livraison / 30% with order, balance on delivery']),
 'G': ('Oui / Non', ['Oui', 'Non']),
 'H2': None,
 'L': ('Unité', ['forfait', '€/unité', '€/jour', '€/pers']),
 'M': ('Mode transport', ['Coût réel +15 %', 'Forfait']),
 'P': ('Garantie', ['6 mois / 6 months', '12 mois / 12 months', '24 mois / 24 months', 'Selon CGV / As per general conditions']),
 'Q': ('Délai de livraison', ['En stock / Ex stock', '2 semaines / 2 weeks', '4 semaines / 4 weeks', '6 semaines / 6 weeks', '8 semaines / 8 weeks', '12 semaines / 12 weeks']),
}
del LISTS['H2']
SOCIETE = "ENEDRIL · Z-Induspal · 3 Av. des Lacs · 64140 LONS (France) · SIRET 79464246200020 · TVA FR11794642462"
CONDS_FR = [
 ("1. Prix et validité de l'offre", "Les prix sont exprimés en euros, hors taxes, hors transport et emballage sauf mention contraire. L'offre est valable pendant la durée indiquée à compter de sa date d'émission."),
 ("2. Délai de livraison", "Le délai de livraison indiqué court à compter de la réception de la commande et, le cas échéant, de l'acompte. Il est donné à titre indicatif et ne peut donner lieu à pénalités ni à annulation de la commande."),
 ("3. Livraison, transport et transfert des risques", "La livraison s'effectue selon l'Incoterm® 2020 indiqué dans l'offre. Le transfert des risques intervient conformément à cet Incoterm."),
 ("4. Frais de douane et frais annexes", "Tous les frais liés au transport, à l'importation, à l'exportation et au dédouanement (transit, inspections, manutention, stockage, surestaries) sont à la charge du client, sauf s'ils sont expressément inclus dans l'offre."),
 ("5. Garantie", "Les équipements sont garantis pour la durée indiquée dans l'offre, contre tout défaut de fabrication, dans les conditions des conditions générales de vente. La garantie ne couvre pas l'usure normale ni les dommages liés à une utilisation anormale."),
 ("6. Paiement", "Les factures sont payables aux conditions de règlement indiquées dans l'offre. Tout retard de paiement entraîne l'application de pénalités de retard et de l'indemnité forfaitaire de recouvrement prévues par la loi."),
 ("7. Conditions générales de vente", "Les conditions générales de vente d'ENEDRIL sont disponibles sur demande ou sur notre site internet : www.enedril.com."),
]
CONDS_EN = [
 ("1. Prices and validity of the offer", "Prices are in euros, excluding taxes, transport and packing unless otherwise stated. The offer is valid for the period indicated from its date of issue."),
 ("2. Delivery time", "The stated delivery time runs from receipt of the order and, where applicable, of the down payment. It is indicative and cannot give rise to penalties or cancellation of the order."),
 ("3. Delivery, transport and transfer of risk", "Delivery is made under the Incoterms® 2020 rule stated in the offer. Risk transfers in accordance with that Incoterm."),
 ("4. Customs and ancillary costs", "All costs related to transport, import, export and customs clearance (forwarding, inspections, handling, storage, demurrage) are borne by the customer unless expressly included in the offer."),
 ("5. Warranty", "The equipment is warranted for the period stated in the offer against manufacturing defects, under the general conditions of sale. The warranty does not cover normal wear or damage caused by abnormal use."),
 ("6. Payment", "Invoices are payable under the payment terms stated in the offer. Any late payment will incur late-payment penalties and the statutory fixed recovery indemnity."),
 ("7. General conditions of sale", "ENEDRIL's general conditions of sale are available on request or on our website: www.enedril.com."),
]

def build_vente(USED, LANG):
    wb = Workbook()
    wsA = new_sheet(wb, '1 Affaire', CYAN, True); wsM = new_sheet(wb, '2 Articles', CYAN); wsO = new_sheet(wb, '3 Options', CYAN); wsD = new_sheet(wb, '4 Devis', BLUE)
    build_listes(wb, LANG)
    wsX = new_sheet(wb, 'Textes', '9FB6CE')
    AF, MT, OP = "'1 Affaire'!", "'2 Articles'!", "'3 Options'!"
    TXT = {
     'title': ('OFFRE DE VENTE', 'SALES QUOTATION'), 'client': ('Client', 'Company'), 'attn': ("À l'attention de", 'Attention'),
     'well': ('Projet / Chantier', 'Project / Location'), 'offer': ("N° d'offre", 'Offer N°'), 'date': ('Date', 'Date'),
     'valid': ("Validité de l'offre", 'Validity'), 'inco': ('Incoterm', 'Incoterm'), 'lead': ('Délai de livraison', 'Delivery time'),
     'pay': ('Conditions de règlement', 'Payment terms'), 'warr': ('Garantie', 'Warranty'),
     'by': ('Établi par', 'Established by'), 'mail': ('E-mail', 'E-mail'), 'tel': ('Téléphone', 'Phone'),
     'sec_eq': ('ARTICLES', 'ITEMS'), 'h_n': ('#', '#'), 'h_desc': ('Description', 'Description'), 'h_qty': ('Qté', 'Qty'),
     'h_ref': ('Référence', 'Part N°'), 'h_pu': ('Prix unitaire\n€ HT', 'Unit price\n€ excl. VAT'), 'h_rem': ('Remise\n%', 'Discount\n%'),
     'h_tot': ('Total\n€ HT', 'Total\n€ excl. VAT'), 'h_lead': ('Délai', 'Lead time'), 'h_rmk': ('Remarque', 'Remark'),
     'incl': ('incl.', 'incl.'), 'incl_long': ('Inclus au prix global', 'Included in lump sum'),
     'sec_opt': ('PRESTATIONS ET OPTIONS', 'SERVICES AND OPTIONS'), 'h_label': ('Prestation', 'Service'), 'h_unit': ('Unité', 'Unit'),
     'free': ('Option', 'Option'), 'lump_u': ('forfait', 'lump sum'), 'tr': ('Transport', 'Transport'), 'pack': ('Emballage et conditionnement', 'Packing and packaging'),
     'at_cost': ('au coût réel +15 %', 'at cost +15%'),
     'lump': ('PRIX GLOBAL', 'LUMP SUM PRICE'), 'sec_tot': ('RÉCAPITULATIF', 'SUMMARY'), 't_items': ('Total articles HT', 'Items total excl. VAT'),
     't_opts': ('Prestations, emballage et transport HT', 'Services, packing and transport excl. VAT'), 't_disc': ('Remise globale', 'Global discount'),
     't_ht': ('TOTAL HT', 'TOTAL EXCL. VAT'), 't_vat': ('TVA', 'VAT'), 't_ttc': ('TOTAL TTC', 'TOTAL INCL. VAT'),
     'sec_cond': ('CONDITIONS PARTICULIÈRES', 'SPECIFIC CONDITIONS'), 'accept': ('BON POUR ACCORD', 'ACCEPTED BY'),
     'sig_name': ('Nom et qualité', 'Name and title'), 'sig_date': ('Date', 'Date'), 'sig_sig': ('Signature et cachet', 'Signature and stamp'),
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
    banner(ws, 'DEVIS DE VENTE 2027', "Remplir les onglets 1, 2 et 3 : le devis (4) se complète tout seul. Cases bleues = à saisir.", 7)
    if EXEMPLE:
        ws['F1'] = 'EXEMPLE · tarifs fictifs'; ws['F1'].font = font(11, True, 'FFFFFF'); ws['F1'].fill = fill(RED); ws['F1'].alignment = Alignment(horizontal='center', vertical='center')
    section(ws, 5, 2, 3, "L'AFFAIRE"); section(ws, 5, 5, 6, "L'OFFRE")
    for r, t in [(6, "N° d'offre"), (7, 'Date'), (8, 'Client'), (9, "À l'attention de"), (10, 'Projet / Chantier')]: label(ws, f'B{r}', t)
    for r, t in [(6, 'Établi par'), (7, 'E-mail'), (8, 'Téléphone'), (9, "Validité de l'offre"), (10, 'Incoterm'), (11, 'Conditions de règlement'), (12, 'Délai de livraison'), (13, 'Garantie'), (14, 'Lieu de l\'Incoterm (ville, port, site)')]: label(ws, f'E{r}', t)
    for ref in ('C6', 'C8', 'C9', 'C10'): inp(ws, ref)
    inp(ws, 'C7', None, 'dd/mm/yyyy')
    inp(ws, 'F6'); dv_list(ws, 'F6', 'A', False)
    for r in (7, 8): ws[f'F{r}'].font = font(10.5, c=MUTED); ws[f'F{r}'].alignment = Alignment(vertical='center', indent=1); ws[f'F{r}'].border = Border(bottom=thin())
    ws['F7'] = '=IFERROR(VLOOKUP(F6,Listes!$A$2:$B$12,2,FALSE),"")'; ws['F8'] = '+33 (0)5 59 04 50 45'
    for ref, col, v, strict in (('F9', 'E', '30 jours / 30 days', True), ('F10', 'D', 'EXW', True), ('F11', 'F', '30 jours date de facture / 30 days invoice date', True), ('F12', 'Q', '6 semaines / 6 weeks', False), ('F13', 'P', 'Selon CGV / As per general conditions', False)):
        inp(ws, ref, v); dv_list(ws, ref, col, strict)
    inp(ws, 'F14', 'Lons')
    for r in range(6, 16): ws.row_dimensions[r].height = 22
    ws['B17'] = '➜ Étape suivante : onglet « 2 Articles »'; ws['B17'].font = font(11, True, BLUE)
    if EXEMPLE:
        ws['C6'] = '26-VTE-0042'; ws['C7'] = datetime.date(2026, 11, 20); ws['C8'] = 'Geopetrol'; ws['C9'] = 'M. Dupont'; ws['C10'] = 'Programme de fishing 2027'; ws['F6'] = 'Paul HYNDERICK'

    # ================= 2 ARTICLES
    ws = wsM
    for col, w in zip('ABCDEFGHIJKL', (5, 10, 56, 16, 7, 14, 10, 18, 22, 14, 8, 8)): ws.column_dimensions[col].width = w
    banner(ws, 'ARTICLES DU DEVIS', "Une ligne par article. Pour un titre de groupe (ex. Lot 1), mettre « Oui » dans Bannière et écrire le titre en Description.", 12)
    heads = ['#', 'Bannière ?', 'Description  (ou titre de bannière)', 'Référence', 'Qté', 'Prix unitaire\n€ HT', 'Remise\n%', 'Délai\n(facultatif)', 'Remarque\n(facultatif)', 'Total HT\n€ (calc.)', 'Ligne\nactive', 'Cumul']
    for i, h in enumerate(heads, 1):
        c = ws.cell(5, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE if i <= 9 else '7A8CA3')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 34
    for r in range(M1, M2 + 1):
        ws.row_dimensions[r].height = 21
        ws[f'A{r}'] = f'=IF(AND(K{r}>0,B{r}<>"Oui"),COUNTIFS(K${M1}:K{r},">0",B${M1}:B{r},"<>Oui"),"")'
        ws[f'A{r}'].font = font(10, True, MUTED); ws[f'A{r}'].alignment = Alignment(horizontal='center', vertical='center')
        for col in 'BCDEFGHI':
            inp(ws, f'{col}{r}', None, '#,##0.00' if col == 'F' else ('0' if col == 'E' else ('0.0' if col == 'G' else None)), 'left' if col in 'CI' else 'center')
        ws[f'J{r}'] = f'=IF(AND(K{r}>0,B{r}<>"Oui"),ROUND(N(E{r})*N(F{r})*(1-N(G{r})/100),2),0)'
        ws[f'K{r}'] = f'=IF($C{r}="",0,1)'; ws[f'L{r}'] = f'=SUM(K${M1}:K{r})'
        ws[f'J{r}'].number_format = '#,##0.00;-#,##0.00;;@'; ws[f'K{r}'].number_format = '0;-0;;@'
        for col in 'JKL': ws[f'{col}{r}'].font = font(9, c='7A8CA3'); ws[f'{col}{r}'].alignment = Alignment(horizontal='center', vertical='center')
    dv_list(ws, f'B{M1}:B{M2}', 'G')
    dvq = DataValidation(type='whole', operator='between', formula1='1', formula2='9999', allow_blank=True, showErrorMessage=True, error='Quantité entière entre 1 et 9999.')
    ws.add_data_validation(dvq); dvq.add(f'E{M1}:E{M2}')
    ws.conditional_formatting.add(f'A{M1}:I{M2}', FormulaRule(formula=[f'$B{M1}="Oui"'], fill=fill('C9DAF0'), font=Font(name=F, bold=True, color=NAVY)))
    ws.cell(M2 + 2, 3).value = f'=COUNTIFS(K{M1}:K{M2},">0",B{M1}:B{M2},"<>Oui")&" article(s)  ·  total articles HT : "&TEXT(SUM(J{M1}:J{M2}),"#,##0.00")&" €"'
    ws.cell(M2 + 2, 3).font = font(10, True, BLUE)
    ws.cell(M2 + 3, 3).value = 'Pour une liste de matériel : copier les colonnes B, C et E (Bannière, Description, Qté) et les coller dans le classeur « Tool List » (sans les prix).'
    ws.cell(M2 + 3, 3).font = font(9, i=True, c=MUTED)
    ws.cell(M2 + 4, 3).value = f'Capacité : {NM} lignes (bannières comprises). Si des lignes manquent sur l’onglet 4, appuyer sur Ctrl + Alt + L. Colonnes grises (J à L) : calculs, ne pas modifier.'
    ws.cell(M2 + 4, 3).font = font(9, i=True, c=MUTED)
    ws.freeze_panes = 'D6'
    if EXEMPLE:
        rows = [('Oui', 'LOT 1 · OUTILS DE FISHING'),
                ('', 'Releasing spear, mandrel 5-11/16" OD · 3-1/2" IF Box', 'RS-5116-35', 1, 8900, 5, '6 semaines', ''),
                ('', 'Spear grapple pour releasing spear 5-11/16"', 'SG-5116-A', 3, 650, 0, '', ''),
                ('Oui', 'LOT 2 · RACCORDS'),
                ('', 'XO 3-1/2" IF Pin x 4-1/2" IF Box', 'XO-35-45', 2, 1850, 0, 'En stock', 'Traité thermiquement')]
        for i, row in enumerate(rows):
            r = M1 + i
            for col, v in zip('BCDEFGHI', row):
                if v not in (None, ''): ws[f'{col}{r}'] = v

    # ================= 3 OPTIONS
    ws = wsO
    for col, w in zip('ABCDEFGH', (2, 52, 12, 40, 9, 14, 28, 14)): ws.column_dimensions[col].width = w
    banner(ws, 'OPTIONS ET PRIX GLOBAL', "Une option sur « Non » disparaît du devis. Prestations et transport s'affichent dans leur bloc ; remise et TVA dans le récapitulatif.", 8)
    for i, h in enumerate(['', 'Option', 'Inclure ?', 'Intitulé affiché (facultatif)', 'Qté', 'Prix €', 'Unité / mode', 'Total €'], 1):
        if i == 1: continue
        c = ws.cell(5, i); c.value = h; c.font = font(9, True, 'FFFFFF'); c.fill = fill(BLUE); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 28
    def optrow(r, nom, inc, unit, listcol, strict):
        ws.row_dimensions[r].height = 26
        ws[f'B{r}'] = nom; ws[f'B{r}'].font = font(10.5, True, NAVY); ws[f'B{r}'].alignment = Alignment(vertical='center', indent=1)
        inp(ws, f'C{r}', inc, None, 'center'); inp(ws, f'D{r}'); inp(ws, f'E{r}', 1, '0', 'center'); inp(ws, f'F{r}', None, '#,##0.00', 'center'); inp(ws, f'G{r}', unit, None, 'center')
        ws[f'H{r}'] = f'=IF(C{r}="Oui",IF(AND(G{r}="Coût réel +15 %",F{r}=""),0,N(E{r})*N(F{r})),0)'
        ws[f'H{r}'].number_format = '#,##0.00'; ws[f'H{r}'].font = font(10.5, True); ws[f'H{r}'].alignment = Alignment(horizontal='center', vertical='center')
        dv_list(ws, f'C{r}', 'G'); dv_list(ws, f'G{r}', listcol, strict)
    optrow(6, '📦  Emballage et conditionnement', 'Non', 'forfait', 'L', False)
    optrow(7, '📄  Certificats, rapports d\'inspection, dossier qualité', 'Non', 'forfait', 'L', False)
    optrow(8, '🔍  Test / contrôle avant expédition', 'Non', 'forfait', 'L', False)
    optrow(9, '➕  Option libre 1 (formation, assistance, pièces de rechange…)', 'Non', 'forfait', 'L', False)
    optrow(10, '➕  Option libre 2', 'Non', 'forfait', 'L', False)
    optrow(11, '🚚  Transport', 'Oui', 'Coût réel +15 %', 'M', True)
    section(ws, 13, 2, 8, '🧾  REMISE ET TVA')
    label(ws, 'B14', 'Remise globale sur les articles (%)'); inp(ws, 'C14', 0, '0.0', 'center')
    label(ws, 'B15', 'TVA (%)'); inp(ws, 'C15', 20, '0.0', 'center')
    ws['D14'] = 'S\'applique au total des articles (après remises de ligne). Laisser 0 pour ne pas afficher de remise.'; ws['D15'] = '0 pour une vente export ou en exonération de TVA.'
    for r in (14, 15):
        ws[f'D{r}'].font = font(9, i=True, c=MUTED); ws[f'D{r}'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells(f'D{r}:H{r}'); ws.row_dimensions[r].height = 22
    section(ws, 17, 2, 8, '📦  PRIX GLOBAL · un seul prix pour l\'ensemble des articles')
    optrow(18, 'Prix global', 'Non', 'forfait', 'L', False)
    ws['H18'] = '=IF(C18="Oui",IF(C23<>"",C23,C21),0)'
    label(ws, 'B19', 'Périmètre affiché sous le prix global'); inp(ws, 'D19'); ws.merge_cells('D19:H19'); ws.row_dimensions[19].height = 30
    label(ws, 'B20', 'Afficher les prix des articles sur le devis'); inp(ws, 'C20', 'Non', None, 'center'); dv_list(ws, 'C20', 'G'); ws.row_dimensions[20].height = 22
    ws['D20'] = 'Oui : chaque article garde son prix ; Non : « incl. » (avec un prix global). Sans prix global, les prix restent toujours affichés.'
    ws['D20'].font = font(9, i=True, c=MUTED); ws['D20'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('D20:H20')
    label(ws, 'B21', 'Montant calculé des articles (après remises de ligne)'); ws['C21'] = f'=SUM({MT}$J${M1}:$J${M2})'
    ws['C21'].number_format = '#,##0.00 "€"'; ws['C21'].font = font(10.5, True); ws['C21'].alignment = Alignment(horizontal='center', vertical='center')
    label(ws, 'B22', 'Écart du prix global par rapport au calcul'); ws['C22'] = '=IF(OR(C23="",C21=0),"",C23/C21-1)'; ws['C22'].number_format = '0.0%'; ws['C22'].font = font(10, c=MUTED); ws['C22'].alignment = Alignment(horizontal='center', vertical='center')
    label(ws, 'B23', 'Prix global retenu : saisir pour remplacer le calcul'); inp(ws, 'C23', None, '#,##0.00', 'center'); ws['C23'].font = font(11, True, BLUE)
    ws['D23'] = 'Laisser vide = montant calculé. Saisir un montant (remise, prix négocié) : les lignes et leurs prix ne changent pas, seul le prix global facturé change.'
    ws['D23'].font = font(9, i=True, c=MUTED); ws['D23'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('D23:H23'); ws.row_dimensions[23].height = 30
    section(ws, 25, 2, 8, '📑  COLONNES FACULTATIVES DU DEVIS')
    for r, t, note in [(26, 'Colonne Remise (%)', 'Oui : la colonne Remise s\'affiche sur le devis (valeurs saisies ligne par ligne dans l\'onglet 2).'),
                       (27, 'Colonne Délai (par article)', 'Oui : la colonne Délai s\'affiche (onglet 2, colonne Délai).'),
                       (28, 'Colonne Remarque', 'Oui : la colonne Remarque s\'affiche (onglet 2, colonne Remarque).')]:
        label(ws, f'B{r}', t); inp(ws, f'C{r}', 'Non', None, 'center'); dv_list(ws, f'C{r}', 'G'); ws.row_dimensions[r].height = 22
        ws[f'D{r}'] = note; ws[f'D{r}'].font = font(9, i=True, c=MUTED); ws[f'D{r}'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells(f'D{r}:H{r}')
    ws['D29'] = 'Délai et Remarque sont dans les colonnes repliées de l\'onglet 4 Devis : cliquer sur le [+] au-dessus des colonnes (ou sélectionner I:J, clic droit > Afficher).'
    ws['D29'].font = font(9, i=True, c=RED); ws['D29'].alignment = Alignment(wrap_text=True, vertical='center', indent=1); ws.merge_cells('D29:H29'); ws.row_dimensions[29].height = 28
    section(ws, 31, 2, 8, '🧮  RÉCAPITULATIF (calculé)')
    calc = [(32, 'Total articles HT (prix global si activé)', '=IF(C18="Oui",H18,C21)'),
            (33, 'Prestations, emballage et transport HT', '=SUM(H6:H11)'),
            (34, 'Remise globale', '=IF(N(C14)>0,-ROUND(C32*N(C14)/100,2),0)'),
            (35, 'TOTAL HT', '=C32+C33+C34'),
            (36, 'TVA', '=ROUND(C35*N(C15)/100,2)'),
            (37, 'TOTAL TTC', '=C35+C36')]
    for r, t, f in calc:
        label(ws, f'B{r}', t); ws[f'C{r}'] = f; ws[f'C{r}'].number_format = '#,##0.00 "€"'; ws[f'C{r}'].font = font(10.5, r in (35, 37)); ws[f'C{r}'].alignment = Alignment(horizontal='center', vertical='center')
    ws['B39'] = 'Rappels'; ws['B39'].font = font(10, True, BLUE)
    for i, t in enumerate(["Transport « Coût réel +15 % » : aucun montant affiché ni compté. Choisir « Forfait » pour imposer un prix.",
                           "Les remises de ligne se saisissent dans l'onglet 2 ; la remise globale ci-dessus s'ajoute au total des articles."]):
        ws[f'B{40+i}'] = t; ws[f'B{40+i}'].font = font(9.5, c=MUTED)
    if EXEMPLE:
        ws['C6'] = 'Oui'; ws['F6'] = 450; ws['C11'] = 'Oui'; ws['G11'] = 'Forfait'; ws['F11'] = 380; ws['C14'] = 3
    ws.freeze_panes = 'A6'

    # ================= 4 DEVIS : flux dynamique
    wsF = new_sheet(wb, 'Flux', '9FB6CE'); wsF.sheet_state = 'hidden'
    for i, h in enumerate(['actif', 'rang', 'type', '#', 'libellé', 'qté', 'v1', 'v2', 'v3', 'v4', 'v5', 'v6'], 1): wsF.cell(1, i).value = h
    FR0 = 2; B0 = FR0 + NM; FR1 = B0 + 14
    GL = f'{OP}$C$18="Oui"'; mask = f'AND({GL},{OP}$C$20<>"Oui")'
    for i in range(NM):
        r = 2 + i; m = M1 + i
        wsF[f'A{r}'] = f'=IF({MT}$K{m}>0,1,0)'
        wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'
        wsF[f'C{r}'] = f'=IF(A{r}=1,IF({MT}$B{m}="Oui","BAN","ITM"),"")'
        wsF[f'D{r}'] = f'=IF(C{r}="ITM",{MT}$A{m},"")'
        wsF[f'E{r}'] = f'=IF(C{r}="BAN",UPPER({MT}$C{m}),IF(C{r}="ITM",{MT}$C{m}&IF({GL},"  ·  "&{T("incl_long")},""),""))'
        wsF[f'F{r}'] = f'=IF(C{r}="ITM",IF({MT}$E{m}="",1,{MT}$E{m}),"")'
        wsF[f'G{r}'] = f'=IF(C{r}="ITM",IF({MT}$D{m}="","",{MT}$D{m}),"")'                                           # référence
        wsF[f'H{r}'] = f'=IF(C{r}="ITM",IF({mask},{T("incl")},IF({MT}$F{m}="","",{MT}$F{m})),"")'                  # PU
        wsF[f'I{r}'] = f'=IF(C{r}="ITM",IF({OP}$C$26<>"Oui","",IF({mask},{T("incl")},IF(N({MT}$G{m})=0,"",{MT}$G{m}))),"")'   # remise
        wsF[f'J{r}'] = f'=IF(C{r}="ITM",IF({mask},{T("incl")},IF({MT}$J{m}=0,"",{MT}$J{m})),"")'                     # total
        wsF[f'K{r}'] = f'=IF(C{r}="ITM",IF({OP}$C$27<>"Oui","",IF({MT}$H{m}="","",{MT}$H{m})),"")'                  # délai
        wsF[f'L{r}'] = f'=IF(C{r}="ITM",IF({OP}$C$28<>"Oui","",IF({MT}$I{m}="","",{MT}$I{m})),"")'                  # remarque
    def f_head(r, flag, hkey):
        wsF[f'A{r}'] = f'=IF({flag},1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,"HDR","")'
        wsF[f'E{r}'] = f'={T(hkey)}'; wsF[f'F{r}'] = f'={T("h_qty")}'; wsF[f'G{r}'] = f'={T("h_unit")}'; wsF[f'H{r}'] = f'={T("h_pu")}'; wsF[f'J{r}'] = f'={T("h_tot")}'
    def f_line(r, o, defkey):
        inc = f'{OP}$C${o}="Oui"'; cost = f'{OP}$G${o}="Coût réel +15 %"'
        wsF[f'A{r}'] = f'=IF({inc},1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,"LIN","")'
        wsF[f'E{r}'] = f'=IF({OP}$D${o}<>"",{OP}$D${o},{T(defkey)})'
        wsF[f'F{r}'] = f'=IF({cost},"",{OP}$E${o})'
        wsF[f'G{r}'] = f'=IF({cost},"",IF(Listes!$H$1=2,SUBSTITUTE(SUBSTITUTE({OP}$G${o},"forfait","lump sum"),"unité","unit"),{OP}$G${o}))'
        wsF[f'H{r}'] = f'=IF({cost},{T("at_cost")},IF({OP}$F${o}="","",{OP}$F${o}))'
        wsF[f'J{r}'] = f'=IF({cost},"—",{OP}$H${o})'
    opts_any = 'OR(' + ','.join(f'{OP}$C${o}="Oui"' for o in range(6, 12)) + ')'
    f_head(B0, opts_any, 'sec_opt')
    for k, (o, key) in enumerate([(6, 'pack'), (7, 'free'), (8, 'free'), (9, 'free'), (10, 'free'), (11, 'tr')]): f_line(B0 + 1 + k, o, key)
    # prix global (bandeau) et périmètre
    g = B0 + 7
    wsF[f'A{g}'] = f'=IF({GL},1,0)'; wsF[f'B{g}'] = f'=IF(A{g}=1,COUNTIF(A$2:A{g},1),"")'; wsF[f'C{g}'] = f'=IF(A{g}=1,"FB","")'
    wsF[f'E{g}'] = f'={T("lump")}&IF({OP}$D$18<>"","   ·   "&{OP}$D$18,"")'
    wsF[f'J{g}'] = f'=FIXED({OP}$H$18,2)&" € HT"'
    wsF[f'E{g+1}'] = f'=IF({OP}$D$19="","",{OP}$D$19)'
    wsF[f'A{g+1}'] = f'=IF(AND({GL},E{g+1}<>""),1,0)'; wsF[f'B{g+1}'] = f'=IF(A{g+1}=1,COUNTIF(A$2:A{g+1},1),"")'; wsF[f'C{g+1}'] = f'=IF(A{g+1}=1,"FD","")'
    # récapitulatif
    def tot(r, flag, key, formula, kind='TOT', suffix=''):
        wsF[f'A{r}'] = f'=IF({flag},1,0)'; wsF[f'B{r}'] = f'=IF(A{r}=1,COUNTIF(A$2:A{r},1),"")'; wsF[f'C{r}'] = f'=IF(A{r}=1,"{kind}","")'
        wsF[f'E{r}'] = f'={T(key)}{suffix}'; wsF[f'J{r}'] = f'=FIXED({formula},2)&" €"'
    t0 = g + 2
    tot(t0, 'TRUE', 't_items', f'{OP}$C$32')
    tot(t0 + 1, f'{OP}$C$33<>0', 't_opts', f'{OP}$C$33')
    tot(t0 + 2, f'N({OP}$C$14)>0', 't_disc', f'{OP}$C$34', suffix=f'&" "&{OP}$C$14&" %"')
    tot(t0 + 3, 'TRUE', 't_ht', f'{OP}$C$35', 'TOTB')
    tot(t0 + 4, f'N({OP}$C$15)>0', 't_vat', f'{OP}$C$36', suffix=f'&" "&{OP}$C$15&" %"')
    tot(t0 + 5, 'TRUE', 't_ttc', f'{OP}$C$37', 'TOTB')
    assert t0 + 5 == FR1, (t0 + 5, FR1)
    for rr in range(FR0, FR1 + 1):
        for cc in 'DEFGHIJKL':
            if wsF[f'{cc}{rr}'].value is None: wsF[f'{cc}{rr}'] = '=""'
    FL = lambda col: f'Flux!${col}${FR0}:${col}${FR1}'

    ws = wsD
    for col, w in zip('ABCDEFGHIJK', (1.5, 4.5, 45, 6, 14, 11, 9, 14, 12, 14, 1.5)): ws.column_dimensions[col].width = w
    for r in (1, 2, 3):
        for c in range(1, 12): ws.cell(r, c).fill = fill(NAVY if r < 3 else CYAN)
    ws.row_dimensions[1].height = 40; ws.row_dimensions[2].height = 26; ws.row_dimensions[3].height = 5
    img = XLImage(LOGO); img.width, img.height = 250, 57; ws.add_image(img, 'B1')
    ws.merge_cells('D1:J1'); ws['D1'] = '=' + T('title'); ws['D1'].font = font(14, True, 'FFFFFF'); ws['D1'].alignment = Alignment(horizontal='right', vertical='center')
    ws.merge_cells('D2:J2'); DT = f'IF({AF}$C$7="","",IF(ISNUMBER({AF}$C$7),TEXT(DAY({AF}$C$7),"00")&"/"&TEXT(MONTH({AF}$C$7),"00")&"/"&YEAR({AF}$C$7),{AF}$C$7&""))'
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
    GR = [(2, 3), (4, 6), (7, 8)]; a = lambda c: AF + c
    for r, items in [(5, [('client', '=' + a('$C$8')), ('offer', '=' + a('$C$6')), ('date', '=' + DT)]),
                     (7, [('attn', '=' + a('$C$9')), ('well', '=' + a('$C$10')), ('by', '=' + a('$F$6'))]),
                     (9, [('inco', f'=TRIM({a("$F$10")}&" "&{a("$F$14")})'), ('valid', '=' + a('$F$9')), ('mail', '=' + a('$F$7'))]),
                     (11, [('pay', '=' + a('$F$11')), ('lead', '=' + a('$F$12')), ('tel', '=' + a('$F$8'))]),
                     (13, [('warr', '=' + a('$F$13'))])]:
        for (c1, c2), it in zip(GR, items):
            if it: info(r, c1, c2, it[0], it[1])
        ws.row_dimensions[r].height = 15; ws.row_dimensions[r+1].height = 19
    ws.row_dimensions[15].height = 8
    def dsec(r, key):
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=10)
        c = ws.cell(r, 2); c.value = '=' + T(key); c.font = font(10, True, 'FFFFFF'); c.alignment = Alignment(vertical='center', indent=1)
        for k in range(2, 11): ws.cell(r, k).fill = fill(BLUE)
        ws.row_dimensions[r].height = 20
    dsec(16, 'sec_eq')
    for k, col in [('h_n', 'B'), ('h_desc', 'C'), ('h_qty', 'D'), ('h_ref', 'E'), ('h_pu', 'F'), ('h_rem', 'G'), ('h_tot', 'H'), ('h_lead', 'I'), ('h_rmk', 'J')]:
        c = ws[f'{col}17']; c.value = '=' + T(k) if col not in 'GIJ' else f'=IF({OP}$C${ {"G": 26, "I": 27, "J": 28}[col] }="Oui",{T(k)},"")'
        c.font = font(7.5, True, NAVY); c.fill = fill('DCE8F5')
        c.alignment = Alignment(horizontal='center' if col != 'C' else 'left', vertical='center', wrap_text=True, indent=1 if col == 'C' else 0)
    ws.row_dimensions[17].height = 34
    D1, SCAP = 18, NM + 15
    for i in range(SCAP):
        r = D1 + i; ws.row_dimensions[r].height = 22
        ws[f'L{r}'] = f'=IFERROR(MATCH({i+1},{FL("B")},0),0)'; ws[f'M{r}'] = f'=IF(L{r}=0,"",INDEX({FL("C")},L{r}))'; ws[f'N{r}'] = f'=IF(L{r}>0,1,0)'
        for col, fc in zip('BCDEFGHIJ', 'DEFGHIJKL'):
            ws[f'{col}{r}'] = f'=IF($L{r}=0,"",INDEX({FL(fc)},$L{r}))'
            ws[f'{col}{r}'].font = font(9.5, col == 'B', MUTED if col == 'B' else INK)
            ws[f'{col}{r}'].number_format = '#,##0.00' if col in 'FH' else ('0.0' if col == 'G' else 'General')
            ws[f'{col}{r}'].alignment = Alignment(horizontal='left' if col in 'CIJ' else 'center', vertical='center', indent=1 if col in 'CIJ' else 0, wrap_text=(col in 'CIJ'), shrink_to_fit=(col in 'EFGH'))
        for hc in 'LMN': ws[f'{hc}{r}'].font = font(7, c='B8C4D2')
    LAST = D1 + SCAP - 1; rng = f'B{D1}:J{LAST}'
    from openpyxl.worksheet.filters import FilterColumn, CustomFilters, CustomFilter
    for hc, t in (('L', 'pos'), ('M', 'type'), ('N', 'actif')): ws[f'{hc}17'] = t; ws[f'{hc}17'].font = font(7, c='B8C4D2')
    ws.auto_filter.ref = f'B17:N{LAST}'
    for cid in range(13):
        ws.auto_filter.filterColumn.append(FilterColumn(colId=cid, hiddenButton=True, showButton=False, customFilters=CustomFilters(customFilter=[CustomFilter(operator='greaterThan', val='0')]) if cid == 12 else None))
    for i in range(USED, SCAP): ws.row_dimensions[D1 + i].hidden = True
    ws.merge_cells('B15:J15'); ws['B15'] = (f'=IF(SUBTOTAL(103,B{D1}:B{LAST})<>SUM(N{D1}:N{LAST}),"⚠  Appuyer sur Ctrl + Alt + L pour mettre à jour les lignes du devis (articles ou options modifiés).",'
                 f'IF(AND(OR({OP}$C$27="Oui",{OP}$C$28="Oui"),CELL("width",I17)=0),"⚠  Colonnes Délai / Remarque repliées : cliquer sur le [+] au-dessus des colonnes pour les afficher.",""))')
    ws['B15'].font = font(9, True, RED); ws['B15'].alignment = Alignment(indent=1, vertical='center'); ws.row_dimensions[15].height = 14
    cf = ws.conditional_formatting
    cf.add(rng, FormulaRule(formula=[f'OR($M{D1}="BAN",$M{D1}="FB",$M{D1}="TOTB")'], fill=fill(NAVY), font=Font(name=F, bold=True, color='FFFFFF'), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="HDR"'], fill=fill(BLUE), font=Font(name=F, bold=True, color='FFFFFF'), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="FD"'], fill=fill('EAF6FD'), font=Font(name=F, italic=True, color=NAVY), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'$M{D1}="TOT"'], fill=fill('F6F9FC'), font=Font(name=F, bold=True, color=NAVY), border=Border(bottom=thin(LINE)), stopIfTrue=True))
    cf.add(rng, FormulaRule(formula=[f'OR($M{D1}="ITM",$M{D1}="LIN")'], border=Border(bottom=thin(LINE))))
    cf.add(rng, FormulaRule(formula=[f'AND($M{D1}="ITM",MOD(ROW(),2)=0)'], fill=fill('F6F9FC')))
    cf.add(f'E{D1}:J{LAST}', FormulaRule(formula=[f'E{D1}="incl."'], font=Font(name=F, italic=True, color=CYAN)))
    # ---- conditions et signature
    r4 = LAST + 3
    ws.row_dimensions[LAST + 1].height = 22; ws.row_dimensions[LAST + 2].height = 22
    dsec(r4, 'sec_cond')
    rr = r4 + 1
    for i, ((tf, xf), (te, xe)) in enumerate(zip(CONDS_FR, CONDS_EN), 1):
        ws.merge_cells(f'B{rr}:J{rr}'); ws[f'B{rr}'] = '=' + T(f'c{i}t'); ws[f'B{rr}'].font = font(8.5, True, NAVY); ws[f'B{rr}'].alignment = Alignment(vertical='bottom', indent=1); ws.row_dimensions[rr].height = 14
        rr += 1
        ws.merge_cells(f'B{rr}:J{rr}'); ws[f'B{rr}'] = '=' + T(f'c{i}'); ws[f'B{rr}'].font = font(8, c=MUTED); ws[f'B{rr}'].alignment = Alignment(wrap_text=True, vertical='top', indent=1)
        nl = sum(-(-len(p) // 118) for p in max(xf, xe, key=len).split('\n'))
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
    ws.column_dimensions.group('I', 'J', outline_level=1, hidden=True)
    page(ws, 'portrait', 0, f'A1:K{rf}'); ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = .35; ws.page_margins.top = .4; ws.page_margins.bottom = .5
    ws.oddFooter.center.text = 'Enedril · Devis de vente &P / &N'; ws.oddFooter.center.size = 8
    for w in (wsA, wsM, wsO): page(w)
    wb.calculation.fullCalcOnLoad = True; wb.active = 0
    out = os.path.join(OUTDIR, f'Devis_Vente_Enedril_2027_{"FR" if LANG == 1 else "EN"}{SUF}.xlsx'); wb.save(out); print('ok', out)

build_vente(15 if EXEMPLE else 3, 1); build_vente(15 if EXEMPLE else 3, 2)
