from PIL import Image, ImageDraw, ImageFilter
import math
S=4; W,H=1480*S//4*1, 380*S//4*1
W,H=900,380; K=3
im=Image.new('RGBA',(W*K,H*K),(0,0,0,0)); d=ImageDraw.Draw(im)
NAVY=(8,32,63); BLUE=(10,79,160); SKY=(0,131,203); CYAN=(0,174,239); PALE=(214,238,251); WH=(255,255,255)
def P(x,y): return (x*K,y*K)
def shade(box,c1,c2,horizontal=True):
    x0,y0,x1,y1=box
    for i in range(int((x1-x0) if horizontal else (y1-y0))):
        t=i/max(1,((x1-x0) if horizontal else (y1-y0))-1)
        c=tuple(int(c1[j]+(c2[j]-c1[j])*(1-abs(2*t-1)**1.5)) for j in range(3))
        if horizontal: d.rectangle([P(x0+i,y0),P(x0+i+1,y1)],fill=c)
        else: d.rectangle([P(x0,y0+i),P(x1,y0+i+1)],fill=c)
def grapple(cx,top,bot,w,kind):
    x0,x1=cx-w/2,cx+w/2
    # corps
    shade((x0,top,x1,bot),BLUE,SKY)
    # ellipses haut/bas
    ry=w*0.13
    d.ellipse([P(x0,bot-ry),P(x1,bot+ry)],fill=BLUE)
    d.ellipse([P(x0,top-ry),P(x1,top+ry)],fill=PALE,outline=NAVY,width=2*K)
    d.ellipse([P(x0+w*0.14,top-ry*0.62),P(x1-w*0.14,top+ry*0.62)],fill=(8,32,63))
    # dents (wickers) visibles à l'intérieur : petits triangles
    n=9
    for i in range(n):
        a=math.pi*(0.08+0.84*i/(n-1)); x=cx+math.cos(a)*(w/2-w*0.16)
        y=top+ry*0.45*math.sin(a)
        d.polygon([P(x-5,y),P(x+5,y),P(x,y+9)],fill=CYAN)
    if kind=='spiral':
        # fente hélicoïdale : 3 spires
        for s in range(0,5):
            pts=[]
            for t in range(0,101):
                u=t/100; y=top+8+(bot-top-20)*u
                x=cx-w/2+ (w)*((u*2.2+s*0.45)%1.0)
                pts.append(P(x,y+ry*0.2*math.sin(u*40)))
            # on trace des segments continus
        for k in range(6):
            y0=top+22+k*(bot-top-40)/6
            d.line([P(x0+4,y0+22),P(x1-4,y0-10)],fill=NAVY,width=3*K)
            d.line([P(x0+4,y0+25),P(x1-4,y0-7)],fill=PALE,width=1*K)
    else:
        # doigts verticaux séparés par des fentes
        m=6
        for k in range(1,m):
            x=x0+k*w/m
            d.rectangle([P(x-1.5,top+ry*0.4),P(x+1.5,bot-26)],fill=NAVY)
        # anneau de base plein
        shade((x0-8,bot-28,x1+8,bot+4),NAVY,BLUE)
    wx0,wx1,wy0,wy1=cx-w*0.30,cx+w*0.30,top+(bot-top)*0.34,top+(bot-top)*0.72
    d.rectangle([P(wx0,wy0),P(wx1,wy1)],fill=NAVY,outline=WH,width=2*K)
    nt=7
    for j in range(nt):
        y=wy0+6+j*(wy1-wy0-12)/nt
        d.polygon([P(wx0+2,y),P(wx0+2,y+(wy1-wy0-12)/nt),P(wx0+w*0.22,y+(wy1-wy0-12)/(2*nt))],fill=CYAN)
    d.line([P(x0,top),P(x0,bot)],fill=NAVY,width=2*K); d.line([P(x1,top),P(x1,bot)],fill=NAVY,width=2*K)
grapple(230,70,330,190,'spiral')
grapple(660,70,330,160,'basket')
im=im.resize((W,H),Image.LANCZOS)
im.save('grapples.png'); print(im.size)
