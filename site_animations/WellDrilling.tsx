// Composant Framer : forage dirigé 3D piloté par le scroll (FR / EN). Coller dans Framer > Assets > Code > New component.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

// Forage dirigé piloté par le scroll : coupe verticale d'un puits (vertical, kick-off, courbe, palier horizontal dans le réservoir).
// createWell(THREE, container, opts) -> { setProgress(p), setLang(l), destroy() } ; opts.onData({tvd, inc, md}) à chaque image.
function createWell(THREE, container, opts) {
  const W = () => container.clientWidth || 800, H = () => container.clientHeight || 600;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(W(), H());
  container.appendChild(renderer.domElement); renderer.domElement.style.cssText = 'display:block;width:100%;height:100%';
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, W() / H(), .1, 100);
  scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x1a2a44, 1.3)); const key = new THREE.DirectionalLight(0xffffff, 1.8); key.position.set(3, 6, 8); scene.add(key);
  const M = (c, m, r, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, metalness: m, roughness: r }, o || {}));
  // ---- trajectoire : vertical -> courbe de montée en inclinaison -> horizontal
  const X0 = -5, KOP = 3.5, R = 3.6, HL = 6.5, pts = [];
  for (let i = 0; i <= 20; i++) pts.push(new THREE.Vector3(X0, -KOP * i / 20, 0));
  for (let i = 1; i <= 40; i++) { const a = i / 40 * Math.PI / 2; pts.push(new THREE.Vector3(X0 + R - R * Math.cos(a), -KOP - R * Math.sin(a), 0)) }
  const xe = X0 + R, ye = -KOP - R; for (let i = 1; i <= 30; i++) pts.push(new THREE.Vector3(xe + HL * i / 30, ye, 0));
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), N = 400;
  const tube = new THREE.TubeGeometry(curve, N, .055, 10, false), idxPer = 10 * 6;
  const mTube = M(0x00aeef, .2, .4, { emissive: 0x0077aa, emissiveIntensity: .8 }); const well = new THREE.Mesh(tube, mTube); scene.add(well);
  // ---- terrains
  const layers = [[0, -2.2, 0x3b3a2f], [-2.2, -4.6, 0x2c3a4a], [-4.6, -6.2, 0x23344d], [-6.2, -7.8, 0x0e5f86], [-7.8, -9.6, 0x1a2538]];
  layers.forEach(([a, b, c], i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(17, a - b, 1.6), M(c, 0, 1, i === 3 ? { emissive: 0x04506f, emissiveIntensity: .6, transparent: true, opacity: .92 } : {})); m.position.set(.5, (a + b) / 2, -.9); scene.add(m) });
  const grass = new THREE.Mesh(new THREE.BoxGeometry(17, .12, 1.7), M(0x2f7d4a, 0, .9)); grass.position.set(.5, .06, -.9); scene.add(grass);
  // ---- appareil de forage (derrick stylisé)
  const rig = new THREE.Group(), mr = M(0xe2231a, .3, .5);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(.06, .22, 2.6, 4, 1), mr); mast.position.y = 1.35; mast.rotation.y = Math.PI / 4; rig.add(mast);
  const crown = new THREE.Mesh(new THREE.BoxGeometry(.5, .16, .5), M(0xdfe6ee, .5, .4)); crown.position.y = 2.7; rig.add(crown);
  const sub = new THREE.Mesh(new THREE.BoxGeometry(1.5, .3, 1), M(0x42566e, .4, .6)); sub.position.y = .27; rig.add(sub);
  rig.position.set(X0 + .05, .12, -.2); scene.add(rig);
  // ---- tête de forage : trépan PDC (couronne dorée à lames et taillants, jupe bleue, queue grise) + collier MWD
  const head = new THREE.Group(), mbl = M(0x1f4fd1, .5, .35), mgr = M(0x8c9199, .7, .45), mgd = M(0xd8a847, .6, .45), mcu = M(0x1a1d22, .8, .35), mk = M(0x111418, .6, .4);
  const lt = (pts, mat) => { const m = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), 32), mat); m.rotation.z = -Math.PI / 2; return m };
  head.add(lt([[0, -.62], [.09, -.62], [.09, -.3], [0, -.3]], mgr));                                         // queue (pin)
  head.add(lt([[0, -.3], [.21, -.3], [.21, 0], [0, 0]], mbl));                                               // jupe bleue
  head.add(lt([[0, 0], [.21, 0], [.21, .1], [.17, .22], [.09, .29], [0, .31]], mgd));                        // couronne dorée
  for (let b = 0; b < 6; b++) { const a = b * Math.PI / 3, w = new THREE.Group(); w.rotation.x = a;
    const blade = new THREE.Mesh(new THREE.BoxGeometry(.3, .045, .07), mgd); blade.position.set(.15, .19, 0); blade.rotation.z = -.55; w.add(blade);
    for (let q = 0; q < 3; q++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, .03, 12), mcu), s = q / 2; c.position.set(.06 + s * .17, .225 - s * .13, .045); c.rotation.set(0, 0, -.55 - 1.4); w.add(c) }
    head.add(w) }
  const mwd = new THREE.Mesh(new THREE.CylinderGeometry(.16, .16, .5, 16), mk); mwd.rotation.z = Math.PI / 2; mwd.position.x = -.88; head.add(mwd);
  head.scale.setScalar(1.5);
  const glow = new THREE.PointLight(0x00aeef, 2.5, 3); glow.position.x = -.2; head.add(glow); scene.add(head);
  // impulsions MWD qui remontent le long du puits
  const pulses = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.16, .012, 6, 32), new THREE.MeshBasicMaterial({ color: 0x00aeef, transparent: true, opacity: 0 })); scene.add(r); pulses.push(r) }
  // ---- étiquettes
  const lab = (fr, en, u) => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;font:600 12px/1.35 "Ubuntu Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:#eaf2fa;padding:6px 9px;border:1px solid rgba(0,174,239,.7);background:rgba(8,32,63,.78);border-radius:3px;white-space:nowrap;opacity:0;transition:opacity .3s'; container.appendChild(d); return { d, fr, en, u } };
  const labels = [lab('KOP · début de la déviation', 'KOP · kick-off point', .26), lab('Montée en inclinaison', 'Build section', .5), lab('Cible · réservoir', 'Target · reservoir', .93)];
  const anchor = [new THREE.Vector3(X0, -KOP, 0), curve.getPointAt(.44), new THREE.Vector3(xe + HL * .9, ye, 0)];
  container.style.position = container.style.position || 'relative';
  let lang = opts && opts.lang || 'fr', prog = 0, act = true; const clamp = (a, b, x) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t);
  const total = curve.getLength(), v = new THREE.Vector3(), tmp = new THREE.Vector3(); const t0 = performance.now();
  function frame() {
    const t = clamp(0, 1, prog * 1.04), tt = ease(t) * .6 + t * .4;                          // avance légèrement ralentie aux extrémités
    well.geometry.setDrawRange(0, Math.max(0, Math.floor(tt * N)) * idxPer);
    const pos = curve.getPointAt(Math.max(.0001, tt)), tan = curve.getTangentAt(Math.max(.0001, tt));
    head.position.copy(pos); head.rotation.z = Math.atan2(tan.y, tan.x); head.visible = tt > .002;
    const incl = Math.acos(clamp(-1, 1, -tan.y)) * 180 / Math.PI, tvd = clamp(0, 1, -pos.y / (KOP + R)) * 3000, md = tt * total / (KOP + R) * 3000 * 1.25;
    if (opts && opts.onData) opts.onData({ tvd: Math.round(tvd / 10) * 10, inc: Math.round(incl), md: Math.round(md / 10) * 10 });
    // caméra : cadre large, puis suit la tête pendant la montée en inclinaison
    const follow = clamp(0, 1, (tt - .2) / .25) * (1 - clamp(0, 1, (tt - .88) / .12)), aspect = W() / H(), th = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
    const dWide = Math.max(10 / th / 2, 12.5 / (th * Math.min(aspect, 2.2)) / 2 * 1.12), d = dWide * (1 - .45 * follow);
    const cx = (1 - follow) * .6 + follow * pos.x * .7 + .3 * Math.sin(prog * 2), cy = (1 - follow) * -4.3 + follow * pos.y;
    cam.position.set(cx + 1.2 * (1 - follow), cy + .6, d); cam.lookAt(cx, cy, 0); cam.updateProjectionMatrix();
    // impulsions MWD (étape 3)
    const mw = clamp(0, 1, (tt - .45) / .1) * (1 - clamp(0, 1, (tt - .9) / .08)), tm = (performance.now() - t0) / 1000;
    pulses.forEach((r, i) => { const u = (tm * .35 + i / 4) % 1, pp = curve.getPointAt(Math.max(.0001, tt * (1 - u)));  const tg = curve.getTangentAt(Math.max(.0001, tt * (1 - u))); r.position.copy(pp); r.rotation.set(0, 0, Math.atan2(tg.y, tg.x)); r.rotation.y = Math.PI / 2; r.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), tg.clone().normalize()); r.scale.setScalar(1 + u * 1.4); r.material.opacity = mw * (1 - u) * .8 });
    labels.forEach((l, i) => { v.copy(anchor[i]).project(cam); l.d.style.opacity = (tt > l.u && tt < l.u + .5 + (i === 2 ? 1 : 0)) ? 1 : 0; l.d.textContent = lang === 'fr' ? l.fr : l.en; l.d.style.transform = `translate(${((v.x + 1) / 2 * W() + (i === 2 ? -40 : 24)).toFixed(0)}px,${((1 - v.y) / 2 * H() - (i === 1 ? -10 : 48)).toFixed(0)}px) translate(${i === 2 ? '-100%' : '0'},0)` });
    renderer.render(scene, cam);
  }
  let raf = 0, vis = true; const loop = () => { raf = requestAnimationFrame(loop); if (vis) frame() }; loop();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting }); io.observe(container);
  const ro = new ResizeObserver(() => { renderer.setSize(W(), H()); cam.aspect = W() / H() }); ro.observe(container);
  return { setProgress(x) { prog = clamp(0, 1, x) }, setLang(l) { lang = l }, destroy() { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); renderer.dispose(); labels.forEach(l => l.d.remove()); renderer.domElement.remove() } };
}

const STEPS = [{"fr": ["0°, on fore droit", "Le trou descend à la verticale jusqu’au point de départ de la déviation (KOP)."], "en": ["Drilling straight down", "The hole goes straight down to the kick-off point (KOP)."]}, {"fr": ["Kick-off : on construit l’angle", "Moteur de fond coudé et MWD : l’inclinaison monte progressivement et se mesure en continu."], "en": ["Kick-off: building the angle", "Bent-housing motor and MWD: inclination builds up gradually and is measured continuously."]}, {"fr": ["Le MWD guide le trou en temps réel", "Les impulsions de boue remontent inclinaison et azimut en surface pendant le forage."], "en": ["MWD steers the hole in real time", "Mud pulses send inclination and azimuth to surface while drilling."]}, {"fr": ["Cible atteinte", "Drain horizontal dans le réservoir, jusqu’à 3 000 m TVD et plus."], "en": ["Target reached", "Horizontal section in the reservoir, down to 3,000 m TVD and more."]}]
const LAB = { fr: ["Profondeur verticale (TVD)", "Inclinaison", "Profondeur forée (MD)", "Schéma illustratif"], en: ["True vertical depth (TVD)", "Inclination", "Measured depth (MD)", "Illustrative diagram"] }

export default function WellDrilling(props: { lang: "fr" | "en"; hauteur: number; fond: string; texte: string; accent: string }) {
    const wrap = React.useRef<HTMLDivElement>(null)
    const view = React.useRef<HTMLDivElement>(null)
    const scene = React.useRef<any>(null)
    const [step, setStep] = React.useState(0)
    const [d, setD] = React.useState({ tvd: 0, inc: 0, md: 0 })
    React.useEffect(() => {
        if (!view.current) return
        scene.current = createWell(THREE, view.current, { lang: props.lang, onData: (o: any) => setD((p) => (p.tvd === o.tvd && p.inc === o.inc && p.md === o.md ? p : o)) })
        const on = () => {
            const r = wrap.current!.getBoundingClientRect()
            const p = Math.min(1, Math.max(0, -r.top / (r.height - window.innerHeight)))
            scene.current.setProgress(p); setStep(Math.min(3, Math.floor(p * 4)))
        }
        on(); window.addEventListener("scroll", on, { passive: true }); window.addEventListener("resize", on)
        return () => { window.removeEventListener("scroll", on); window.removeEventListener("resize", on); scene.current.destroy() }
    }, [])
    React.useEffect(() => { scene.current && scene.current.setLang(props.lang) }, [props.lang])
    const s = STEPS[step][props.lang], L = LAB[props.lang]
    const box: React.CSSProperties = { background: "rgba(8,32,63,.78)", border: "1px solid rgba(0,174,239,.55)", borderRadius: 6, padding: "10px 14px", minWidth: 190 }
    const val: React.CSSProperties = { fontFamily: "'Barlow Condensed',sans-serif", fontSize: 28, fontWeight: 600, color: "#fff" }
    const lab: React.CSSProperties = { fontFamily: "'Ubuntu Mono',monospace", fontSize: 11, letterSpacing: ".12em", textTransform: "uppercase", color: props.accent }
    return (
        <div ref={wrap} style={{ height: `${props.hauteur}vh`, width: "100%", position: "relative", background: props.fond }}>
            <div style={{ position: "sticky", top: 0, height: "100vh", overflow: "hidden" }}>
                <div ref={view} style={{ position: "absolute", inset: 0 }} />
                <div style={{ position: "absolute", right: "4%", top: 110, display: "grid", gap: 10, pointerEvents: "none" }}>
                    <div style={box}><div style={lab}>{L[0]}</div><div style={val}>{d.tvd.toLocaleString(props.lang)} m</div></div>
                    <div style={box}><div style={lab}>{L[1]}</div><div style={val}>{d.inc}°</div></div>
                    <div style={box}><div style={lab}>{L[2]}</div><div style={val}>{d.md.toLocaleString(props.lang)} m</div></div>
                </div>
                <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: "46%", background: "linear-gradient(0deg,rgba(6,26,51,.94),transparent)", pointerEvents: "none" }} />
                <div style={{ position: "absolute", left: "6%", bottom: "9%", maxWidth: 540, color: props.texte, pointerEvents: "none" }}>
                    <div style={{ ...lab, fontSize: 13 }}>0{step + 1} / 04</div>
                    <h2 style={{ margin: "8px 0", fontFamily: "'Barlow Condensed',sans-serif", fontSize: "clamp(32px,5vw,58px)", lineHeight: 1.02, fontWeight: 600 }}>{s[0]}</h2>
                    <p style={{ margin: 0, fontFamily: "'Barlow',sans-serif", fontSize: 17, lineHeight: 1.5, opacity: .85 }}>{s[1]}</p>
                </div>
                <div style={{ position: "absolute", right: "4%", bottom: "9%", ...lab, color: "#9fb6ce" }}>{L[3]}</div>
            </div>
        </div>
    )
}
WellDrilling.defaultProps = { lang: "fr", hauteur: 450, fond: "#08203F", texte: "#EAF2FA", accent: "#00AEEF" }
addPropertyControls(WellDrilling, {
    lang: { type: ControlType.Enum, title: "Langue", options: ["fr", "en"], optionTitles: ["Français", "English"] },
    hauteur: { type: ControlType.Number, title: "Hauteur (vh)", min: 250, max: 800, step: 50 },
    fond: { type: ControlType.Color, title: "Fond" },
    texte: { type: ControlType.Color, title: "Texte" },
    accent: { type: ControlType.Color, title: "Accent" },
})
