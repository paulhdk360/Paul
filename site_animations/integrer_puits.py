# Injecte la section « Forage dirigé » (animation scroll 3D) dans ../enedril-maquette.html, juste après le hero (accueil) : python3 -I integrer_puits.py [three_src]
import re, sys, json
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core_well.js').read()
STEPS = [("0°, on fore droit", "Drilling straight down", "Le trou descend à la verticale jusqu’au point de départ de la déviation (KOP).", "The hole goes straight down to the kick-off point (KOP)."),
 ("Kick-off : on construit l’angle", "Kick-off: building the angle", "Moteur de fond coudé et MWD : l’inclinaison monte progressivement et se mesure en continu.", "Bent-housing motor and MWD: inclination builds up gradually and is measured continuously."),
 ("Le MWD guide le trou en temps réel", "MWD steers the hole in real time", "Les impulsions de boue remontent inclinaison et azimut en surface pendant le forage.", "Mud pulses send inclination and azimuth to surface while drilling."),
 ("Cible atteinte", "Target reached", "Drain horizontal dans le réservoir, jusqu’à 3 000 m TVD et plus.", "Horizontal section in the reservoir, down to 3,000 m TVD and more.")]
css = '''<!-- puits:css:start --><style>
#puits{position:relative;height:430vh;background:linear-gradient(180deg,var(--deep),#061a33);color:var(--on-deep)}
#puits .stick{position:sticky;top:0;height:100vh;overflow:hidden}#puits .view{position:absolute;inset:0}#puits .stick::after{content:'';position:absolute;inset:auto 0 0 0;height:46%;background:linear-gradient(0deg,rgba(6,26,51,.94),transparent);pointer-events:none}
#puits .cap{z-index:2;position:absolute;left:max(24px,6vw);bottom:9vh;max-width:540px;pointer-events:none;text-shadow:0 2px 14px rgba(4,16,31,.9)}
#puits .cap small{color:var(--cyan);font:500 .8rem/1 var(--f-mono);letter-spacing:.14em}
#puits .cap h2{margin:10px 0 8px;font-size:clamp(2rem,5vw,3.6rem);color:#fff}#puits .cap p{color:#c9d8e8;font-size:1.05rem}
#puits .hud{position:absolute;right:max(16px,4vw);top:110px;display:grid;gap:10px;font-family:var(--f-mono);pointer-events:none}
#puits .hud div{background:rgba(8,32,63,.78);border:1px solid rgba(0,174,239,.55);border-radius:6px;padding:10px 14px;min-width:190px}
#puits .hud b{display:block;font:600 1.7rem/1.1 var(--f-display);color:#fff;letter-spacing:.02em}#puits .hud span{font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--cyan)}
#puits .note{z-index:2;position:absolute;right:max(16px,4vw);bottom:9vh;font:500 .7rem/1 var(--f-mono);letter-spacing:.12em;color:var(--on-deep-muted);text-transform:uppercase}
@media (max-width:700px){#puits{height:360vh}#puits .hud{top:84px;right:12px;left:12px;grid-template-columns:1fr 1fr 1fr}#puits .hud div{min-width:0;padding:8px}#puits .hud b{font-size:1.2rem}#puits .note{display:none}}
@media (prefers-reduced-motion:reduce){#puits{height:auto}#puits .stick{position:relative;height:80vh}}
</style><!-- puits:css:end -->'''
html = '''<!-- puits:html:start -->
<section id="puits" data-depth="50" aria-label="Forage dirigé, du puits vertical à la cible"><div class="stick"><div class="view" id="puits-view" role="img" aria-label="Coupe d'un puits dirigé : vertical, kick-off, montée en inclinaison, drain horizontal dans le réservoir"></div>
<div class="hud"><div><span id="hd-t1"></span><b id="hd-tvd">0 m</b></div><div><span id="hd-t2"></span><b id="hd-inc">0°</b></div><div><span id="hd-t3"></span><b id="hd-md">0 m</b></div></div>
<div class="cap"><small id="pz-n"></small><h2 id="pz-h"></h2><p id="pz-p"></p></div><div class="note" id="pz-note"></div></div></section>
<!-- puits:html:end -->'''
js = '''<!-- puits:js:start -->
<script type="module">
import * as THREE from "''' + THREE + '''";
''' + core + '''
const STEPS=''' + json.dumps([{"fr": [a, c], "en": [b, d]} for a, b, c, d in STEPS], ensure_ascii=False) + ''';
const T={fr:['Profondeur verticale (TVD)','Inclinaison','Profondeur forée (MD)','Schéma illustratif'],en:['True vertical depth (TVD)','Inclination','Measured depth (MD)','Illustrative diagram']};
const sec=document.getElementById('puits'),view=document.getElementById('puits-view');
const getLang=()=>document.documentElement.lang==='en'?'en':'fr';
const fmt=n=>(getLang()==='en'?n.toLocaleString('en-US'):n.toLocaleString('fr-FR'))+' m';
let lang=getLang(),step=-1,sc=null,last='';
function hud(o){const k=o.tvd+'|'+o.inc+'|'+o.md;if(k===last)return;last=k;document.getElementById('hd-tvd').textContent=fmt(o.tvd);document.getElementById('hd-inc').textContent=o.inc+'°';document.getElementById('hd-md').textContent=fmt(o.md)}
try{sc=createWell(THREE,view,{lang,onData:hud})}catch(e){console.warn('3D indisponible',e)}
function paint(){const s=STEPS[Math.max(0,step)][lang],t=T[lang];document.getElementById('pz-n').textContent='0'+(Math.max(0,step)+1)+' / 04';document.getElementById('pz-h').textContent=s[0];document.getElementById('pz-p').textContent=s[1];['hd-t1','hd-t2','hd-t3'].forEach((id,i)=>document.getElementById(id).textContent=t[i]);document.getElementById('pz-note').textContent=t[3];last=''}
function on(){const r=sec.getBoundingClientRect(),p=Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)));if(sc)sc.setProgress(matchMedia('(prefers-reduced-motion:reduce)').matches?1:p);const s=Math.min(3,Math.floor(p*4));if(s!==step){step=s;paint()}}
addEventListener('scroll',on,{passive:true});addEventListener('resize',on);on();paint();
new MutationObserver(()=>{const l=getLang();if(l!==lang){lang=l;if(sc)sc.setLang(l);paint()}}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
</script>
<!-- puits:js:end -->'''
p = '../enedril-maquette.html'; s = open(p).read()
for k in ('css', 'html', 'js'): s = re.sub(r'<!-- puits:%s:start -->.*?<!-- puits:%s:end -->\n?' % (k, k), '', s, flags=re.S)
assert '<section id="qui-sommes-nous"' in s
s = s.replace('<section id="qui-sommes-nous"', css + '\n' + html + '\n\n<section id="qui-sommes-nous"', 1)
s = s.rstrip('\n') + '\n' + js + '\n'
open(p, 'w').write(s); print('ok')
