# Fichiers d'impression du stand 274 aux formats de Messe Offenburg (fiches techniques de décembre 2026) : tout en CMYK, vectoriel, polices incorporées, sans traits de coupe.
#   python3 -I generer_fichiers_salon.py        (depuis ce dossier ; polices Ubuntu Mono : variable FONT_DIR, par défaut /root/.fonts)
# Formats (mm) :
#   mur             : fichier 985 x 2420 ; zone visible 950 x 2390 (marges 17,5 gauche/droite, 15 haut/bas) ; cadre métal de 45 mm entre deux murs ; 1 fichier par mur
#   banderole comptoir : fichier 1000 x 850 = 950 x 800 fini + 25 mm de fond perdu ; distance de sécurité 10 mm
#   panneau fascia  : fichier 2006 x 299 = 2000 x 293 fini + 3 mm de fond perdu ; distance de sécurité 10 mm
import os,re,segno
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here)
FD=os.environ.get('FONT_DIR','/root/.fonts')
pdfmetrics.registerFont(TTFont('UM',FD+'/UbuntuMono-Regular.ttf'));pdfmetrics.registerFont(TTFont('UMB',FD+'/UbuntuMono-Bold.ttf'))
MM=72/25.4;LOGO_DIR='../00_Logo_vectoriel/'
# couleurs de la marque en CMYK (valeurs d'imprimerie ; les teintes spéciales ne sont pas garanties par l'organisateur)
NAVY=(1,.80,.35,.55);BLUE=(1,.75,0,.04);SKY=(.88,.38,0,0);CYAN=(1,.05,0,0);RED=(0,.95,.90,0);WHITE=(0,0,0,0)
PALE=(.07,.02,0,0);GREY=(.60,.42,.30,.22);GREYL=(.14,.06,0,0);GREYT=(.24,.10,0,0);LINE=(.18,.10,.03,0);BAR=(.82,.22,0,0)
HEX={'#0451A4':BLUE,'#0183CB':SKY,'#02ADF0':CYAN,'#E61D23':RED,'#FFFFFF':WHITE}
class Pg:
    def __init__(s,fn,W,H,ox=0,oy=0,k=1,bg=WHITE):
        s.c=canvas.Canvas(fn,pagesize=(W*MM,H*MM),pageCompression=1);s.W,s.H,s.ox,s.oy,s.k=W,H,ox,oy,k
        s.c.setFillColorCMYK(*bg);s.c.rect(0,0,W*MM,H*MM,stroke=0,fill=1)
    def X(s,x):return (s.ox+s.k*x)*MM
    def Y(s,y):return (s.H-(s.oy+s.k*y))*MM
    def rect(s,x,y,w,h,col):s.c.setFillColorCMYK(*col);s.c.rect(s.X(x),s.Y(y+h),s.k*w*MM,s.k*h*MM,stroke=0,fill=1)
    def poly(s,pts,col):
        s.c.setFillColorCMYK(*col);p=s.c.beginPath();p.moveTo(s.X(pts[0][0]),s.Y(pts[0][1]))
        for x,y in pts[1:]:p.lineTo(s.X(x),s.Y(y))
        p.close();s.c.drawPath(p,stroke=0,fill=1)
    def text(s,x,y,t,size,col,bold=False,w=None,align='left'):
        t=t.replace('&amp;','&');s.c.setFillColorCMYK(*col);s.c.setFont('UMB' if bold else 'UM',size*s.k*MM);by=s.Y(y+0.9715*size)
        if align=='center':s.c.drawCentredString(s.X(x+w/2),by,t)
        elif align=='right':s.c.drawRightString(s.X(x+w),by,t)
        else:s.c.drawString(s.X(x),by,t)
    def logo(s,x,y,w,h,white=False,base=True):
        f=LOGO_DIR+'Enedril_logo_'+('blanc' if white else 'couleur')+('' if base else '_sans_baseline')+'.svg'
        svg=open(f).read();vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',svg).group(1).split()]
        sc=min(w/vb[2],h/vb[3]);dy=(h-vb[3]*sc)/2
        stops=[(float(a),b.upper()) for a,b in re.findall(r'offset="([\d.]+)" stop-color="(#[0-9A-Fa-f]+)"',svg)]
        for m in re.finditer(r'<path ([^>]*?)/>',svg):
            at=m.group(1);d=re.search(r' d="([^"]+)"|^d="([^"]+)"',' '+at);d=(d.group(1) or d.group(2))
            fill=re.search(r'fill="([^"]+)"',at).group(1);eo='evenodd' in at
            toks=re.findall(r'[MLCZ]|-?\d+\.?\d*',d);p=s.c.beginPath();i=0
            gx=lambda v:s.X(x+v*sc);gy=lambda v:s.Y(y+dy+v*sc)
            while i<len(toks):
                t=toks[i]
                if t=='M':p.moveTo(gx(float(toks[i+1])),gy(float(toks[i+2])));i+=3
                elif t=='L':p.lineTo(gx(float(toks[i+1])),gy(float(toks[i+2])));i+=3
                elif t=='C':p.curveTo(*[(gx if j%2==0 else gy)(float(toks[i+1+j])) for j in range(6)]);i+=7
                elif t=='Z':p.close();i+=1
                else:i+=1
            if fill.startswith('url('):    # bandes de couleur à arêtes franches : trace en clip, puis 3 aplats
                s.c.saveState();s.c.clipPath(p,stroke=0,fill=0,fillMode=0 if eo else 1)
                offs=[a for a,_ in stops]+[1.0]
                for j in range(0,len(stops),2):
                    a=stops[j][0];b=stops[j+1][0];col=HEX.get(stops[j][1],BLUE)
                    s.c.setFillColorCMYK(*col);s.c.rect(s.X(x)-5*MM,s.Y(y+dy+vb[3]*sc*b)-0.3,s.W*MM*3,vb[3]*sc*(b-a)*MM+0.6,stroke=0,fill=1)
                s.c.restoreState()
            else:
                s.c.setFillColorCMYK(*(WHITE if white else HEX.get(fill.upper(),BLUE)));s.c.drawPath(p,stroke=0,fill=1,fillMode=0 if eo else 1)
    def qr(s,x,y,size,col=NAVY):
        m=segno.make('https://www.enedril.com',error='h',micro=False).matrix;n=len(m);u=size/n
        for r,row in enumerate(m):
            c0=None
            for cidx,v in enumerate(list(row)+[0]):
                if v and c0 is None:c0=cidx
                if not v and c0 is not None:s.rect(x+c0*u,y+r*u,(cidx-c0)*u+0.05,u+0.05,col);c0=None
    def save(s,trim=None,bleed=None):
        if trim:
            try:s.c.setTrimBox(trim);s.c.setBleedBox(bleed or (0,0,s.W*MM,s.H*MM))
            except Exception:pass
        s.c.showPage();s.c.save()
os.makedirs('Walls',exist_ok=True);os.makedirs('Counter_banners',exist_ok=True);os.makedirs('Front_panels',exist_ok=True);os.makedirs('OPTION_Side_panels',exist_ok=True)
# ---------- panneaux fascia : 2006 x 299 (fini 2000 x 293 + 3 mm de fond perdu)
def fascia(fn,kind):
    p=Pg(fn,2006,299,3,3)
    p.rect(-3,-3,2006,35,BLUE);p.rect(-3,32,2006,11,CYAN)
    if kind=='A':
        p.logo(100,60,950,213);p.rect(1180,75,3,175,BAR);p.text(1230,110,'DIRECTIONAL DRILLING',70,BLUE,True);p.text(1230,185,'FISHING · MWD · P&amp;A',70,SKY,True)
    else:p.logo(500,55,1000,225)
    p.save((3*MM,3*MM,2003*MM,296*MM))
fascia('Front_panels/Front_panel_west_1_left_logo_2006x299.pdf','B')
fascia('Front_panels/Front_panel_west_2_centre_logo_and_services_2006x299.pdf','A')
fascia('Front_panels/Front_panel_west_3_right_logo_2006x299.pdf','B')
fascia('OPTION_Side_panels/OPTION_Side_panel_north_2m_logo_2006x299.pdf','B')
fascia('OPTION_Side_panels/OPTION_Side_panel_south_2m_logo_2006x299.pdf','B')
# ---------- banderoles de comptoir : 1000 x 850 (fini 950 x 800 + 25 mm de fond perdu)
def banner(fn,kind):
    p=Pg(fn,1000,850,25,25);p.rect(-25,-25,1000,55,BLUE);p.rect(-25,30,1000,10,CYAN)
    if kind=='logo':p.logo(95,335,760,171)
    else:
        p.qr(285,150,380);p.text(0,565,'SCAN · www.enedril.com',44,SKY,True,950,'center');p.text(0,635,'Fishing and Drilling Solutions',32,GREY,False,950,'center')
    p.save((25*MM,25*MM,975*MM,825*MM))
banner('Counter_banners/Counter_banner_1_logo_1000x850.pdf','logo');banner('Counter_banners/Counter_banner_2_QR_1000x850.pdf','qr')
# ---------- murs : fichier 985 x 2420, zone visible 950 x 2390, cadre de 45 mm entre deux murs (pas de 995 mm)
FW,FH,MX,MY,PITCH=985,2420,17.5,15,995
LOGO_W,LOGO_X,LOGO_Y=2100,1000,965      # logo calé juste après le 1er cadre pour que le symbole ne soit pas coupé ; centré sur les 4 murs visibles
for n in range(4):
    p=Pg(f'Walls/Back_wall_panel_{n+1}_985x2420.pdf',FW,FH,MX-n*PITCH,MY,1,NAVY)
    p.logo(LOGO_X,LOGO_Y,LOGO_W,LOGO_W*449/2000,True,False);p.save()
# face du placard (2 murs) : le visuel « Our services » de 2000 x 2500 est réduit à 95,6 % pour tenir en 1945 x 2390 (2 zones visibles de 950 + cadre de 45)
S=2390/2500;OX=(2*950+45-2000*S)/2
def services(n):
    p=Pg(f'Walls/Placard_face_panel_{n+1}_985x2420.pdf',FW,FH,MX-n*PITCH+OX,MY,S)
    p.rect(-400,-100,2800,170,BLUE);p.rect(-400,70,2800,22,CYAN);p.logo(150,200,800,180)      # logo, texte et cartes calés pour que le cadre de 45 mm (x = 976 à 1023 dans ce visuel) ne coupe ni le logo ni un mot
    p.text(190,430,'OUR',250,SKY,True);p.text(190,640,'SERVICES',330,NAVY,True)
    for i,(h,d) in enumerate((('DIRECTIONAL DRILLING','PDM 3-1/8" to 9-5/8", RSS, up to 200°C'),('FISHING','Rods, strings, stuck tools. 24/48h'),('WORKOVER','Milling, wash over, casing repair'),('PLUG &amp; ABANDONMENT','Cutters, whipstocks, packers'))):
        y=1160+i*285;p.rect(150,y,1700,250,PALE);p.rect(150,y,14,250,CYAN);p.text(210,y+42,h,66,NAVY,True);p.text(210,y+135,d,40,GREY)
    p.rect(-400,2330,2800,400,NAVY);p.text(150,2390,'STAND 274 · www.enedril.com',56,WHITE,True);p.save()
services(0);services(1)
print('ok')
