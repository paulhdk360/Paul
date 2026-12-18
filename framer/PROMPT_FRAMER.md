# Construire le site Enedril dans Framer (à partir de zéro)

Framer n'importe pas un fichier HTML. Il y a donc deux voies, à combiner :
1. **Coller le prompt ci-dessous** dans l'assistant de Framer (Wireframer / « Generate with AI ») pour obtenir les pages et les sections.
2. **Compléter à la main** avec : les textes (`CONTENU_FR_EN.md`), les deux composants de code (`site_animations/`), le SEO (`seo/SEO_Enedril_FR_EN.md`).

Ce que la maquette contient : **une seule page** (`enedril-maquette.html`, longue, avec toutes les sections). Les autres pages (forage dirigé, fishing, catalogue, 6 catégories) n'existent pas encore : leur structure et leurs textes SEO sont prêts, leur mise en page est à faire dans Framer (voir étape 4).

---

## PROMPT À COLLER DANS L'ASSISTANT FRAMER

> Crée le site vitrine bilingue (anglais par défaut, avec possibilité de passer en français) d'Enedril, entreprise française indépendante de forage dirigé, MWD et fishing basée à Lons près de Pau (64), fondée en 2013. Clients : géothermie, pétrole et gaz, stockage souterrain, forages d'eau. Ton : technique, sobre, rassurant, orienté devis et urgence. Le concept : « le site se lit comme un puits dirigé » : en descendant la page, la profondeur augmente.
>
> **Style** : thème sombre profond sur les sections hero, forage, entreprise et contact, fond clair (#F3F6F9) ailleurs. Couleurs : bleu profond #08203F (fond sombre), bleu #0A4FA0, bleu ciel #0083CB, cyan #00AEEF (accents, étiquettes techniques), rouge #E2231A (très rare, alertes/urgence), texte #0B1B2E, texte secondaire #51647A, filets #D5DEE8. Typographies : Barlow Condensed (titres, 600), Barlow (texte, 400), JetBrains Mono (étiquettes, chiffres, légendes, majuscules espacées). Coins arrondis modérés (12 px), boutons primaires cyan/bleu pleins, boutons secondaires contour blanc sur fond sombre. Un sélecteur de thème (icône soleil/lune) dans la navigation permet de basculer entre mode clair et mode sombre ; le choix suit par défaut la préférence du système et est mémorisé.
>
> **Navigation fixe** : logo Enedril à gauche ; menus « Qui sommes-nous » (Notre histoire, Notre atelier, RSE & QHSE), « Nos solutions » (Forage dirigé & MWD, Fishing & Workover, Catalogue d'outils), « Actualités », « Contact » ; à droite, sélecteur de langue EN/FR (anglais par défaut), sélecteur de thème clair/sombre, bouton « Demander un devis » toujours visible. Au-dessus : barre fine « Lons (64) · Nouvelle-Aquitaine · ISO 9001 » et « Urgence fishing 24/48h · +33 (0)5 59 04 50 45 » (cliquable). Menu burger sur mobile avec le bouton devis et le téléphone d'urgence.
>
> **MENU AND DEPTH SCALE (important)**: (a) A clear, always-visible main menu: on desktop a horizontal bar with the labels, the active section underlined in cyan and smooth scrolling to each section anchor; on mobile a full-screen burger menu with large links, the quote button and the emergency phone. Add a small secondary "section menu" on the left or in the bar listing the home sections (About us, Solutions, Catalogue, Directional drilling & MWD, News, Contact) with the current one highlighted. (b) A refined vertical DEPTH SCALE fixed on the right edge, like a well-log depth track: a thin 1 px line (#D5DEE8 on light, rgba(255,255,255,.25) on dark) with a major tick every 500 m labelled in JetBrains Mono 11 px ("0 m", "500", "1,000" ... "3,000 m"), minor ticks every 100 m, a cyan (#00AEEF) progress fill and a small cyan marker with the current depth value ("1,240 m") that follows the scroll from 0 m (top) to 3,000 m (footer). Clicking a tick scrolls to the matching section; sections are mapped to depths (hero 0 m, about 400 m, solutions 900 m, catalogue 1,500 m, drilling & MWD 2,200 m, news 2,600 m, contact 3,000 m). Hidden on mobile (replace with a thin progress bar under the header), and a static version when the user prefers reduced motion.
> **NO team photo**: do not use any team/group photo or the pink "Octobre rose" photo anywhere on the site.

> **TOOL CATALOGUE TABLE (section 8, mandatory)**: for each of the 6 category tabs, show the tools as a clean responsive TABLE (not cards): columns "Tool" (English name, French name in small grey text under it on the FR locale), "Size / series range", and a "Datasheet" link (PDF) when available; header row in #08203F with white text, zebra rows (#F3F6F9), mono font for the ranges, sticky header on scroll, horizontally scrollable on mobile, plus a search field above the tabs that filters all rows. Use EXACTLY the 30 rows of the uploaded file "Catalogue_outils.csv" (import it as a CMS collection "Tools": Category, Catégorie, Tool, Outil, Range). A short intro line per category: Retrieval "Recover stuck pipe, packers and tools", Cutting "Cut casing and tubing downhole", Milling & washover "Destroy, machine and clear", Cleaning "Prepare and clean the well", Hole enlargement "Enlarge and re-gauge the hole", Jarring & impact "Free stuck assemblies".
> **FOOTER (mandatory, uploaded images)**: dark #08203F footer, top row: white Enedril logo + short description "Directional drilling, fishing, workover and P&A services. Founded in 2013 in Lons (64)." + 3 link columns: Services (Directional drilling, Fishing, Workover, Plug & Abandonment), Company (Workshop, Why Enedril, CSR & QHSE, Contact), Legal (Legal notice, Terms and conditions, Privacy). Middle band in 3 blocks with the uploaded images, each with a small cyan uppercase label: "They trust us" = image "Logos_clients.png" (all our clients' logos wall), "Privileged partner" = image "Logo_Fixndril_partenaire.png" (Fixndril), "Partners & supported organisations" = image "Logos_partenaires_et_organisations.png". Bottom line: "© 2026 Enedril · Fishing and Drilling Solutions" left, "ISO 9001 · Lons (64)" right, LinkedIn icon. Footer shown on every page; logos displayed in white/grayscale on the dark background with a hover to full color.

> PHOTOS (uploaded in 03_Photos, use them, no team/group photos): in "Directional drilling & MWD" use "Photo_derrick_rig.jpg" as a large banner/parallax image next to the Boost Mud Pulse MWD text, and "Visuel_Boost_MWD_specs.png" beside the sensors table (185 C / 20,000 psi / 47.6 mm). In "About us / Our workshop" use "Photo_atelier_soudure.jpg" and "Photo_atelier_flamme.jpg" as a 2-image gallery; in Solutions / Fishing use "Photo_chantier_coucher_soleil.jpg" as a full-width background band with a navy overlay. Rounded 4 px corners, lazy loading, descriptive alt text (EN/FR).

> INTERACTIVE EUROPE MAP (section "Where to find us", id #localisation, EN: "Based in Lons, near Pau, serving France and Europe"): build it with NATIVE Framer interactions using the 3 uploaded images (04_Carte: Carte_hq.png, Carte_fr.png, Carte_eu.png, same size, stacked in one frame with rounded corners 18 px). Left (about 60% width) = the map frame showing Carte_hq.png by default; right (about 40%) = 3 clickable cards stacked, each with a small uppercase label, a bold line and one sentence: (1) "Headquarters & workshops" / "Lons (64), near Pau" / "Two workshops of more than 1,000 sq m and 3,500 sq m of outdoor yard." (shows Carte_hq.png, the default, active); (2) "Mainland France" / "Response within 24/48 h" / "Fishing: a fast response anywhere in France." (shows Carte_fr.png, France glowing in cyan); (3) "Europe and North Africa" / "International operations" / "Geothermal, oil & gas, underground gas storage." (shows Carte_eu.png, whole map highlighted). Use Framer variants/component states: clicking or hovering a card switches the map image with a 0.4 s cross-fade; the active card gets a cyan left border (4 px) and white background. On mobile the cards go under the map. Alt text on the images (EN/FR). Do NOT replace the map with a generic embedded map.

> **Page d'accueil**, sections dans cet ordre : 
> 1. Hero : H1 « Forage dirigé & fishing, 3 000 mètres et plus », texte d'intro, deux boutons (Demander un devis / Voir le catalogue d'outils), 4 chiffres animés (98 500 m forés, 75 puits jusqu'à 3 000 m TVD, 142 interventions fishing/workover/P&A, 2 500 outils en stock). À droite, un emplacement plein pour un composant de code (animation 3D « HeroMotor »).
> 2. Qui sommes-nous : histoire en frise (2013 création, 2021 deux ateliers, aujourd'hui), visuels d'outils et d'atelier ; PAS de photo d'équipe (ne pas utiliser de photo « Octobre rose »).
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
> Prévois les pages : Accueil et Forage dirigé & MWD (pas de page « Outils » pour le moment : elle est mise en attente). Le catalogue d'outils reste une SECTION de l'accueil (ancre #catalogue) : ne crée pas de page catalogue ni de pages par catégorie ; tous les liens « Fishing », « Fishing & Workover » et « Catalogue » mènent à cette section. Tout le site doit être localisé en français et en anglais (anglais par défaut sur `/…` ou `/en/…`, français sur `/fr/…` ; sélecteur EN/FR dans la navigation). Responsive (desktop, tablette, mobile). Accessibilité : contrastes AA, focus visible, texte alternatif sur les images, animations désactivées si l'utilisateur demande moins de mouvement.
>
> 
> ANIMATIONS / 3D VISUALS (use the uploaded assets exactly, do NOT generate or redraw any 3D tool, do NOT write code components):
> - Hero, right side: place the uploaded video "HeroMotor_loop_transparent_1000.webm" (fallback "HeroMotor_loop_fond_marine_1000.mp4" on the navy background), autoplay, loop, muted, playsInline, object-fit contain, poster "Hero_motor_assemble.png". It shows a directional-drilling assembly (MWD, mud motor, adjustable bent housing, PDC bit) exploding and reassembling with cyan labels. Replace it with the still "Hero_motor_assemble.png" when the user prefers reduced motion.
> - Section 7 "BHA" (dark #08203F, sticky scroll section about 400 vh tall, 100 vh sticky stage): tool visual on the whole stage, 4 steps changing with the scroll by cross-fading the uploaded stills, text on the left bottom with a small cyan counter "01 / 04":
>   1. image "BHA_etape1_assemblee.png": "A BHA assembled in our workshop": "Crossover, drill collar, stabilizer, section mill and taper mill: 6-5/8 in. REG connections checked before dispatch."
>   2. image "BHA_etape2_eclatee.png": "Every element, traceable": "From the 4-1/2 in. IF crossover to the taper mill, every part is identified and replaceable."
>   3. image "BHA_etape3_section_mill.png": "Section Mill 11 700, knives out": "The knives open downhole to cut the casing at the required depth."
>   4. image "BHA_etape4_prete.png": "Ready for the well": "2,500 tools in stock, crews ready within 24/48h." + button "See the tool catalogue" scrolling to #catalogue.
>   French texts for /fr: (1) « Une BHA assemblée en atelier » (2) « Chaque élément, traçable » (3) « Section Mill 11 700, couteaux sortis » (4) « Prête pour le puits ».
>   Optional smoother version: the uploaded video "BHA_ScrollTool_scroll_1600x900.mp4" played in the sticky stage, with the 4 texts switching at 0-25 %, 25-50 %, 50-75 %, 75-100 % of the section.
> 

---

## ÉTAPES DANS FRAMER, DANS L'ORDRE

### 1. Réglages du site
- Nouveau projet vide. **Localization** : activer *English* (par défaut) et *Français*. Slugs par langue (voir SEO).
- **Thème clair/sombre** : créer les variables de couleur en deux modes (clair, sombre) et un interrupteur dans la navigation.
- **Styles** : créer les styles de couleur et de texte avec les valeurs du prompt (couleurs, Barlow Condensed / Barlow / JetBrains Mono via Google Fonts).
- **Breakpoints** : Desktop 1200, Tablette 810, Mobile 390.

### 2. Composants à créer d'abord
- (Optionnel) Les deux animations sont décrites dans le prompt et générées par l'assistant. Si besoin, `HeroMotor` : Assets > Code > New component, coller `site_animations/HeroMotor.tsx`. Hauteur du conteneur hero : ~620 px desktop. Propriété *Langue* : lier à la locale Framer.
- `ScrollTool` : coller `site_animations/ScrollTool.tsx`. À poser en pleine largeur, hauteur de composant 450 vh. Propriété *Langue* : même liaison.
- Les deux composants chargent Three.js depuis `esm.sh` (connexion internet nécessaire). Non testés dans Framer : vérifier l'aperçu avant publication.
- Les ancres du catalogue : le bouton « Voir le catalogue » de ScrollTool pointe vers `#catalogue` (donner cet identifiant à la section).

### 3. Page d'accueil
- Construire les 13 sections dans l'ordre ci-dessus.
- Textes : copier depuis `CONTENU_FR_EN.md` (colonne EN sur la locale anglaise par défaut, colonne FR sur la française).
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
## Page « Outils » (défilement des visuels) : EN ATTENTE
La page « Outils » (`enedril-page-outils.html`, composant `site_animations/OutilsGallery.tsx`) est mise en stand-by : ne pas la créer dans Framer pour le moment. Les fichiers restent dans le dépôt, prêts à être réutilisés plus tard. Le menu « Nos solutions » et l'animation BHA pointent vers la section `#catalogue` de l'accueil.

### Règle de navigation (à respecter)
Il n'y a pas de page « Catalogue » séparée : le catalogue est la section `#catalogue` de l'accueil. Tout clic sur « Fishing », « Fishing & Workover », « Catalogue d'outils » ou « Voir dans le catalogue » doit ouvrir l'accueil à cette section (lien `/#catalogue`, et `/en/#catalogue` en anglais).
