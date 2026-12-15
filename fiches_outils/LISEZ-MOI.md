# Fiches outils Enedril

Catalogue de 42 pages (Fiches_outils_Enedril_catalogue.pdf / .pptx) : page 1 présentation, page 2 sommaire cliquable par famille, puis 40 fiches d'une page rangées par famille (nettoyage, coupe, fraisage, élargissement, battage, repêchage, forage).

Les 38 outils de la liste sont couverts : Scraper, LIB (Impression Block), Circulating Sub, RCJB, Junk Basket, HEC, Pipe Cutter, Section Mill, RTU, DTU, Hole Opener, SPX, Intensifier, Jar Z, Bumper Sub, Drilling Jar, Safety Joint, Economill, Junk Mill, Super Junk Mill, Viper Pilot Mill, Pilot Mill, String Mill, Taper Mill, Washover Shoe, Fishing Magnet, Die Collar, Hook, Overshot, Taper Tap, Spear, T catch (T-Tang), T-Dog (2 tailles), Stab (Stabilizer), PDM with sleeve, MWD (Boost), Whipstock, Venturi Basket. Fiche en plus : String Magnet.

## Visuel de l'outil au-dessus de la bande bleue
Chaque fiche affiche un visuel de l'outil juste au-dessus de la bande bleue du titre (28 visuels ajoutés ; les 4 fiches qui en avaient déjà un et les 9 pages fournies en PDF fini sont inchangées).
- 14 fiches reprennent l'image d'outil déjà présente dans la fiche (remise à l'horizontale).
- 14 outils sans image ont un visuel **illustratif** dessiné par `generer_visuels_entete.py` (style bleu acier) : Circulating Sub, Venturi Basket, Section Mill, Economill, Junk Mill, Pilot Mill, Taper Mill, DTU, Intensifier, Jar Z, Bumper Sub, Drilling Jar, PDM, Whipstock. À remplacer par les vrais visuels dès qu'ils sont disponibles.
- `appliquer_visuels_entete.py` pose les visuels sur le PPTX (images déplaçables) et sur le PDF (superposition, mise en page d'origine inchangée).

## Formats
- Fiches créées par Claude (modifiables en PPTX) : 27 + String Magnet.
- Pages fournies par Enedril sous forme de PDF finis (Safety Joint, Stabilizer, Die Collar, Hook, Taper Tap, T-Tang, T-Dog x2) : insérées telles quelles ; dans le PPTX du catalogue ce sont des images non modifiables.

## Points à vérifier
- Les pages T-Dog citent encore une marque tierce (« Bull Dog's »).
- Certaines tables des fiches créées viennent de textes extraits de PDF scannés : contrôler Economill, Pilot Mill, Whipstock, Jar Z (courses), Intensifier, RTU et Hole Opener avant diffusion.
