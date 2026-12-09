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
  // BHA, de gauche (haut, vers la garniture) à droite (fond) : XO, drill collar, stabilisateur, section mill, taper mill
  const parts = [];
  const add = (obj, len, label, sub) => { parts.push({ obj, len, label, sub }); scene.add(obj) };
  const pin = (g, len, L) => { const t = thread(.3, .7, mSteel); t.position.x = L + .35; g.add(t) };            // filetage mâle vers le fond
  const knives = [];
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.5, 0], [.5, 1.1], [.36, 1.7], [.36, 2.3], [0, 2.3]], mBlue)); g.children[0].material = mBlue;
    const b = lathe([[0, 1.1], [.5, 1.1], [.36, 1.7], [.36, 2.3], [0, 2.3]], mBlack); g.add(b); pin(g, 0, 2.3); add(g, 2.3, { fr: 'Crossover', en: 'Crossover' }, '6-5/8" REG Pin × 4-1/2" IF Box') }
  { const g = new THREE.Group(); g.add(lathe([[0, 0], [.5, 0], [.5, 5.6], [0, 5.6]], mDeep)); for (const x of [.25, 5.35]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.505, .03, 8, 48), mSteel); r.rotation.y = Math.PI / 2; r.position.x = x; g.add(r) } pin(g, 0, 5.6); add(g, 5.6, { fr: 'Masse-tige (drill collar)', en: 'Drill collar' }, '6-5/8" REG Pin × Box') }
  // Stabilisateur : corps bleu, zone centrale renflée avec 4 lames hélicoïdales rechargées (carbure, gris clair)
  { const g = new THREE.Group(), bl = M(0x1f4fd1, .45, .35), hf = M(0xd5d9de, .6, .55);
    g.add(lathe([[0, 0], [.4, 0], [.4, 3.2], [0, 3.2]], bl)); g.add(lathe([[.4, .9], [.55, 1.15], [.55, 2.05], [.4, 2.3]], bl));
    for (let k = 0; k < 4; k++) for (let i = 0; i < 24; i++) { const t = i / 23, a = k * Math.PI / 2 + t * 1.1, x = .95 + t * 1.3, r = .48 + .1 * Math.sin(Math.PI * t) ** .5, seg = new THREE.Mesh(new THREE.BoxGeometry(.2, .08, .24), (i % 6 < 4) ? hf : bl); seg.position.set(x, Math.cos(a) * r, Math.sin(a) * r); seg.rotation.x = -a; seg.rotation.z = .35; g.add(seg) }
    pin(g, 0, 3.2); add(g, 3.2, { fr: 'Stabilisateur', en: 'Stabilizer' }, '6-5/8" REG Pin') }
  // Section Mill : corps bleu étagé, couteaux triangulaires gris articulés en tête, plaques carbure beige et boulons (d'après les visuels)
  { const g = new THREE.Group(), bl = M(0x2b86cf, .45, .32), win = M(0x15181b, .5, .6), kn = M(0xaeb6bf, .85, .35), cb = M(0xb59a74, .35, .9), dk = M(0x2a2f35, .8, .4);
    g.add(lathe([[0, 0], [.46, 0], [.46, 1.2], [.52, 1.3], [.52, 3.45], [.46, 3.6], [0, 3.6]], bl));
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(1.6, 0); sh.lineTo(1.7, .6); sh.lineTo(.3, .08); sh.closePath();
    const kg = new THREE.ExtrudeGeometry(sh, { depth: .16, bevelEnabled: false }); kg.translate(0, 0, -.08);
    for (let i = 0; i < 3; i++) { const w = new THREE.Group(); w.rotation.x = i * Math.PI * 2 / 3;
      const slot = new THREE.Mesh(new THREE.BoxGeometry(1.5, .05, .24), win); slot.position.set(1.9, .525, 0); w.add(slot);
      const pv = new THREE.Group(), k = new THREE.Mesh(kg, kn); pv.add(k); pv.position.set(1.15, .5, 0); w.add(pv); knives.push(pv);
      const pad = new THREE.Mesh(new THREE.BoxGeometry(.8, .05, .3), cb); const wp = new THREE.Group(); wp.rotation.x = Math.PI / 3; pad.position.set(3.0, .53, 0); wp.add(pad); w.add(wp);
      for (const bx of [2.4, 2.65]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.045, .045, .06, 12), dk); b.position.set(bx, .53, 0); w.add(b) }
      g.add(w) }
    pin(g, 0, 3.6); add(g, 3.6, { fr: 'Section Mill 11 700 · couteaux', en: 'Section Mill 11 700 · knives' }, '6-5/8" REG Pin') }
  // Taper Mill : arbre noir, bague dorée, tête conique fendue en 5 pétales matricés dorés (d'après les visuels)
  { const g = new THREE.Group(), bk = M(0x15181c, .6, .4), au = new THREE.MeshStandardMaterial({ color: 0xd9aa3c, metalness: .55, roughness: .8, flatShading: true, side: THREE.DoubleSide });
    g.add(lathe([[0, 0], [.4, 0], [.4, 1.2], [.46, 1.3], [.46, 1.5], [0, 1.5]], bk));
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.47, .05, 10, 48), au); ring.rotation.y = Math.PI / 2; ring.position.x = 1.45; g.add(ring);
    g.add(lathe([[0, 1.5], [.4, 1.5], [.3, 3.2], [.08, 3.9], [0, 3.9]], bk));
    const prof = [[.52, 1.5], [.56, 1.9], [.5, 2.5], [.34, 3.3], [.16, 3.85], [.1, 3.92], [.05, 3.9], [.22, 3.3], [.38, 2.5], [.44, 1.9], [.4, 1.5]].map(p => new THREE.Vector2(p[0], p[1]));
    for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.LatheGeometry(prof, 10, i * Math.PI * 2 / 5, Math.PI * 2 / 5 * .62), au); m.rotation.z = -Math.PI / 2; g.add(m) }
    add(g, 3.9, { fr: 'Taper Mill', en: 'Taper mill' }, '6-5/8" REG Pin') }
  const GAP0 = 0.04, GAP1 = 1.6, total0 = parts.reduce((s, p) => s + p.len, 0) + GAP0 * (parts.length - 1);
  const root = new THREE.Group(); parts.forEach(p => root.add(p.obj)); scene.add(root);
  // étiquettes HTML
  const labels = parts.map((p, pi) => { const d = document.createElement('div'); d.onclick = () => { opts && opts.onPick && opts.onPick(pi) }; d.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;cursor:pointer;font:600 12px/1 "Ubuntu Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:#eaf2fa;padding:6px 9px;border:1px solid rgba(0,174,239,.7);background:rgba(8,32,63,.72);border-radius:3px;white-space:nowrap;text-align:center;line-height:1.35;opacity:0;transition:opacity .25s'; container.appendChild(d); return d });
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
    const open = seg(.56, .7, p) * (1 - seg(.74, .84, p)); knives.forEach(k => { k.rotation.z = open * 1.25 });
    root.rotation.y = -.55 + p * 1.4 + (1 - intro) * .6; root.rotation.z = -.12 + explode * .1;
    const aspect = W() / H(), th = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
    const dist = (tot / 2 * 1.18) / (th * Math.min(aspect, 2.4));                      // tout l'outil tient dans la largeur
    const f = seg(.5, .66, p) * (1 - seg(.72, .86, p));                                  // zoom sur le crossover (phase 3)
    const cx = centers[3] * f, d = dist * (1 - .6 * f), up = 1.1 * (1 - f) + .2 * f;
    root.position.y = up; cam.position.set(cx, up + .8, d); cam.lookAt(cx, up, 0);
    cam.updateProjectionMatrix();
    parts.forEach((q, i) => { v.set(centers[i], .9, 0); root.localToWorld(v); v.project(cam); const on = explode > .55 || (f > .3 && i === 3); labels[i].style.opacity = on ? 1 : 0; labels[i].style.pointerEvents = on ? 'auto' : 'none'; labels[i].innerHTML = '<b style="font-weight:700">' + q.label[lang] + '</b><br><span style="color:#00aeef;font-weight:500">' + q.sub + '</span>'; labels[i].style.transform = `translate(${((v.x + 1) / 2 * W()).toFixed(0)}px,${((1 - v.y) / 2 * H() - (i % 2 ? 40 : 78)).toFixed(0)}px) translate(-50%,0)` });
    renderer.render(scene, cam);
  }
  let raf = 0, dirty = true; const loop = () => { raf = requestAnimationFrame(loop); if (dirty) { frame(); dirty = false } }; loop();
  const ro = new ResizeObserver(() => { renderer.setSize(W(), H()); cam.aspect = W() / H(); dirty = true }); ro.observe(container);
  return { setProgress(x) { prog = clamp(0, 1, x); dirty = true }, setLang(l) { lang = l; dirty = true }, destroy() { cancelAnimationFrame(raf); ro.disconnect(); renderer.dispose(); labels.forEach(l => l.remove()); renderer.domElement.remove() } };
}

const STEPS = [{"fr": ["Une BHA assemblée en atelier", "Crossover, drill collar, stabilisateur, section mill et taper mill : connexions 6-5/8" REG contrôlées avant départ."], "en": ["A BHA assembled in our workshop", "Crossover, drill collar, stabilizer, section mill and taper mill: 6-5/8" REG connections checked before dispatch."]}, {"fr": ["Chaque élément, traçable", "Du crossover 4-1/2" IF jusqu’à la taper mill, chaque pièce est identifiée et remplaçable."], "en": ["Every element, traceable", "From the 4-1/2" IF crossover to the taper mill, every part is identified and replaceable."]}, {"fr": ["Section Mill 11 700, couteaux sortis", "Les couteaux s’ouvrent au fond pour découper le tubage à la profondeur voulue."], "en": ["Section Mill 11 700, knives out", "The knives open downhole to cut the casing at the required depth."]}, {"fr": ["Prêt pour le puits", "Stock de 2 500 outils, équipes mobilisables sous 24/48h."], "en": ["Ready for the well", "2,500 tools in stock, crews ready within 24/48h."]}]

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
