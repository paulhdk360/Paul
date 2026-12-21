"""Signatures mail Enedril pour toute l'équipe, au modèle « Signature_mail_2027_EN_v2_3bleus.html » (filet 3 bleus, bandeau).
Usage : python3 -I generer_signatures_equipe.py <modele.html> <equipe.csv> <dossier_sortie>
equipe.csv (séparateur ;) : prenom;nom;titre;email;mobile   (mobile facultatif, format affiché ; l'e-mail n'est pas affiché)
Le CSV contient des données personnelles : il n'est pas versionné."""
import sys,re,csv,os,html
tpl=open(sys.argv[1],encoding="utf-8").read();out=sys.argv[3];os.makedirs(out,exist_ok=True)
NOM_RE=r'(font-weight:bold;color:#0A4FA0;">)Paul HYNDERICK(</div>)'
TIT_RE=r'(color:#0083CB;padding-bottom:8px;">)[^<]*(</div>)'
assert re.search(NOM_RE,tpl) and re.search(TIT_RE,tpl)
m=re.search(r'<span style="color:#51647A;">M</span>&nbsp;<a href="tel:[^"]*"[^>]*>[^<]*</a>&nbsp;<span style="color:#00AEEF;">\|</span>&nbsp;',tpl);assert m
bloc_mobile=m.group(0)
def tel(num): return ("+" if num.strip().startswith("+") else "")+re.sub(r"\D","",num)
n=0
for p,nom,titre,mail,mob in csv.reader(open(sys.argv[2],encoding="utf-8"),delimiter=";"):
    s=tpl.replace("Email signature Paul HYNDERICK (EN) - 3 blues",f"Email signature {p} {nom}")
    s=re.sub(NOM_RE,lambda x:x.group(1)+html.escape(f"{p} {nom}")+x.group(2),s,count=1)
    s=re.sub(TIT_RE,lambda x:x.group(1)+html.escape(titre.upper())+x.group(2),s,count=1)
    if mob.strip():
        nb=re.sub(r'href="tel:[^"]*"',f'href="tel:{tel(mob)}"',bloc_mobile,count=1)
        nb=re.sub(r'(<a [^>]*>)[^<]*(</a>)',lambda x:x.group(1)+html.escape(mob)+x.group(2),nb,count=1)
        s=s.replace(bloc_mobile,nb)
    else: s=s.replace(bloc_mobile,"")
    s=s.replace("Sélectionnez uniquement la signature à la souris (sans ce texte), copiez-la (Ctrl+C), puis collez-la dans Outlook : Fichier &gt; Options &gt; Courrier &gt; Signatures.","Select only the signature (without this text), copy it (Ctrl+C), then paste it into Outlook: File &gt; Options &gt; Mail &gt; Signatures.")
    assert "98.12.34" not in s and ("HYNDERICK" not in s or nom=="HYNDERICK"),(p,nom)   # aucun résidu de la signature modèle
    fn=re.sub(r"[^A-Za-z0-9]+","_",f"{p}_{nom}")
    open(os.path.join(out,f"Signature_mail_{fn}.html"),"w",encoding="utf-8").write(s);n+=1
print(n,"signatures")
