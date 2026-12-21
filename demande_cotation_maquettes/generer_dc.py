# Demande de cotation « maquettes d'outils + support » sur le papier à en-tête Enedril.
# Usage : python3 -I generer_dc.py <entete_vierge.docx> <sortie.docx>
# Les liens de la colonne « Documentation » sont relatifs : ils pointent vers le dossier « Documentation/ » placé à côté du document.
import sys,docx
from docx.shared import Pt,RGBColor,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=docx.Document(sys.argv[1])
for p in list(d.paragraphs):p._element.getparent().remove(p._element)
BLUE=RGBColor(0x0A,0x4F,0xA0);NAVY=RGBColor(0x08,0x20,0x3F);GREY=RGBColor(0x51,0x64,0x7A)
def para(text='',bold=False,size=10.5,color=None,after=5,italic=False,before=0):
    p=d.add_paragraph();p.paragraph_format.space_after=Pt(after);p.paragraph_format.space_before=Pt(before)
    if text:
        r=p.add_run(text);r.bold=bold;r.italic=italic;r.font.size=Pt(size)
        if color:r.font.color.rgb=color
    return p
def todo(p,text):
    r=p.add_run(text);r.font.size=Pt(10.5);r.font.highlight_color=WD_COLOR_INDEX.YELLOW;return r
def link(p,text,target,size=10):
    rid=d.part.relate_to(target,"http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",is_external=True)
    h=OxmlElement("w:hyperlink");h.set(qn("r:id"),rid)
    r=OxmlElement("w:r");rp=OxmlElement("w:rPr")
    c=OxmlElement("w:color");c.set(qn("w:val"),"0563C1");rp.append(c)
    u=OxmlElement("w:u");u.set(qn("w:val"),"single");rp.append(u)
    sz=OxmlElement("w:sz");sz.set(qn("w:val"),str(int(size*2)));rp.append(sz)
    r.append(rp);t=OxmlElement("w:t");t.text=text;r.append(t);h.append(r);p._p.append(h)
def shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr();sh=OxmlElement("w:shd");sh.set(qn("w:val"),"clear");sh.set(qn("w:color"),"auto");sh.set(qn("w:fill"),fill);tcPr.append(sh)
def H(text): 
    p=para(text,True,12.5,BLUE,after=3,before=8);p.paragraph_format.keep_with_next=True
def bullet(label,text,hl=False):
    p=d.add_paragraph();p.paragraph_format.left_indent=Pt(16);p.paragraph_format.space_after=Pt(2)
    p.add_run("•  ").font.size=Pt(10.5)
    if label:
        a=p.add_run(label);a.bold=True;a.font.size=Pt(10.5)
    if hl: todo(p,text)
    else: p.add_run(text).font.size=Pt(10.5)
    return p
t=para("DEMANDE DE COTATION",True,21,BLUE,after=1,before=14)
para("Maquettes d'outils de fond de puits et support de présentation",size=12,color=NAVY,after=2)
p=para("Lons, le 30 novembre 2026",size=10,italic=True,color=GREY,after=8)
for lab,tx,hl in (("À : ","[nom du maquettiste / de la société]",True),("De : ","Paul Hynderick, marketing et commercial, Enedril",False),("Objet : ","devis pour 7 maquettes d'outils et un support de présentation",False),("Réponse souhaitée avant le : ","[date à compléter]",True)):
    p=d.add_paragraph();p.paragraph_format.space_after=Pt(1);a=p.add_run(lab);a.bold=True;a.font.size=Pt(10.5)
    if hl: todo(p,tx)
    else: p.add_run(tx).font.size=Pt(10.5)
para(after=2)
para("Bonjour,",after=4)
para("Enedril conçoit et loue des outils de fishing, de fraisage et d'élargissement pour les puits. Nous souhaitons faire réaliser des maquettes de plusieurs de nos outils, accompagnées d'un support pour les présenter ensemble. Les maquettes à mécanisme (SPX, Scraper, Spear) doivent être fonctionnelles, et non fixes : les mécanismes doivent réellement fonctionner. Le moteur de forage, présenté dans une coupe de forage, n'a qu'une légère animation : celle de son angle de forage. Merci de nous adresser un devis détaillé.",after=4)
H("1. Pièces demandées (1 maquette de chaque)")
rows=[("N°","Outil","Fonction","Mécanisme (doit fonctionner)","Documentation"),
("1","SPX","Élargisseur (underreamer) à lames PDC","Piston qui ouvre les couteaux","Fiche_technique_SPX.pdf"),
("2","Scraper","Racleur de tubage à lames","Ressorts et aimant qui fixent les lames (blades)","Fiche_technique_Scraper.pdf"),
("3","Spear","Harpon de repêchage à prise interne","Grapplin (grapple) qui attrape un tube de l'intérieur ; livré avec le tube à attraper","Fiche_technique_Spear.pdf"),
("4","Pilot Mill","Fraise à guide (pilot) pour tubulaires et liners","Aucun mécanisme particulier","Fiche_technique_PilotMill.pdf"),
("5","Taper Mill","Fraise conique pour passer les restrictions (versions CP et CT)","Aucun mécanisme particulier","Fiche_technique_TaperMill.pdf"),
("6","Economill","Fraise légère, carbure de tungstène","Aucun mécanisme particulier","Fiche_technique_Economill.pdf"),
("7","Moteur de forage","Moteur de fond à déplacement positif (PDM)","Légère animation de l'angle de forage du moteur, dans une coupe de forage (voir photo)","Fiche_technique_PDMwithSleeve.pdf")]
tb=d.add_table(rows=len(rows),cols=5);tb.style="Table Grid";tb.autofit=False
W=[0.9,2.4,4.7,5.0,4.1]
for j,w in enumerate(W): tb.columns[j].width=Cm(w)
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        c=tb.cell(i,j);c.width=Cm(W[j]);c.text="";pp=c.paragraphs[0];pp.paragraph_format.space_after=Pt(0)
        if i==0:
            x=pp.add_run(v);x.bold=True;x.font.size=Pt(9.5);x.font.color.rgb=RGBColor(255,255,255);shade(c,"0A4FA0")
        elif j==4: link(pp,"Fiche "+(r[1] if r[0]!="7" else "PDM")+" (PDF)","Documentation/"+v,9.5)
        else:
            x=pp.add_run(v);x.font.size=Pt(9.5);x.bold=(j==1)
para("Variante possible pour le n° 4 : Viper Pilot Mill (fiche jointe). Pour le n° 7, une photo montre l\'idée de la coupe de forage. Les fiches donnent les gammes de tailles : la taille de référence de chaque maquette est à convenir avec vous.",size=9.5,italic=True,color=GREY,after=3,before=3)
p=d.add_paragraph();p.paragraph_format.space_after=Pt(2);a=p.add_run("Taille / série de référence pour la maquette : ");a.bold=True;a.font.size=Pt(10.5);todo(p,"[à préciser, par exemple série et diamètre de chaque outil]")
H("2. Support de présentation")
bullet("","Un support unique présentant les 7 maquettes ensemble (socle ou présentoir).")
bullet("Fixation : ","chaque maquette tenue sur le support, démontable pour le transport.")
bullet("Identification : ","nom de chaque outil sur une plaque ; logo Enedril (fichier fourni dans la documentation).")
p=bullet("Dimensions et usage : ","[dimensions maximales, transport, usage en salon ou en showroom à préciser]",hl=True)
H("3. Ce que nous attendons de votre devis")
bullet("","Prix unitaire de chaque maquette et du support, hors taxes.")
bullet("","Matériaux et finitions proposés, et échelles possibles (options chiffrées si plusieurs solutions).")
bullet("","Pour chaque outil, comment le mécanisme fonctionnera (piston, ressorts et aimant, grapplin, angle de forage du moteur) et le niveau de détail réalisable (lames, filetages, connexions) d'après les fiches techniques.")
bullet("","Délai de fabrication, validité du devis, conditions de paiement.")
bullet("","Livraison : Enedril, 3 avenue des Lacs, 64140 Lons, avec emballage de protection. Une validation sur photos avant livraison est souhaitée.")
H("4. Documentation")
para("Les liens ci-dessous renvoient aux fiches techniques jointes (dossier « Documentation », à placer à côté de ce document). Les fiches donnent les dimensions et les connexions de chaque outil.",after=3)
docs=[("Fiche technique SPX","Fiche_technique_SPX.pdf"),("Fiche technique Scraper","Fiche_technique_Scraper.pdf"),("Fiche technique Spear","Fiche_technique_Spear.pdf"),("Fiche technique Pilot Mill","Fiche_technique_PilotMill.pdf"),("Fiche technique Viper Pilot Mill (variante)","Fiche_technique_ViperPilotMill.pdf"),("Fiche technique Taper Mill","Fiche_technique_TaperMill.pdf"),("Fiche technique Economill","Fiche_technique_Economill.pdf"),("Fiche technique moteur de forage (PDM)","Fiche_technique_PDMwithSleeve.pdf"),("Catalogue complet des fiches outils (42 pages)","Fiches_outils_Enedril_catalogue.pdf"),("Logo Enedril (vectoriel)","Enedril_logo_couleur.svg")]
for lab,fn in docs:
    p=d.add_paragraph();p.paragraph_format.left_indent=Pt(16);p.paragraph_format.space_after=Pt(1);p.add_run("•  ").font.size=Pt(10.5);link(p,lab,"Documentation/"+fn,10.5)
p=d.add_paragraph();p.paragraph_format.left_indent=Pt(16);p.paragraph_format.space_after=Pt(4);p.add_run("•  Site Enedril : ").font.size=Pt(10.5);link(p,"www.enedril.com","https://www.enedril.com",10.5)
H("5. Contact")
para("Paul Hynderick · Marketing et commercial · phynderick@enedril.fr · +33 (0)6 01 88 17 84 · standard +33 (0)559 045 045",after=6)
para("Merci d'avance et bien cordialement,",after=8)
para("Paul Hynderick",True,after=0);para("Enedril · 3 avenue des Lacs, 64140 Lons",size=10,color=GREY)
d.save(sys.argv[2])
