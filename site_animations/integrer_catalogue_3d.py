# Catalogue de la maquette : visuel 3D de l'outil à côté du tableau, qui change avec l'onglet. python3 -I integrer_catalogue_3d.py [three_src]. Relançable.
import re, sys
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core_gallery.js').read()
css = '''<!-- cat3d:css:start --><style>
.cat{grid-template-columns:240px minmax(0,1fr) 380px}
.cat3d{position:relative;min-height:440px;border-radius:var(--r,14px);overflow:hidden;background:radial-gradient(80% 70% at 50% 45%,#134488 0,#071a38 62%,#050f22 100%);color:#eaf1fb}
.cat3d::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,#ffffff07 0 1px,transparent 1px 60px),repeating-linear-gradient(0deg,#ffffff06 0 1px,transparent 1px 60px)}
.cat3d .v{position:absolute;inset:0}
.cat3d .cap{position:absolute;left:20px;right:20px;bottom:18px;display:flex;justify-content:space-between;align-items:end;gap:12px;font:500 .72rem/1.4 var(--f-mono);letter-spacing:.14em;text-transform:uppercase;color:#7fdcff}
.cat3d .cap b{display:block;color:#fff;font-size:1rem;letter-spacing:.04em;text-transform:none;font-family:var(--f-body)}
.cat3d .cap span{opacity:.6;font-size:.62rem;text-align:right}
@media (max-width:1100px){.cat{grid-template-columns:200px minmax(0,1fr)}.cat3d{grid-column:1/-1;order:-1;min-height:300px}}
@media (max-width:760px){.cat{grid-template-columns:1fr}}
</style><!-- cat3d:css:end -->'''
html = '<div class="cat3d" id="cat3d" aria-hidden="true"><div class="v" id="cat3d-v"></div><div class="cap"><div><small id="cat3d-k"></small><b id="cat3d-n"></b></div><span id="cat3d-i"></span></div></div>'
js = '''<!-- cat3d:js:start -->
<script type="module">
import * as THREE from "''' + THREE + '''";
''' + core + '''
const NAMES={'Repêchage':['Overshot','Overshot'],'Coupe':['Section mill','Section mill'],'Fraisage & surforage':['Junk mill','Junk mill'],'Nettoyage':['Racleur de tubage','Casing scraper'],'Alésage':['Élargisseur','Reamer'],'Battage & impact':['Coulisse de battage','Jar']};
const EN_K={'Repêchage':'Fishing','Coupe':'Cutting','Fraisage & surforage':'Milling & washover','Nettoyage':'Cleaning','Alésage':'Reaming','Battage & impact':'Jarring & impact'};
const host=document.getElementById('cat3d-v');let g=null;try{g=createGallery(THREE,host,{single:true})}catch(e){console.warn('3D indisponible',e);document.getElementById('cat3d').style.display='none'}
const keys=Object.keys(NAMES);let cur='Repêchage';
function paint(){const en=document.documentElement.lang==='en',i=keys.indexOf(cur);document.getElementById('cat3d-k').textContent=en?EN_K[cur]:cur;document.getElementById('cat3d-n').textContent=NAMES[cur][en?1:0];document.getElementById('cat3d-i').textContent=(en?'Illustrative 3D visual':'Visuel 3D illustratif')+' · '+String(i+1).padStart(2,'0')+'/'+String(keys.length).padStart(2,'0')}
const old=window.show;window.show=function(k){old(k);if(NAMES[k]){cur=k;if(g)g.setIndex(keys.indexOf(k));paint()}};
paint();new MutationObserver(paint).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
</script>
<!-- cat3d:js:end -->'''
p = '../enedril-maquette.html'; s = open(p, encoding='utf8').read()
for k in ('css', 'js'): s = re.sub(r'<!-- cat3d:%s:start -->.*?<!-- cat3d:%s:end -->\n?' % (k, k), '', s, flags=re.S)
s = s.replace(html, '')
i = s.find('<main id="top">'); s = s[:i] + css + '\n' + s[i:]
a = '<div class="panel" id="panel" role="tabpanel" aria-live="polite"></div>'; assert a in s
s = s.replace(a, a + html, 1)
s = s.rstrip() + '\n' + js + '\n'
open(p, 'w', encoding='utf8').write(s); print('ok')
