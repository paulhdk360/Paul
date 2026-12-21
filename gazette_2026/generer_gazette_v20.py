# Gazette Enedril 2026 (v20 : v19 + double page photos A3 pour le poster dépliable) : GAZETTE_PHOTOS=<dossier des photos> GAZETTE_OUT=<dossier de sortie> GAZETTE_MOT=<Mot_de_fin_2026.docx> python3 -I generer_gazette_v20.py
# Les photos (visages de collaborateurs) ne sont pas dans le dépôt : 61..68 = IFP, soudure, chalumeau, team building, opérateurs au rig, Geodays, GeoTHERM, Berne.
# Polices : Barlow Condensed (titres, chiffres) et Barlow (texte), dans ../voeux_2027/polices/ : à installer pour ouvrir le PPTX.
# Les rectangles hachurés « PHOTO » sont des emplacements vides : y glisser les photos.
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image, ImageDraw, ImageFont
import os, tempfile, math
BLUE=(10,79,160);SKY=(0,131,203);CYAN=(0,174,239);NAVY=(8,32,63);RED=(226,35,26);PALE=(234,243,251);PALE2=(205,228,246);WHITE=(255,255,255);INK=(11,27,46);GREY=(81,100,122);LIGHT=(190,225,248)
rgb=lambda t:C(*t)
DISP='Barlow Condensed';BODY='Barlow';BODYB='Barlow SemiBold'
W,H=595,842;R='../'
LOGO=R+'public/logo-enedril-white.png';LRQA=R+'certifications/LRQA_ISO9001_gris.png';RSE=R+'certifications/RSE_badge_entreprise_engagee.png'
FP=R+'voeux_2027/polices/Barlow-Medium.ttf'
P=Presentation();P.slide_width=Pt(W);P.slide_height=Pt(H);TMP=tempfile.mkdtemp();K=[0]
def poly(s,pts,fill):
    fb=s.shapes.build_freeform(Pt(pts[0][0]),Pt(pts[0][1]));fb.add_line_segments([(Pt(x),Pt(y)) for x,y in pts[1:]],close=True)
    sh=fb.convert_to_shape();sh.shadow.inherit=False;sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill);sh.line.fill.background();return sh
def rect(s,x,y,w,h,fill):return poly(s,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill)
def txt(s,x,y,w,h,text,size=11,color=INK,font=BODY,bold=False,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP,line=None):
    tb=s.shapes.add_textbox(Pt(x),Pt(y),Pt(w),Pt(h));tf=tb.text_frame;tf.word_wrap=True;tf.vertical_anchor=anchor
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    for i,t in enumerate(text if isinstance(text,list) else [text]):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.alignment=align
        if line:p.line_spacing=Pt(line)
        p.space_after=Pt(size*0.4)
        r=p.add_run();r.text=t;r.font.size=Pt(size);r.font.bold=bold;r.font.name=font;r.font.color.rgb=rgb(color)
    return tb
def D(s,x,y,w,h,t,size,color=BLUE,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP,line=None):return txt(s,x,y,w,h,t,size,color,DISP,True,align,anchor,line)
def slide(bg=WHITE):
    s=P.slides.add_slide(P.slide_layouts[6]);rect(s,0,0,W,H,bg);return s

from pptx.enum.shapes import MSO_SHAPE
def rr(s,x,y,w,h,fill,r=18):
    sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Pt(x),Pt(y),Pt(w),Pt(h));sh.adjustments[0]=min(0.5,r/min(w,h))
    sh.shadow.inherit=False;sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill);sh.line.fill.background();return sh
def circ(s,x,y,d,fill):
    sh=s.shapes.add_shape(MSO_SHAPE.OVAL,Pt(x),Pt(y),Pt(d),Pt(d));sh.shadow.inherit=False;sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill);sh.line.fill.background();return sh
def ph(s,x,y,w,h,label,r=18,oval=False,tint=PALE2,line=(218,236,250),ink=(70,120,170)):
    k=3;sz=(int(w*k),int(h*k));base=Image.new('RGB',sz,tint);d=ImageDraw.Draw(base)
    for i in range(-sz[1],sz[0],40):d.line([(i,sz[1]),(i+sz[1],0)],fill=line,width=10)
    try:f=ImageFont.truetype(FP,int(10*k))
    except Exception:f=ImageFont.load_default()
    t='PHOTO · '+label.upper();tw=d.textlength(t,font=f);d.text(((sz[0]-tw)/2,sz[1]/2-14),t,font=f,fill=ink)
    m=Image.new('L',sz,0);md=ImageDraw.Draw(m)
    if oval:md.ellipse([0,0,sz[0]-1,sz[1]-1],fill=255)
    else:md.rounded_rectangle([0,0,sz[0]-1,sz[1]-1],radius=r*k,fill=255)
    im=Image.new('RGBA',sz,(0,0,0,0));im.paste(base,(0,0),m);K[0]+=1;fn=os.path.join(TMP,'p%d.png'%K[0]);im.save(fn);return s.shapes.add_picture(fn,Pt(x),Pt(y),Pt(w),Pt(h))
IMG=os.environ.get('GAZETTE_PHOTOS','.');OUTD=os.environ.get('GAZETTE_OUT','.')
def photo(s,name,x,y,w,h,fx=.5,fy=.5,r=14,cap=None,capc=None):
    import glob
    f=glob.glob(os.path.join(IMG,name+'.*'))[0];from PIL import ImageOps;im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');W0,H0=im.size
    ar=w/h
    cw,ch=(W0,W0/ar) if W0/H0<ar else (H0*ar,H0)
    cx=min(max(fx*W0,cw/2),W0-cw/2);cy=min(max(fy*H0,ch/2),H0-ch/2)
    im=im.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2)))
    k=min(4,1500/ max(w,h));sz=(int(w*k),int(h*k));im=im.resize(sz,Image.LANCZOS)
    m=Image.new('L',sz,0);ImageDraw.Draw(m).rounded_rectangle([0,0,sz[0]-1,sz[1]-1],radius=int(r*k),fill=255)
    o=Image.new('RGBA',sz,(0,0,0,0));o.paste(im,(0,0),m);K[0]+=1;fn=os.path.join(TMP,'ph%d.png'%K[0]);o.save(fn)
    s.shapes.add_picture(fn,Pt(x),Pt(y),Pt(w),Pt(h))
    if cap:txt(s,x+2,y+h+4,w,14,cap,9,capc or GREY,BODYB)
def pill(s,x,y,w,text,fill=BLUE,col=WHITE,size=10,h=24):
    rr(s,x,y,w,h,fill,h/2);txt(s,x,y,w,h,text,size,col,BODYB,False,PP_ALIGN.CENTER,MSO_ANCHOR.MIDDLE)
def foot(s,n,dark=False):
    c=WHITE if dark else GREY
    txt(s,44,H-30,300,12,'ENEDRIL · RÉTROSPECTIVE 2026',8,c,BODYB);D(s,W-84,H-36,40,20,str(n),16,WHITE if dark else CYAN,PP_ALIGN.RIGHT)
def page(num,label,title,sub,dark=False):
    s=slide(BLUE if dark else WHITE)
    D(s,W-300,-40,320,300,num,270,SKY if dark else PALE,PP_ALIGN.RIGHT)
    pill(s,44,44,28+len(label)*6.4,num+'  ·  '+label,WHITE if dark else BLUE,BLUE if dark else WHITE)
    D(s,44,82,430,100,title,46,WHITE if dark else BLUE,line=44)
    if sub:txt(s,44,188,430,40,sub,12,WHITE if dark else INK,BODY,False,line=17)
    return s
def body(s,x,y,w,paras,size=10,color=INK):return txt(s,x,y,w,300,paras,size,color,BODY,False,line=size*1.42)
def card(s,x,y,w,h,title,paras,fill=PALE,tc=BLUE,size=9.5,num=None):
    rr(s,x,y,w,h,fill);ty=y+16
    if num:D(s,x+16,y+8,70,46,num,40,CYAN);ty=y+54
    D(s,x+16,ty,w-32,26,title,21,tc);body(s,x+16,ty+28,w-32,paras,size)
def stat(s,x,y,w,h,num,label,fill=BLUE,nc=WHITE,lc=LIGHT,size=70):
    rr(s,x,y,w,h,fill);D(s,x+16,y+8,w-24,size+6,num,size,nc,line=size);txt(s,x+16,y+h-34,w-28,26,label.upper(),8.5,lc,BODYB,line=10.5)

# 1 couverture : photo des 2 opérateurs de dos (coucher de soleil) en fondu vers le bleu
import numpy as np
from PIL import ImageEnhance
_ph=Image.open(R+'voeux_2027/photos/chantier_coucher_soleil_large.jpg').convert('RGB')
_k=4;_w,_h=int(W*_k),int(H*_k);_ph_h=int(570*_k)
_ar=_w/_ph_h;_W0,_H0=_ph.size
_cw,_ch=(_W0,_W0/_ar) if _W0/_H0<_ar else (_H0*_ar,_H0)
_ph=_ph.crop((int((_W0-_cw)/2),int(_H0*0.02),int((_W0+_cw)/2),int(_H0*0.02+_ch))).resize((_w,_ph_h),Image.LANCZOS)
_ph=ImageEnhance.Brightness(_ph).enhance(1.12)
_cv=Image.new('RGB',(_w,_h),BLUE);_cv.paste(_ph,(0,0))
_v=np.clip((np.arange(_h)-0.56*_h*0.68)/(0.30*_h*0.68),0,1)
_m=np.tile((_v[:,None]**0.9),(1,_w));_m[_ph_h:,:]=1
_cv=Image.composite(Image.new('RGB',(_w,_h),BLUE),_cv,Image.fromarray((_m*255).astype('uint8')))
K[0]+=1;_fn=os.path.join(TMP,'cover.png');_cv.save(_fn)
s=slide(BLUE);s.shapes.add_picture(_fn,0,0,Pt(W),Pt(H))
s.shapes.add_picture(LOGO,Pt(44),Pt(46),width=Pt(150))
pill(s,44,516,262,"LA GAZETTE DE FIN D'ANNÉE",WHITE,BLUE,13,32)
D(s,30,548,560,300,'2026',215,WHITE,line=215)
D(s,44,758,420,30,'RÉTROSPECTIVE ET PROJETS',22,WHITE)
txt(s,44,795,500,14,'Enedril · 3 avenue des Lacs, 64140 Lons · www.enedril.com',9.5,LIGHT,BODY)
# 2 sommaire
s=slide(PALE);D(s,44,44,400,70,'SOMMAIRE',54,BLUE);rect(s,44,112,64,6,RED)
rows=[('Le mot de la direction','3'),("Les news de l'entreprise",'4'),('Les news RSE','5'),('Les news marketing','6'),('Les news commerciales','7'),("L'année en images",'8-9')]
for i,(t_,p) in enumerate(rows):
    y=150+i*104;rr(s,44,y,507,88,WHITE,22);circ(s,58,y+14,60,[BLUE,SKY,CYAN,BLUE,SKY,CYAN][i]);D(s,58,y+14,60,60,'0%d'%(i+1),30,WHITE,PP_ALIGN.CENTER,MSO_ANCHOR.MIDDLE)
    D(s,138,y+10,300,68,t_,30,BLUE,anchor=MSO_ANCHOR.MIDDLE,line=30);D(s,440,y+10,95,68,p,40,RED,PP_ALIGN.RIGHT,MSO_ANCHOR.MIDDLE)
foot(s,2)
# 3 mot de la direction
s=slide(WHITE);circ(s,360,-120,330,CYAN);circ(s,330,190,70,RED)
pill(s,44,44,200,'01  ·  MOT DE LA DIRECTION');D(s,44,82,320,100,'LE MOT DE\nLA DIRECTION',46,BLUE,line=44)
rr(s,44,178,507,612,PALE,26)
# texte du mot de la direction : lu dans le .docx (GAZETTE_MOT), mis en deux colonnes
import docx as _docx,math as _m
_mot=os.environ.get('GAZETTE_MOT')
if _mot:
    _ps=[p.text.strip() for p in _docx.Document(_mot).paragraphs if p.text.strip()]
    _sz=8.7;_cw=227;_cpl=_cw/(_sz*0.50)
    _est=[_m.ceil(len(p)/_cpl)+0.45 for p in _ps];_tot=sum(_est);_acc=0;_cut=len(_ps)
    for _i,_e in enumerate(_est):
        if _acc+_e/2>_tot/2:_cut=_i;break
        _acc+=_e
    for _col,(_x,_chunk) in enumerate(((64,_ps[:_cut]),(307,_ps[_cut:]))):
        _tb=txt(s,_x,200,_cw,575,_chunk,_sz,INK,BODY,False,line=_sz*1.34)
        for _p in _tb.text_frame.paragraphs:
            if _p.runs[0].text.startswith('Alors, quelles perspectives'):
                _p.runs[0].font.bold=True;_p.runs[0].font.color.rgb=rgb(BLUE);_p.runs[0].font.size=Pt(11)
foot(s,3)
# 4 entreprise
s=page('02',"NEWS DE L'ENTREPRISE","LES NEWS\nDE L'ENTREPRISE","Une année d'accueil et de mieux-être au travail : de nouveaux visages, des avantages concrets et des outils pour travailler plus simplement.")
stat(s,44,240,161,88,'5','nouvelles arrivées',BLUE,size=56);stat(s,217,240,161,88,'4','jours : test de la semaine de 4 jours',SKY,size=56);stat(s,390,240,161,88,'2','puits de géothermie pour notre chauffage',CYAN,WHITE,WHITE,size=56)
card(s,44,338,247,135,'Ils nous ont rejoints',["Segen Abraham, assistante administrative et commerciale, a signé son CDI en mars. Thibaud Worgague et Mickael Arolfo nous ont rejoints en août. Maïalen Etchecopar poursuit son alternance en HSE/RSE. Caïo (novembre) et un élève de 3ᵉ (décembre) sont accueillis en stage. Fixndril s'installe aussi sur notre parc, avec Delphine et Julien."],size=9)
card(s,304,338,247,135,'Mieux travailler ensemble',["Titres-restaurant en janvier, chèques-vacances ANCV en juillet, puis un test de la semaine de 4 jours d'août à octobre. Badgeuse, bureaux assis-debout et lunettes de sécurité à la vue complètent ces avancées."],size=9)
card(s,44,483,247,135,"Se former, s'équiper",["Lancement du projet ERP et d'un cycle de pilotage de l'activité en février. Formations des opérateurs et de l'atelier de février à avril. Nous avons accueilli des jeunes en formation de l'IFP Training. En novembre : Copilot, et un diagnostic RH avec Agilyce."],size=9)
card(s,304,483,247,135,'Se retrouver',["Barbecue de printemps en mars, team building avec la Section Paloise en septembre, puis des places pour l'Élan Béarnais le même mois. Le 11 décembre : repas de fin d'année, avec un Secret Santa à organiser. L'activité reste ouverte à Noël et au Nouvel An, avec des congés organisés."],size=9)
photo(s,'61',44,632,163,132,.5,.47,cap="Jeunes en formation de l'IFP")
photo(s,'64',216,632,163,132,.5,.62,cap='Team building, Section Paloise')
photo(s,'65',388,632,163,132,.5,.46,cap='Nos opérateurs sur chantier')
foot(s,4)
# 5 RSE
s=page('03','NEWS RSE','LES NEWS RSE',"Qualité, sécurité, santé, solidarité : ce que nous avons fait cette année pour travailler mieux et plus responsable.")
cards=[('01','Une qualité suivie',"Notre certification ISO 9001 a fait l'objet d'un audit de suivi en mai, et un diagnostic de conformité a passé en revue nos machines."),
('02','La sécurité au quotidien',"Un point HSE a lieu chaque semaine. L'atelier a reçu des lunettes de sécurité adaptées à la vue de chacun, et le poste de soudure une ventilation dédiée."),
('03','Prendre soin de chacun',"Des bureaux assis-debout améliorent le confort au travail, et une journée de sensibilisation aux addictions a réuni l'équipe en octobre."),
('04',"S'engager autour de nous","Nous avons maintenu notre charte RSE et reconduit l'alternance en HSE/RSE. Dons à la Banque alimentaire, Octobre rose, Movember et collecte de jouets ont rythmé l'année.")]
for i,(n,t_,p) in enumerate(cards):card(s,44+(i%2)*260,240+(i//2)*178,247,166,t_,[p],PALE,BLUE,9.5,n)
rr(s,44,606,163,130,PALE2);s.shapes.add_picture(LRQA,Pt(52),Pt(618),width=Pt(62));s.shapes.add_picture(RSE,Pt(128),Pt(620),width=Pt(60))
txt(s,50,692,75,30,'ISO 9001 (LRQA)',7.5,GREY,BODYB,line=9);txt(s,126,692,75,30,"Charte RSE UIMM",7.5,GREY,BODYB,line=9)
photo(s,'69',216,606,335,130,.5,.5,cap='Movember')
foot(s,5)
# 6 marketing
s=page('04','NEWS MARKETING','LES NEWS\nMARKETING',"LinkedIn reste notre vitrine : 2026 a fait grandir la communauté d'Enedril, avec des temps forts liés aux salons et à nos outils.")
rr(s,44,240,507,130,BLUE);D(s,60,240,260,100,'4 920',92,WHITE,line=92);txt(s,62,330,200,12,'ABONNÉS LINKEDIN',8.5,LIGHT,BODYB)
D(s,300,248,240,70,'+1 177',58,CYAN,PP_ALIGN.RIGHT);txt(s,330,310,210,12,'ABONNÉS GAGNÉS EN 2026',8.5,LIGHT,BODYB,False,PP_ALIGN.RIGHT)
txt(s,62,348,480,14,"98 % de l'objectif de 5 000 · 21 posts · 261 384 impressions · 11 067 interactions",10,WHITE,BODYB)
rr(s,44,382,507,190,PALE);D(s,60,392,300,22,'NOUVEAUX ABONNÉS PAR MOIS',16,BLUE)
vals=[47,91,124,142,125,68,70,23,68,131,260,28];mm=['J','F','M','A','M','J','J','A','S','O','N','D'];base=548;sc=100/260
for i,v in enumerate(vals):
    x=62+i*23;hh=v*sc;rr(s,x,base-hh,16,hh,RED if i==10 else CYAN,4);txt(s,x-6,base+3,28,10,mm[i],8,GREY,BODY,False,PP_ALIGN.CENTER);txt(s,x-8,base-hh-12,32,11,str(v),8,NAVY,BODYB,False,PP_ALIGN.CENTER)
body(s,352,420,190,["Novembre est le meilleur mois de l'année : 260 nouveaux abonnés. Le post sur le DTU y a largement contribué, avec 86 539 impressions et 39 129 vues vidéo."],10.5)
rr(s,44,584,507,208,WHITE,18);D(s,60,592,400,22,'LES 5 POSTS QUI ONT LE PLUS RÉAGI',16,BLUE)
top=[('Performance Kem One',2196),('DTU',1449),('Teambuilding',1251),('Enedril au GeoTHERM',1211),('Junk Mill GMX 10',955)]
for i,(t_,e) in enumerate(top):
    y=620+i*34;circ(s,60,y,26,RED if i==0 else BLUE);D(s,60,y,26,26,str(i+1),16,WHITE,PP_ALIGN.CENTER,MSO_ANCHOR.MIDDLE);txt(s,96,y+5,150,16,t_,11,INK,BODYB)
    ww=int(230*e/2196);rr(s,250,y+5,ww,16,BLUE if i==0 else CYAN,8);txt(s,256+ww,y+6,50,14,f"{e:,}".replace(',',' '),10,NAVY,BODYB)
foot(s,6)
# 7 commerciales
s=page('05','NEWS COMMERCIALES','LES NEWS\nCOMMERCIALES',"Une année d'échanges nourris avec nos clients, en France comme à l'international, avec la location comme moteur.",True)
stat(s,44,240,161,118,'205','devis envoyés',WHITE,BLUE,GREY);stat(s,217,240,161,118,'56','commandes remportées',WHITE,BLUE,GREY);stat(s,390,240,161,118,'27 %','de devis transformés',CYAN,WHITE,WHITE)
txt(s,44,370,507,30,"Au 4 décembre : 208 demandes reçues, 84 devis en attente, 8 perdus, 35 annulés. Le délai moyen d'envoi d'un devis est de 5,6 jours.",10.5,LIGHT,BODY,line=14)
rr(s,44,400,300,192,WHITE);D(s,60,408,260,26,'NOUS Y ÉTIONS',24,BLUE)
sal=[('GeoTHERM','Offenburg, Allemagne · février'),('Geodays','Pau, France · juin'),('GEOFLUID','Piacenza, Italie · 9 octobre'),('Rencontres franco-suisses de la géothermie','Berne, Suisse · novembre'),('ADIPEC','Abu Dhabi · 2-5 novembre')]
for i,(a,b) in enumerate(sal):
    y=440+i*29;circ(s,60,y+6,10,RED);D(s,78,y-3,262,24,a.upper(),18 if len(a)<20 else 12.5,BLUE);txt(s,78,y+17,200,12,b,8.5,GREY,BODY)
rr(s,356,400,195,192,CYAN);D(s,372,408,170,40,"D'OÙ VIENNENT\nLES DEMANDES",14,WHITE,line=15)
for i,(p,n) in enumerate([('France',101),('Allemagne',26),('Norvège',20),('Cameroun',13),('Suisse',7)]):
    y=452+i*27;txt(s,372,y,70,12,p,9.5,WHITE,BODYB);ww=max(6,int(80*n/101));rr(s,372,y+14,ww,8,WHITE,4);txt(s,376+ww,y+11,30,12,str(n),9,WHITE,BODYB)
txt(s,44,602,507,44,["79 % de location, 21 % de vente, 24 pays et 66 clients et prospects."],11.5,WHITE,BODYB,line=16)
photo(s,'66',44,654,163,112,.5,.42,cap='Geodays, Pau · juin',capc=WHITE)
photo(s,'67',216,654,163,112,.5,.40,cap='GeoTHERM, Offenburg · février',capc=WHITE)
photo(s,'68',388,654,163,112,.5,.5,cap='Rencontres franco-suisses, Berne · nov.',capc=WHITE)
foot(s,7,True)
# 8-9 photos
s=page('06',"L'ANNÉE EN IMAGES  1/2","L'ANNÉE\nEN IMAGES","Les moments qui ont marqué 2026 : salons, atelier, équipe, rencontres.")
photo(s,'62',44,240,247,380,.5,.5);photo(s,'63',304,240,247,380,.5,.5)
for i in range(3):ph(s,44+i*172,632,163,158,'photo %d'%(i+1))
foot(s,8)
s=page('06',"L'ANNÉE EN IMAGES  2/2","L'ANNÉE\nEN IMAGES","Équipe, salons, chantiers, bons moments : à compléter avec vos photos préférées.")
photo(s,'70',44,240,247,396,.5,.45,cap='Journée de sensibilisation aux addictions');ph(s,304,240,247,194,'photo 1');ph(s,304,442,247,194,'photo 2')
ph(s,44,664,163,128,'photo 3');ph(s,218,664,163,128,'photo 4');ph(s,392,664,159,128,'photo 5');foot(s,9)
# 10 dos
s=slide(BLUE);circ(s,250,300,520,CYAN);circ(s,-140,560,340,SKY);circ(s,70,380,90,WHITE);circ(s,500,230,38,RED)
s.shapes.add_picture(LOGO,Pt(44),Pt(60),width=Pt(250));D(s,40,150,500,170,'MERCI,\nBONNES FÊTES\nET À 2027 !',60,WHITE,line=58)
rr(s,44,720,340,60,WHITE,30);txt(s,64,732,320,16,'Enedril · 3 avenue des Lacs, 64140 Lons',11,BLUE,BODYB);txt(s,64,752,320,16,'www.enedril.com',11,GREY,BODY)
P.save(os.path.join(OUTD,'Gazette_Enedril_2026_v20.pptx'))

# 11 poster dépliable : la double page « L'année en images » (pages 8-9) en une seule feuille A3 paysage (2 x A4 côte à côte)
P=Presentation();W=2*595;P.slide_width=Pt(W);P.slide_height=Pt(H)   # les fonctions slide() / foot() lisent les variables globales P et W
s=slide(WHITE)
D(s,W-330,-40,330,300,'06',270,PALE,PP_ALIGN.RIGHT)
pill(s,44,44,28+len("L'ANNÉE EN IMAGES")*6.4,"06  ·  L'ANNÉE EN IMAGES")
D(s,44,82,520,100,"L'ANNÉE\nEN IMAGES",46,BLUE,line=44)
txt(s,560,92,420,40,"Les moments qui ont marqué 2026 : salons, atelier, équipe, rencontres.",12,INK,BODY,False,line=17)
photo(s,'62',44,190,230,600,.5,.5);photo(s,'63',290,190,230,600,.5,.5)
for i,(x_,y_) in enumerate(((536,190),(690,190),(536,498),(690,498))):ph(s,x_,y_,146,292,'photo %d'%(i+1))
photo(s,'70',852,190,294,404,.5,.45,cap='Journée de sensibilisation aux addictions')
ph(s,852,622,143,168,'photo 5');ph(s,1003,622,143,168,'photo 6')
txt(s,44,H-30,300,12,'ENEDRIL · RÉTROSPECTIVE 2026',8,GREY,BODYB);D(s,W-84,H-36,40,20,'8-9',16,CYAN,PP_ALIGN.RIGHT)
P.save(os.path.join(OUTD,'Poster_A3_double_page.pptx'))
