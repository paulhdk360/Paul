# Remplace la photo du hero par l'animation « forage dirigé » (trépan PDC + moteur à bent housing + MWD) : python3 -I integrer_hero.py [three_src]
# Retire aussi l'ancienne section scroll « puits ». Relançable sans doublon.
import re, sys
THREE = sys.argv[1] if len(sys.argv) > 1 else 'https://unpkg.com/three@0.160.0/build/three.module.js'
core = open('core_motor.js').read()
css = '''<!-- hero3d:css:start --><style>
.hero-photo .h3d{position:absolute;inset:0;z-index:1}
.hero-photo .hero-tag{z-index:3}
.hero-photo::after{pointer-events:none;z-index:2}
</style><!-- hero3d:css:end -->'''
js = '''<!-- hero3d:js:start -->
<script type="module">
import * as THREE from "''' + THREE + '''";
''' + core + '''
const host=document.getElementById('hero3d'),hero=document.querySelector('.hero'),photo=document.querySelector('.hero-photo');
const getLang=()=>document.documentElement.lang==='en'?'en':'fr';
const TAG={fr:['Forage dirigé','Moteur de fond · bent housing · MWD'],en:['Directional drilling','Mud motor · bent housing · MWD']};
function tag(){const t=document.getElementById('hero-tag-t');if(t){const l=getLang();t.innerHTML='<b>'+TAG[l][0]+'</b>'+TAG[l][1]}}
let sc=null;try{sc=createMotor(THREE,host,{lang:getLang()})}catch(e){console.warn('3D indisponible',e)}
let hover=0,cur=0;const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
photo.addEventListener('pointerenter',()=>hover=.62);photo.addEventListener('pointerleave',()=>hover=0);
function tick(){const sp=Math.min(1,Math.max(0,scrollY/(hero.offsetHeight*.8))),target=RM?0:Math.max(sp,hover);cur+=(target-cur)*.08;if(sc)sc.setProgress(cur);requestAnimationFrame(tick)}tick();
tag();new MutationObserver(()=>{if(sc)sc.setLang(getLang());tag()}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
</script>
<!-- hero3d:js:end -->'''
p = '../enedril-maquette.html'; s = open(p).read()
# 1) retirer l'ancienne section puits
for k in ('css', 'html', 'js'): s = re.sub(r'<!-- puits:%s:start -->.*?<!-- puits:%s:end -->\n?' % (k, k), '', s, flags=re.S)
# 2) hero : canvas à la place de la photo (la photo reste dans le DOM, masquée)
if 'id="hero3d"' not in s:
    m = re.search(r'<div class="hero-photo"><img ([^>]*)>(<div class="hero-tag">.*?</div>)</div>', s, flags=re.S)
    assert m, 'bloc hero-photo introuvable'
    new = '<div class="hero-photo"><img ' + m.group(1) + ' style="display:none"><div class="h3d" id="hero3d" role="img" aria-label="Ensemble de forage dirigé : trépan PDC, moteur de fond à bent housing, MWD"></div><div class="hero-tag" id="hero-tag-t"></div></div>'
    s = s.replace(m.group(0), new, 1)
for k in ('css', 'js'): s = re.sub(r'<!-- hero3d:%s:start -->.*?<!-- hero3d:%s:end -->\n?' % (k, k), '', s, flags=re.S)
s = s.replace('<section class="hero"', css + '\n<section class="hero"', 1)
s = s.rstrip('\n') + '\n' + js + '\n'
open(p, 'w').write(s); print('ok')
