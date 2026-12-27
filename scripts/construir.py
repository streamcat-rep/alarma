"""Genera el sitio estático en docs/ a partir de data/articulos.json."""
import html, itertools, json, pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent
docs = raiz / "docs"
arts = json.loads((raiz / "data/articulos.json").read_text())
e = html.escape
MUNIS = [a for a in arts if a["munis"]]
DESC = f"Los {len(arts)} artículos de «Alarma», boletín del Fomento Obrero Revolucionario (1958-1988), con filtro de los textos de G. Munis."

def serie(a):
    return next((v for k, v in (("tercera", "3"), ("nueva", "2")) if k in a["numero"]), "1")

def pagina(titulo, desc, base, cuerpo, script=""):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{base}icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}estilo.css">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera"><div class="ancho">
  <a class="marca" href="{base}index.html">Archivo <b>Alarma</b></a>
  <nav aria-label="Principal"><a href="{base}index.html">Todos</a><a href="{base}index.html?filtro=munis">Munis</a></nav>
</div></header>
<main id="contenido" class="ancho">
{cuerpo}
</main>
<footer class="pie"><div class="ancho">
  <p>Transcripciones y PDF: <a href="https://marxismo.school/hemeroteca/alarma">Escuela de marxismo</a>, que publica sus textos propios con <a href="https://creativecommons.org/publicdomain/zero/1.0/deed.es">licencia CC0 1.0</a>. Este sitio es una copia independiente, sin relación con la Escuela.</p>
</div></footer>
{script}</body>
</html>
"""

# ---------- portada ----------
anos, saltos = [], []
for ano, g in itertools.groupby(arts, key=lambda a: a["ano"]):
    g = list(g)
    saltos.append(f'<li><a href="#y{ano}">{ano}</a></li>')
    meses = []
    for mes, h in itertools.groupby(g, key=lambda a: a["mes"]):
        filas = []
        for a in h:
            autor = f' <span class="autor">{e(a["autor"])}</span>' if a["autor"] else ""
            filas.append(
                f'<li data-munis="{int(a["munis"])}" data-serie="{serie(a)}" data-autor="{e(a["autor"])}" data-resumen="{e(a["resumen"])}">'
                f'<a href="articulo/{a["slug"]}.html">{e(a["titulo"])}</a>{autor}</li>')
        meses.append(f'<section class="mes"><h3>{e(mes)}</h3>\n<ul>\n' + "\n".join(filas) + "\n</ul></section>")
    anos.append(f'<section class="ano" id="y{ano}"><h2>{ano} <small>{len(g)} artículo{"s" * (len(g) != 1)}</small></h2>\n' + "\n".join(meses) + "</section>")

portada = f"""<header class="portada">
  <h1>Alarma <span>(1958-1988)</span></h1>
  <p class="entradilla">Índice cronológico de los artículos de «Alarma», boletín del Fomento Obrero Revolucionario (FOR), con el texto íntegro de cada uno y el PDF de su número.</p>
</header>
<form class="filtros" role="search" hidden>
  <div class="botones" role="group" aria-label="Autor">
    <button type="button" data-filtro="" aria-pressed="true">Todos <small>{len(arts)}</small></button>
    <button type="button" data-filtro="munis" aria-pressed="false">Munis <small>{len(MUNIS)}</small></button>
  </div>
  <label>Serie <select name="serie"><option value="">Todas</option><option value="1">Primera serie</option><option value="2">Nueva serie</option><option value="3">Tercera serie</option></select></label>
  <label class="buscar">Buscar <input type="search" name="q" placeholder="Título, autor o tema" autocomplete="off"></label>
</form>
<p class="estado" role="status"></p>
<p class="nota" hidden>Textos firmados «G. Munis» (también en coautoría) o con sus iniciales, «G. M.». Muchos artículos de Alarma salieron sin firma y no se le atribuyen aquí.</p>
<div class="columnas">
  <nav class="indice" aria-label="Años"><ol>{"".join(saltos)}</ol></nav>
  <div class="lista">
{chr(10).join(anos)}
  <p class="vacio" hidden>Ningún artículo coincide. <button type="button">Quitar filtros</button></p>
  </div>
</div>"""
(docs / "index.html").write_text(pagina("Alarma (1958-1988)", DESC, "", portada, '<script src="filtro.js"></script>\n'))

# ---------- artículos ----------
dest = docs / "articulo"
dest.mkdir(parents=True, exist_ok=True)
for viejo in dest.glob("*.html"):
    viejo.unlink()

def paso(a, clase, rotulo):
    return f'<a class="{clase}" href="{a["slug"]}.html"><small>{rotulo}</small>{e(a["titulo"])}</a>' if a else "<span></span>"

def pager(lista, i, nombre, pre=""):
    ant = lista[i - 1] if i else None
    sig = lista[i + 1] if i + 1 < len(lista) else None
    return f'<nav class="paso" aria-label="{nombre}">{paso(ant, "ant", "Anterior" + pre)}{paso(sig, "sig", "Siguiente" + pre)}</nav>'

pos = {a["slug"]: i for i, a in enumerate(MUNIS)}
for i, a in enumerate(arts):
    autor = e(a["autor"])
    if a["munis"]:
        autor = f'<a href="../index.html?filtro=munis">{autor}</a>'
    c = f"""<article class="articulo">
<header>
  <p class="ruta"><a href="../index.html#y{a["ano"]}">Alarma, {a["ano"]}</a></p>
  <h1>{e(a["titulo"])}</h1>
  <p class="entradilla">{e(a["resumen"])}</p>
  <p class="datos">{f'<span class="autor">{autor}</span>' if autor else ""}<span>{e(a["ficha"])}</span><a href="{e(a["pdf"])}">PDF del número</a></p>
</header>
<div class="texto">
{a["cuerpo"]}
</div>
{pager(MUNIS, pos[a["slug"]], "Artículos de Munis", " de Munis") if a["munis"] else ""}
{pager(arts, i, "Todos los artículos")}
<p class="fuente">Transcripción original en <a href="https://marxismo.school/hemeroteca/alarma/{a["slug"]}">marxismo.school</a></p>
</article>"""
    (dest / f'{a["slug"]}.html').write_text(pagina(f'{a["titulo"]} | Alarma', a["resumen"], "../", c))
(docs / ".nojekyll").touch()
print(len(arts), "páginas")
