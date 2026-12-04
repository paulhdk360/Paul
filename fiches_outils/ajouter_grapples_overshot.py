import sys,copy
from pptx import Presentation
from pptx.util import Emu
SRC,OUT,IMG=sys.argv[1:4]
P=Presentation(SRC); s=P.slides[0]
by={sh.shape_id:sh for sh in s.shapes}
hdr,body=by[32],by[33]           # « COMMENT COMMANDER » et son texte -> remplacés par « GRAPPLES »
def settext(sh,paras):
    tf=sh.text_frame; ps=tf.paragraphs
    tpl=copy.deepcopy(ps[0]._p)
    for p in ps[1:]: p._p.getparent().remove(p._p)
    def fill(p,t):
        rs=p.runs; rs[0].text=t
        for r in rs[1:]: r.text=''
    fill(tf.paragraphs[0],paras[0])
    for t in paras[1:]:
        np_=copy.deepcopy(tpl); tf._txBody.append(np_); fill(tf.paragraphs[-1],t)
settext(hdr,['GRAPPLES'])
hdr.top=Emu(8900000)
from PIL import Image
w,h=Image.open(IMG).size
W=2200000; Hh=int(W*h/w)
X0=1498600; Y0=9130000
pic=s.shapes.add_picture(IMG,Emu(X0),Emu(Y0),Emu(W),Emu(Hh))
settext(body,["Spiral : bague fendue en hélice, dents (wickers) à l'intérieur. Elle épouse le poisson sur une grande longueur : traction et couple. Pour les poissons proches du diamètre de prise maximal.",
              "Panier : cage à doigts fendus, dents intérieures. Pour les poissons plus petits, avec garniture de contrôle à double lèvre.",
              "Rechanges : spiral, 3 garnitures, 2 grapples par dimension, 1 de contrôle ; panier, 2 grapples et garnitures de contrôle par dimension."])
body.top=Emu(9140000)
# légendes sous le visuel (copie du style du texte courant)
for txt,dx in (('Grapple spiral',0),('Grapple panier',W//2)):
    el=copy.deepcopy(body._element); s.shapes._spTree.append(el)
    sh=[x for x in s.shapes][-1]
    settext(sh,[txt]); sh.left=Emu(X0+dx); sh.top=Emu(Y0+Hh+30000); sh.width=Emu(W//2)
P.save(OUT); print('ok',Hh,Y0+Hh)
