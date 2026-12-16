# Devis et Tool List 2027

Deux classeurs Excel, dans deux fichiers séparés :

- `Devis_Enedril_2027_FR.xlsx` et `Devis_Enedril_2027_EN.xlsx` : onglets 1 Affaire, 2 Matériel, 3 Options, 4 Devis (avec les prix). Le devis imprimé est entièrement en français ou en anglais (titres, libellés, unités, conditions) ; la saisie reste en français.
- `Tool_List_Enedril_2027.xlsx` : onglets 1 Matériel (à coller), 2 Tool List et colisage (sans aucun prix, pour l'atelier).
- Les fichiers `_exemple` sont remplis avec un exemple (tarifs fictifs).
- `generer_devis_2027.py` recrée les quatre fichiers : `python3 generer_devis_2027.py <dossier> [exemple]`.

## Articles en vente dans le devis de location (option)
Onglet **3b Vente** (entre 3 Options et 4 Devis) : pour ajouter à l'offre de location des articles vendus (pièces, consommables, outils). Mettre « Oui » en D5 : un bloc **ARTICLES EN VENTE** (en-tête Qté / Remise / Prix unitaire / Total, une ligne par article, total € HT) s'affiche sur le devis juste après le matériel, au-dessus du serrage. « Non » = aucun bloc.
- 20 lignes : bannière (facultative), référence (facultative), description, quantité, prix unitaire HT, remise % (facultative). Total calculé automatiquement.
- **Bannières** : « Oui » dans la colonne Bannière, titre dans Description (ex. « Pièces de rechange », « Consommables ») : bandeau marine sur le devis, comme pour le matériel.
- Le total des ventes n'entre pas dans le forfait ni dans la tool list (qui ne contient que le matériel en location).
- Après modification, Ctrl + Alt + L sur l'onglet 4 Devis pour actualiser les lignes.
- Les conditions du devis restent celles de la location ; pour une vente complète, utiliser le devis de vente.

## Du devis à la tool list
Dans le devis, onglet 2, copier B6:D29 (Bannière, Description, Qté) et coller en B6 de l'onglet « 1 Matériel » du classeur Tool List.
Une quantité de 2 donne 2 lignes ; une bannière (ex. « BHA #1 ») donne une ligne de titre. Les références se saisissent dans la tool list.

## Bannières
Dans l'onglet 2 du devis : « Oui » dans la colonne Bannière, titre dans Description. La bannière s'affiche en bandeau sur le devis et sur la tool list.

## Forfait
Bloc détaché et en grand sous la liste du matériel (onglet 3, section Forfait). Mode « calculé » : 3 jours de stand-by + 2 jours d'opérations + toutes les utilisations de charge, sur les lignes « Inclus au forfait ».

## Forfait : prix affichés ou masqués
Onglet 2, colonne « Inclus au forfait ? » : Oui = stand-by + opérations + UC ; Sans UC = stand-by + opérations sans l'UC (ex. grapple sans redressage) ; Stand-by seul = stand-by uniquement (ex. grapple de secours).

Onglet 3, section Forfait : « Afficher les prix des lignes du forfait sur le devis ». Non : les lignes couvertes s'affichent « incl. » ; Oui : elles gardent leurs tarifs ; LIH seulement : « incl. » partout sauf la colonne LIH / DBR, qui garde sa valeur. Le prix final du forfait apparaît dans le bandeau dans les deux cas.

## Impression
Le devis est en A4 portrait, sur 2 pages (matériel, puis serrage, transport, opérateurs, forfait, conditions et signature). La tool list reste en paysage.

Opérateurs : jusqu'à 4 lignes de tarif journalier (onglet 3, lignes 6 à 9, les unes sous les autres), par exemple Directional Driller, MWD, Fishing Operator et Whipstock Operator, plus la ligne Mob / Demob (Qté = nombre de personnes). L'intitulé affiché est libre. Ils sont tous inclus dans le forfait si la case « Inclure l'opérateur dans le forfait » est sur Oui.

## Forfait, serrage et transport
Dans le forfait, le serrage, le transport et l'opérateur sont inclus par défaut (onglet 3, trois cases « Inclure … dans le forfait ») : leur prix s'ajoute au montant calculé et leurs lignes s'affichent « incl. » (ou avec leurs prix si l'affichage des prix du forfait est sur Oui). Mettre « Non » pour facturer l'opérateur à part.
Le devis n'écrit pas le détail du calcul : il montre le bandeau Forfait et son montant, avec le périmètre en dessous s'il est renseigné.

## Mise en page du devis
Les lignes du devis se compactent toutes seules : matériel, puis serrage, transport, opérateurs et forfait se suivent sans ligne vide. Les conditions et la signature sont sur la page 2.

## Mise à jour des lignes du devis
Les lignes vides du devis sont masquées par un filtre. Après avoir modifié le matériel ou les options, appuyer sur **Ctrl + Alt + L** (Données > Réappliquer) dans l'onglet 4 pour recompacter. Un message rouge en haut du devis le rappelle quand c'est nécessaire.

## Français ou anglais
Deux fichiers : `_FR` et `_EN`. Pour basculer un fichier de langue, mettre 1 (français) ou 2 (anglais) dans la cellule H1 de l'onglet « Listes ».

## Tool list : mise à jour des lignes
Comme pour le devis, les lignes vides de la tool list sont masquées par un filtre : après avoir collé le matériel, appuyer sur **Ctrl + Alt + L** (Données > Réappliquer) pour afficher toutes les lignes. Un message rouge le rappelle quand c'est nécessaire.
La tool list contient : préparée par et validée par en haut, les items avec leurs relevés (la référence et le numéro de série s'écrivent à la main, en gros), le nombre de serrages effectués, puis le colisage de l'ensemble des items (type, dimensions, poids, volume).

## Options Inspection et Restocking (colonnes facultatives)
Onglet 3, section « Options » : deux cases Oui/Non, « Non » par défaut. Sur Oui, la colonne correspondante (Inspection par pièce / Restocking charge) apparaît sur le devis. Sur Non, elle n'existe pas dans le calcul ni à l'impression. Sur le devis, les colonnes I:J sont groupées : clique sur [+] au-dessus pour les afficher dans Excel.

## Montant du forfait retenu
Onglet 3, cellule « Montant du forfait retenu » : saisir un montant pour remplacer le calcul sans toucher aux lignes (le variance % par rapport au calcul est affiché). Vide = montant calculé.

## Incoterm aller / retour
Onglet 1 : choisis l'incoterm dans la liste (EXW, FCA, DAP, DDP, FOB, CPT, CIP, CIF), puis écris le lieu / puits / projet dans la case « Lieu / puits / projet » correspondante (aller, puis retour si différent). Le devis affiche par ex. « Aller : DAP Puits Lacq-12 · Retour : EXW Lons ». Retour vide = un seul incoterm.

## Conditions particulières
Les 7 articles complets (période de location, usure et dommages, transport et retour, douane et frais annexes +15 %, retards, emballage, CGV) sont imprimés sur le devis FR et EN.

## Date et titre
Le sous-titre « N° offre · date » gère une date saisie en texte ou en date, et l'absence de n° ou de date.

## Devis de VENTE (`generer_devis_vente_2027.py`)
Même fonctionnement que le devis de location : onglets 1 Affaire, 2 Articles, 3 Options, 4 Devis (FR / EN, un exemple chacun).
- **2 Articles** : bannières de groupe, référence, quantité, prix unitaire HT, remise de ligne, délai et remarque (facultatifs).
- **3 Options** : emballage, certificats, test avant expédition, 2 options libres, transport (coût réel +15 % ou forfait) ; remise globale et TVA ; **prix global** (un seul prix, lignes en « incl. » ou avec leurs prix) ; colonnes facultatives Remise / Délai / Remarque.
- **4 Devis** : récapitulatif HT / remise / TVA / TTC, conditions de vente (à relire par le juridique), bon pour accord.
Après modification, appuyer sur Ctrl + Alt + L sur l'onglet 4 pour actualiser les lignes.

## Facturation des week-ends et jours fériés (option)
Ce n'est plus un champ de l'onglet 1 : c'est une option de l'onglet **3 Options** (ligne 14). « Oui » ajoute sur le devis la ligne « Week-ends et jours fériés facturés en sus » (EN : « Weekends and public holidays invoiced in addition »), juste avant le forfait ; l'intitulé facultatif (colonne D) la complète. « Non » = aucune ligne.
