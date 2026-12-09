// Composant Framer : outil de fond de puits 3D piloté par le scroll (FR / EN).
// Framer > Assets > Code > New component > coller ce fichier. Placer le composant en pleine largeur dans la page.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

// Scène 3D pilotée par le scroll : un outil de fond de puits qui s'assemble, s'éclate, puis se recompose.
// createScene(THREE, container, opts) -> { setProgress(p 0..1), setLang('fr'|'en'), destroy() }
function createScene(THREE, container, opts) {
  const BLUE = 0x2563d6, DEEP = 0x0a2a5e, BLACK = 0x0d0f12, STEEL = 0x9aa7b5, CYAN = 0x00aeef;
  const W = () => container.clientWidth || 800, H = () => container.clientHeight || 600;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(W(), H());
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  container.appendChild(renderer.domElement); renderer.domElement.style.cssText = 'display:block;width:100%;height:100%';
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(32, W() / H(), 0.1, 100);
  scene.add(new THREE.HemisphereLight(0xdfeaff, 0x1a2a44, 1.1));
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(CYAN, 1.4); rim.position.set(-5, 2, -4); scene.add(rim);
  // environnement simple pour les reflets métalliques
  const pm = new THREE.PMREMGenerator(renderer), envS = new THREE.Scene();
  const eg = new THREE.SphereGeometry(10, 32, 16), ec = []; for (let i = 0; i < eg.attributes.position.count; i++) { const y = eg.attributes.position.getY(i) / 10; const c = new THREE.Color().setHSL(0.6, 0.35, 0.25 + 0.55 * Math.max(0, y)); ec.push(c.r, c.g, c.b) }
  eg.setAttribute('color', new THREE.Float32BufferAttribute(ec, 3)); envS.add(new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  scene.environment = pm.fromScene(envS).texture;
  const M = (color, metal, rough) => new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough });
  const mBlue = M(BLUE, 0.55, 0.32), mBlack = M(BLACK, 0.7, 0.35), mSteel = M(STEEL, 0.9, 0.35), mDeep = M(DEEP, 0.6, 0.4), mCarb = M(0xc9a64a, 0.8, 0.3);
  const lathe = (pts, mat) => { const g = new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), 64); const m = new THREE.Mesh(g, mat); m.rotation.z = -Math.PI / 2; return m };   // axe de l'outil = X
  const thread = (r, len, mat) => { const g = new THREE.Group(); const n = 14; for (let i = 0; i < n; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(r, 0.035, 8, 48), mat); t.rotation.y = Math.PI / 2; t.position.x = -len / 2 + (i + .5) * len / n; g.add(t) } g.add(lathe([[0, -len / 2], [r * .95, -len / 2], [r * .95, len / 2], [0, len / 2]], mat)); return g };
  // segments : de gauche (haut de la garniture) à droite (fond)
  const parts = [];
  const add = (obj, len, key, label) => { parts.push({ obj, len, key, label }); scene.add(obj) };
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.55, 0], [.55, 1.6], [.46, 1.75], [.46, 2.2], [0, 2.2]], mBlue)); const t = thread(.38, .9, mSteel); t.position.x = -.4; g.add(t); add(g, 2.7, 'top', { fr: 'Raccord de tête', en: 'Top sub' }) }
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.52, 0], [.52, 1.8], [0, 1.8]], mBlue)); g.add(lathe([[0, 1.8], [.52, 1.8], [.38, 2.4], [.38, 3.4], [0, 3.4]], mBlack)); add(g, 3.4, 'xo', { fr: 'Crossover', en: 'Crossover' }) }
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.4, 0], [.4, 3.6], [0, 3.6]], mDeep)); for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.41, .04, 8, 48), mSteel); r.rotation.y = Math.PI / 2; r.position.x = .6 + i * .8; g.add(r) } add(g, 3.6, 'body', { fr: 'Corps de l’outil', en: 'Tool body' }) }
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.4, 0], [.4, 2.4], [0, 2.4]], mBlack)); for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(2, .12, .34), mBlue); b.position.x = 1.2; const w = new THREE.Group(); w.add(b); b.position.y = .55; w.rotation.x = i * Math.PI / 2; g.add(w) } add(g, 2.4, 'stab', { fr: 'Stabilisateur', en: 'Stabilizer' }) }
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.4, 0], [.4, 1.2], [.55, 1.5], [.55, 2.4], [.3, 2.8], [0, 2.9]], mSteel)); for (let i = 0; i < 12; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(.28, .14, .16), mCarb); const a = i / 12 * Math.PI * 2; c.position.set(2.1, Math.cos(a) * .55, Math.sin(a) * .55); c.rotation.x = -a; g.add(c) } add(g, 2.9, 'mill', { fr: 'Fraise carbure', en: 'Carbide mill' }) }
  const GAP0 = 0.04, GAP1 = 1.6, total0 = parts.reduce((s, p) => s + p.len, 0) + GAP0 * (parts.length - 1);
  const root = new THREE.Group(); parts.forEach(p => root.add(p.obj)); scene.add(root);
  // étiquettes HTML
  const labels = parts.map(p => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;font:600 12px/1 "Ubuntu Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:#eaf2fa;padding:6px 9px;border:1px solid rgba(0,174,239,.7);background:rgba(8,32,63,.72);border-radius:3px;white-space:nowrap;opacity:0;transition:opacity .25s'; container.appendChild(d); return d });
  container.style.position = container.style.position || 'relative';
  let lang = opts && opts.lang || 'fr', prog = 0;
  const ease = t => t * t * (3 - 2 * t), clamp = (a, b, x) => Math.min(b, Math.max(a, x)), seg = (a, b, x) => ease(clamp(0, 1, (x - a) / (b - a)));
  const v = new THREE.Vector3();
  function frame() {
    const p = prog;
    const intro = seg(0, .18, p), explode = seg(.22, .52, p) - seg(.72, .92, p), zoomOut = seg(.52, .72, p) - seg(.72, .92, p);
    const gap = GAP0 + (GAP1 - GAP0) * explode, tot = parts.reduce((s, q) => s + q.len, 0) + gap * (parts.length - 1);
    let x = -tot / 2; const centers = [];
    parts.forEach((q, i) => { const slide = (1 - intro) * (i % 2 ? 9 : -9); q.obj.position.set(x + slide, (1 - intro) * (i % 2 ? 2 : -2), 0); q.obj.rotation.x = (1 - intro) * 2 + explode * (i * .35); centers.push(x + q.len / 2); x += q.len + gap });
    root.rotation.y = -.55 + p * 1.4 + (1 - intro) * .6; root.rotation.z = -.12 + explode * .1;
    const aspect = W() / H(), th = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
    const dist = (tot / 2 * 1.18) / (th * Math.min(aspect, 2.4));                      // tout l'outil tient dans la largeur
    const f = seg(.5, .66, p) * (1 - seg(.72, .86, p));                                  // zoom sur le crossover (phase 3)
    const cx = centers[1] * f, d = dist * (1 - .6 * f), up = 1.1 * (1 - f) + .2 * f;
    root.position.y = up; cam.position.set(cx, up + .8, d); cam.lookAt(cx, up, 0);
    cam.updateProjectionMatrix();
    parts.forEach((q, i) => { v.set(centers[i], .9, 0); root.localToWorld(v); v.project(cam); const on = explode > .55 || (f > .3 && i === 1); labels[i].style.opacity = on ? 1 : 0; labels[i].textContent = q.label[lang]; labels[i].style.transform = `translate(${((v.x + 1) / 2 * W()).toFixed(0)}px,${((1 - v.y) / 2 * H() - 40).toFixed(0)}px) translate(-50%,0)` });
    renderer.render(scene, cam);
  }
  let raf = 0, dirty = true; const loop = () => { raf = requestAnimationFrame(loop); if (dirty) { frame(); dirty = false } }; loop();
  const ro = new ResizeObserver(() => { renderer.setSize(W(), H()); cam.aspect = W() / H(); dirty = true }); ro.observe(container);
  return { setProgress(x) { prog = clamp(0, 1, x); dirty = true }, setLang(l) { lang = l; dirty = true }, destroy() { cancelAnimationFrame(raf); ro.disconnect(); renderer.dispose(); labels.forEach(l => l.remove()); renderer.domElement.remove() } };
}

const STEPS = [{"fr": ["Un outil, des pièces maîtrisées", "Chaque outil est assemblé, inspecté et réparé dans notre atelier de Lons."], "en": ["One tool, fully controlled parts", "Every tool is assembled, inspected and repaired in our Lons workshop."]}, {"fr": ["On le démonte pièce par pièce", "Raccords, crossover, corps, stabilisateur, fraise : tout est traçable et remplaçable."], "en": ["Taken apart piece by piece", "Top sub, crossover, body, stabilizer, mill: every part is traceable and replaceable."]}, {"fr": ["Le détail qui fait la différence", "Connexions REG, IF, EU : nous adaptons l’outil à votre garniture."], "en": ["The detail that matters", "REG, IF and EU connections: we adapt the tool to your string."]}, {"fr": ["Prêt pour le puits", "Stock de 2 500 outils, équipes mobilisables sous 24/48h."], "en": ["Ready for the well", "2,500 tools in stock, crews ready within 24/48h."]}]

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
