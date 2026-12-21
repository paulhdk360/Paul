import type { ReactNode } from "react";

/** Carte « maillot » du Hall of fame : le numéro est le rang, le nom est le joueur. */
export function MvpCard({
  title,
  number,
  name,
  stat,
  sub,
  tone = "bg-navy",
  icon,
  href,
  children,
}: {
  title: string;
  number: string | number;
  name: string;
  stat: string;
  sub?: string;
  tone?: string;
  icon?: string;
  href?: string;
  children?: ReactNode;
}) {
  const body = (
    <div className={`jersey-pop relative overflow-hidden rounded-[12px] ${tone} p-4 text-white shadow-md`}>
      <div className="absolute -right-2 -top-4 select-none font-display text-[120px] font-extrabold leading-none text-white/10">{number}</div>
      <div className="relative">
        <div className="mb-1 flex items-center gap-2 text-[10.5px] font-semibold uppercase tracking-[0.2em] text-white/70">
          {icon && <span aria-hidden>{icon}</span>}
          {title}
        </div>
        <div className="font-display text-[26px] font-bold leading-tight">{name}</div>
        <div className="mt-1 font-mono text-[18px] font-semibold text-[#FFD43B]">{stat}</div>
        {sub && <div className="mt-0.5 text-[12px] text-white/70">{sub}</div>}
        {children}
      </div>
      <div className="absolute inset-x-0 bottom-0 h-1.5 turf-line" />
    </div>
  );
  return href ? (
    <a href={href} className="block transition-transform hover:-translate-y-0.5">
      {body}
    </a>
  ) : (
    body
  );
}
