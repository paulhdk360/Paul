# Construire le site Enedril dans Framer (à partir de zéro)

Framer n'importe pas un fichier HTML. Il y a donc deux voies, à combiner :
1. **Coller le prompt ci-dessous** dans l'assistant de Framer (Wireframer / « Generate with AI ») pour obtenir les pages et les sections.
2. **Compléter à la main** avec : les textes (`CONTENU_FR_EN.md`), les deux composants de code (`site_animations/`), le SEO (`seo/SEO_Enedril_FR_EN.md`).

Ce que la maquette contient : **une seule page** (`enedril-maquette.html`, longue, avec toutes les sections). Les autres pages (forage dirigé, fishing, catalogue, 6 catégories) n'existent pas encore : leur structure et leurs textes SEO sont prêts, leur mise en page est à faire dans Framer (voir étape 4).

---

## PROMPT À COLLER DANS L'ASSISTANT FRAMER

> Crée le site vitrine bilingue (français par défaut, anglais) d'Enedril, entreprise française indépendante de forage dirigé, MWD et fishing basée à Lons près de Pau (64), fondée en 2013. Clients : géothermie, pétrole et gaz, stockage souterrain, forages d'eau. Ton : technique, sobre, rassurant, orienté devis et urgence. Le concept : « le site se lit comme un puits dirigé » : en descendant la page, la profondeur augmente.
>
> **Style** : thème sombre profond sur les sections hero, forage, entreprise et contact, fond clair (#F3F6F9) ailleurs. Couleurs : bleu profond #08203F (fond sombre), bleu #0A4FA0, bleu ciel #0083CB, cyan #00AEEF (accents, étiquettes techniques), rouge #E2231A (très rare, alertes/urgence), texte #0B1B2E, texte secondaire #51647A, filets #D5DEE8. Typographies : Barlow Condensed (titres, 600), Barlow (texte, 400), JetBrains Mono (étiquettes, chiffres, légendes, majuscules espacées). Coins arrondis modérés (12 px), boutons primaires cyan/bleu pleins, boutons secondaires contour blanc sur fond sombre. Mode sombre automatique en option.
>
> **Navigation fixe** : logo Enedril à gauche ; menus « Qui sommes-nous » (Notre histoire, Notre atelier, RSE & QHSE), « Nos solutions » (Forage dirigé & MWD, Fishing & Workover, Catalogue d'outils), « Actualités », « Contact » ; à droite, sélecteur de langue FR/EN, bouton « Demander un devis » toujours visible. Au-dessus : barre fine « Lons (64) · Nouvelle-Aquitaine · ISO 9001 » et « Urgence fishing 24/48h · +33 (0)5 59 04 50 45 » (cliquable). Menu burger sur mobile avec le bouton devis et le téléphone d'urgence.
>
> **Page d'accueil**, sections dans cet ordre : 
> 1. Hero : H1 « Forage dirigé & fishing, 3 000 mètres et plus », texte d'intro, deux boutons (Demander un devis / Voir le catalogue d'outils), 4 chiffres animés (98 500 m forés, 75 puits jusqu'à 3 000 m TVD, 142 interventions fishing/workover/P&A, 2 500 outils en stock). À droite, un emplacement plein pour un composant de code (animation 3D « HeroMotor »).
> 2. Qui sommes-nous : histoire en frise (2013 création, 2021 deux ateliers, aujourd'hui), photos.
> 3. Atelier intégré.
> 4. RSE & QHSE avec certifications.
> 5. Nos solutions : quatre métiers, un seul interlocuteur (cartes).
> 6. Bandeau urgence fishing : téléphone en grand.
> 7. Animation BHA (composant de code « ScrollTool », section sombre, haute de ~430 vh, sticky), qui mène au catalogue.
> 8. Catalogue d'outils : 6 catégories en onglets (Repêchage, Coupe, Fraisage & surforage, Nettoyage, Alésage, Battage & impact), chacune avec son tableau d'outils et sa gamme.
> 9. Forage dirigé & MWD : Boost Mud Pulse MWD (185 °C en standard, 200 °C en option), tableau des capteurs.
> 10. Entreprise : valeurs et chiffres (section sombre).
> 11. Actualités : les 3 derniers posts LinkedIn.
> 12. Localisation : carte d'Europe avec zones d'intervention.
> 13. Contact : formulaire (nom, société, e-mail, téléphone, message), coordonnées : 3 avenue des Lacs, 64140 Lons, info@enedril.fr.
> Pied de page : liens, mentions légales, CGV, LinkedIn.
>
> Prévois les pages : Accueil, Forage dirigé & MWD et Outils (défilement 3D). Le catalogue d'outils reste une SECTION de l'accueil (ancre #catalogue) : ne crée pas de page catalogue ni de pages par catégorie ; tous les liens « Fishing », « Fishing & Workover » et « Catalogue » mènent à cette section. Tout le site doit être localisé en français et en anglais (URL `/fr/…` et `/en/…`). Responsive (desktop, tablette, mobile). Accessibilité : contrastes AA, focus visible, texte alternatif sur les images, animations désactivées si l'utilisateur demande moins de mouvement.

---

## ÉTAPES DANS FRAMER, DANS L'ORDRE

### 1. Réglages du site
- Nouveau projet vide. **Localization** : activer *Français* (par défaut) et *English*. Slugs par langue (voir SEO).
- **Styles** : créer les styles de couleur et de texte avec les valeurs du prompt (couleurs, Barlow Condensed / Barlow / JetBrains Mono via Google Fonts).
- **Breakpoints** : Desktop 1200, Tablette 810, Mobile 390.

### 2. Composants à créer d'abord
- `HeroMotor` : Assets > Code > New component, coller `site_animations/HeroMotor.tsx`. Hauteur du conteneur hero : ~620 px desktop. Propriété *Langue* : lier à la locale Framer.
- `ScrollTool` : coller `site_animations/ScrollTool.tsx`. À poser en pleine largeur, hauteur de composant 450 vh. Propriété *Langue* : même liaison.
- Les deux composants chargent Three.js depuis `esm.sh` (connexion internet nécessaire). Non testés dans Framer : vérifier l'aperçu avant publication.
- Les ancres du catalogue : le bouton « Voir le catalogue » de ScrollTool pointe vers `#catalogue` (donner cet identifiant à la section).

### 3. Page d'accueil
- Construire les 13 sections dans l'ordre ci-dessus.
- Textes : copier depuis `CONTENU_FR_EN.md` (colonne FR sur la locale française, colonne EN sur l'anglaise).
- Chiffres animés : composant *Counter* de Framer (ou un petit composant de code).
- Catalogue : créer une **collection CMS** « Catégories » (6 entrées) et une collection « Outils » (nom FR, nom EN, gamme, catégorie, fiche PDF). Les onglets filtrent par catégorie. Les données de départ sont dans la maquette (variable `CAT` du fichier HTML) et dans `SEO_Enedril_FR_EN.md`.
- Actualités : *LinkedIn* n'a pas de flux natif dans Framer ; soit un embed, soit une collection CMS mise à jour à la main (3 posts).
- Formulaire : *Form* de Framer, envoi vers `info@enedril.fr`.

### 4. Pages à créer (aucune n'existe encore)
| Page | Contenu à reprendre |
|---|---|
| Forage dirigé & MWD | section « forage » de la maquette + `HeroMotor` en tête |
| Fishing & Workover | section « services » + « catalogue » condensés |
| Catalogue d'outils | liste des 6 catégories + recherche |
| 6 pages catégories | template CMS : H1, intro, tableau des outils, fiches techniques PDF (dossier `fiches_outils/`) |
| Mentions légales / CGV | CGV : `public/cgv-enedril.pdf` |

### 5. SEO et publication
- Pour chaque page : titre, description, image de partage (1200×630), slug : copier depuis `seo/SEO_Enedril_FR_EN.md`.
- Coller `seo/jsonld_organization.json` dans *Custom Code > Head* (accueil uniquement).
- Retirer `noindex` à la mise en ligne. Déclarer le site dans Google Search Console et déposer le sitemap.

### 6. Fichiers à importer dans Framer (dans le dépôt)
- Logos : `public/logo-enedril-white.png` (fond sombre) ; version couleur : à exporter depuis la maquette (image intégrée).
- Cartes : `carte_europe/carte_europe_site.svg`.
- Photos : `equipe-enedril-*.jpg`, `plaquettes_photo_a_propos/`, rendus d'outils.
- Fiches techniques : `fiches_outils/*.pdf`.

### À vérifier avant publication
- Le **domaine** (`enedril.com` ou `enedril.fr`), l'adresse e-mail de contact, le MWD « 200 °C en option » et le texte des 4 métiers.
- Les chiffres du hero (98 500 m, 75 puits, 142 interventions, 2 500 outils) : à valider.
- L'ordre des étapes de la BHA (crossover, drill collar, stabilisateur, section mill, taper mill) : exemple.

---
## Page supplémentaire : « Outils » (défilement des visuels)
Une 2ᵉ page existe maintenant : `enedril-page-outils.html` (générée par `site_animations/page_outils.py`, moteur `core_gallery.js`).
Principe (inspiré des sites immersifs vus en vidéo) : une introduction plein écran, puis une scène épinglée de 6 étapes pilotée par le scroll
(Repêchage, Coupe, Fraisage & surforage, Nettoyage, Alésage, Battage & impact). À chaque étape : un outil 3D qui glisse et pivote, un mot géant en
contour derrière l'outil, le texte et les gammes à gauche, une barre de progression cliquable en bas, un bouton vers le catalogue. FR / EN inclus.
Dans Framer : créer la page « Outils » (/outils, /en/tools) et y coller le code de la page (composant de code), ou recréer les 6 étapes avec les textes du tableau SC du fichier.
Le menu « Nos solutions » de l'accueil et l'animation BHA pointent déjà vers cette page.

### Composant Framer prêt pour la page « Outils »
`site_animations/OutilsGallery.tsx` : Framer > Assets > Code > New component > coller le fichier, puis le placer en pleine largeur sur la page « Outils » (propriétés : langue, hauteur, lien catalogue, couleur d'accent). Il contient la scène 3D, le mot géant, la roue à 6 parts et la barre de progression. Les visuels réels des outils pourront remplacer les modèles 3D plus tard.


### Règle de navigation (à respecter)
Il n'y a pas de page « Catalogue » séparée : le catalogue est la section `#catalogue` de l'accueil. Tout clic sur « Fishing », « Fishing & Workover », « Catalogue d'outils » ou « Voir dans le catalogue » doit ouvrir l'accueil à cette section (lien `/#catalogue`, et `/en/#catalogue` en anglais).
