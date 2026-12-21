# Génère ScrollTool.tsx (composant Framer) et demo.html à partir de core.js : python3 -I build.py
core = open('core.js').read()
STEPS = [
 ("Une BHA assemblée en atelier", "A BHA assembled in our workshop", "Crossover, drill collar, stabilisateur, section mill et taper mill : connexions 6-5/8\" REG contrôlées avant départ.", "Crossover, drill collar, stabilizer, section mill and taper mill: 6-5/8\" REG connections checked before dispatch."),
 ("Chaque élément, traçable", "Every element, traceable", "Du crossover 4-1/2\" IF jusqu’à la taper mill, chaque pièce est identifiée et remplaçable.", "From the 4-1/2\" IF crossover to the taper mill, every part is identified and replaceable."),
 ("Section Mill 11 700, couteaux sortis", "Section Mill 11 700, knives out", "Les couteaux s’ouvrent au fond pour découper le tubage à la profondeur voulue.", "The knives open downhole to cut the casing at the required depth."),
 ("Prêt pour le puits", "Ready for the well", "Stock de 2 500 outils, équipes mobilisables sous 24/48h.", "2,500 tools in stock, crews ready within 24/48h.")]
tsx = '''// Composant Framer : outil de fond de puits 3D piloté par le scroll (FR / EN).
// Framer > Assets > Code > New component > coller ce fichier. Placer le composant en pleine largeur dans la page.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

''' + core + '''
const STEPS = ''' + repr([{"fr": [a, c], "en": [b, d]} for a, b, c, d in STEPS]).replace("'", '"') + '''

export default function ScrollTool(props: { lang: "fr" | "en"; hauteur: number; fond: string; texte: string; accent: string }) {
    const wrap = React.useRef<HTMLDivElement>(null)
    const view = React.useRef<HTMLDivElement>(null)
    const scene = React.useRef<any>(null)
    const [step, setStep] = React.useState(0)
    React.useEffect(() => {
        if (!view.current) return
        scene.current = createScene(THREE, view.current, { lang: props.lang })
        const on = () => {
            const r = wrap.current!.getBoundingClientRect()
            const p = Math.min(1, Math.max(0, -r.top / (r.height - window.innerHeight)))
            scene.current.setProgress(p); setStep(Math.min(3, Math.floor(p * 4)))
        }
        on(); window.addEventListener("scroll", on, { passive: true }); window.addEventListener("resize", on)
        return () => { window.removeEventListener("scroll", on); window.removeEventListener("resize", on); scene.current.destroy() }
    }, [])
    React.useEffect(() => { scene.current && scene.current.setLang(props.lang) }, [props.lang])
    const s = STEPS[step][props.lang]
    return (
        <div ref={wrap} style={{ height: `${props.hauteur}vh`, width: "100%", position: "relative", background: props.fond }}>
            <div style={{ position: "sticky", top: 0, height: "100vh", overflow: "hidden" }}>
                <div ref={view} style={{ position: "absolute", inset: 0 }} />
                <div style={{ position: "absolute", left: "6%", bottom: "9%", maxWidth: 520, color: props.texte, fontFamily: "'Barlow Condensed', sans-serif" }}>
                    <div style={{ color: props.accent, fontFamily: "'Ubuntu Mono', monospace", fontSize: 13, letterSpacing: ".12em" }}>0{step + 1} / 04</div>
                    <h2 style={{ margin: "8px 0", fontSize: "clamp(32px,5vw,60px)", lineHeight: 1.02, fontWeight: 600 }}>{s[0]}</h2>
                    <p style={{ margin: 0, fontFamily: "'Barlow', sans-serif", fontSize: 17, lineHeight: 1.5, opacity: .85 }}>{s[1]}</p>
                </div>
            </div>
        </div>
    )
}
ScrollTool.defaultProps = { lang: "fr", hauteur: 450, fond: "#08203F", texte: "#EAF2FA", accent: "#00AEEF" }
addPropertyControls(ScrollTool, {
    lang: { type: ControlType.Enum, title: "Langue", options: ["fr", "en"], optionTitles: ["Français", "English"] },
    hauteur: { type: ControlType.Number, title: "Hauteur (vh)", min: 250, max: 800, step: 50 },
    fond: { type: ControlType.Color, title: "Fond" },
    texte: { type: ControlType.Color, title: "Texte" },
    accent: { type: ControlType.Color, title: "Accent" },
})
'''
open('ScrollTool.tsx', 'w').write(tsx)
import json
def demo(three_src):
    return '''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Enedril · animation scroll</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=Barlow:wght@400&family=Ubuntu+Mono&display=swap">
<style>body{margin:0;background:#08203F;color:#EAF2FA;font-family:Barlow,sans-serif}.pre{height:70vh;display:grid;place-items:center;text-align:center;font:600 clamp(32px,6vw,72px)/1 'Barlow Condensed'}
#wrap{height:450vh;position:relative}#stick{position:sticky;top:0;height:100vh;overflow:hidden}#view{position:absolute;inset:0}
#txt{position:absolute;left:6%;bottom:9%;max-width:520px}#txt small{color:#00AEEF;font:13px 'Ubuntu Mono';letter-spacing:.12em}#txt h2{margin:8px 0;font:600 clamp(32px,5vw,60px)/1.02 'Barlow Condensed'}#txt p{margin:0;font-size:17px;line-height:1.5;opacity:.85}
.lang{position:fixed;top:16px;right:16px;z-index:9;display:flex;gap:4px}.lang button{background:#0c2d57;color:#eaf2fa;border:1px solid #1e4373;padding:6px 12px;cursor:pointer;font:600 13px 'Ubuntu Mono'}.lang button[aria-pressed=true]{background:#00aeef;color:#08203f}</style></head><body>
<div class="lang"><button data-l="fr" aria-pressed="true">FR</button><button data-l="en" aria-pressed="false">EN</button></div>
<div class="pre" id="pre">Faites défiler ↓</div><div id="wrap"><div id="stick"><div id="view"></div><div id="txt"><small></small><h2></h2><p></p></div></div></div><div class="pre">Enedril</div>
<script type="module">
import * as THREE from "''' + three_src + '''";
''' + core + '''
const STEPS=''' + json.dumps([{"fr": [a, c], "en": [b, d]} for a, b, c, d in STEPS], ensure_ascii=False) + ''';
let lang='fr',step=-1;const sc=createScene(THREE,document.getElementById('view'),{lang});
const t=document.getElementById('txt'),w=document.getElementById('wrap');
function paint(){const s=STEPS[Math.max(0,step)][lang];t.querySelector('small').textContent='0'+(Math.max(0,step)+1)+' / 04';t.querySelector('h2').textContent=s[0];t.querySelector('p').textContent=s[1];document.getElementById('pre').textContent=lang==='fr'?'Faites défiler ↓':'Scroll down ↓'}
function on(){const r=w.getBoundingClientRect(),p=Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)));sc.setProgress(p);const s=Math.min(3,Math.floor(p*4));if(s!==step){step=s;paint()}}
addEventListener('scroll',on,{passive:true});addEventListener('resize',on);on();paint();
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>{lang=b.dataset.l;sc.setLang(lang);document.documentElement.lang=lang;document.querySelectorAll('.lang button').forEach(x=>x.setAttribute('aria-pressed',x===b));paint()});
window.__sc=sc;
</script></body></html>'''
open('demo.html', 'w').write(demo('https://unpkg.com/three@0.160.0/build/three.module.js'))
open('/tmp/claude-0/s/185617939514/scratchpad/demo_local.html', 'w').write(demo('./w/node_modules/three/build/three.module.js'))
