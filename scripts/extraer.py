"""Convierte las páginas descargadas de marxismo.school en data/articulos.json.

Uso: python3 scripts/extraer.py CARPETA
CARPETA contiene alarma.html (índice), llms.txt y pages/<slug>.html.
"""
import html, json, pathlib, re, sys

ORIGEN = "https://marxismo.school"
src = pathlib.Path(sys.argv[1])
MUNIS = re.compile(r"\bMunis\b|^G\. ?M\.$")
limpio = lambda s: html.unescape(re.sub(r"<.*?>", "", s)).strip()

indice = (src / "alarma.html").read_text()
indice = indice[indice.index('class="article-body'):]
numero = dict(re.findall(r"/hemeroteca/alarma/([^)/]+)\) — \S+ · (.+)", (src / "llms.txt").read_text()))

def enlace(m):
    h = m[1]
    if h.startswith("#"):
        return m[0]
    a = re.fullmatch(r"/hemeroteca/alarma/([^/#]+)(#.*)?", h)
    if a and a[1] in numero:
        return f'href="{a[1]}.html{a[2] or ""}"'
    return f'href="{ORIGEN}{h}"' if h.startswith("/") else m[0]

arts, mes = [], None
for m in re.finditer(r'<h3 id="m([\d-]+)">(.*?)</h3>|<li><a href="/hemeroteca/alarma/([^"]+)">(.*?)</a>', indice):
    if m[1]:
        mes = limpio(m[2]); continue
    slug = m[3]
    p = (src / "pages" / f"{slug}.html").read_text()
    cuerpo = re.search(r'<div class="article-body prose">(.*?)\n  </div>\n\n', p, re.S)[1].strip()
    assert not re.search(r"<(script|iframe|style|object|form)|<[^>]+\son\w+=|javascript:", cuerpo, re.I), slug
    ficha, _, resto = cuerpo.partition("</p>")
    assert ficha.startswith("<p><em>Alarma"), slug
    autor = re.search(r'class="author">(.*?)</span>', p)
    autor = limpio(autor[1]) if autor else ""
    lede = re.search(r'<p class="lede">(.*?)</p>', p, re.S)
    arts.append({
        "slug": slug, "titulo": limpio(m[4]), "ano": int(slug[:4]), "mes": mes,
        "numero": numero[slug], "autor": autor, "munis": bool(MUNIS.search(autor)),
        "resumen": limpio(lede[1]) if lede else "",
        "ficha": limpio(ficha).split(" PDF del")[0],
        "pdf": ORIGEN + re.search(r'href="([^"]+\.pdf)"', ficha)[1],
        "cuerpo": re.sub(r'href="([^"]*)"', enlace, resto.strip()),
    })
assert len(arts) == len(numero) == len({a["slug"] for a in arts}), (len(arts), len(numero))
json.dump(arts, open("data/articulos.json", "w"), ensure_ascii=False, indent=1)
print(len(arts), "artículos;", sum(a["munis"] for a in arts), "de Munis")
