# Catalogue de la maquette : visuel 3D de l'outil à côté du tableau, qui change avec l'onglet. python3 -I integrer_catalogue_3d.py [three_src]. Relançable.
import re, sys
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core_gallery.js').read()
css = '''<!-- cat3d:css:start --><style>
.cat{grid-template-columns:240px minmax(0,1fr) 380px}
.cat3d{position:relative;min-height:440px;border-radius:var(--r,14px);overflow:hidden;background:linear-gradient(160deg,#fbfdff 0,#e3edf9 100%);border:1px solid var(--line)}
.cat3d .shd{position:absolute;left:50%;bottom:26%;width:62%;height:26px;transform:translateX(-50%);background:radial-gradient(closest-side,#0a2a5e33,transparent);filter:blur(4px)}
.cat3d .v,.cat3d .ph{position:absolute;inset:0;transition:opacity .45s ease}
.cat3d .ph{width:100%;height:100%;object-fit:contain;padding:36px 24px 84px;opacity:0;pointer-events:none}
.cat3d.img .ph{opacity:1}.cat3d.img .v,.cat3d.img .shd{opacity:0}
.cat3d .cap{position:absolute;left:22px;right:22px;bottom:20px;font:500 .7rem/1.4 var(--f-mono);letter-spacing:.14em;text-transform:uppercase;color:var(--sky,#0a66c2)}
.cat3d .cap b{display:block;margin-top:4px;color:var(--ink);font:700 1.25rem/1.2 var(--f-body);letter-spacing:0;text-transform:none}
.cat3d .cap span{display:block;margin-top:6px;color:var(--muted);font-size:.62rem;letter-spacing:.1em}
.tools tbody tr{cursor:pointer;transition:background .2s}
.tools tbody tr:hover{background:#f1f6fd}
.tools tbody tr.sel{background:#e8f1fd;box-shadow:inset 3px 0 0 var(--cyan,#00aeef)}
@media (max-width:1100px){.cat{grid-template-columns:200px minmax(0,1fr)}.cat3d{grid-column:1/-1;order:-1;min-height:300px}}
@media (max-width:760px){.cat{grid-template-columns:1fr}}
</style><!-- cat3d:css:end -->'''
html = '<div class="cat3d" id="cat3d"><div class="shd"></div><div class="v" id="cat3d-v" aria-hidden="true"></div><img class="ph" id="cat3d-img" alt=""><div class="cap"><small id="cat3d-k"></small><b id="cat3d-n"></b><span id="cat3d-i"></span></div></div>'
js = '''<!-- cat3d:js:start -->
<script type="module">
import * as THREE from "''' + THREE + '''";
''' + core + '''
// Chaque outil du tableau peut avoir son propre visuel : déposer images/outils/<nom>.png (ou .webp / .jpg) ; sinon la 3D de la famille est affichée.
const EN_K={'Repêchage':'Fishing','Coupe':'Cutting','Fraisage & surforage':'Milling & washover','Nettoyage':'Cleaning','Alésage':'Reaming','Battage & impact':'Jarring & impact'};
const keys=Object.keys(EN_K),slug=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const box=document.getElementById('cat3d'),img=document.getElementById('cat3d-img'),cache={};
let g=null;try{g=createGallery(THREE,document.getElementById('cat3d-v'),{single:true})}catch(e){console.warn('3D indisponible',e)}
function probe(sl,cb){if(sl in cache)return cb(cache[sl]);const ex=['png','webp','jpg'];let i=0;const t=()=>{if(i>=ex.length){cache[sl]=false;return cb(false)}const u='images/outils/'+sl+'.'+ex[i++],im=new Image();im.onload=()=>{cache[sl]=u;cb(u)};im.onerror=t;im.src=u};t()}
let cur='Repêchage',row=0,tok=0;
const lang=()=>document.documentElement.lang==='en'?'en':'fr';
function caption(){const c=CAT[cur].rows[row],en=lang()==='en';document.getElementById('cat3d-k').textContent=en?EN_K[cur]:cur;document.getElementById('cat3d-n').textContent=en?(c[1]||c[0]):c[0];document.getElementById('cat3d-i').textContent=(box.classList.contains('img')?'':(en?'Illustrative 3D visual · ':'Visuel 3D illustratif · '))+c[2]}
function select(k,ri,kick){const fam=k!==cur;cur=k;row=ri;const my=++tok;[...panel.querySelectorAll('tbody tr')].forEach((r,i)=>r.classList.toggle('sel',i===ri));
 const c=CAT[k].rows[ri];if(g){g.setIndex(keys.indexOf(k));if(kick&&!fam)g.kick()}
 probe(slug(c[1]||c[0]),u=>{if(my!==tok)return;if(u){img.src=u;img.alt=c[0];box.classList.add('img')}else box.classList.remove('img');caption()});caption()}
const old=window.show;window.show=function(k){old(k);if(!CAT[k])return;[...panel.querySelectorAll('tbody tr')].forEach((r,i)=>{const go=()=>{if(!(cur===k&&row===i))select(k,i,true)};r.addEventListener('click',go);r.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')go()})});select(k,0,false)};
window.show(cur);new MutationObserver(caption).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
</script>
<!-- cat3d:js:end -->'''
p = '../enedril-maquette.html'; s = open(p, encoding='utf8').read()
for k in ('css', 'js'): s = re.sub(r'<!-- cat3d:%s:start -->.*?<!-- cat3d:%s:end -->\n?' % (k, k), '', s, flags=re.S)
while '<div class="cat3d"' in s:
    i = s.find('<div class="cat3d"'); d = 0
    for mm in re.finditer(r'<div\b|</div>', s[i:]):
        d += 1 if mm.group(0) != '</div>' else -1
        if d == 0: s = s[:i] + s[i + mm.end():]; break
i = s.find('<main id="top">'); s = s[:i] + css + '\n' + s[i:]
a = '<div class="panel" id="panel" role="tabpanel" aria-live="polite"></div>'; assert a in s
s = s.replace(a, a + html, 1)
s = s.rstrip() + '\n' + js + '\n'
open(p, 'w', encoding='utf8').write(s); print('ok')
