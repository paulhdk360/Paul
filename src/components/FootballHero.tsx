"use client";

import { useEffect, useState } from "react";

/**
 * Bandeau « terrain de football américain » du tableau de bord.
 * - Le terrain (100 yards + 2 end zones) est dessiné en SVG.
 * - La balle suit une passe en cloche en boucle (SMIL, désactivé si l'utilisateur
 *   demande moins de mouvement).
 * - Le « drive » : la ligne de mêlée avance jusqu'au taux de réussite des devis
 *   (devis acceptés / devis décidés), la ligne jaune de 1st down est 10 yards devant.
 * - Le scoreboard affiche les devis acceptés (Enedril) contre refusés (Concurrence).
 */
export function FootballHero({
  acceptes,
  refuses,
  envoyes,
  appelsOffres,
  tauxAO,
}: {
  acceptes: number;
  refuses: number;
  envoyes: number;
  appelsOffres: number;
  tauxAO: number | null;
}) {
  const decides = acceptes + refuses;
  const pct = decides > 0 ? Math.round((acceptes / decides) * 100) : 0;
  const [yard, setYard] = useState(0);
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduced(mq.matches);
    const t = window.setTimeout(() => setYard(pct), 150);
    return () => window.clearTimeout(t);
  }, [pct]);

  // Géométrie : viewBox 1200 x 300, end zones de 100 px, 10 px par yard.
  const X0 = 100;
  const losX = X0 + yard * 10;
  const firstDownX = Math.min(X0 + 1000, losX + 100);
  const zone = pct >= 80 ? "RED ZONE" : pct >= 50 ? "CAMP ADVERSE" : "CAMP ENEDRIL";
  const boxLeft = losX > X0 + 760;
  const down = pct >= 100 ? "TOUCHDOWN !" : pct >= 80 ? "GOAL TO GO" : "1st & 10";

  const yardLines = Array.from({ length: 21 }, (_, i) => X0 + i * 50);
  const numbers = [10, 20, 30, 40, 50, 40, 30, 20, 10];

  return (
    <div className="mb-8 overflow-hidden rounded-[14px] border border-navy-dark/30 bg-navy-dark shadow-md">
      {/* Scoreboard */}
      <div className="flex flex-wrap items-stretch justify-between gap-px bg-navy-dark text-text-light">
        <div className="flex flex-1 items-center gap-4 px-5 py-3">
          <div className="text-[26px] leading-none">🏈</div>
          <div>
            <div className="font-display text-[22px] font-bold uppercase tracking-wider">Game day · Tableau de bord</div>
            <div className="text-[11.5px] uppercase tracking-widest text-cyan">Saison commerciale en cours</div>
          </div>
        </div>
        <Score label="Enedril" sub="Devis gagnés" value={acceptes} tone="bg-blue" />
        <Score label="Concurrence" sub="Devis perdus" value={refuses} tone="bg-flag/80" />
        <Score label="En jeu" sub="Devis envoyés" value={envoyes} tone="bg-white/10" />
        <Score
          label="Appels d'offres"
          sub={tauxAO === null ? `${appelsOffres} en lice` : `${tauxAO.toFixed(0)} % de réussite`}
          value={appelsOffres}
          tone="bg-white/10"
        />
      </div>

      {/* Terrain */}
      <svg viewBox="0 0 1200 300" className="block w-full" role="img" aria-label={`Drive : ${pct} % de devis gagnés, ${zone}`}>
        <defs>
          <linearGradient id="turf" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#2c7a3f" />
            <stop offset="1" stopColor="#1f5e30" />
          </linearGradient>
          <pattern id="mow" width="100" height="300" patternUnits="userSpaceOnUse" x={X0}>
            <rect width="50" height="300" fill="#ffffff" opacity="0.045" />
          </pattern>
          <radialGradient id="light" cx="0.5" cy="0" r="0.9">
            <stop offset="0" stopColor="#ffffff" stopOpacity="0.22" />
            <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
          </radialGradient>
        </defs>

        <rect width="1200" height="300" fill="url(#turf)" />
        <rect x={X0} width="1000" height="300" fill="url(#mow)" />

        {/* End zones */}
        <rect width={X0} height="300" fill="#0B2E6B" />
        <rect x={X0 + 1000} width={X0} height="300" fill="#1477C6" />
        <text x="50" y="150" transform="rotate(-90 50 150)" textAnchor="middle" fontSize="44" fontWeight="800" letterSpacing="8" fill="#fff" fontFamily="var(--font-barlow), sans-serif">
          ENEDRIL
        </text>
        <text x="1150" y="150" transform="rotate(90 1150 150)" textAnchor="middle" fontSize="44" fontWeight="800" letterSpacing="8" fill="#fff" fontFamily="var(--font-barlow), sans-serif">
          TOUCHDOWN
        </text>

        {/* Yard lines */}
        {yardLines.map((x, i) => (
          <g key={x}>
            <line x1={x} x2={x} y1="0" y2="300" stroke="#fff" strokeOpacity={i % 2 === 0 ? 0.85 : 0.35} strokeWidth={i % 2 === 0 ? 3 : 1.5} />
            {i % 2 === 1 && (
              <>
                {[60, 120, 180, 240].map((y) => (
                  <line key={y} x1={x - 4} x2={x + 4} y1={y} y2={y} stroke="#fff" strokeOpacity="0.5" strokeWidth="2" />
                ))}
              </>
            )}
          </g>
        ))}
        {/* Hash marks tous les yards */}
        {Array.from({ length: 100 }, (_, i) => X0 + i * 10).map((x) => (
          <g key={x} stroke="#fff" strokeOpacity="0.5" strokeWidth="2">
            <line x1={x} x2={x} y1="96" y2="106" />
            <line x1={x} x2={x} y1="194" y2="204" />
          </g>
        ))}
        {/* Yard numbers */}
        {numbers.map((n, i) => {
          const x = X0 + (i + 1) * 100;
          return (
            <g key={i} fill="#fff" fillOpacity="0.8" fontFamily="var(--font-barlow), sans-serif" fontWeight="700" fontSize="34" textAnchor="middle">
              <text x={x + 34} y="62">{n}</text>
              <text x={x - 34} y="260" transform={`rotate(180 ${x} 250)`}>{n}</text>
            </g>
          );
        })}
        <rect width="1200" height="300" fill="url(#light)" />

        {/* Drive : première descente + ligne de mêlée */}
        <rect x={losX} y="0" width={firstDownX - losX} height="300" fill="#1CB4FF" opacity="0.12" style={{ transition: reduced ? "none" : "all 1.6s cubic-bezier(.2,.8,.2,1)" }} />
        <line x1={firstDownX} x2={firstDownX} y1="0" y2="300" stroke="#FFD43B" strokeWidth="5" style={{ transition: reduced ? "none" : "all 1.6s cubic-bezier(.2,.8,.2,1)" }} />
        <line x1={losX} x2={losX} y1="0" y2="300" stroke="#1CB4FF" strokeWidth="5" style={{ transition: reduced ? "none" : "all 1.6s cubic-bezier(.2,.8,.2,1)" }} />

        {/* Joueurs (casques) sur la ligne de mêlée */}
        <g style={{ transform: `translateX(${losX}px)`, transition: reduced ? "none" : "transform 1.6s cubic-bezier(.2,.8,.2,1)" }}>
          {[70, 105, 140, 175, 210, 245].map((y, i) => (
            <g key={y} transform={`translate(${i % 2 === 0 ? -16 : -26} ${y})`}>
              <circle r="9" fill="#0B2E6B" stroke="#fff" strokeWidth="2" />
              <rect x="-2" y="-2" width="10" height="4" rx="2" fill="#fff" />
            </g>
          ))}
        </g>

        {/* Marqueur de position */}
        <g style={{ transform: `translateX(${losX}px)`, transition: reduced ? "none" : "transform 1.6s cubic-bezier(.2,.8,.2,1)" }}>
          <rect x={boxLeft ? -238 : 8} y="118" width="230" height="64" rx="8" fill="#08153A" fillOpacity="0.88" stroke="#1CB4FF" />
          <text x={boxLeft ? -228 : 18} y="142" fontSize="14" fontWeight="700" letterSpacing="2" fill="#1CB4FF" fontFamily="var(--font-plex-mono), monospace">{zone}</text>
          <text x={boxLeft ? -228 : 18} y="171" fontSize="26" fontWeight="800" fill="#fff" fontFamily="var(--font-barlow), sans-serif">{down} · {pct} %</text>
        </g>

        {/* Passe en cloche : la balle tourne sur elle-même */}
        {!reduced && (
          <g>
            <ellipse rx="16" ry="5" fill="#000" opacity="0.25">
              <animateMotion dur="3.4s" repeatCount="indefinite" path="M180,262 L1020,262" keyTimes="0;1" calcMode="linear" />
              <animate attributeName="opacity" values="0.1;0.3;0.1" dur="3.4s" repeatCount="indefinite" />
            </ellipse>
            <g>
              <animateMotion dur="3.4s" repeatCount="indefinite" path="M180,230 Q600,-40 1020,230" rotate="auto" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.1 0.7 0.9" />
              <g>
                <animateTransform attributeName="transform" type="rotate" from="0" to="1080" dur="3.4s" repeatCount="indefinite" />
                <ellipse rx="18" ry="10" fill="#8B4513" stroke="#4a2408" strokeWidth="1.5" />
                <path d="M-6,0 H6" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
                {[-4, -1.3, 1.3, 4].map((x) => (
                  <line key={x} x1={x} x2={x} y1="-3" y2="3" stroke="#fff" strokeWidth="1.2" />
                ))}
                <path d="M-12,-6 Q-10,0 -12,6 M12,-6 Q10,0 12,6" fill="none" stroke="#fff" strokeWidth="1.6" />
              </g>
            </g>
          </g>
        )}
        {reduced && (
          <g transform={`translate(${losX + 60} 150)`}>
            <ellipse rx="18" ry="10" fill="#8B4513" stroke="#4a2408" strokeWidth="1.5" />
            <path d="M-6,0 H6" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
          </g>
        )}
      </svg>

      {/* Play clock */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-navy-dark px-5 py-2 text-[11.5px] uppercase tracking-widest text-white/70">
        <span>
          Ligne de mêlée : <b className="text-cyan">{pct} yards</b> · Prochaine descente : <b className="text-[#FFD43B]">{Math.min(100, pct + 10)}</b>
        </span>
        <span>{decides > 0 ? `${acceptes} gagnés sur ${decides} devis décidés` : "Aucun devis décidé pour le moment — kick-off !"}</span>
      </div>
    </div>
  );
}

function Score({ label, sub, value, tone }: { label: string; sub: string; value: number; tone: string }) {
  return (
    <div className={`flex min-w-[130px] flex-col items-center justify-center px-4 py-2 text-center ${tone}`}>
      <div className="text-[10.5px] font-semibold uppercase tracking-widest text-white/80">{label}</div>
      <div className="font-mono text-[30px] font-semibold leading-none text-white">{value}</div>
      <div className="text-[10.5px] text-white/70">{sub}</div>
    </div>
  );
}
