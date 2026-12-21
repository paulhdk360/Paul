// Composant Framer : animation d'accueil « forage dirigé » (trépan PDC, moteur à bent housing réglable, MWD), FR / EN.
// Coller dans Framer > Assets > Code > New component, puis le placer à la place de la photo du hero.
// L'éclaté se déclenche au survol ou au scroll de la page ; l'ensemble tourne lentement au repos.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

// Ensemble de forage dirigé (trépan PDC, moteur de fond à bent housing réglable, MWD) : assemblage, éclaté, déviation du bent.
// createMotor(THREE, container, opts) -> { setProgress(p 0..1), setLang(l), destroy() } ; vertical, trépan vers le bas.
function createMotor(THREE, container, opts) {
  const W = () => container.clientWidth || 600, H = () => container.clientHeight || 600;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(W(), H());
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  container.appendChild(renderer.domElement); renderer.domElement.style.cssText = 'display:block;width:100%;height:100%';
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, W() / H(), .1, 100);
  scene.add(new THREE.HemisphereLight(0xdfeaff, 0x1a2a44, 1.1)); const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 6, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0x00aeef, 1.4); rim.position.set(-5, 2, -4); scene.add(rim);
  const pm = new THREE.PMREMGenerator(renderer), envS = new THREE.Scene(), eg = new THREE.SphereGeometry(10, 32, 16), ec = [];
  for (let i = 0; i < eg.attributes.position.count; i++) { const y = eg.attributes.position.getY(i) / 10; const c = new THREE.Color().setHSL(.6, .35, .25 + .55 * Math.max(0, y)); ec.push(c.r, c.g, c.b) }
  eg.setAttribute('color', new THREE.Float32BufferAttribute(ec, 3)); envS.add(new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide }))); scene.environment = pm.fromScene(envS).texture;
  const M = (c, m, r, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, metalness: m, roughness: r }, o || {}));
  const mBlue = M(0x1f4fd1, .5, .33), mDeep = M(0x0a2a5e, .6, .4), mBlack = M(0x111418, .65, .4), mSteel = M(0x9aa7b5, .9, .35), mGold = M(0xd8a847, .6, .45), mCut = M(0x1a1d22, .8, .35), mRub = M(0x23262b, .1, .85), mRed = M(0xe2231a, .4, .4);
  // cylindre d'axe Y (le haut de l'outil est +Y) de rayon r, de y0 à y1
  const cyl = (r, y0, y1, mat, r2) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r2 === undefined ? r : r2, y1 - y0, 40), mat); m.position.y = (y0 + y1) / 2; return m };
  const ring = (r, y, mat) => { const t = new THREE.Mesh(new THREE.TorusGeometry(r, .03, 8, 48), mat); t.rotation.x = Math.PI / 2; t.position.y = y; return t };
  const parts = [];                                                              // du haut vers le bas ; chaque pièce : y local de 0 (haut) à -len (bas)
  const add = (g, len, name, sub, bend) => { parts.push({ g, len, name, sub, bend }); scene.add(g) };
  // 1. MWD
  { const g = new THREE.Group(); g.add(cyl(.5, -3, 0, mBlack)); g.add(ring(.51, -.15, mSteel)); g.add(ring(.51, -2.85, mSteel)); const w = cyl(.2, -2.1, -.9, mBlue); w.material = mBlue; g.add(w); g.add(cyl(.5, -3, -2.6, mSteel, .5).clone());
    add(g, 3, { fr: 'MWD', en: 'MWD' }, { fr: 'Mesure en continu · 185 °C', en: 'Continuous survey · 185 °C' }) }
  // 2. Moteur de fond : section de puissance (stator caoutchouc, spires visibles)
  { const g = new THREE.Group(); g.add(cyl(.55, -4.6, 0, mDeep)); for (let i = 0; i < 14; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(.56, .045, 8, 40), mSteel); t.rotation.x = Math.PI / 2 + .35; t.position.y = -.3 - i * .3; g.add(t) } g.add(cyl(.5, 0, .0, mRub));
    add(g, 4.6, { fr: 'Moteur de fond', en: 'Mud motor' }, { fr: 'Section de puissance', en: 'Power section' }) }
  // 3. Bent housing réglable : bague graduée + coude
  { const g = new THREE.Group(); g.add(cyl(.55, -2.2, 0, mBlue)); g.add(cyl(.62, -1.3, -.8, mSteel)); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, tk = new THREE.Mesh(new THREE.BoxGeometry(.05, .12, .05), mRed); tk.position.set(Math.cos(a) * .64, -1.05, Math.sin(a) * .64); g.add(tk) }
    add(g, 2.2, { fr: 'Bent housing réglable', en: 'Adjustable bent housing' }, { fr: 'L’angle de coude oriente le trou', en: 'The bend angle steers the hole' }, true) }
  // 4. Section roulements + stabilisateur de jupe
  { const g = new THREE.Group(); g.add(cyl(.5, -3.2, 0, mBlue)); g.add(cyl(.6, -2.4, -1.1, mDeep)); for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(.1, 1.3, .3), mSteel); const a = k * Math.PI / 2 + Math.PI / 4; b.position.set(Math.cos(a) * .66, -1.75, Math.sin(a) * .66); b.rotation.y = -a; g.add(b) } g.add(cyl(.4, -3.5, -3.2, mSteel));
    add(g, 3.5, { fr: 'Section roulements', en: 'Bearing section' }, { fr: 'Arbre de sortie · stabilisation', en: 'Output shaft · stabilization' }, true) }
  // 5. Trépan PDC
  { const g = new THREE.Group(), neck = cyl(.4, -.7, 0, mSteel); g.add(neck); g.add(cyl(.62, -1.6, -.7, mBlue));
    const crown = new THREE.Mesh(new THREE.LatheGeometry([[0, -2.4], [.2, -2.38], [.45, -2.25], [.62, -1.95], [.62, -1.6]].map(p => new THREE.Vector2(p[0], p[1])), 36), mGold); g.add(crown);
    for (let b = 0; b < 6; b++) { const a = b * Math.PI / 3, w = new THREE.Group(); w.rotation.y = a; const bl = new THREE.Mesh(new THREE.BoxGeometry(.09, .75, .22), mGold); bl.position.set(.5, -2.05, 0); bl.rotation.z = -.55; w.add(bl);
      for (let q = 0; q < 3; q++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.075, .075, .05, 14), mCut); c.position.set(.2 + q * .17, -2.33 + q * .17, 0); c.rotation.z = -.55 + Math.PI / 2 * 0; c.rotation.x = Math.PI / 2; w.add(c) } g.add(w) }
    add(g, 2.4, { fr: 'Trépan PDC', en: 'PDC bit' }, { fr: 'Taillants polycristallins', en: 'Polycrystalline cutters' }) }
  const labels = parts.map((p, i) => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;font:600 11px/1.35 "Ubuntu Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:#eaf2fa;padding:5px 8px;border-left:2px solid #00aeef;background:rgba(8,32,63,.72);white-space:nowrap;opacity:0;transition:opacity .3s'; container.appendChild(d); return d });
  container.style.position = container.style.position || 'relative';
  let lang = opts && opts.lang || 'fr', prog = 0, intro = 0; const clamp = (a, b, x) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t), seg = (a, b, x) => ease(clamp(0, 1, (x - a) / (b - a)));
  const t0 = performance.now(), v = new THREE.Vector3(), BEND = .2;
  const pivotG = new THREE.Group(), root = new THREE.Group(); parts.forEach(p => root.add(p.g)); pivotG.add(root); scene.add(pivotG);
  function frame() {
    const tm = (performance.now() - t0) / 1000, appear = ease(clamp(0, 1, tm / 1.6));             // arrivée au chargement
    const exp = seg(.05, .55, prog), steer = seg(.45, .8, prog) * (1 - seg(.88, 1, prog) * .5);   // éclaté puis coude actif
    const gap = .06 + exp * 1.05, bendA = BEND * (.25 + steer * 1.3) * (1 + .15 * Math.sin(tm * 1.3));
    let y = 0; const centers = [], pv = [];
    // chaîne : les pièces 3 et suivantes pivotent autour du bas du bent housing
    let pivot = null, acc = new THREE.Vector3(), ang = 0;
    parts.forEach((p, i) => {
      const slide = (1 - appear) * (i % 2 ? 7 : -7);
      if (p.bend && !pivot) { /* le bent housing lui-même reste droit ; le pivot est à son bas */ }
      p.g.rotation.set(0, 0, 0); p.g.position.set(slide * .3, y - 0 + (1 - appear) * (i - 2) * 1.2, 0);
      if (i >= 3) { const a = ang; p.g.rotation.z = a; const off = y - (parts[2].g.position.y - parts[2].len); }
      centers.push(y - p.len / 2); y -= p.len + gap;
    });
    // appliquer le coude : pièces 3,4 (index 3 et 4) tournent autour du point bas du bent housing
    const bh = parts[2], px = bh.g.position.x, py = bh.g.position.y - bh.len;
    for (let i = 3; i < parts.length; i++) { const p = parts[i], dx = p.g.position.x - px, dy = p.g.position.y - py, c = Math.cos(bendA), s = Math.sin(bendA); p.g.position.x = px + dx * c - dy * s; p.g.position.y = py + dx * s + dy * c; p.g.rotation.z = bendA }
    const tot = -y - gap, TH = 1.0;                                                              // longueur totale, inclinaison de l'ensemble
    root.rotation.set(0, -.5 + tm * .3 + prog * 1.4, 0); root.position.set(0, 0, 0);
    parts.forEach(p => { p.g.position.y += tot / 2 });                                            // centre l'ensemble sur l'origine (avant inclinaison)
    pivotG.rotation.z = TH; pivotG.position.set(0, 0, 0);
    const aspect = W() / H(), th = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)), vE = tot * Math.cos(TH) + 2.8 * Math.sin(TH), hE = tot * Math.sin(TH) + 2.8 * Math.cos(TH);
    const dist = Math.max(vE / 2 * 1.12 / th, hE / 2 * 1.12 / (th * aspect));
    cam.position.set(0, 0, dist); cam.lookAt(0, 0, 0);
    if (aspect > 1.7) cam.setViewOffset(W(), H(), -W() * .2, 0, W(), H()); else cam.clearViewOffset();
    cam.updateProjectionMatrix();
    root.updateMatrixWorld(true); pivotG.updateMatrixWorld(true);
    parts.forEach((p, i) => { v.set(.7, centers[i] + tot / 2, 0); p.g.parent.localToWorld(v); const q = v.project(cam), on = exp > .6;
      labels[i].style.opacity = on ? 1 : 0; labels[i].innerHTML = '<b style="font-weight:700">' + p.name[lang] + '</b><br><span style="color:#00aeef;font-weight:500">' + p.sub[lang] + '</span>'; labels[i].style.transform = `translate(${Math.max(4, Math.min((q.x + 1) / 2 * W() + 10, W() - labels[i].offsetWidth - 6)).toFixed(0)}px,${((1 - q.y) / 2 * H() - 14).toFixed(0)}px)` });
    renderer.render(scene, cam);
  }
  let raf = 0, vis = true; const loop = () => { raf = requestAnimationFrame(loop); if (vis) frame() }; loop();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting }); io.observe(container);
  const ro = new ResizeObserver(() => { renderer.setSize(W(), H()); cam.aspect = W() / H() }); ro.observe(container);
  return { setProgress(x) { prog = clamp(0, 1, x) }, setLang(l) { lang = l }, destroy() { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); renderer.dispose(); labels.forEach(l => l.remove()); renderer.domElement.remove() } };
}

export default function HeroMotor(props: { lang: "fr" | "en"; fond: string }) {
    const host = React.useRef<HTMLDivElement>(null)
    const scene = React.useRef<any>(null)
    React.useEffect(() => {
        if (!host.current) return
        scene.current = createMotor(THREE, host.current, { lang: props.lang })
        let hover = 0, cur = 0, raf = 0
        const el = host.current
        const enter = () => (hover = 0.62), leave = () => (hover = 0)
        el.addEventListener("pointerenter", enter); el.addEventListener("pointerleave", leave)
        const tick = () => {
            const sp = Math.min(1, Math.max(0, window.scrollY / (window.innerHeight * 0.8)))
            cur += (Math.max(sp, hover) - cur) * 0.08; scene.current.setProgress(cur); raf = requestAnimationFrame(tick)
        }
        tick()
        return () => { cancelAnimationFrame(raf); el.removeEventListener("pointerenter", enter); el.removeEventListener("pointerleave", leave); scene.current.destroy() }
    }, [])
    React.useEffect(() => { scene.current && scene.current.setLang(props.lang) }, [props.lang])
    return <div ref={host} style={{ position: "relative", width: "100%", height: "100%", background: props.fond }} />
}
HeroMotor.defaultProps = { lang: "fr", fond: "transparent" }
addPropertyControls(HeroMotor, {
    lang: { type: ControlType.Enum, title: "Langue", options: ["fr", "en"], optionTitles: ["Français", "English"] },
    fond: { type: ControlType.Color, title: "Fond" },
})
