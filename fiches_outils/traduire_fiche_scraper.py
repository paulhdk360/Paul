# Traduit la fiche Scraper (EN) en français : python3 -I traduire_fiche_scraper.py Fiche_technique_Scraper.pptx Fiche_technique_Scraper_FR.pptx
import sys
from pptx import Presentation
SRC, OUT = sys.argv[1:3]
T = {
'CLEANING': 'NETTOYAGE',
'FULL-CIRCLE CASING SCRAPER': 'SCRAPER DE CASING À CIRCONFÉRENCE COMPLÈTE',
'GENERAL DESCRIPTION': 'DESCRIPTION GÉNÉRALE',
'CASING SCRAPER THAT REMOVES MUD, CEMENT, BULLETS, RUST, SCALE, PARAFFIN AND PERFORATION BURRS FROM THE INSIDE WALL OF CASING. THE BLADES ARE SPACED TO CONTACT 600 DEGREES OF THE CASING SURFACE AT ONCE, SO EVERY PART OF THE WALL IS SCRAPED WHETHER THE TOOL IS ROTATED OR SPUDDED. SHORT AND COMPACT, WITH A LONG TAPER ON THE BLADES, IT PASSES THROUGH CASING JOINTS WITHOUT HANGING. IT WORKS IN VERTICAL OR ROTARY OPERATIONS AND CAN BE RUN ON DRILL PIPE, PIN UP OR PIN DOWN.':
'SCRAPER DE CASING QUI ÉLIMINE BOUE, CIMENT, BALLES, ROUILLE, TARTRE, PARAFFINE ET BAVURES DE PERFORATION SUR LA PAROI INTÉRIEURE DU CASING. LES LAMES SONT ESPACÉES POUR ÊTRE EN CONTACT AVEC 600 DEGRÉS DE LA SURFACE DU CASING À LA FOIS : TOUTE LA PAROI EST RACLÉE, QUE L\'OUTIL SOIT EN ROTATION OU EN VA-ET-VIENT. COURT ET COMPACT, AVEC UN LONG CONE SUR LES LAMES, IL PASSE LES JOINTS DE CASING SANS S\'ACCROCHER. IL TRAVAILLE EN OPÉRATIONS VERTICALES OU ROTARY ET PEUT ÊTRE DESCENDU SUR TIGES, PIN VERS LE HAUT OU VERS LE BAS.',
'TECHNICAL CHARACTERISTICS': 'CARACTÉRISTIQUES TECHNIQUES',
'Scraper for casing OD': 'Scraper pour casing Ø ext.', 'Casing weight (lb/ft)': 'Poids casing (lb/ft)',
'Casing ID min.': 'ID casing min.', 'Casing ID max.': 'ID casing max.', 'Top connection API Reg.': 'Connexion sup. API Reg.',
'Fishing neck Ø': 'Ø fishing neck', 'Tool ID': 'ID outil', 'Tool OD': 'Ø ext. outil',
'5-1/2, dressed for 6-5/8': '5-1/2, équipé pour 6-5/8', '7, dressed for 7-5/8': '7, équipé pour 7-5/8',
'Dimensions in inches. One blade size covers a full range of casing weights for each casing OD. Casing ID range = recommended minimum and maximum.':
'Dimensions en pouces. Une taille de lames couvre toute la plage de poids de casing pour chaque Ø ext. de casing. Plage d\'ID casing = minimum et maximum recommandés.',
'DESIGN FEATURES': 'CARACTÉRISTIQUES', 'APPLICATIONS': 'APPLICATIONS', 'OPERATION AND MAINTENANCE': 'MISE EN ŒUVRE ET ENTRETIEN', 'HOW TO ORDER': 'COMMENT COMMANDER',
'Full-circle scraping: ': 'Raclage sur toute la circonférence : ', 'two rows of blades overlap, covering 600 degrees of casing wall.': 'deux rangées de lames se chevauchent et couvrent 600 degrés de la paroi du casing.',
'Spring-loaded blades: ': 'Lames à ressort : ', 'move in or out with gradual ID changes and stay on the clean wall without cutting the metal.': 'elles rentrent ou sortent selon les variations progressives d\'ID et restent sur la paroi propre sans entamer le métal.',
'Abrupt obstructions: ': 'Obstructions brusques : ', 'a burr or cement fragment is held by the close-fitting blade slot, the mandrel and the split retainer ring.': 'une bavure ou un fragment de ciment est retenu par la rainure ajustée de la lame, le mandrin et la bague de retenue fendue.',
'Wear-resistant blades: ': 'Lames résistantes à l\'usure : ', 'precision-cast tool steel, tough, slightly work-hardening in service.': 'acier à outils moulé de précision, tenace, légèrement écrouissable en service.',
'Secure construction: ': 'Construction sûre : ', 'springs fully enclosed, blades fit closely over the spring housing, so loss downhole is virtually impossible.': 'ressorts entièrement enfermés, lames ajustées sur le logement des ressorts : une perte au fond du puits est pratiquement impossible.',
'One-piece mandrel: ': 'Mandrin monobloc : ', 'heat-treated alloy steel, pin by box, with a fishing neck at both ends.': 'acier allié traité thermiquement, pin x box, avec une fishing neck à chaque extrémité.',
'Clean out cement, hardened mud and paraffin.': 'Nettoyer le ciment, la boue durcie et la paraffine.',
'Remove perforation burrs and embedded bullets.': 'Éliminer les bavures de perforation et les balles incrustées.',
'Dress burrs, nicks and tight spots left by bits, fishing tools or dents.': 'Dresser les bavures, entailles et points durs laissés par les outils de forage, de fishing ou par des bosses.',
'Prepare a clean casing ID before running packers, patches, spears, swabs and wireline tools.': 'Préparer un ID de casing propre avant de descendre packers, patchs, spears, swabs et outils de wireline.',
'Run: ': 'Descente : ', 'usually pin up, with a bit installed below; scrape by rotating or spudding.': 'en général pin vers le haut, avec un trépan monté en dessous ; racler en rotation ou en va-et-vient.',
'After each run: ': 'Après chaque descente : ', 'disassemble, clean, inspect and replace worn parts; blades and springs are removed after taking out the four retainer-ring screws.': 'démonter, nettoyer, inspecter et remplacer les pièces usées ; les lames et ressorts se retirent après dépose des quatre vis de la bague de retenue.',
'Re-dressing: ': 'Remise en état : ', 'a blade installation tool (required accessory) compresses the blades during assembly.': 'un outil de pose des lames (accessoire obligatoire) comprime les lames pendant le montage.',
'Please specify: 1. tool or part name  2. size and weight of casing  3. tool joint connection  4. recommended spares: one set of blades and one set of springs.':
'Préciser : 1. nom de l\'outil ou de la pièce  2. dimension et poids du casing  3. connexion tool joint  4. pièces de rechange recommandées : un jeu de lames et un jeu de ressorts.',
}
n = 0
def fix(par):
    global n
    for r in par.runs:
        if r.text in T: r.text = T[r.text]; n += 1
    full = ''.join(r.text for r in par.runs)       # paragraphe d'un seul bloc (cas des textes en majuscules)
    if len(par.runs) == 1 and full in T: par.runs[0].text = T[full]; n += 1
P = Presentation(SRC)
for s in P.slides:
    for sh in s.shapes:
        if sh.has_text_frame:
            for par in sh.text_frame.paragraphs: fix(par)
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    for par in c.text_frame.paragraphs: fix(par)
P.save(OUT); print('remplacements', n)
