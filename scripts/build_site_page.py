import sys
import re
import json
import base64
import hashlib
import shutil
import datetime

tpl_path, data_path, site_dir, backup_dir = sys.argv[1:5]
html = open(tpl_path, encoding="utf-8").read()
data = json.dumps(json.load(open(data_path, encoding="utf-8")), ensure_ascii=False).replace("</", "<\\/")

head = """<!doctype html>
<html lang="nl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Kustweer nagerekend | Linda Hoeberigs</title>
<link rel="canonical" href="https://lindahoeberigs.com/notities/kustweer">
<meta property="og:type" content="article">
<meta property="og:title" content="Kustweer nagerekend">
<meta property="og:description" content="Dertig jaar KNMI-uurmetingen: aan zee schijnt de zon vaker en regent het niet meer, maar het waait anderhalf keer zo hard.">
<meta property="og:image" content="https://lindahoeberigs.com/notities/kustweer.png">
<meta property="og:locale" content="nl_NL">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="Verdient kustweer zijn slechte naam? Dertig jaar KNMI-uurmetingen van drie kuststations en zes stations landinwaarts: meer zon, niet meer regen, wel veel meer wind. Met wat dat betekent voor Den Haag.">
"""

start = html.index("<link rel=\"preconnect\"")
body_start = html.index("<header class=\"hero\">")
head_rest = html[start:body_start]
body = html[body_start:]

extra_css = """
.byline { font-family: var(--mono); font-size: 0.8rem; letter-spacing: 0.04em; color: var(--hero-muted); }
.byline a { color: var(--hero-fg); text-decoration: none; border-bottom: 1px solid var(--hero-muted); }
.film { display: grid; gap: 0.8rem; justify-items: start; }
.film video { width: 100%; max-width: 420px; height: auto; display: block; background: var(--surface); border: 1px solid var(--line); }
.back a { color: var(--ink); }
</style>"""
head_rest = head_rest.replace("</style>", extra_css, 1)

body = body.replace(
    '<div class="kicker">Kustweer, nagerekend · 30 jaar KNMI-uurmetingen</div>',
    '<div class="kicker">Kustweer, nagerekend · 30 jaar KNMI-uurmetingen</div>\n    <div class="byline"><a href="/">Linda Hoeberigs</a> · 29 november 2026 · <a href="https://github.com/hoeberigs/kustweer-nagerekend">code op GitHub</a></div>', 1)

film = """<section class="chapter film" id="film">
  <div class="label">In 45 seconden</div>
  <video controls playsinline preload="none" poster="/notities/kustweer-poster.jpg" width="1080" height="1350">
    <source src="/notities/kustweer.mp4" type="video/mp4">
  </video>
  <p class="meta" style="color:var(--muted);font-size:0.9rem">Elk vakje in de film is een uur van het jaar, gemiddeld over 1996-2025. Geluid: gesynthetiseerd zee- en windgeruis.</p>
</section>

<section class="chapter" id="zon">"""
body = body.replace('<section class="chapter" id="zon">', film, 1)

body = re.sub(r'<summary>Bronnen</summary>\s*<div>\s*<p>.*?</p>',
              '<summary>Bronnen</summary>\n    <div>\n      <p>KNMI-uurgegevens (open data, licentie CC BY 4.0) van 11 stations, opgehaald 27 november 2026. Stationswijzigingen uit de KNMI-rapporten WR-26-01, TR-26-04 en TR-394 en het KNMI-logboek wijzigingen uur- en daggegevens. Bewerking en analyse: Linda Hoeberigs.</p>',
              body, count=1, flags=re.S)
body = re.sub(r'<footer>.*?</footer>',
              '<footer><div class="inner back">Eigen analyse op openbare KNMI-data, november 2026. Code en resultaten: <a href="https://github.com/hoeberigs/kustweer-nagerekend">github.com/hoeberigs/kustweer-nagerekend</a>. <a href="/">Terug naar lindahoeberigs.com</a></div></footer>',
              body, count=1, flags=re.S)
body = body.replace("__DATA__", data)

page = head + head_rest + "</head>\n<body>\n" + body + "\n</body>\n</html>\n"
assert "__DATA__" not in page and "claude:viewport" not in page
out = f"{site_dir}/notities/kustweer.html"
open(out, "w", encoding="utf-8").write(page)

scripts = [b for a, b in re.findall(r"<script([^>]*)>(.*?)</script>", page, re.S) if "src=" not in a and "application/json" not in a]
assert len(scripts) == 1
h = base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()

csp = ("default-src 'none'; script-src 'sha256-" + h + "'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; media-src 'self'; base-uri 'self'; form-action 'none'; "
       "frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests")
hp = f"{site_dir}/_headers"
hdr = open(hp, encoding="utf-8").read()
stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
shutil.copy(hp, f"{backup_dir}/_headers.prewrite_{stamp}.bak")
hdr = re.sub(r"\n/notities/kustweer(\.html)?\n  Content-Security-Policy: [^\n]*\n", "\n", hdr)
block = f"\n/notities/kustweer\n  Content-Security-Policy: {csp}\n\n/notities/kustweer.html\n  Content-Security-Policy: {csp}\n"
hdr = hdr.rstrip("\n") + "\n" + block
open(hp, "w", encoding="utf-8").write(hdr)
print(out, len(page), "sha256-" + h)
