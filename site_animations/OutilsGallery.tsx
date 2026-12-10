// Composant Framer : page « Outils » à défilement (6 familles d'outils 3D + roue qui tourne), FR / EN.
// Framer > Assets > Code > New component > coller ce fichier. Placer le composant en pleine largeur sur la page « Outils ».
// Propriété « Lien catalogue » : URL de la page catalogue de ton site.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

// Galerie 3D pilotée par le scroll : un outil de fishing & workover par scène (repêchage, coupe, fraisage, nettoyage, alésage, battage).
// createGallery(THREE, container, opts) -> { setProgress(p 0..1), count, destroy() }. Outils procéduraux, axe vers la droite.
function createGallery(THREE, container, opts) {
  const W = () => container.clientWidth || 800, H = () => container.clientHeight || 600;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(W(), H());
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
  container.appendChild(renderer.domElement); renderer.domElement.style.cssText = 'display:block;width:100%;height:100%';
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, W() / H(), .1, 200);
  scene.add(new THREE.HemisphereLight(0xdfeaff, 0x14243f, 1.0));
  const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(4, 7, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0x00aeef, 2.2); rim.position.set(-6, 2, -5); scene.add(rim);
  const pm = new THREE.PMREMGenerator(renderer), envS = new THREE.Scene(), eg = new THREE.SphereGeometry(10, 32, 16), ec = [];
  for (let i = 0; i < eg.attributes.position.count; i++) { const y = eg.attributes.position.getY(i) / 10; const c = new THREE.Color().setHSL(.6, .4, .22 + .6 * Math.max(0, y)); ec.push(c.r, c.g, c.b) }
  eg.setAttribute('color', new THREE.Float32BufferAttribute(ec, 3)); envS.add(new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide }))); scene.environment = pm.fromScene(envS).texture;
  const M = (c, m, r, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, metalness: m, roughness: r }, o || {}));
  const mBlue = M(0x2563d6, .55, .32), mDeep = M(0x0a2a5e, .6, .4), mBlack = M(0x101318, .7, .38), mSteel = M(0xa5b1be, .9, .33), mGold = M(0xd8a847, .75, .32), mDark = M(0x05070a, .3, .9, { side: THREE.DoubleSide });
  // révolution autour de l'axe X : profil [[x, r], ...]
  const lathe = (pts, mat) => { const g = new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[1], p[0])), 72); const m = new THREE.Mesh(g, mat); m.rotation.z = -Math.PI / 2; return m };
  const thread = (x, r, mat) => { const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(r, .035, 8, 40), mat); t.rotation.y = Math.PI / 2; t.position.x = x + i * .09; g.add(t) } return g };
  const ring = (x, r, mat, w) => { const t = new THREE.Mesh(new THREE.TorusGeometry(r, w || .03, 8, 56), mat); t.rotation.y = Math.PI / 2; t.position.x = x; return t };
  const box = (sx, sy, sz, mat, x, y, z, rx, ry, rz) => { const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat); b.position.set(x, y, z); b.rotation.set(rx || 0, ry || 0, rz || 0); return b };
  const around = (n, fn) => { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const o = fn(i); const h = new THREE.Group(); h.rotation.x = i / n * Math.PI * 2; h.add(o); g.add(h) } return g };
  const tools = [];
  // 1. Overshot : sous de raccord, cloche évasée avec guide, intérieur sombre
  { const g = new THREE.Group();
    g.add(lathe([[0, 0], [0, .4], [.9, .4], [.9, 0]], mDeep)); g.add(thread(-.5, .3, mSteel)); g.children[0].material = mDeep;
    g.add(lathe([[1.2, .5], [1.2, 1.0], [3.6, 1.0], [3.9, 1.25], [4.5, 1.25], [4.5, 1.05], [3.6, .82], [1.2, .82]], mBlue)); g.add(lathe([[1.2, .5], [1.2, .82], [4.5, .82]], mDark));
    g.add(lathe([[0, 0], [0, .35], [.9, .45], [1.2, 1.0]], mBlue)); for (const x of [1.9, 2.8]) g.add(ring(x, 1.01, mSteel, .05));
    g.add(around(4, () => box(.9, .12, .26, mSteel, 4.1, .98, 0))); g.userData = { len: 4.5 }; tools.push(g) }
  // 2. Section mill : corps bleu, trois couteaux sortis, plaquettes carbure
  { const g = new THREE.Group(), kn = M(0xaeb6bf, .85, .35), cb = M(0xb59a74, .35, .9);
    g.add(lathe([[0, 0], [0, .5], [1.4, .5], [1.5, .62], [3.4, .62], [3.5, .5], [3.5, 0]], mBlue)); g.add(thread(-.55, .3, mSteel)); g.add(lathe([[1.4, .22], [3.5, .22]], mBlack));
    g.add(around(3, () => { const k = new THREE.Group(); k.add(box(1.5, .1, .5, kn, 2.9, .95, 0, 0, 0, .55)); k.add(box(1.2, .05, .38, cb, 3.0, 1.06, 0, 0, 0, .55)); return k }));
    g.add(ring(3.45, .62, mSteel, .04)); g.userData = { len: 4 }; tools.push(g) }
  // 3. Junk mill : corps acier, face carbure dorée rainurée
  { const g = new THREE.Group();
    g.add(lathe([[0, 0], [0, .46], [1.6, .46], [2.0, .8], [2.7, .86], [2.7, 0]], mBlack)); g.add(thread(-.5, .3, mSteel));
    g.add(lathe([[2.7, 0], [2.7, .88], [3.05, .88], [3.05, 0]], mGold)); g.add(lathe([[1.7, .5], [1.9, .7]], mSteel));
    g.add(around(10, () => box(.38, .12, .14, mBlack, 2.9, .84, 0))); g.add(around(5, () => box(.1, .6, .05, mBlack, 3.06, .45, 0))); g.userData = { len: 3.6 }; tools.push(g) }
  // 4. Racleur de tubage : lames à ressort en deux étages
  { const g = new THREE.Group(), bl = M(0xc9ced4, .85, .4);
    g.add(lathe([[0, 0], [0, .42], [4.2, .42], [4.2, 0]], mBlue)); g.add(thread(-.5, .3, mSteel)); g.add(thread(4.2, .3, mSteel));
    for (const x of [.9, 2.7]) { g.add(lathe([[x - .1, .42], [x - .1, .55], [x + 1.3, .55], [x + 1.3, .42]], mDeep)); g.add(around(6, () => box(1.1, .22, .34, bl, x + .6, .66, 0))); g.add(around(6, () => box(1.1, .03, .30, mGold, x + .6, .78, 0))) }
    g.userData = { len: 4.7 }; tools.push(g) }
  // 5. Élargisseur (reamer) : corps, trois bras à molettes sorties
  { const g = new THREE.Group(), tc = M(0x9a8f7a, .5, .55);
    g.add(lathe([[0, 0], [0, .5], [3.2, .5], [3.5, .42], [3.5, 0]], mBlue)); g.add(thread(-.5, .3, mSteel)); g.add(ring(.7, .52, mSteel, .05)); g.add(ring(3.0, .52, mSteel, .05));
    g.add(around(3, () => { const a = new THREE.Group(); a.add(box(1.5, .5, .5, mDeep, 1.9, .7, 0)); const c = new THREE.Mesh(new THREE.CylinderGeometry(.5, .32, 1.1, 24), tc); c.position.set(1.9, 1.15, 0); c.rotation.z = 0; a.add(c);
      for (let i = 0; i < 6; i++) a.add(ring(1.9, .4, mGold, .02)); return a }));
    g.userData = { len: 4.0 }; tools.push(g) }
  // 6. Coulisse de battage (jar) : corps long, mandrin, bagues
  { const g = new THREE.Group();
    g.add(lathe([[0, 0], [0, .52], [2.6, .52], [2.7, .46], [3.6, .46], [3.6, 0]], mBlue)); g.add(lathe([[3.6, 0], [3.6, .34], [5.7, .34], [5.7, 0]], mSteel)); g.add(thread(-.5, .3, mSteel)); g.add(thread(5.7, .28, mSteel));
    g.add(lathe([[1.0, .52], [1.0, .6], [1.3, .6], [1.3, .52]], mBlack)); g.add(ring(2.6, .53, mGold, .05)); g.add(ring(3.6, .47, mSteel, .05));
    g.add(around(6, () => box(.7, .06, .12, mBlack, 4.6, .34, 0))); g.userData = { len: 6.2 }; tools.push(g) }
  // rendu « hologramme » : arêtes cyan en surimpression, léger auto-éclairage, base à anneaux, faisceau de scan
  const lineMat = new THREE.LineBasicMaterial({ color: 0x6fe3ff, transparent: true, opacity: .32, blending: THREE.AdditiveBlending, depthWrite: false });
  tools.forEach(g => g.traverse(o => { if (o.isMesh && o.geometry) { if (o.material && o.material.emissive && o.material.color) { o.material.emissive.copy(o.material.color); o.material.emissiveIntensity = .22 }
    if (!o.userData.edge && o.geometry.type !== 'TorusGeometry') { const e = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 35), lineMat); e.userData.edge = 1; o.add(e) } } }));
  const beamMat = new THREE.MeshBasicMaterial({ color: 0x00e5ff, transparent: true, opacity: .5, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false });
  const baseMat = new THREE.MeshBasicMaterial({ color: 0x19c3ff, transparent: true, opacity: .45, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false });
  const bases = [], beams = [];
  tools.forEach((g, i) => { const b = new THREE.Group(); [3.8, 5.6].forEach((r, k) => { const m = new THREE.Mesh(new THREE.RingGeometry(r - .02, r + .02 + k * .01, 160), baseMat); m.rotation.x = -Math.PI / 2; b.add(m) });
    scene.add(b); bases.push(b);
    const bm = new THREE.Mesh(new THREE.PlaneGeometry(.05, 3.4), beamMat); g.add(bm); beams.push(bm) });
  const N = tools.length, STEP = 24;
  tools.forEach(t => { const L = t.userData.len, s = 5.6 / L; t.scale.setScalar(s); t.position.set(-L * s / 2 + .0, 0, 0); const h = new THREE.Group(); h.add(t); h.userData.base = t; scene.add(h); t.userData.holder = h; tools[tools.indexOf(t)] = h });
  const clamp = (a, b, x) => Math.min(b, Math.max(a, x));
  const SG = !!(opts && opts.single); let tgt = 0, running = true; let prog = 0, raf = 0, t0 = performance.now(), mx = 0, my = 0, tmx = 0, tmy = 0;
  const onMove = e => { tmx = (e.clientX / innerWidth - .5) * 2; tmy = (e.clientY / innerHeight - .5) * 2 }; addEventListener('pointermove', onMove);
  function frame() {
    if (SG) prog += (tgt - prog) * .08;
    const aspect = W() / H(), f = prog * (N - 1), time = (performance.now() - t0) / 1000; mx += (tmx - mx) * .06; my += (tmy - my) * .06;
    tools.forEach((h, i) => { const d = i - f, a = Math.abs(d);
      h.visible = a < 1.6; h.position.set(d * STEP * .6 + (SG ? 0 : aspect < 1 ? 0 : 3.2), (SG ? .2 : aspect < 1 ? 2.6 : .6) + d * -.6, -a * 3);
      h.rotation.set(.12 - d * .1, -.35 + d * .9 + Math.sin(time * .5) * .18, -.2 - d * .08); h.scale.setScalar(clamp(.55, 1, 1 - a * .4) * (SG ? .62 : aspect < 1 ? .5 : 1));
      h.rotation.y += mx * .25; h.rotation.x += my * .12;
      const b = bases[i]; b.visible = h.visible && !SG; b.position.set(h.position.x, h.position.y - 3.4 * h.scale.x, h.position.z); b.rotation.y = time * .25 * (i % 2 ? 1 : -1); b.scale.setScalar(h.scale.x * .9);
      const bm = beams[i], tl = h.userData.base, L = tl.userData.len; bm.position.set(((time * .35 + i * .2) % 1) * L, 0, 0); bm.material.opacity = .5; });
    cam.aspect = aspect; cam.position.set(0, 1.2, 15); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix(); renderer.render(scene, cam);
  }
  const loop = () => { raf = requestAnimationFrame(loop); if (running) frame() }; loop();
  let io = null; if (SG && window.IntersectionObserver) { io = new IntersectionObserver(es => { running = es[0].isIntersecting }); io.observe(container) }
  const ro = new ResizeObserver(() => { renderer.setSize(W(), H()) }); ro.observe(container);
  return { count: N, setProgress(p) { prog = clamp(0, 1, p) }, setIndex(i) { tgt = clamp(0, 1, i / (N - 1)) }, destroy() { if (io) io.disconnect(); removeEventListener('pointermove', onMove); cancelAnimationFrame(raf); ro.disconnect(); renderer.dispose(); renderer.domElement.remove() } };
}

const SC=[
 {k:'rep',w:{fr:'REPÊCHER',en:'FISH'},t:{fr:'Repêchage',en:'Fishing'},d:{fr:'Récupérer tiges, garnitures et outils coincés.',en:'Recover stuck pipe, tubulars and tools.'},c:{fr:[['Overshot','SFS · SH · XSH · FS'],['Spear','2-3/8" à 20"'],['Aimant','3-3/4" à 15"'],['Die collar','4" à 9-5/8"']],en:[['Overshot','SFS · SH · XSH · FS'],['Spear','2-3/8" to 20"'],['Fishing magnet','3-3/4" to 15"'],['Die collar','4" to 9-5/8"']]},cat:'Repêchage'},
 {k:'cut',w:{fr:'COUPER',en:'CUT'},t:{fr:'Coupe',en:'Cutting'},d:{fr:'Couper tubages et garnitures en fond de puits.',en:'Cut casing and tubulars downhole.'},c:{fr:[['Section mill','3600 · 5500 · 8200 · 11 700'],['Coupe hydraulique','Pipe cutter'],['Coupe externe','5-5/8" à 8"']],en:[['Section mill','3600 · 5500 · 8200 · 11,700'],['Hydraulic cutter','Pipe cutter'],['External cutter','5-5/8" to 8"']]},cat:'Coupe'},
 {k:'mill',w:{fr:'FRAISER',en:'MILL'},t:{fr:'Fraisage & surforage',en:'Milling & washover'},d:{fr:'Détruire, usiner et dégager.',en:'Destroy, machine and clear.'},c:{fr:[['Junk mill','2-1/8" à 17-3/8"'],['Taper mill','2-1/2" à 18-1/2"'],['Economill','3-3/4" à 12-1/8"'],['Washover shoe','2-9/16" à 13-3/8"']],en:[['Junk mill','2-1/8" to 17-3/8"'],['Taper mill','2-1/2" to 18-1/2"'],['Economill','3-3/4" to 12-1/8"'],['Washover shoe','2-9/16" to 13-3/8"']]},cat:'Fraisage & surforage'},
 {k:'cln',w:{fr:'NETTOYER',en:'CLEAN'},t:{fr:'Nettoyage',en:'Cleaning'},d:{fr:'Préparer et nettoyer le puits.',en:'Prepare and clean the well.'},c:{fr:[['Casing scraper','3-5/8" à 7-7/8"'],['Impression block','2-1/8" à 13-1/2"'],['Junk basket','3-1/2" à 13-3/8"'],['RCJB','5-5/8" à 17"']],en:[['Casing scraper','3-5/8" to 7-7/8"'],['Impression block','2-1/8" to 13-1/2"'],['Junk basket','3-1/2" to 13-3/8"'],['RCJB','5-5/8" to 17"']]},cat:'Nettoyage'},
 {k:'rea',w:{fr:'ALÉSER',en:'REAM'},t:{fr:'Alésage',en:'Reaming'},d:{fr:'Élargir et recalibrer le trou.',en:'Open up and re-gauge the hole.'},c:{fr:[['RTU','DTS 350 · 5700 · 8200'],['DTU','5700 à 18 000'],['Master Driller','8200 · 14 000'],['Hole opener','14-3/4"']],en:[['RTU','DTS 350 · 5700 · 8200'],['DTU','5700 to 18,000'],['Master Driller','8200 · 14,000'],['Hole opener','14-3/4"']]},cat:'Alésage'},
 {k:'jar',w:{fr:'BATTRE',en:'JAR'},t:{fr:'Battage & impact',en:'Jarring & impact'},d:{fr:'Libérer les garnitures coincées.',en:'Free stuck strings.'},c:{fr:[['Coulisse','3-1/8" à 8"'],['Intensifier','3-1/8" à 6-1/2"'],['Safety joint','3-1/2" à 8"'],['Bumper sub','3-1/2" à 8"']],en:[['Jar','3-1/8" to 8"'],['Intensifier','3-1/8" to 6-1/2"'],['Safety joint','3-1/2" to 8"'],['Bumper sub','3-1/2" to 8"']]},cat:'Battage & impact'}];

const wheelPath = (i: number, n: number) => {
    const a = (2 * Math.PI) / n, c = -Math.PI / 2 + i * a, a0 = c - a / 2, a1 = c + a / 2, R = 470, r0 = 70
    const P = (r: number, t: number) => (r * Math.cos(t)).toFixed(1) + " " + (r * Math.sin(t)).toFixed(1)
    return "M" + P(r0, a0) + " L" + P(R, a0) + " A" + R + " " + R + " 0 0 1 " + P(R, a1) + " L" + P(r0, a1) + " A" + r0 + " " + r0 + " 0 0 0 " + P(r0, a0) + "Z"
}

export default function OutilsGallery(props: { lang: "fr" | "en"; hauteur: number; lienCatalogue: string; accent: string }) {
    const wrap = React.useRef<HTMLDivElement>(null)
    const view = React.useRef<HTMLDivElement>(null)
    const rot = React.useRef<SVGGElement>(null)
    const gal = React.useRef<any>(null)
    const [step, setStep] = React.useState(0)
    const N = SC.length, l = props.lang
    React.useEffect(() => {
        if (!view.current) return
        gal.current = createGallery(THREE, view.current, {})
        let raf = 0, sm = 0
        const tick = () => {
            const r = wrap.current!.getBoundingClientRect()
            const p = Math.min(1, Math.max(0, -r.top / (r.height - window.innerHeight)))
            sm += (p - sm) * 0.12; gal.current.setProgress(sm)
            if (rot.current) rot.current.setAttribute("transform", "rotate(" + (-sm * (N - 1) * 360 / N).toFixed(2) + ")")
            setStep(Math.min(N - 1, Math.max(0, Math.round(sm * (N - 1)))))
            raf = requestAnimationFrame(tick)
        }
        tick()
        return () => { cancelAnimationFrame(raf); gal.current.destroy() }
    }, [])
    const go = (i: number) => {
        const r = wrap.current!.getBoundingClientRect(), top = window.scrollY + r.top
        window.scrollTo({ top: top + (r.height - window.innerHeight) * (i / (N - 1) + (i === 0 ? 0.001 : 0)), behavior: "smooth" })
    }
    const s = SC[step], mono = "'Ubuntu Mono', ui-monospace, monospace"
    return (
        <div ref={wrap} style={{ height: `${props.hauteur}vh`, width: "100%", position: "relative", background: "#06142b", color: "#eaf1fb", fontFamily: mono }}>
            <div style={{ position: "sticky", top: 0, height: "100vh", overflow: "hidden", background: "radial-gradient(70% 70% at 62% 50%,#0f3a7d 0,#071a38 55%,#050f22 100%)" }}>
                <style>{`@keyframes fl{to{background-position:0 90px,0 90px}}`}</style>
                <div style={{ position: "absolute", left: "-40%", right: "-40%", bottom: "-6%", height: "58%", transform: "perspective(520px) rotateX(64deg)", transformOrigin: "50% 100%", backgroundImage: "repeating-linear-gradient(90deg,#00c8ff33 0 1px,transparent 1px 90px),repeating-linear-gradient(0deg,#00c8ff33 0 1px,transparent 1px 90px)", WebkitMaskImage: "linear-gradient(transparent,#000 70%)", maskImage: "linear-gradient(transparent,#000 70%)", animation: "fl 5s linear infinite", pointerEvents: "none" }} />
                {[{ left: 14, top: 14, borderRight: 0, borderBottom: 0 }, { right: 14, top: 14, borderLeft: 0, borderBottom: 0 }, { left: 14, bottom: 62, borderRight: 0, borderTop: 0 }, { right: 14, bottom: 62, borderLeft: 0, borderTop: 0 }].map((b: any, k: number) => <i key={k} style={{ position: "absolute", width: 26, height: 26, border: "2px solid #00e5ffaa", zIndex: 8, pointerEvents: "none", ...b }} />)}
                <div style={{ position: "absolute", left: "clamp(18px,3vw,44px)", top: 22, zIndex: 6, fontSize: 11, letterSpacing: ".22em", color: "#6fe3ff", lineHeight: 1.7, textShadow: "0 0 8px #00e5ff88" }}><b style={{ color: "#fff" }}>ENEDRIL // TOOL SCAN</b><br />{(l === "fr" ? "OUTIL " : "TOOL ") + String(step + 1).padStart(2, "0") + "/" + String(N).padStart(2, "0")}</div>
                <div style={{ position: "absolute", width: "min(112vh,92vw)", aspectRatio: "1", left: "66%", top: "62%", transform: "translate(-50%,0)", pointerEvents: "none" }}>
                    <svg viewBox="-500 -500 1000 1000" style={{ width: "100%", height: "100%", overflow: "visible" }}>
                        <g ref={rot}>
                            {SC.map((q: any, i: number) => {
                                const a = (2 * Math.PI) / N, c = -Math.PI / 2 + i * a
                                return (
                                    <g key={q.k}>
                                        <path d={wheelPath(i, N)} fill={i === step ? "#1f5fd1" : "#0b2f66"} fillOpacity={i === step ? 0.55 : 0.35} stroke="#2a67c8" strokeOpacity={0.5} strokeWidth={1.5} style={{ transition: "all .4s" }} />
                                        <text transform={"rotate(" + ((c * 180) / Math.PI + 90) + ") translate(0," + (-470 + 62) + ")"} textAnchor="middle" dominantBaseline="middle" fontSize={26} letterSpacing="0.12em" fill={i === step ? "#fff" : "#c5d4ea"} fontWeight={i === step ? 700 : 400} fontFamily={mono}>{q.t[l].split(" ")[0].toUpperCase()}</text>
                                    </g>
                                )
                            })}
                        </g>
                        <circle r={46} fill="#06142b" stroke={props.accent} strokeWidth={3} />
                    </svg>
                </div>
                <div style={{ position: "absolute", left: 0, right: 0, top: "50%", transform: "translateY(-50%)", textAlign: "center", fontWeight: 700, fontSize: "clamp(70px,17vw,300px)", lineHeight: 0.9, letterSpacing: "-.03em", color: "transparent", WebkitTextStroke: "2px #2a67c866", whiteSpace: "nowrap", pointerEvents: "none" }}>{s.w[l]}</div>
                <div ref={view} style={{ position: "absolute", inset: 0 }} />
                <div style={{ position: "absolute", left: "clamp(18px,5vw,80px)", bottom: "clamp(90px,14vh,150px)", maxWidth: "min(460px,86vw)", zIndex: 5 }}>
                    <div style={{ color: props.accent, fontSize: 13, letterSpacing: ".3em" }}>{String(step + 1).padStart(2, "0")} / {String(N).padStart(2, "0")}</div>
                    <h2 style={{ fontSize: "clamp(28px,4.4vw,56px)", lineHeight: 1, margin: "8px 0 12px", fontWeight: 700 }}>{s.t[l]}</h2>
                    <p style={{ color: "#c5d4ea", fontSize: "clamp(14px,1.35vw,17px)", lineHeight: 1.5, margin: 0 }}>{s.d[l]}</p>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "16px 0 18px" }}>
                        {s.c[l].map((c: string[]) => <span key={c[0]} style={{ border: "1px solid #ffffff33", background: "#06142b99", padding: "4px 10px", fontSize: 12 }}>{c[0]} <em style={{ color: "#d8a847", fontStyle: "normal" }}>{c[1]}</em></span>)}
                    </div>
                    <a href={props.lienCatalogue} style={{ display: "inline-block", background: props.accent, color: "#001a33", padding: "11px 20px", fontWeight: 700, fontSize: 14, textDecoration: "none" }}>{l === "fr" ? "Voir dans le catalogue →" : "See in the catalogue →"}</a>
                </div>
                <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, display: "flex", padding: "0 clamp(12px,4vw,60px) 18px", zIndex: 6 }}>
                    {SC.map((q: any, i: number) => (
                        <button key={q.k} onClick={() => go(i)} style={{ flex: 1, background: "none", border: 0, borderTop: "2px solid " + (i === step ? props.accent : "#ffffff26"), color: i === step ? "#eaf1fb" : "#8fa6c4", font: "inherit", fontSize: "clamp(10px,1.1vw,13px)", textAlign: "left", padding: "9px 6px 0", cursor: "pointer" }}>{String(i + 1).padStart(2, "0")} {q.t[l]}</button>
                    ))}
                </div>
            </div>
        </div>
    )
}

OutilsGallery.defaultProps = { lang: "fr", hauteur: 760, lienCatalogue: "/catalogue", accent: "#00aeef" }
addPropertyControls(OutilsGallery, {
    lang: { type: ControlType.Enum, title: "Langue", options: ["fr", "en"], optionTitles: ["Français", "English"] },
    hauteur: { type: ControlType.Number, title: "Hauteur (vh)", min: 400, max: 1400, step: 20 },
    lienCatalogue: { type: ControlType.String, title: "Lien catalogue" },
    accent: { type: ControlType.Color, title: "Accent" },
})
