import sys
from pptx import Presentation
SRC,OUT=sys.argv[1:3]
T={
'SERIES 150 RELEASING AND CIRCULATING OVERSHOT':'OVERSHOT SÉRIE 150 DÉGAGEABLE ET À CIRCULATION',
'GENERAL DESCRIPTION':'DESCRIPTION GÉNÉRALE',
'EXTERNAL-CATCH FISHING TOOL THAT ENGAGES, PACKS OFF AND PULLS TWISTED-OFF OR LOST TUBING, DRILL PIPE, COUPLINGS, TOOL JOINTS, CASING AND OTHER SMOOTH-O.D. FISH. A SPIRAL OR BASKET GRAPPLE GRIPS THE FISH OVER A LONG SECTION, SO HEAVY PULLING, TORSION AND JARRING LOADS ARE TAKEN WITHOUT DAMAGING THE TOOL OR THE FISH. ENGAGING AND RELEASING BOTH USE RIGHT-HAND ROTATION ONLY.':
"OUTIL DE FISHING À PRISE EXTÉRIEURE : ENGAGE, ÉTANCHE ET EXTRAIT TUBINGS, TIGES, MANCHONS, TOOL JOINTS, CASING ET AUTRES POISSONS À DIAMÈTRE EXTÉRIEUR LISSE, DÉVISSÉS OU PERDUS. UN GRAPPLE SPIRAL OU PANIER SAISIT LE POISSON SUR UNE GRANDE LONGUEUR : FORTES TRACTIONS, COUPLES ET BATTAGES SONT REPRIS SANS ENDOMMAGER L'OUTIL NI LE POISSON. ENGAGEMENT ET DÉGAGEMENT PAR ROTATION À DROITE UNIQUEMENT.",
'FULL STRENGTH SIZES':'DIMENSIONS PLEINE RÉSISTANCE',
'Overshot O.D.':'Ø ext. overshot','Max. catch, spiral':'Prise max., spiral','Max. catch, basket':'Prise max., panier','Wt (lb)*':'Poids (lb)*',
'* Assembly dressed with spiral parts. Inches. FS = full strength. Slim-hole and semi full strength types also exist; undersize parts fit smaller fish.':
'* Ensemble avec pièces spirales. Pouces. FS = pleine résistance. Existe aussi en slim-hole et semi pleine résistance ; pièces sous-dimensionnées pour poissons plus petits.',
'WIDE CATCH VERSION':'VERSION GRANDE PLAGE DE PRISE',
'Tool O.D.':'Ø ext. outil','Catch range':'Plage de prise','Load, spiral (lb)':'Charge, spiral (lb)',
'Same design with an extended catch range, up to four times that of a standard overshot, to reach heavily worn fish. Standard or high-pressure seals, full flow through the fish, coarse top-sub threads with set screws, 18 in. fish neck. Can cut grapple inventory by up to 75%.':
"Même conception avec une plage de prise étendue, jusqu'à quatre fois celle d'un overshot standard, pour atteindre des poissons très usés. Joints standard ou haute pression, passage intégral à travers le poisson, filetages grossiers du top sub avec vis de blocage, col de pêche de 18 in. Peut réduire le stock de grapples jusqu'à 75 %.",
'DESIGN FEATURES':'CARACTÉRISTIQUES',
'■ Spiral or basket grapple: spiral for fish near maximum catch size, basket for smaller fish.':'■ Grapple spiral ou panier : spiral pour les poissons proches du diamètre de prise maximal, panier pour les poissons plus petits.',
'■ Pack-off: sleeve packer with spiral grapple; double-lip mill control packer (field-replaceable seals) with basket grapple.':"■ Étanchéité : garniture manchon (sleeve packer) avec grapple spiral ; garniture de contrôle à double lèvre (mill control packer, joints remplaçables sur site) avec grapple panier.",
'■ Circulation through the fish to help free it.':'■ Circulation à travers le poisson pour aider à le libérer.',
'■ Right-hand only: no left-hand rotation to engage or release.':'■ Rotation à droite uniquement : aucune rotation à gauche pour engager ou dégager.',
'■ Accessories: oversize, wall hook and mill guides, extension subs, lock rings; coarse-thread version for easier assembly.':'■ Accessoires : guides oversize, wall hook et mill guides, extension subs, bagues de blocage ; version à filetage grossier pour un assemblage plus facile.',
'OPERATION':'MISE EN ŒUVRE',
'■ Engage: rotate slowly right while lowering over the fish, let the twist slack out, then pull.':'■ Engagement : tourner lentement à droite en descendant sur le poisson, laisser le couple se détendre, puis tirer.',
'■ If the fish stays: start the pumps and keep an upward strain.':'■ Si le poisson reste en place : lancer les pompes et maintenir une tension vers le haut.',
'■ Release: bump down, then rotate right while slowly raising.':'■ Dégagement : frapper vers le bas (bump down), puis tourner à droite en remontant lentement.',
'■ Precautions: stop the pumps before lowering over the fish; bump full string weight before releasing; no left-hand rotation without upward strain.':'■ Précautions : arrêter les pompes avant de descendre sur le poisson ; appliquer tout le poids du train de tiges avant de dégager ; pas de rotation à gauche sans tension vers le haut.',
'HOW TO ORDER':'COMMENT COMMANDER',
'Please specify: 1. tool name and assembly number  2. size and type of fish  3. top connection  4. O.D. if other than standard. Spares (spiral): 3 packers, 2 grapples per size, 1 control. Spares (basket): 2 grapples, mill control packers per size.':
"Préciser : 1. nom de l'outil et numéro d'ensemble  2. dimension et type de poisson  3. connexion supérieure  4. Ø ext. si différent du standard. Pièces de rechange (spiral) : 3 garnitures, 2 grapples par dimension, 1 de contrôle. Pièces de rechange (panier) : 2 grapples, garnitures de contrôle (mill control packers) par dimension.",
}
def tr(t):
    if t in T: return T[t]
    if ',' in t and t.replace(',','').isdigit(): return t.replace(',',' ')   # 332,100 -> 332 100
    return t
n=0
def fix(par):
    global n
    rs=par.runs
    if not rs: return
    full=''.join(r.text for r in rs); new=tr(full)
    if new!=full: rs[0].text=new; [setattr(r,'text','') for r in rs[1:]]; n+=1
P=Presentation(SRC)
for s in P.slides:
    for sh in s.shapes:
        if sh.has_text_frame:
            for par in sh.text_frame.paragraphs: fix(par)
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    for par in c.text_frame.paragraphs: fix(par)
P.save(OUT); print('remplacements',n)
