"""Signatures mail Enedril pour toute l'équipe, au modèle de la signature de Paul (logo + icônes).
Usage : python3 -I generer_signatures_equipe.py <modele.html> <equipe.csv> <dossier_sortie>
modele.html : Signature_mail_Paul_Hynderick_EN_logo.html (le logo et les icônes sont repris tels quels)
equipe.csv (séparateur ;) : prenom;nom;titre;email;mobile   (mobile facultatif, format affiché)
Le CSV contient des données personnelles : il n'est pas versionné."""
import sys,re,csv,os,html
tpl=open(sys.argv[1],encoding="utf-8").read();out=sys.argv[3];os.makedirs(out,exist_ok=True)
tpl=tpl.replace("Email signature Paul HYNDERICK","Email signature {NOM_COMPLET}")
# lignes du tableau de contact : 1 mobile, 2 fixe, 3 web, 4 linkedin, 5 adresse
a=tpl.index('<tr><td width="22"');b=tpl.index("</table></td></tr></table>")
rows=re.findall(r'<tr><td width="22".*?</td></tr>',tpl[a:b],flags=re.S);assert len(rows)==5
def ligne_mobile(num):
    digits="+"+re.sub(r"\D","",num) if num.strip().startswith("+") else re.sub(r"\D","",num)
    r=rows[0];r=re.sub(r'href="tel:[^"]*"',f'href="tel:{digits}"',r);return re.sub(r'(<a [^>]*>)[^<]*(</a>)',lambda m:m.group(1)+html.escape(num)+m.group(2),r,count=1)
n=0
for p,nom,titre,mail,mob in csv.reader(open(sys.argv[2],encoding="utf-8"),delimiter=";"):
    s=tpl.replace("{NOM_COMPLET}",f"{p} {nom}")
    s=s.replace("Paul HYNDERICK</div>",f"{html.escape(p)} {html.escape(nom)}</div>").replace("Marketing Officer and Sales Representative",html.escape(titre))
    new=([ligne_mobile(mob)] if mob.strip() else [])+rows[1:]
    s=s[:s.index(rows[0])]+"".join(new)+s[s.index(rows[4])+len(rows[4]):]
    s=s.replace("+33 (0)6.35.14.93.96","")  # sécurité : plus aucun numéro de Paul résiduel
    assert "HYNDERICK" not in s or nom=="HYNDERICK",(p,nom)
    fn=re.sub(r"[^A-Za-z0-9]+","_",f"{p}_{nom}")
    open(os.path.join(out,f"Signature_mail_{fn}.html"),"w",encoding="utf-8").write(s);n+=1
print(n,"signatures")
