# Relie la maquette à la page « Outils » (enedril-page-outils.html) : menu Nos solutions + lien sous l'animation BHA. Relançable sans doublon.
p = '../enedril-maquette.html'; s = open(p, encoding='utf8').read()
if 'enedril-page-outils.html' not in s:
    a = '<a href="#catalogue">Catalogue d\'outils</a></div></div>'
    assert a in s
    s = s.replace(a, '<a href="#catalogue">Catalogue d\'outils</a><a href="enedril-page-outils.html">Les outils en 3D</a></div></div>', 1)
    s = s.replace('const EN={', 'const EN={/*outils-en*/"Les outils en 3D":"Tools in 3D","Parcourir les outils en 3D →":"Browse the tools in 3D →",/*end*/', 1)
    i = s.find('id="bha-cta"'); assert i > 0
    j = s.find('</a>', i) + 4
    s = s[:j] + '<a class="bha-3d" href="enedril-page-outils.html" style="display:block;margin-top:12px;font-size:13px;color:var(--cyan)">Parcourir les outils en 3D →</a>' + s[j:]
    open(p, 'w', encoding='utf8').write(s); print('lié')
else: print('déjà lié')
