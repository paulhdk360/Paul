# Injecte la section « BHA » (animation scroll 3D) dans ../enedril-maquette.html : python3 -I integrer_maquette.py [three_src]
# Repère les blocs <!-- bha:start --> ... <!-- bha:end --> : relançable sans doublon.
import re, sys, json
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core.js').read()
STEPS = [
 ("Une BHA assemblée en atelier", "A BHA assembled in our workshop", "Crossover, drill collar, stabilisateur, section mill et taper mill : connexions 6-5/8\" REG contrôlées avant départ.", "Crossover, drill collar, stabilizer, section mill and taper mill: 6-5/8\" REG connections checked before dispatch."),
 ("Chaque élément, traçable", "Every element, traceable", "Du crossover 4-1/2\" IF jusqu’à la taper mill, chaque pièce est identifiée et remplaçable.", "From the 4-1/2\" IF crossover to the taper mill, every part is identified and replaceable."),
 ("Section Mill 11 700, couteaux sortis", "Section Mill 11 700, knives out", "Les couteaux s’ouvrent au fond pour découper le tubage à la profondeur voulue.", "The knives open downhole to cut the casing at the required depth."),
 ("Prêt pour le puits", "Ready for the well", "Stock de 2 500 outils, équipes mobilisables sous 24/48h.", "2,500 tools in stock, crews ready within 24/48h.")]
css = '''<!-- bha:css:start --><style>
#bha{position:relative;height:430vh;background:radial-gradient(900px 600px at 80% 0,rgba(0,174,239,.16),transparent 70%),var(--deep);color:var(--on-deep)}
#bha .stick{position:sticky;top:0;height:100vh;overflow:hidden}
#bha .view{position:absolute;inset:0}
#bha .cap{position:absolute;left:max(24px,6vw);bottom:calc(9vh + 20px);max-width:540px;pointer-events:none}
#bha .cap small{color:var(--cyan);font:500 .8rem/1 var(--f-mono);letter-spacing:.14em}
#bha .cap h2{margin:10px 0 8px;font-size:clamp(2rem,5vw,3.6rem);color:#fff}
#bha .cap p{color:var(--on-deep-muted);font-size:1.05rem}
#bha .cta{position:absolute;left:max(24px,6vw);bottom:calc(9vh - 64px);opacity:0;pointer-events:none;transition:opacity .4s}#bha .cta.on{opacity:1;pointer-events:auto}
#bha .hint{position:absolute;right:max(24px,4vw);bottom:9vh;font:500 .75rem/1 var(--f-mono);letter-spacing:.12em;color:var(--on-deep-muted);text-transform:uppercase}
@media (max-width:700px){#bha{height:360vh}#bha .cap{bottom:6vh}#bha .cta{position:absolute;left:max(24px,6vw);bottom:calc(9vh - 64px);opacity:0;pointer-events:none;transition:opacity .4s}#bha .cta.on{opacity:1;pointer-events:auto}
#bha .hint{display:none}}
@media (prefers-reduced-motion:reduce){#bha{height:auto}#bha .stick{position:relative;height:80vh}}
</style><!-- bha:css:end -->'''
html = '''<!-- bha:html:start -->
<section id="bha" data-depth="40" aria-label="Notre BHA, de l'atelier au puits"><div class="stick"><div class="view" id="bha-view" role="img" aria-label="BHA en 3D : crossover, drill collar, stabilisateur, section mill et taper mill"></div>
<div class="cap"><small id="bha-n"></small><h2 id="bha-h"></h2><p id="bha-p"></p></div><a class="btn btn-primary cta" id="bha-cta" href="#catalogue"></a><div class="hint" id="bha-hint"></div></div></section>
<!-- bha:html:end -->'''
js = '''<!-- bha:js:start -->
<script type="module">
import * as THREE from "''' + THREE + '''";
''' + core + '''
const STEPS=''' + json.dumps([{"fr": [a, c], "en": [b, d]} for a, b, c, d in STEPS], ensure_ascii=False) + ''';
const sec=document.getElementById('bha'),view=document.getElementById('bha-view');
const getLang=()=>document.documentElement.lang==='en'?'en':'fr';
let lang=getLang(),step=-1,sc=null;
const CATS=[null,null,null,'Coupe','Fraisage & surforage'];
function pick(i){try{if(CATS[i]&&window.show)window.show(CATS[i])}catch(e){}document.getElementById('catalogue').scrollIntoView({behavior:'smooth'})}
try{sc=createScene(THREE,view,{lang,onPick:pick})}catch(e){console.warn('3D indisponible',e);view.textContent=''}
function paint(){const s=STEPS[Math.max(0,step)][lang];document.getElementById('bha-n').textContent='0'+(Math.max(0,step)+1)+' / 04';document.getElementById('bha-h').textContent=s[0];document.getElementById('bha-p').textContent=s[1];document.getElementById('bha-hint').textContent=lang==='fr'?'Faites défiler ↓':'Scroll ↓';const c=document.getElementById('bha-cta');c.textContent=lang==='fr'?'Voir le catalogue Fishing & Workover →':'See the Fishing & Workover catalogue →';c.classList.toggle('on',step===3)}
function on(){const r=sec.getBoundingClientRect(),p=Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)));if(sc)sc.setProgress(matchMedia('(prefers-reduced-motion:reduce)').matches?.5:p);const s=Math.min(3,Math.floor(p*4));if(s!==step){step=s;paint()}}
addEventListener('scroll',on,{passive:true});addEventListener('resize',on);on();paint();
new MutationObserver(()=>{const l=getLang();if(l!==lang){lang=l;if(sc)sc.setLang(l);paint()}}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
</script>
<!-- bha:js:end -->'''
p = '../enedril-maquette.html'; s = open(p).read()
for k in ('css', 'html', 'js'): s = re.sub(r'<!-- bha:%s:start -->.*?<!-- bha:%s:end -->\n?' % (k, k), '', s, flags=re.S)
if '<meta charset' not in s: s = '<meta charset="utf-8">\n' + s
s = s.replace('<section id="qui-sommes-nous"', css + '\n' + html + '\n\n<section id="qui-sommes-nous"', 1)
s = s.rstrip('\n') + '\n' + js + '\n'
# nav : lien d'ancre inutile ; la jauge de profondeur lit data-depth
open(p, 'w').write(s); print('ok', len(s))
