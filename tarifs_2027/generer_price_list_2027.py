"""Price List 2027 Enedril (Fishing + Directional Drilling) : tarif simple, 3 coefficients (Location / Maintenance / LIH) x 3 matières (Standard / Carbure / Insert), prêt pour un futur ERP.
Usage : python3 -I generer_price_list_2027.py <Fishing_Price_List_2026.xlsx> <Price_List_2027.xlsx> [<Directional_Drilling_Price_List_2026.xlsx> [<achats_devis.json>]]
6 onglets : Coef_Fishing + Tarif_Fishing, Coef_DD + Tarif_DD (chaque gamme a ses coefficients), PL_2026 (base commune), Export_ERP (import ERP, colonne Gamme).
Les valeurs de coefficients fournies sont des EXEMPLES à confirmer (cases jaunes)."""
import sys,os,datetime,re,json
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
SRC,OUT=sys.argv[1],sys.argv[2];DDSRC=sys.argv[3] if len(sys.argv)>3 else None;ACHATS=sys.argv[4] if len(sys.argv)>4 else None
EURF='#,##0 "€"'
NAVY,ACCENT,YEL,GREYT="08203F","0A4FA0","FFF2CC","7F8C9B"
DDONLY=os.environ.get("PL_ONLY")=="DD"
MATS=["Standard","Carbure","Insert"]
MSHOW=MATS[:1] if DDONLY else MATS      # version DD seule : une seule matière, colonne masquée
SEC_COL={"1":"2E75B6","2":"1F9E89","3":"C55A11","4":"7B5EA7","5":"B8860B","6":"3B8EA5","7":"A23B72","8":"5C7F3F","9":"6C757D","D1":"B5533C","D2":"2A7F8E","D3":"8A5A9E","D4":"6B8E23","D5":"A0732F","D6":"4F6D8F","D7":"B0486B","D8":"6C757D"}
sk=lambda sec:sec.split()[0]
def tint(hexc,k=0.86):
    r,g,b=(int(hexc[i:i+2],16) for i in (0,2,4));return "%02X%02X%02X"%tuple(int(c+(255-c)*k) for c in (r,g,b))
line=Side(style="thin",color="E3E8EE");bot=Border(bottom=line)
F=lambda **k:Font(name="Calibri",**k)
def fill(c):return PatternFill("solid",fgColor=c)
# ---------- lecture de l'ancien tarif
ws0=openpyxl.load_workbook(SRC,data_only=True)["Inventaire & Tarifs 2026"]
CODES_FISHING=["STANDBY_DAY","OPERATING_DAY","USAGE_CHARGE","LIH","INSPECTION"]
CODES_DD=["STANDBY_DAY","OPERATING_DAY","REDRESS","LIH","OTHER_REDRESS"]
rows=[];fam_prec={};last_sec=None
def matiere(sec,fam,typ,des=""):
    t=str(typ or "").strip().lower()
    if sec[:1]=="D": return "Standard"   # gamme Directional Drilling : pas de carbure / insert
    if sec[:1] in ("2","3"):   # élargissage / coupe : seuls les couteaux et arm sets sont en carbure/insert, le corps reste Standard
        if not str(des).startswith("↳"): return "Standard"
        if t=="tci": return "Insert"
        if t=="mt": return "Standard"
        return "Carbure"
    if t in ("insert","inserts","tci"): return "Insert"
    if t in ("carbure","carbures","pdc","pmt"): return "Carbure"
    if t=="mt": return "Standard"
    if sec[:1] in ("2","3","5") and fam!="Ditch Magnet": return "Carbure"
    return "Standard"
for r in range(3,ws0.max_row+1):
    v=[ws0.cell(r,c).value for c in range(1,11)]
    if v[0] is None and v[1] is None and v[2] is None: continue
    sec,fam,des,typ,sb,op,uc,lih,ins,tail=v
    if not sec: sec=last_sec
    else: last_sec=sec
    if not fam: fam=fam_prec.get(sec)
    else: fam_prec[sec]=fam
    sec=str(sec).strip();fam=str(fam).strip()
    rows.append(dict(sec=sec,fam=fam,des=str(des).strip(),typ=typ,tail=tail,prix=[sb,op,uc,lih,ins],mat=matiere(sec,fam,typ,str(des).strip()),src="FISHING",achat=None,codes=CODES_FISHING))
# ---------- gamme Directional Drilling (PL MTG 2026) : STD-BY -> StandBy, OPS -> Operating, REDRESS -> colonne UC, Other -> colonne Inspection, LIH/DBR -> LIH
def num(v):
    if v is None: return None
    if isinstance(v,(int,float)): return v
    m=re.match(r"\s*(\d[\d\s]*(?:[.,]\d+)?)",str(v))
    return float(re.sub(r"\s","",m.group(1)).replace(",",".")) if m else None
DDS={"D1":"D1 — DD · Moteurs","D2":"D2 — DD · Mesure","D3":"D3 — DD · Percussion","D4":"D4 — DD · Stabilisation","D5":"D5 — DD · Masses-tiges","D6":"D6 — DD · Raccords et subs","D7":"D7 — DD · Autres outils","D8":"D8 — DD · Personnel"}
DDMAP={"PDM":("D1","PDM"),"UBHO":("D2","UBHO"),"MWD Monel":("D2","MWD Monel"),"MWD full kit ENEDRIL":("D2","MWD Enedril"),"MWD light kit ENEDRIL":("D2","MWD Enedril"),"MWD full kit NOV SPR":("D2","MWD NOV"),"MWD light kit NOV Gamma":("D2","MWD NOV"),"PWD NOV":("D2","PWD NOV"),
"Drilling Jar":("D3","Drilling Jar"),"Drilling Jar Intensifier":("D3","Drilling Jar Intensifier"),"Absorber":("D3","Absorber"),
"NB Stabilizer IBS":("D4","NB Stabilizer IBS"),"Steel IBS":("D4","Steel IBS"),"Non Mag IBS":("D4","Non Mag IBS"),
"Steel Pony DC":("D5","Steel Pony DC"),"Non Mag Pony DC":("D5","Non Mag Pony DC"),"Non Mag DC":("D5","Non Mag DC"),"Non Mag HWDP":("D5","Non Mag HWDP"),
"XO":("D6","XO"),"Bit Sub":("D6","Bit Sub"),"Float Sub":("D6","Float Sub"),"Float Valve":("D6","Float Valve"),"Lift Sub":("D6","Lift Sub"),
"Agitator NOV":("D7","Agitator NOV"),"DSI":("D7","PBL Sub (DSI)"),"Proshot NOV":("D7","Proshot NOV"),"Dog Leg Reamer":("D7","Dog Leg Reamer"),"STAFF":("D8","Personnel")}
DDPH={};CSEC_DD="DD — Ajustement par outil (toutes les phases)"
DDSPE={"MWD / PWD":"MWD / PWD","AGITATOR":"Agitators","PBL":"PBL subs","PROSHOT":"Proshot","Dog Leg Reamer":"Dog Leg Reamers","STAFF":"Personnel"}
if DDSRC:
    wd=openpyxl.load_workbook(DDSRC,data_only=True)["PL MTG 2026"]
    for r in range(4,wd.max_row+1):
        a,b,c,dq,e,f,g,h,i=[wd.cell(r,k).value for k in range(1,10)]
        if a is None or str(a).strip() in ("*","**","***"): continue
        a=str(a).strip();t=str(b).strip().rstrip("*") if b else a
        if t not in DDMAP: print("DD ignoré :",r,a,b); continue
        sc,fam=DDMAP[t];notes=[]
        sec=DDPH.setdefault(a,"D%02d — %s"%(len(DDPH)+1,("Phase "+a) if a.endswith('"') else DDSPE.get(a,a)))
        raw=" ".join(str(x) for x in (e,f,g,h,i) if x is not None)
        m=re.search(r"\((\d+) days min ops\)",raw)
        if m: notes.append(f"{m.group(1)} jours mini en opération")
        if "stator reline" in raw: notes.append("autre prix = reline du stator")
        if isinstance(g,str) and g.strip().endswith("**"): notes.append("prix hors batterie")
        elif isinstance(g,str) and g.strip().endswith("*"): notes.append("prix pour batterie standard")
        if b and str(b).strip().endswith("***"): notes.append("à utiliser uniquement avec un MWD NOV")
        if t=="STAFF":
            if num(dq) is not None: prix=[None,num(dq),None,None,None];notes.append("par jour")
            else: prix=[None]*5;notes.append("à prix coûtant + 15 %")
        else:
            uc,ins=num(g),num(h)
            if not uc and ins and "stator reline" not in str(h):   # stabilisateurs : le REDRESS est dans la colonne « Other » (REDRESS FULL STABS) -> colonne UC
                uc,ins=ins,None;notes.append("redress complet (full stabs)")
            prix=[(v if v else None) for v in (num(e),num(f),uc,num(i),ins)]   # 0 = non applicable
        fix=None
        if fam in ("Steel Pony DC","Non Mag IBS") and t!="STAFF" and not prix[2]:   # UC absente de la liste 2026 (0) : prix 2027 fixé à 110 €
            fix=[None,None,110,None,None];notes.append("UC 2027 fixée à 110 € (0 en 2026)")
        tail=" · ".join(notes)
        rows.append(dict(sec=sec,csec=CSEC_DD,nofam=True,fix=fix,fam="DD · "+fam,des=re.sub(r"\s+"," ",str(c)).strip(),typ=a,tail=tail,prix=prix,mat="Standard",src="DD",achat=None,codes=CODES_DD))
# ---------- lignes d'achat fournisseur (prix d'achat issus d'un fichier JSON local, marge appliquée sur la page Coefficients)
_a=json.load(open(ACHATS,encoding="utf-8")) if ACHATS else {"fournisseur":"Fournisseur","lignes":[]}
if isinstance(_a,list):_a={"fournisseur":"Fournisseur","lignes":_a}
SUP=_a["fournisseur"];ACH=_a["lignes"]   # [section, famille, désignation, remarque, [StandBy, Operating, UC, LIH, Inspection]] ; fichier non versionné
for sc,fam,des,tail,ach in ACH:
    rows.append(dict(sec="D%02d — Compléments %s"%(len(DDPH)+1,SUP),csec=CSEC_DD,nofam=True,fam="DD · "+fam,des=des,typ="Achat "+SUP,tail=tail,prix=[None]*5,mat="Standard",src=SUP,achat=ach,codes=CODES_FISHING))
# regrouper les lignes d'une même famille (ordre de première apparition)
_ord={};_so={}
for x in rows: _ord.setdefault((x["sec"],x["fam"]),len(_ord));_so.setdefault(x["sec"],len(_so))
rows.sort(key=lambda x:(_so[x["sec"]],_ord[(x["sec"],x["fam"])]))   # ordre de la liste d'origine conservé : phase par phase
if os.environ.get('PL_ONLY')=='DD': rows=[x for x in rows if x['src']!='FISHING']   # version Directional Drilling seule (gamme DD + achats)
if os.environ.get('PL_ONLY')=='FISHING': rows=[x for x in rows if x['src']=='FISHING']   # version Fishing seule
# ======== classeur : 2 gammes séparées (Fishing, Directional Drilling), chacune avec SES coefficients et SON tarif ; PL_2026 (base) et Export_ERP communs
famall=[];_seen=set()
for x in rows:
    k=(x.get("csec",x["sec"]),x["fam"])
    if k not in _seen:_seen.add(k);famall.append(k)
assert len({f for _,f in famall})==len(famall),"noms de famille en double"
famcode={k:i+1 for i,k in enumerate(famall)}
NR=len(rows)+1
PHASE_PAL=["2E75B6","1F9E89","C55A11","7B5EA7","B8860B","A23B72","5C7F3F","3B8EA5","B5533C","4F6D8F","6C757D","8A5A9E","A0732F","2A7F8E","6B8E23","B0486B","5E6AD2"]   # une couleur par phase
def seccol(sec):
    t=sk(sec)
    if re.fullmatch(r"D\d+",t):return PHASE_PAL[(int(t[1:])-1)%len(PHASE_PAL)]
    return SEC_COL.get(t) or ("B5533C" if sec.startswith("D") else "6C757D")
def nrt(rs):   # lignes du tarif : articles + titres de section + titres de famille (sauf gamme DD, présentée phase par phase)
    n=len(rs)+1;ps=pf=None
    for x in rs:
        if x["sec"]!=ps:n+=1;ps=x["sec"];pf=None
        if x.get("nofam"):pf=None
        elif x["fam"]!=pf:n+=1;pf=x["fam"]
    return n
wb=openpyxl.Workbook();first=True
GAMMES=[("Fishing","Fishing",[i for i,x in enumerate(rows) if x["src"]=="FISHING"],ACCENT,NAVY),
        ("DD","Directional Drilling",[i for i,x in enumerate(rows) if x["src"]!="FISHING"],"B5533C","7A3524")]
GAMMES=[g for g in GAMMES if g[2]]
pl=None;ex=None;rowmap={}
def build(key,title,idx,c_tab,t_tab):
    global first
    isdd=(key=="DD");rs=[rows[i] for i in idx];CS="Coef_"+key;TS="Tarif_"+key;NRT=nrt(rs)
    co=wb.active if first else wb.create_sheet();co.title=CS;first=False;ta=wb.create_sheet(TS)
    co.sheet_properties.tabColor=c_tab;ta.sheet_properties.tabColor=t_tab
    for w in (co,ta): w.sheet_view.showGridLines=False
    mshow=MATS[:1] if isdd else MATS
    fams=[];seen=set()
    for x in rs:
        k=(x.get("csec",x["sec"]),x["fam"])
        if k not in seen:seen.add(k);fams.append(k)
    secs=[];[secs.append(s) for s,_ in fams if s not in secs]
    # ---- page Coefficients de la gamme
    for c,w in zip("ABCDEFGHIJ",(2,40,13,13,15,15,12,3,26,14)): co.column_dimensions[c].width=w
    co["B2"]="Price List 2027 · "+title;co["B2"].font=F(size=24,bold=True,color=NAVY)
    co["B3"]="Coefficients de la gamme : tout se règle sur cette page. Les cases jaunes sont à renseigner (valeurs actuelles = exemples à confirmer).";co["B3"].font=F(italic=True,color="C00000")
    for cell,txt,tgt in (("B4","Tarif "+title+"  →",TS),("C4","PL 2026  →","PL_2026"),("E4","Export ERP  →","Export_ERP")):
        co[cell]=txt;co[cell].hyperlink=f"#'{tgt}'!A1";co[cell].font=F(color="0563C1",underline="single",bold=True)
    def label(cell,txt):co[cell]=txt;co[cell].font=F(size=12,bold=True,color=ACCENT)
    label("B6","1   COEFFICIENTS DE L'ANNÉE")
    co["B7"]="Chaque prix est multiplié par le coefficient de son groupe de prix."  if isdd else "Chaque prix est multiplié par le coefficient de son groupe de prix (ligne) et de sa matière (colonne).";co["B7"].font=F(color=GREYT)
    for j,h in enumerate(["Groupe de prix"]+mshow):
        c=co.cell(9,2+j,h);c.font=F(bold=True,color="FFFFFF");c.fill=fill(NAVY);c.alignment=Alignment(horizontal="center" if j else "left",vertical="center",indent=0 if j else 1)
    co.row_dimensions[9].height=26
    GR=[("Location","Stand-by · Operating",(1.03,1.05,1.07)),("Maintenance","Utilisation charge · Inspection",(1.03,1.10,1.15)),("LIH","Valeur de remplacement",(1.04,1.12,1.18))]
    for i,(g,d,vals) in enumerate(GR):
        r=10+i;co.row_dimensions[r].height=30
        c=co.cell(r,2,f"{g}  ·  {d}");c.font=F(size=12,bold=True,color=NAVY);c.alignment=Alignment(vertical="center",indent=1,wrap_text=True)
        for j,v in enumerate(vals[:len(mshow)]):
            x=co.cell(r,3+j,v);x.fill=fill(YEL);x.font=F(size=13,bold=True,color="C00000");x.number_format="0.000";x.alignment=Alignment(horizontal="center",vertical="center")
        for cc in range(2,3+len(mshow)): co.cell(r,cc).border=bot
    if not isdd:
        co["B14"]="Articles par matière";co["B14"].font=F(color=GREYT)
        for j,m in enumerate(mshow):
            c=co.cell(14,3+j,f'=COUNTIF({TS}!$D$2:$D${NRT},"{m}")');c.alignment=Alignment(horizontal="center");c.font=F(color=GREYT)
    label("I6","INFOS DU TARIF")
    for i,(a,b) in enumerate([("Version","PL-2027-v3-"+key),("Début de validité",datetime.date(2027,1,1)),("Devise","EUR"),("Arrondi (multiple de)",5)]):
        co.cell(7+i,9,a).font=F(color=GREYT);c=co.cell(7+i,10,b);c.fill=fill(YEL);c.font=F(bold=True,color="C00000");c.alignment=Alignment(horizontal="center")
    co["J8"].number_format="dd/mm/yyyy"
    if isdd:
        label("I12","MARGE SUR ACHATS "+SUP.upper())
        for i,(g,v) in enumerate((("Location",1.20),("Maintenance",1.20),("LIH",1.05))):
            co.cell(13+i,9,g).font=F(color=GREYT);c=co.cell(13+i,10,v);c.fill=fill(YEL);c.font=F(bold=True,color="C00000");c.alignment=Alignment(horizontal="center");c.number_format="0.00"
        co["I16"]=f"Lignes {SUP} : prix d'achat × marge, sans coefficient annuel.";co["I16"].font=F(size=9,color=GREYT)
        co["B15"]="Gamme DD : colonne UC = REDRESS (ou REDRESS FULL STABS pour les stabilisateurs), colonne Inspection = reline du stator (agitators).";co["B15"].font=F(size=9,color=GREYT)
    label("B17","2   AJUSTEMENT PAR "+("OUTIL (toutes les phases)" if isdd else "FAMILLE")+" (facultatif)");co["B18"]="Facteur multiplié par le coefficient ci-dessus. 1,000 = pas d'ajustement. Ex. 1,020 = 2 % de plus pour cette famille.";co["B18"].font=F(color=GREYT)
    for j,h in enumerate(["Outil" if isdd else "Famille","Facteur","Articles","LIH 2026","LIH 2027","Variation"]):
        c=co.cell(20,2+j,h);c.font=F(bold=True,color="FFFFFF");c.fill=fill(NAVY);c.alignment=Alignment(horizontal="center" if j else "left",indent=0 if j else 1)
    r=21;PL_C=f"PL_2026!$C$2:$C${NR}"
    for sec in secs:
        col=seccol(sec)
        for cc in range(2,8): co.cell(r,cc).fill=fill(col)
        c=co.cell(r,2,sec.upper());c.font=F(bold=True,color="FFFFFF");c.alignment=Alignment(indent=1);r+=1
        for s_,f_ in fams:
            if s_!=sec: continue
            c=co.cell(r,2,f_);c.fill=fill(tint(col));c.font=F(bold=True,color=NAVY);c.alignment=Alignment(indent=1)
            x=co.cell(r,3,1.0);x.fill=fill(YEL);x.number_format="0.000";x.font=F(bold=True,color="C00000");x.alignment=Alignment(horizontal="center")
            co.cell(r,4,f"=COUNTIF({PL_C},B{r})").alignment=Alignment(horizontal="center")
            co.cell(r,5,f"=SUMIFS(PL_2026!$J$2:$J${NR},{PL_C},B{r})").number_format=EURF
            co.cell(r,6,f'=SUMIFS({TS}!$H$2:$H${NRT},{TS}!$K$2:$K${NRT},B{r},{TS}!$L$2:$L${NRT},"<>{SUP}")').number_format=EURF
            co.cell(r,7,f'=IF(E{r}=0,"",F{r}/E{r}-1)').number_format="0.0%"
            for cc in range(3,8): co.cell(r,cc).border=bot
            r+=1
    F1=21;LF=r-1
    co.cell(r+1,2,"TOTAL").font=F(bold=True,color=NAVY)
    for cc in (4,5,6):
        c=co.cell(r+1,cc,f"=SUM({L(cc)}{F1}:{L(cc)}{LF})");c.number_format=EURF;c.font=F(bold=True,color=NAVY)
    co.cell(r+1,4).alignment=Alignment(horizontal="center")
    co.cell(r+1,7,f'=IF(E{r+1}=0,"",F{r+1}/E{r+1}-1)').number_format="0.0%";co.cell(r+1,7).font=F(bold=True,color=NAVY)
    co.conditional_formatting.add(f"G{F1}:G{LF}",CellIsRule(operator="greaterThan",formula=["0.08"],font=F(bold=True,color="C00000")))
    FAMKEY=f"{CS}!$B${F1}:$B${LF}";FAMFAC=f"{CS}!$C${F1}:$C${LF}"
    # ---- tarif 2027 de la gamme
    tah=["ID_Article","Designation","Detail_tailles","Matiere","StandBy","Operating","UC","LIH","Inspection","Variation_vs_2026","Famille"]
    for i,h in enumerate(tah):
        c=ta.cell(1,1+i,h);c.font=F(bold=True,color="FFFFFF");c.fill=fill(NAVY);c.alignment=Alignment(horizontal="center" if i>2 else "left",vertical="center",wrap_text=True,indent=1 if i<3 else 0)
    ta.row_dimensions[1].height=30
    for c,w in zip("ABCDEFGHIJK",(15,44,46,12,12,12,12,12,12,15,2)): ta.column_dimensions[c].width=w
    ta.column_dimensions["K"].hidden=True;ta.column_dimensions["L"].hidden=True
    if isdd:ta.column_dimensions["D"].hidden=True
    tr_=2;prev_sec=None;prev_fam=None
    GROW={0:10,1:10,2:11,3:12,4:11}      # StandBy, Operating -> Location ; UC, Inspection -> Maintenance ; LIH -> LIH
    for gi,x in zip(idx,rs):
        pr=2+gi;col=seccol(x["sec"])
        if x["sec"]!=prev_sec:
            for cc in range(1,11): ta.cell(tr_,cc).fill=fill(col)
            c=ta.cell(tr_,1,x["sec"].upper());c.font=F(bold=True,color="FFFFFF",size=12);c.alignment=Alignment(indent=1);ta.row_dimensions[tr_].height=24;tr_+=1;prev_sec=x["sec"];prev_fam=None
        if x.get("nofam"):prev_fam=None
        elif x["fam"]!=prev_fam:
            for cc in range(1,11): ta.cell(tr_,cc).fill=fill(tint(col))
            c=ta.cell(tr_,1,x["fam"]);c.font=F(bold=True,color=NAVY);c.alignment=Alignment(indent=1);ta.row_dimensions[tr_].height=20;tr_+=1;prev_fam=x["fam"]
        r=tr_;rowmap[gi]=(TS,r,CS);ta.row_dimensions[r].height=18
        if x.get("nofam"):
            for cc in range(1,11): ta.cell(r,cc).fill=fill(tint(col,0.90))   # gamme DD : lignes teintées aux couleurs de la phase
        ta.cell(r,1,f"=PL_2026!A{pr}").font=F(color=GREYT)
        ta.cell(r,2,f'=IF(PL_2026!D{pr}="","",PL_2026!D{pr})');ta.cell(r,3,f'=IF(PL_2026!F{pr}="","",PL_2026!F{pr})').font=F(color=GREYT)
        ta.cell(r,2).alignment=Alignment(indent=1)
        m=ta.cell(r,4,x["mat"]);m.alignment=Alignment(horizontal="center");m.font=F(color=ACCENT,bold=x["mat"]!="Standard")
        ta.cell(r,11,f"=PL_2026!C{pr}");ta.cell(r,12,f"=PL_2026!L{pr}")
        fac=f"INDEX({FAMFAC},MATCH($K{r},{FAMKEY},0))"
        for j in range(5):
            src=f"PL_2026!{L(7+j)}{pr}";g=GROW[j]
            coef=f"INDEX({CS}!$C${g}:$E${g},MATCH($D{r},{CS}!$C$9:$E$9,0))*{fac}"
            if x["achat"]:
                c=ta.cell(r,5+j)
                if x["achat"][j] is not None:
                    mu={0:13,1:13,2:14,3:15,4:14}[j];c.value=f"=ROUND(PL_2026!{L(13+j)}{pr}*{CS}!$J${mu}/{CS}!$J$10,0)*{CS}!$J$10"
            else:
                c=ta.cell(r,5+j,f'=IF({src}="","",ROUND({src}*{coef}/{CS}!$J$10,0)*{CS}!$J$10)')
            if x.get("fix") and x["fix"][j] is not None:c.value=x["fix"][j];c.fill=fill(YEL)   # prix 2027 saisi à la main
            c.number_format=EURF;c.alignment=Alignment(horizontal="right")
        fixsum=sum(v for v in (x.get("fix") or []) if v)
        ta.cell(r,10,f'=IFERROR((SUM(E{r}:I{r})-{fixsum})/SUM(PL_2026!G{pr}:K{pr})-1,"")').number_format="0.0%"
        for cc in range(1,11): ta.cell(r,cc).border=bot
        tr_+=1
    assert tr_-1==NRT,(key,tr_,NRT)
    dvm=DataValidation(type="list",formula1='"Standard,Carbure,Insert"',allow_blank=True);ta.add_data_validation(dvm);dvm.add(f"D2:D{NRT}")
    ta.conditional_formatting.add(f"J2:J{NRT}",CellIsRule(operator="greaterThan",formula=["0.08"],font=F(bold=True,color="C00000")))
    ta.freeze_panes="B2";ta.auto_filter.ref=f"A1:J{NRT}"
for key,title,idx,c_tab,t_tab in GAMMES: build(key,title,idx,c_tab,t_tab)
# ======== PL_2026 (base à plat, les 2 gammes) et Export_ERP (format long, les 2 gammes)
pl=wb.create_sheet("PL_2026");ex=wb.create_sheet("Export_ERP")
pl.sheet_properties.tabColor="BFC7D1";ex.sheet_properties.tabColor="BFC7D1"
for w in (pl,ex): w.sheet_view.showGridLines=False
plh=["ID_Article","Section","Famille","Designation","Type","Detail_tailles","StandBy_2026","Operating_2026","UC_2026","LIH_2026","Inspection_2026","Source","Achat_StandBy","Achat_Operating","Achat_UC","Achat_LIH","Achat_Inspection"]
for i,h in enumerate(plh):
    c=pl.cell(1,1+i,h);c.font=F(bold=True,color="FFFFFF");c.fill=fill("7F8C9B");c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
pl.row_dimensions[1].height=30
cnt={}
for i,x in enumerate(rows):
    pr=2+i;k=(x.get("csec",x["sec"]),x["fam"]);cnt[k]=cnt.get(k,0)+1
    for j,v in enumerate([f"ENE-{famcode[k]:03d}-{cnt[k]:03d}",x["sec"],x["fam"],x["des"],x["typ"],x["tail"]]+x["prix"]): pl.cell(pr,1+j,v)
    pl.cell(pr,12,x["src"])
    for j in range(5): pl.cell(pr,7+j).number_format=EURF
    if x["achat"]:
        for j,v in enumerate(x["achat"]): pl.cell(pr,13+j,v).number_format=EURF
for c,w in zip(range(1,18),(14,26,26,36,10,46,12,12,12,12,12,10,12,12,12,12,12)): pl.column_dimensions[L(c)].width=w
pl.freeze_panes="E2";pl.auto_filter.ref=f"A1:Q{NR}"
eh=["Gamme","ID_Article","Type_prix","Prix_EUR","Debut_validite","Fin_validite","Devise","Version_tarif","Section","Famille","Designation","Detail_tailles"]
for i,h in enumerate(eh):
    c=ex.cell(1,1+i,h);c.font=F(bold=True,color="FFFFFF");c.fill=fill("7F8C9B")
r=2
for i,x in enumerate(rows):
    ts,tr,cs=rowmap[i];pr=2+i
    for j,code in enumerate(x["codes"]):
        ex.cell(r,1,"Directional Drilling" if cs=="Coef_DD" else "Fishing");ex.cell(r,2,f"={ts}!A{tr}");ex.cell(r,3,code);ex.cell(r,4,f"={ts}!{L(5+j)}{tr}").number_format="0"
        ex.cell(r,5,f"={cs}!$J$8").number_format="yyyy-mm-dd";ex.cell(r,7,f"={cs}!$J$9");ex.cell(r,8,f"={cs}!$J$7")
        ex.cell(r,9,f"=PL_2026!B{pr}");ex.cell(r,10,f"=PL_2026!C{pr}");ex.cell(r,11,f"=PL_2026!D{pr}");ex.cell(r,12,f"=PL_2026!F{pr}")
        r+=1
for c,w in zip("ABCDEFGHIJKL",(20,14,16,11,14,12,8,16,24,24,34,44)): ex.column_dimensions[c].width=w
ex.freeze_panes="A2";ex.auto_filter.ref=f"A1:L{r-1}"
wb.calculation.fullCalcOnLoad=True
wb.save(OUT);print("ok",OUT,len(rows),"articles",len(famall),"familles",[g[0] for g in GAMMES])
