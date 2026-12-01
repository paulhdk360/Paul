# Fiche technique « Master Driller », ouverture 32 in. (ouverture 32 à 42 in.) au format Enedril : part de la fiche Hole Opener existante (même mise en page, même image) et remplace les textes et tableaux.
# Données : fiche constructeur du hole opener ajustable, colonne de la série 32 po (ouverture 32-42 in.). Marque, site et adresse du constructeur non repris.
#   python3 -I generer_fiche_master_driller_32.py <sortie.pptx>      (puis conversion PDF avec LibreOffice)
import sys,copy
from pptx import Presentation
from lxml import etree
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P=Presentation('Fiche_technique_HoleOpener.pptx');S=P.slides[0];SH=list(S.shapes)
def set_runs(par,texts):
    runs=par.findall(A+'r')
    for r,t in zip(runs,texts):r.find(A+'t').text=t
    for r in runs[len(texts):]:par.remove(r)
def one(shape,text):                    # zone de texte à un seul paragraphe : garde le format du 1er run
    tb=shape._element.txBody;ps=tb.findall(A+'p')
    for p in ps[1:]:tb.remove(p)
    set_runs(ps[0],[text])
def bullets(shape,items):               # puces « ■ titre en gras + texte »
    tb=shape._element.txBody;ps=tb.findall(A+'p');model=copy.deepcopy(ps[0])
    for p in ps:tb.remove(p)
    for lead,txt in items:
        p=copy.deepcopy(model);set_runs(p,['■ ',lead,txt]);tb.append(p)
def table(shape,rows,widths_pt):
    tbl=shape._element.graphic.graphicData.tbl;trs=tbl.findall(A+'tr');n=len(rows[0])
    for tr in trs:                      # colonnes en trop
        tcs=tr.findall(A+'tc')
        for tc in tcs[n:]:tr.remove(tc)
    grid=tbl.find(A+'tblGrid');gcs=grid.findall(A+'gridCol')
    for gc in gcs[n:]:grid.remove(gc)
    for gc,w in zip(grid.findall(A+'gridCol'),widths_pt):gc.set('w',str(int(w*12700)))
    for tr in trs[len(rows):]:tbl.remove(tr)
    for tr,row in zip(tbl.findall(A+'tr'),rows):
        for tc,t in zip(tr.findall(A+'tc'),row):
            ps=tc.find(A+'txBody').findall(A+'p')
            for p in ps[1:]:tc.find(A+'txBody').remove(p)
            set_runs(ps[0],[t])
one(SH[4],'MASTER DRILLER')
one(SH[6],'ADJUSTABLE HOLE OPENER · OPEN 32 IN. (32 - 42 IN.)')
one(SH[8],"VARIABLE-SIZE HOLE OPENER THAT ENLARGES A PILOT HOLE (MINIMUM 26 IN.) TO 32-42 IN. THE HOLE SIZE IS CHANGED BY CHANGING THE ARMS AND CUTTERS, IN STEPS OF 2 IN., SO ONE BODY COVERS THE WHOLE RANGE. USED IN PRE-EXISTING PILOT HOLES, CLEAN-OUT RUNS, VERTICAL AND HORIZONTAL WELLS (OIL AND GAS, ABANDONMENT, GEOTHERMAL), FAULT ZONES AND SWELLING FORMATIONS, TO IMPROVE CEMENT JOBS AND TO REMOVE BRIDGES AND KEY SEATS.")
tech=[['Parameter','Value','Parameter','Value'],
 ['Opening size range','32 - 42 in.','Smallest internal Ø','2.813 in.'],
 ['Minimum pilot hole','26.00 in.','Max flow rate','1,400 GPM'],
 ['Max roller cutter coverage','16.00 in.','Number of nozzles','6 or 9'],
 ['Cutter / arm model','R8','Max temperature','400 °F (204 °C)'],
 ['Top connection (pin)','7-5/8 in. Reg','Recommended rotary speed','50 - 90 rpm'],
 ['Fishing neck O.D.','9.50 in.','Max drilling weight','25,000 lb'],
 ['Bottom connection (pin)','7-5/8 in. Reg','Tool joint O.D.','9.50 in.']]
table(SH[10],tech,[132,109,132,110])
one(SH[11],'Dimensions in inches. Connections are standard and can be customized. Higher-temperature seals available on request.')
bullets(SH[14],[('Interchangeable arms and cutters: ','the hole size changes with the arms and cutters (2 in. steps; other sizes on request).'),
 ('Cutter retention: ','cutters are carried on the body and held by the arms, secured with load and lock screws.'),
 ('Sealed bearings: ','pressure-compensated lubrication; hard-faced cutters for longer life.'),
 ('One-stage cut: ','from gauge down to the minimum pilot hole.'),
 ('Hole cleaning: ','6 or 9 jets.')])
one(SH[15],'CUTTERS')
bullets(SH[16],[('TCI insert cones: ','IADC 415 or 517.'),('Other cutting structures: ','milled tooth, interrupted milled tooth; PDC and ADD cutters on request.')])
table(SH[18],[['Parameter','Value'],['Max flow rate','1,400 GPM'],['Rotary speed','50 - 90 rpm'],['Max weight on tool','25,000 lb'],['Max temperature','400 °F (204 °C)']],[100,117])
one(SH[19],'Flow rate can be increased with a jet sub above the tool.')
one(SH[20],'CUTTING STRUCTURE')
table(SH[21],[['Cutting structure','IADC'],['TCI insert cones','415 or 517'],['Milled tooth','-'],['PDC, ADD','on request']],[120,97])
one(SH[22],'Final selection with the formation data of the well.')
one(SH[23],'APPLICATIONS')
one(SH[24],'Pre-existing pilot holes, clean-out runs, vertical and horizontal wells, oil and gas, abandonment, geothermal, fault zones and swelling formations, cement job improvement, removal of bridges and key seats.')
one(SH[26],'Please specify: 1. pilot hole size (26 in. minimum)  2. opening size (32 to 42 in., 2 in. steps)  3. cutting structure (TCI insert cones IADC 415 or 517, other on request)  4. top and bottom connections (7-5/8 in. Reg standard)  5. nozzle configuration (6 or 9).')
P.save(sys.argv[1])
