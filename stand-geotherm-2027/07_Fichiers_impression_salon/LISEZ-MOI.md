# Fichiers d'impression · Stand 274 · formats Messe Offenburg (fiches techniques de décembre 2026)

Tout est en **CMYK**, vectoriel (aucune image à 150 dpi à contrôler), polices incorporées, sans traits de coupe, quelques centaines de Ko par fichier. Les noms de fichiers sont en anglais pour l'organisateur. Régénérer avec `python3 -I generer_fichiers_salon.py`. À envoyer **avant fin décembre 2026** (la commande du livret reste à envoyer avant le 11 décembre).

| Dossier | Fichiers | Format du fichier | Fini / zone utile |
|---|---|---|---|
| `Walls/` | `Back_wall_panel_1..4` (mur du fond, de 1 à 4 depuis le sud) et `Placard_face_panel_1..2` (face du placard) | 985 × 2420 mm | zone visible 950 × 2390 mm (marges 17,5 mm gauche/droite, 15 mm haut/bas) ; 1 fichier par mur ; cadre métal de 45 mm entre 2 murs |
| `Counter_banners/` | `Counter_banner_1_logo`, `Counter_banner_2_QR` | 1000 × 850 mm | 950 × 800 mm fini + 25 mm de fond perdu ; texte à 10 mm du bord fini |
| `Front_panels/` | `Front_panel_west_1_left_logo`, `_2_centre_logo_and_services`, `_3_right_logo` | 2006 × 299 mm | 2000 × 293 mm fini + 3 mm de fond perdu ; texte à 10 mm du bord fini |
| `OPTION_Side_panels/` | `OPTION_Side_panel_north_2m_logo`, `OPTION_Side_panel_south_2m_logo` | 2006 × 299 mm | idem : **à n'envoyer que si les panneaux de 2 m des côtés nord et sud sont acceptés** |

## Choix de conception
- **Murs** : les 4 panneaux visibles du mur du fond portent le logo blanc sur fond bleu nuit, en continu. Comme un cadre métal de 45 mm sépare deux murs, le logo est dessiné avec un pas de 995 mm (950 + 45) : la partie sous le cadre est volontairement perdue. Le logo est calé juste après le 1er cadre pour que le symbole ne soit pas coupé ; les lettres, elles, sont coupées par les cadres.
- **Face du placard** : le visuel « Our services » (2 000 × 2 500 mm) est réduit à 95,6 % pour tenir dans 2 zones visibles de 950 mm + 45 mm de cadre, sur 2 390 mm de haut. Logo, titre et cartes sont placés pour que le cadre ne coupe aucun mot (il passe entre le I et le C de « SERVICES »).
- **Fascia ouest (6 m)** : panneau central logo + « Directional Drilling · Fishing · MWD · P&A », panneaux de gauche et de droite logo seul (comme la commande : 107091 + 2 × 107090).
- **Panneaux des côtés (option)** : logo seul, même format. L'organisateur en prévoit un de 2 m par côté ouvert si on ne dit pas non.
- Couleurs CMYK : valeurs d'imprimerie approchant les bleus de la marque ; l'organisateur ne garantit pas les teintes spéciales.

## À confirmer avec l'organisateur
- Bannières de comptoir et fascia : nous avons lu « format de données avec fond perdu » = 1000 × 850 et 2006 × 299 mm (fini 950 × 800 et 2000 × 293). Si le fichier attendu est le format fini, il suffit de réduire.
- Murs : on a pris le pas de 995 mm entre deux zones visibles (950 + 45).
- Les anciens fichiers de `01_Impression_stand` (murs 1000 × 2500, bannières 950 × 800, enseignes 2000 × 299, RVB) sont remplacés par ceux-ci pour l'organisateur. Les roll-ups, imprimés par Enedril, restent ceux de `01_Impression_stand/Roll_ups`.
