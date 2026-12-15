# Fichiers pour l'imprimeur (gazette 12 pages : couverture A3 papier épais, intérieur A4, poster dépliable A3), avec 3 mm de fonds perdus.
# Usage : python3 -I preparer_impression.py <Gazette_12p.pdf> <Poster_A3_double_page.pdf> <dossier_sortie>
# Structure : couverture = feuille A3 paysage pliée (recto : dos p.12 | couverture p.1 ; verso : intérieur de couverture p.2 | intérieur du dos vierge)
#             intérieur  = p.3 à 6 en 2 feuilles A4 recto-verso ; poster = feuille A3 pliée (recto : face arrière vierge | p.7 ; verso : double page photos p.10-11) ;
#             carte = feuille A3 (recto : double page p.8-9 ; verso vierge)
import sys,os,io
import numpy as np,pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from pypdf.generic import RectangleObject
SRC,POSTER,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True)
MM=72/25.4;B=3*MM;A4=(595.276,841.89);DPI=150
src=PdfReader(SRC);pos=PdfReader(POSTER)
def blank(w,h):return PageObject.create_blank_page(width=w,height=h)
def a4(i):
    p=PageObject.create_blank_page(width=A4[0],height=A4[1]);p.merge_page(src.pages[i]);return p
def a3(left,right):
    p=PageObject.create_blank_page(width=2*A4[0],height=A4[1])
    for pg,dx in ((left,0),(right,A4[0])):
        if pg is not None:p.merge_transformed_page(pg,Transformation().translate(dx,0))
    return p
def raster(page):
    buf=io.BytesIO();w=PdfWriter();w.add_page(page);w.write(buf);buf.seek(0)
    return pdfium.PdfDocument(buf.read())[0].render(scale=DPI/72).to_pil().convert('RGB')
def bleed(page):
    """page = recto/verso fini ; retourne la page agrandie de 3 mm de chaque côté (fond prolongé par duplication des bords sous le vectoriel)"""
    w,h=float(page.mediabox.width),float(page.mediabox.height);im=raster(page);n=max(1,round(B*DPI/72))
    a=np.pad(np.asarray(im),((n,n),(n,n),(0,0)),mode='edge');im2=Image.fromarray(a)
    buf=io.BytesIO();im2.save(buf,'PDF',resolution=DPI);buf.seek(0);under=PdfReader(buf).pages[0]
    uw,uh=float(under.mediabox.width),float(under.mediabox.height)
    out=PageObject.create_blank_page(width=w+2*B,height=h+2*B)
    out.merge_transformed_page(under,Transformation().scale((w+2*B)/uw,(h+2*B)/uh))
    out.merge_transformed_page(page,Transformation().translate(B,B))
    out.trimbox=RectangleObject([B,B,B+w,B+h]);out.bleedbox=RectangleObject([0,0,w+2*B,h+2*B]);return out
def save(name,pages):
    w=PdfWriter()
    for p in pages:w.add_page(bleed(p))
    w.write(os.path.join(OUT,name))
save('01_Couverture_A3_papier_epais.pdf',[a3(a4(11),a4(0)),a3(a4(1),blank(*A4))])
save('02_Interieur_A4_papier_courant.pdf',[a4(i) for i in (2,3,4,5)])
pp=PageObject.create_blank_page(width=2*A4[0],height=A4[1]);pp.merge_page(pos.pages[0])
save('03_Poster_depliable_A3.pdf',[a3(blank(*A4),a4(6)),pp])
save('04_Carte_double_page_A3.pdf',[a3(a4(7),a4(8)),a3(None,None)])
print('ok')
