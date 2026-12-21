/**
 * Bandeau défilant « commentaire du match » : les chiffres clés de l'activité
 * racontés comme un direct de football américain. Purement CSS (pause au survol).
 */
export function MatchTicker({ items }: { items: string[] }) {
  const line = items.filter(Boolean);
  if (line.length === 0) return null;
  const render = (key: string) =>
    line.map((t, i) => (
      <span key={`${key}-${i}`} className="mx-6 inline-flex items-center gap-2">
        <span aria-hidden>🏈</span>
        {t}
      </span>
    ));
  return (
    <div className="mb-8 overflow-hidden rounded-[10px] border border-navy-dark/20 bg-navy text-[12.5px] font-semibold uppercase tracking-widest text-white" aria-label="Commentaire du match">
      <div className="flex items-center">
        <span className="z-10 shrink-0 bg-flag px-4 py-2 text-[11px] font-bold tracking-[0.25em]">EN DIRECT</span>
        <div className="relative flex-1 overflow-hidden py-2">
          <div className="ticker-track">
            <div className="flex">{render("a")}</div>
            <div className="flex" aria-hidden>
              {render("b")}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
