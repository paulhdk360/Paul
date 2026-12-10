# Génère la page « Outils » (défilement des visuels d'outils, façon sites immersifs) : python3 -I page_outils.py [three_src] -> ../enedril-page-outils.html
import sys
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core_gallery.js').read()
html = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Outils de fishing & workover · Enedril</title>
<meta name="description" content="Repêchage, coupe, fraisage, nettoyage, alésage, battage : parcourez les outils de fishing & workover Enedril. 3 500 outils disponibles depuis Lons.">
<meta name="robots" content="noindex,nofollow">
<style>
:root{--navy:#06142b;--deep:#0a2a5e;--blue:#2563d6;--cyan:#00aeef;--ink:#eaf1fb;--mut:#8fa6c4;--gold:#d8a847}
*{box-sizing:border-box;margin:0}html{scroll-behavior:smooth}
body{background:var(--navy);color:var(--ink);font-family:"Ubuntu Mono",ui-monospace,Menlo,monospace;overflow-x:hidden}
a{color:inherit;text-decoration:none}
.nav{position:fixed;top:0;left:0;right:0;z-index:50;display:flex;justify-content:space-between;align-items:center;padding:18px clamp(18px,4vw,48px);background:linear-gradient(#06142bcc,#06142b00)}
.nav b{letter-spacing:.14em;font-size:15px}.nav b i{color:var(--cyan);font-style:normal}
.nav .r{display:flex;gap:18px;align-items:center;font-size:13px}.nav .r a:hover{color:var(--cyan)}
.lang button{background:none;border:1px solid #ffffff33;color:var(--ink);font:inherit;font-size:12px;padding:3px 9px;cursor:pointer}.lang button.on{background:var(--cyan);border-color:var(--cyan);color:#001}
.intro{height:100vh;display:grid;place-items:center;text-align:center;padding:0 24px;background:radial-gradient(60% 50% at 50% 55%,#0d2f66 0,#06142b 70%)}
.intro h1{font-size:clamp(34px,7vw,92px);line-height:1;letter-spacing:-.02em;font-weight:700}
.intro h1 span{color:transparent;-webkit-text-stroke:1.5px var(--cyan)}
.intro p{margin-top:22px;color:var(--mut);font-size:clamp(14px,1.6vw,19px)}
.intro .hint{margin-top:44px;font-size:12px;letter-spacing:.3em;color:var(--cyan);animation:b 1.8s infinite}
@keyframes b{50%{transform:translateY(8px);opacity:.5}}
.story{height:760vh;position:relative}
.stage{position:sticky;top:0;height:100vh;overflow:hidden;background:radial-gradient(70% 70% at 62% 50%,#0f3a7d 0,#071a38 55%,#050f22 100%)}
.stage::after{content:"";position:absolute;inset:0;pointer-events:none;z-index:7;background:repeating-linear-gradient(0deg,#00e5ff08 0 1px,transparent 1px 3px);mix-blend-mode:screen}
.floor{position:absolute;left:-40%;right:-40%;bottom:-6%;height:58%;transform:perspective(520px) rotateX(64deg);transform-origin:50% 100%;background:repeating-linear-gradient(90deg,#00c8ff33 0 1px,transparent 1px 90px),repeating-linear-gradient(0deg,#00c8ff33 0 1px,transparent 1px 90px);-webkit-mask-image:linear-gradient(transparent,#000 70%);mask-image:linear-gradient(transparent,#000 70%);animation:fl 5s linear infinite}
@keyframes fl{to{background-position:0 90px,0 90px}}
.hud i{position:absolute;width:26px;height:26px;border:2px solid #00e5ffaa;z-index:8;pointer-events:none}
.hud i:nth-child(1){left:14px;top:76px;border-right:0;border-bottom:0}.hud i:nth-child(2){right:14px;top:76px;border-left:0;border-bottom:0}
.hud i:nth-child(3){left:14px;bottom:62px;border-right:0;border-top:0}.hud i:nth-child(4){right:14px;bottom:62px;border-left:0;border-top:0}
.sys{position:absolute;left:clamp(18px,3vw,44px);top:92px;z-index:6;font-size:11px;letter-spacing:.22em;color:#6fe3ff;line-height:1.7;text-shadow:0 0 8px #00e5ff88}
.sys b{color:#fff;font-weight:700}
.gauge{position:absolute;right:clamp(18px,3vw,44px);top:50%;transform:translateY(-50%);height:46vh;width:54px;z-index:6;font-size:10px;color:#6fe3ff;letter-spacing:.1em;text-shadow:0 0 6px #00e5ff77}
.gauge .ln{position:absolute;right:0;top:0;bottom:0;width:2px;background:repeating-linear-gradient(0deg,#00e5ff99 0 1px,transparent 1px 12px);box-shadow:0 0 8px #00e5ff55}
.gauge .mk{position:absolute;right:-5px;width:14px;height:14px;border:2px solid #fff;background:#00e5ff;border-radius:50%;box-shadow:0 0 14px #00e5ff;transform:translateY(-7px)}
.gauge .rd{position:absolute;right:20px;transform:translateY(-8px);white-space:nowrap;color:#fff}
#gl{filter:drop-shadow(0 0 22px #00aeef55)}
.big{background:linear-gradient(180deg,#00e5ff,#2563d6);-webkit-background-clip:text;background-clip:text;-webkit-text-stroke:1.5px #19c3ff;color:transparent;opacity:.28;filter:drop-shadow(0 0 18px #00aeef66)}
.big.out{opacity:0}
.big.gl{animation:gl .5s steps(2,end)}
@keyframes gl{0%{transform:translateY(-50%) translateX(-14px);filter:drop-shadow(8px 0 0 #ff2bd6aa) drop-shadow(-8px 0 0 #00e5ffaa)}50%{transform:translateY(-50%) translateX(10px)}100%{transform:translateY(-50%);filter:drop-shadow(0 0 18px #00aeef66)}}
.info h2{text-shadow:0 0 22px #00aeef66;text-transform:uppercase;letter-spacing:.03em}
.chips span{border-color:#00e5ff66;background:#021a3acc;box-shadow:inset 0 0 12px #00aeef22;clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,8px 100%,0 calc(100% - 8px));padding:5px 13px}
.btn{clip-path:polygon(0 0,calc(100% - 12px) 0,100% 12px,100% 100%,12px 100%,0 calc(100% - 12px));box-shadow:0 0 24px #00aeef88;background:linear-gradient(90deg,#00e5ff,#2f8cff)}
.intro{background:radial-gradient(60% 50% at 50% 55%,#0d3a82 0,#04101f 72%)}
.intro h1 span{text-shadow:0 0 28px #00aeef;-webkit-text-stroke:1.5px #19e0ff}
@media (max-width:760px){.gauge,.sys{display:none}.hud i:nth-child(1),.hud i:nth-child(2){top:70px}}
.stage::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,#ffffff06 0 1px,transparent 1px 120px),repeating-linear-gradient(0deg,#ffffff05 0 1px,transparent 1px 120px)}
.big{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;font-weight:700;font-size:clamp(70px,17vw,300px);line-height:.9;letter-spacing:-.03em;color:transparent;-webkit-text-stroke:2px #2a67c866;white-space:nowrap;pointer-events:none;transition:opacity .5s,transform .6s}
.big.out{opacity:0;transform:translateY(-35%) scale(.96)}
#gl{position:absolute;inset:0}
.info{position:absolute;left:clamp(18px,5vw,80px);bottom:clamp(90px,14vh,150px);max-width:min(460px,86vw);z-index:5;transition:opacity .35s,transform .45s}
.info.out{opacity:0;transform:translateY(16px)}
.num{color:var(--cyan);font-size:13px;letter-spacing:.3em}
.info h2{font-size:clamp(28px,4.4vw,56px);line-height:1;margin:8px 0 12px;letter-spacing:-.01em}
.info p{color:#c5d4ea;font-size:clamp(14px,1.35vw,17px);line-height:1.5}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 18px}.chips span{border:1px solid #ffffff33;background:#06142b99;padding:4px 10px;font-size:12px;border-radius:2px}
.chips span em{color:var(--gold);font-style:normal}
.btn{display:inline-block;background:var(--cyan);color:#001a33;padding:11px 20px;font-weight:700;font-size:14px;transition:transform .2s}.btn:hover{transform:translateX(5px)}
.rail{position:absolute;left:0;right:0;bottom:0;z-index:6;display:flex;gap:0;padding:0 clamp(12px,4vw,60px) 18px}
.rail button{flex:1;background:none;border:0;border-top:2px solid #ffffff26;color:var(--mut);font:inherit;font-size:clamp(10px,1.1vw,13px);text-align:left;padding:9px 6px 0;cursor:pointer;position:relative}
.rail button.on{color:var(--ink)}.rail button i{position:absolute;left:0;top:-2px;height:2px;background:var(--cyan);width:0}
.wheel{position:absolute;width:min(112vh,92vw);aspect-ratio:1;left:66%;top:62%;transform:translate(-50%,0);z-index:0;pointer-events:none}
.wheel svg{width:100%;height:100%;overflow:visible}.wheel .sl{fill:#0b2f66;fill-opacity:.35;stroke:#2a67c8;stroke-opacity:.5;stroke-width:1.5;transition:fill-opacity .4s,fill .4s}.wheel .sl.on{fill:#1f5fd1;fill-opacity:.55}
.wheel text{fill:#c5d4ea;font-family:inherit;font-size:26px;letter-spacing:.12em;text-anchor:middle;dominant-baseline:middle;text-transform:uppercase}.wheel .on+text{fill:#fff;font-weight:700}
.wheel .hub{fill:#06142b;stroke:var(--cyan);stroke-width:3}.wheel .ring{fill:none;stroke:#ffffff22;stroke-width:1;stroke-dasharray:3 9}
.wheel .tick{position:absolute}
@media (max-width:760px){.wheel{width:150vw;left:50%;top:86%;opacity:.5}.wheel text{font-size:30px}}
.tip{position:absolute;right:clamp(18px,4vw,48px);top:92px;z-index:5;font-size:11px;color:var(--mut);letter-spacing:.2em;text-align:right}
.outro{min-height:80vh;display:grid;place-items:center;text-align:center;padding:90px 24px;background:linear-gradient(#050f22,#0a2a5e)}
.outro h2{font-size:clamp(30px,5vw,64px);margin-bottom:18px}.outro p{color:var(--mut);margin-bottom:28px;max-width:560px}
.fallback{display:none}
@media (max-width:760px){.info{bottom:100px}.tip{display:none}.rail button{font-size:9px}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}

.stage::after,.hud,.sys{display:none}
.floor{opacity:.5}
.big{opacity:.12;font-size:clamp(60px,13vw,220px)}
.info{bottom:auto;top:50%;transform:translateY(-50%);left:clamp(24px,6vw,96px);max-width:min(430px,86vw)}
.info.out{transform:translateY(calc(-50% + 16px))}
.info h2{font-size:clamp(26px,3.6vw,48px);margin:14px 0 20px}
.info p{line-height:1.75}
.chips{gap:10px;margin:26px 0 34px}
.wheel{opacity:.55;left:70%;top:78%;width:min(96vh,84vw)}
.wheel text{font-size:22px}
.rail{justify-content:center;gap:14px;padding-bottom:28px}
.rail button{flex:none;width:clamp(26px,6vw,64px);border-top-width:3px;padding:0;font-size:0;height:14px;margin:0}
.rail button.on{border-top-color:var(--cyan)}.rail button i{display:none}
.tip{top:auto;bottom:30px;right:clamp(24px,4vw,56px);opacity:.6}
.gauge{height:34vh;opacity:.75}
@media (max-width:760px){.info{top:auto;bottom:90px;transform:none}.info.out{transform:translateY(16px)}.wheel{left:50%;top:88%;opacity:.35}}
</style></head><body>
<nav class="nav"><b><a href="enedril-maquette.html">ENE<i>DRIL</i></a></b><div class="r"><a href="enedril-maquette.html" data-i="home">Accueil</a><a href="enedril-maquette.html#catalogue" data-i="cat">Catalogue</a><span class="lang"><button data-l="fr" class="on">FR</button> <button data-l="en">EN</button></span></div></nav>
<section class="intro"><div><h1 data-i="h1">Chaque outil,<br><span>de près.</span></h1><p data-i="sub">3 500 outils de fishing, de maintenance et d'abandon de puits, prêts à partir de Lons.</p><div class="hint" data-i="hint">FAITES DÉFILER ↓</div></div></section>
<section class="story" id="story"><div class="stage"><div class="wheel" id="wheel"><svg viewBox="-500 -500 1000 1000" id="wsvg"><g id="wrot"></g><circle class="hub" r="46"/><circle class="ring" r="330"/></svg></div><div class="floor"></div><div class="big" id="big"></div><div id="gl"></div><div class="hud"><i></i><i></i><i></i><i></i></div>
<div class="sys"><b>ENEDRIL // TOOL SCAN</b><br><span id="sysn">OUTIL 01/06</span><br><span id="sysa">ROT 000°</span></div>
<div class="gauge"><div class="ln"></div><div class="mk" id="gmk"></div><div class="rd" id="grd">0 m</div></div>
<div class="tip" data-i="tip">VISUELS 3D ILLUSTRATIFS</div>
<div class="info" id="info"><div class="num" id="num"></div><h2 id="ttl"></h2><p id="dsc"></p><div class="chips" id="chips"></div><a class="btn" id="cta" href="enedril-maquette.html#catalogue" data-i="btn">Voir dans le catalogue →</a></div>
<div class="rail" id="rail"></div></div></section>
<section class="outro"><div><h2 data-i="o1">Un outil à repêcher, couper, fraiser ?</h2><p data-i="o2">Opérateurs et outils prêts à être déployés partout, depuis notre base de Lons.</p><a class="btn" href="enedril-maquette.html#contact" data-i="o3">Demander une offre →</a></div></section>
<script type="module">
import * as THREE from "__THREE__";
__CORE__
const SC=[
 {k:'rep',w:{fr:'REPÊCHER',en:'FISH'},t:{fr:'Repêchage',en:'Fishing'},d:{fr:'Récupérer tiges, garnitures et outils coincés.',en:'Recover stuck pipe, tubulars and tools.'},c:{fr:[['Overshot','SFS · SH · XSH · FS'],['Spear','2-3/8" à 20"'],['Aimant','3-3/4" à 15"'],['Die collar','4" à 9-5/8"']],en:[['Overshot','SFS · SH · XSH · FS'],['Spear','2-3/8" to 20"'],['Fishing magnet','3-3/4" to 15"'],['Die collar','4" to 9-5/8"']]},cat:'Repêchage'},
 {k:'cut',w:{fr:'COUPER',en:'CUT'},t:{fr:'Coupe',en:'Cutting'},d:{fr:'Couper tubages et garnitures en fond de puits.',en:'Cut casing and tubulars downhole.'},c:{fr:[['Section mill','3600 · 5500 · 8200 · 11 700'],['Coupe hydraulique','Pipe cutter'],['Coupe externe','5-5/8" à 8"']],en:[['Section mill','3600 · 5500 · 8200 · 11,700'],['Hydraulic cutter','Pipe cutter'],['External cutter','5-5/8" to 8"']]},cat:'Coupe'},
 {k:'mill',w:{fr:'FRAISER',en:'MILL'},t:{fr:'Fraisage & surforage',en:'Milling & washover'},d:{fr:'Détruire, usiner et dégager.',en:'Destroy, machine and clear.'},c:{fr:[['Junk mill','2-1/8" à 17-3/8"'],['Taper mill','2-1/2" à 18-1/2"'],['Economill','3-3/4" à 12-1/8"'],['Washover shoe','2-9/16" à 13-3/8"']],en:[['Junk mill','2-1/8" to 17-3/8"'],['Taper mill','2-1/2" to 18-1/2"'],['Economill','3-3/4" to 12-1/8"'],['Washover shoe','2-9/16" to 13-3/8"']]},cat:'Fraisage & surforage'},
 {k:'cln',w:{fr:'NETTOYER',en:'CLEAN'},t:{fr:'Nettoyage',en:'Cleaning'},d:{fr:'Préparer et nettoyer le puits.',en:'Prepare and clean the well.'},c:{fr:[['Casing scraper','3-5/8" à 7-7/8"'],['Impression block','2-1/8" à 13-1/2"'],['Junk basket','3-1/2" à 13-3/8"'],['RCJB','5-5/8" à 17"']],en:[['Casing scraper','3-5/8" to 7-7/8"'],['Impression block','2-1/8" to 13-1/2"'],['Junk basket','3-1/2" to 13-3/8"'],['RCJB','5-5/8" to 17"']]},cat:'Nettoyage'},
 {k:'rea',w:{fr:'ALÉSER',en:'REAM'},t:{fr:'Alésage',en:'Reaming'},d:{fr:'Élargir et recalibrer le trou.',en:'Open up and re-gauge the hole.'},c:{fr:[['RTU','DTS 350 · 5700 · 8200'],['DTU','5700 à 18 000'],['Master Driller','8200 · 14 000'],['Hole opener','14-3/4"']],en:[['RTU','DTS 350 · 5700 · 8200'],['DTU','5700 to 18,000'],['Master Driller','8200 · 14,000'],['Hole opener','14-3/4"']]},cat:'Alésage'},
 {k:'jar',w:{fr:'BATTRE',en:'JAR'},t:{fr:'Battage & impact',en:'Jarring & impact'},d:{fr:'Libérer les garnitures coincées.',en:'Free stuck strings.'},c:{fr:[['Coulisse','3-1/8" à 8"'],['Intensifier','3-1/8" à 6-1/2"'],['Safety joint','3-1/2" à 8"'],['Bumper sub','3-1/2" à 8"']],en:[['Jar','3-1/8" to 8"'],['Intensifier','3-1/8" to 6-1/2"'],['Safety joint','3-1/2" to 8"'],['Bumper sub','3-1/2" to 8"']]},cat:'Battage & impact'}];
const UI={fr:{fish:'Fishing & Workover',home:'Accueil',cat:'Catalogue',h1:'Chaque outil,<br><span>de près.</span>',sub:"3 500 outils de fishing, de maintenance et d'abandon de puits, prêts à partir de Lons.",hint:'FAITES DÉFILER ↓',tip:'VISUELS 3D ILLUSTRATIFS',btn:'Voir dans le catalogue →',o1:'Un outil à repêcher, couper, fraiser ?',o2:'Opérateurs et outils prêts à être déployés partout, depuis notre base de Lons.',o3:'Demander une offre →'},
 en:{fish:'Fishing & Workover',home:'Home',cat:'Catalogue',h1:'Every tool,<br><span>up close.</span>',sub:'3,500 tools for fishing, well maintenance and well abandonment, ready to ship from Lons.',hint:'SCROLL ↓',tip:'ILLUSTRATIVE 3D VISUALS',btn:'See in the catalogue →',o1:'Need to fish, cut or mill?',o2:'Operators and tools ready to deploy anywhere, from our base in Lons.',o3:'Request a quote →'}};
const story=document.getElementById('story'),big=document.getElementById('big'),info=document.getElementById('info'),rail=document.getElementById('rail');
let lang=(document.documentElement.lang||'fr'),cur=-1,sc=null;
try{sc=createGallery(THREE,document.getElementById('gl'),{})}catch(e){console.warn('3D indisponible',e)}
SC.forEach((s,i)=>{const b=document.createElement('button');b.innerHTML='<i></i><span></span>';b.onclick=()=>scrollTo({top:story.offsetTop+(story.offsetHeight-innerHeight)*(i/(SC.length-1)+(i==0?.001:0)),behavior:'smooth'});rail.appendChild(b)});
const NS='http://www.w3.org/2000/svg',wrot=document.getElementById('wrot'),slices=[],labels=[];
(function(){const n=SC.length,a=2*Math.PI/n,R=470,r0=70;SC.forEach((s,i)=>{const c=-Math.PI/2+i*a,a0=c-a/2,a1=c+a/2,P=(r,t)=>(r*Math.cos(t)).toFixed(1)+' '+(r*Math.sin(t)).toFixed(1);
 const path=document.createElementNS(NS,'path');path.setAttribute('d','M'+P(r0,a0)+' L'+P(R,a0)+' A'+R+' '+R+' 0 0 1 '+P(R,a1)+' L'+P(r0,a1)+' A'+r0+' '+r0+' 0 0 0 '+P(r0,a0)+'Z');path.setAttribute('class','sl');wrot.appendChild(path);
 const t=document.createElementNS(NS,'text');t.setAttribute('transform','rotate('+(c*180/Math.PI+90)+') translate(0,'+(-R+62)+')');wrot.appendChild(t);slices.push(path);labels.push(t)})})();
function setLang(l){lang=l;document.documentElement.lang=l;document.querySelectorAll('[data-i]').forEach(e=>{const v=UI[l][e.dataset.i];if(v!==undefined)e.innerHTML=v});document.querySelectorAll('.lang button').forEach(b=>b.classList.toggle('on',b.dataset.l===l));
 [...rail.children].forEach((b,i)=>b.querySelector('span').textContent=String(i+1).padStart(2,'0')+' '+SC[i].t[l]);labels.forEach((t,i)=>t.textContent=SC[i].t[l].split(' ')[0]);const c=cur;cur=-1;show(c<0?0:c)}
function show(i){if(i===cur)return;const first=cur<0;cur=i;const s=SC[i];
 const apply=()=>{big.textContent=s.w[lang];document.getElementById('num').textContent=String(i+1).padStart(2,'0')+' / '+String(SC.length).padStart(2,'0');document.getElementById('ttl').textContent=s.t[lang];document.getElementById('dsc').textContent=s.d[lang];
  document.getElementById('chips').innerHTML=s.c[lang].slice(0,3).map(c=>'<span>'+c[0]+' <em>'+c[1]+'</em></span>').join('');document.getElementById('cta').href='enedril-maquette.html#catalogue';big.classList.remove('out');info.classList.remove('out')};
 if(first){apply()}else{big.classList.add('out');info.classList.add('out');setTimeout(()=>{apply();big.classList.remove('gl');void big.offsetWidth;big.classList.add('gl')},260)}document.getElementById('sysn').textContent=(lang==='fr'?'OUTIL ':'TOOL ')+String(i+1).padStart(2,'0')+'/'+String(SC.length).padStart(2,'0');
 [...rail.children].forEach((b,k)=>b.classList.toggle('on',k===i));slices.forEach((p,k)=>p.classList.toggle('on',k===i))}
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>setLang(b.dataset.l));
let tgt=0,sm=0;function tick(){const r=story.getBoundingClientRect(),tot=story.offsetHeight-innerHeight,p=Math.min(1,Math.max(0,-r.top/tot));tgt=p;sm+=(tgt-sm)*.12;if(sc)sc.setProgress(sm);document.getElementById('gmk').style.top=(sm*100)+'%';document.getElementById('grd').style.top=(sm*100)+'%';document.getElementById('grd').textContent=Math.round(sm*3000).toLocaleString('fr-FR')+' m';document.getElementById('sysa').textContent='ROT '+String(Math.round((sm*720)%360)).padStart(3,'0')+'°';wrot.setAttribute('transform','rotate('+(-sm*(SC.length-1)*360/SC.length).toFixed(2)+')');
 const f=sm*(SC.length-1),idx=Math.round(f);show(Math.min(SC.length-1,Math.max(0,idx)));[...rail.children].forEach((b,k)=>b.querySelector('i').style.width=(k<idx?100:k===idx?Math.min(100,(1-Math.abs(f-k))*100):0)+'%');requestAnimationFrame(tick)}
setLang(new URLSearchParams(location.search).get('lang')==='en'?'en':'fr');tick();
</script></body></html>'''
open('../enedril-page-outils.html', 'w', encoding='utf8').write(html.replace('__THREE__', THREE).replace('__CORE__', core))
print('ok')
