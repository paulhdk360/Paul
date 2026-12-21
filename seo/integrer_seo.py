# Ajoute les balises SEO (title, description, canonical, hreflang, Open Graph, JSON-LD) à ../enedril-maquette.html : python3 -I integrer_seo.py
# Relançable : le bloc est repéré par <!-- seo:start --> ... <!-- seo:end -->. La maquette reste en noindex (à retirer à la mise en ligne).
import re, json
BASE = 'https://www.enedril.com'
T = {'fr': ('Forage dirigé, MWD et fishing | Enedril, Lons (64)', 'Services de forage dirigé, MWD et fishing, 2 500 outils en stock, atelier intégré à Lons. Équipes mobilisables sous 24/48h, jusqu\'à 3 000 m TVD.'),
     'en': ('Directional Drilling, MWD & Fishing | Enedril, France', 'Directional drilling, MWD and fishing services. 2,500 tools in stock, in-house workshop in Lons, France. Crews ready within 24/48h, down to 3,000 m TVD.')}
ld = json.dumps(json.load(open('jsonld_organization.json')), ensure_ascii=False)
e = lambda x: x.replace('&', '&amp;').replace('"', '&quot;')
block = f'''<!-- seo:start -->
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><!-- maquette : à retirer à la mise en ligne -->
<meta name="description" content="{e(T['fr'][1])}">
<meta name="theme-color" content="#08203F">
<link rel="canonical" href="{BASE}/fr/">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/">
<link rel="alternate" hreflang="en" href="{BASE}/en/">
<link rel="alternate" hreflang="x-default" href="{BASE}/fr/">
<meta property="og:type" content="website"><meta property="og:site_name" content="Enedril">
<meta property="og:title" content="{e(T['fr'][0])}"><meta property="og:description" content="{e(T['fr'][1])}">
<meta property="og:url" content="{BASE}/fr/"><meta property="og:locale" content="fr_FR"><meta property="og:locale:alternate" content="en_GB">
<meta property="og:image" content="{BASE}/og-enedril-1200x630.jpg"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<script>
(function(){{var T={json.dumps(T, ensure_ascii=False)};
document.documentElement.lang=document.documentElement.lang||'fr';
function m(s){{return document.querySelector(s)}}
function seo(){{var l=document.documentElement.lang==='en'?'en':'fr',t=T[l];document.title=t[0];
m('meta[name=description]').content=t[1];m('meta[property="og:title"]').content=t[0];m('meta[property="og:description"]').content=t[1];
m('meta[property="og:locale"]').content=l==='en'?'en_GB':'fr_FR';m('meta[property="og:locale:alternate"]').content=l==='en'?'fr_FR':'en_GB';
m('meta[property="og:url"]').content=m('link[rel=canonical]').href='{BASE}/'+l+'/'}}
seo();new MutationObserver(seo).observe(document.documentElement,{{attributes:true,attributeFilter:['lang']}});
new MutationObserver(function(){{var l=document.documentElement.lang==='en'?'en':'fr';if(document.title!==T[l][0])document.title=T[l][0]}}).observe(document.querySelector('title'),{{childList:true}});}})();
</script>
<!-- seo:end -->'''
p = '../enedril-maquette.html'; s = open(p).read()
s = re.sub(r'<!-- seo:start -->.*?<!-- seo:end -->\n?', '', s, flags=re.S)
s = re.sub(r'<title>.*?</title>', '<title>' + T['fr'][0] + '</title>\n' + block, s, count=1, flags=re.S)
s = s.replace("document.title=en?'Enedril Site Mockup':'Enedril Maquette Site'", "document.title=en?'Directional Drilling, MWD & Fishing | Enedril, France':'Forage dirigé, MWD et fishing | Enedril, Lons (64)'")
open(p, 'w').write(s); print('ok', len(s) // 1024, 'KB')
