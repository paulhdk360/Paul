# Génère OutilsGallery.tsx (composant Framer : page « Outils » à défilement 3D + roue) : python3 -I build_outils_tsx.py
import re
core = open('core_gallery.js').read()
h = open('../enedril-page-outils.html', encoding='utf8').read()
sc = re.search(r'const SC=\[.*?\n\];?|const SC=\[.*?\}\]\;', h, re.S).group(0)
sc = sc.rstrip(';') + ';'
tsx = '''// Composant Framer : page « Outils » à défilement (6 familles d'outils 3D + roue qui tourne), FR / EN.
// Framer > Assets > Code > New component > coller ce fichier. Placer le composant en pleine largeur sur la page « Outils ».
// Propriété « Lien catalogue » : URL de la page catalogue de ton site.
import * as React from "react"
import { addPropertyControls, ControlType } from "framer"
import * as THREE from "https://esm.sh/three@0.160.0"

''' + core + '''
''' + sc + '''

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
'''
open('OutilsGallery.tsx', 'w', encoding='utf8').write(tsx); print('ok', len(tsx))
