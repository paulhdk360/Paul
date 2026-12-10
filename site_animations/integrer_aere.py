# Maquette : aère la mise en page (espaces, marges, cartes) + menu « Fishing & Workover » -> page Outils 3D. Relançable sans doublon.
import re
p = '../enedril-maquette.html'; s = open(p, encoding='utf8').read()
# 1) menu
s = s.replace('<a href="#catalogue">Fishing &amp; Workover</a>', '<a href="enedril-page-outils.html">Fishing &amp; Workover</a>', 1)
s = s.replace('<a href="enedril-page-outils.html">Les outils en 3D</a>', '', 1)
# 2) CSS aéré
css = '''<!-- aere:css:start --><style>
section{padding-block:clamp(96px,13vw,180px)}
.wrap{max-width:1120px;padding-inline:clamp(22px,4vw,44px)}
.sec-head{gap:22px;margin-bottom:clamp(48px,6vw,88px)}
.sec-head p,.about .txt p,.atelier-grid p,.dir-grid p,.purpose p{line-height:1.85;max-width:60ch}
.about,.atelier-grid,.dir-grid,.mwd-top,.purpose,.contact-grid,.loc{gap:clamp(44px,7vw,120px)}
.about .txt{gap:24px}
.timeline{gap:26px}
.values,.qhse,.facts,.specs,.pills,.photos,.why{gap:28px}
.svc-grid{gap:32px}.svc{padding:38px 32px 34px;gap:18px}
.cert-grid{gap:44px;margin-bottom:72px}.posts{gap:36px}
.values div,.qhse>div{padding:30px 28px}
.facts{gap:20px}.facts div{padding:22px 20px}
.stats .wrap{gap:32px}
.hero-copy{padding-bottom:clamp(40px,6vw,90px)}
.hero-cta{gap:18px;margin-top:8px}
.hero-tag{display:none}
.chips{gap:12px}
.cat{padding:20px;gap:28px}
.feat{gap:16px}
.contact-list{gap:26px}
form{padding:40px;gap:20px}
footer .wrap{gap:48px}
.urgence .wrap{padding-block:36px}
@media (max-width:760px){section{padding-block:72px}.about,.atelier-grid,.dir-grid,.mwd-top,.purpose,.contact-grid,.loc{gap:40px}}
</style><!-- aere:css:end -->'''
s = re.sub(r'<!-- aere:css:start -->.*?<!-- aere:css:end -->\n?', '', s, flags=re.S)
i = s.find('<main id="top">'); assert i > 0
s = s[:i] + css + '\n' + s[i:]
open(p, 'w', encoding='utf8').write(s); print('ok')
