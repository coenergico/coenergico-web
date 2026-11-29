#!/usr/bin/env python3
"""Generador del sitio estático de CoenergiCo.

Lee los datos de fuente/datos/*.json y escribe las páginas HTML en sitio/.
Uso:  python fuente/build.py      (desde la carpeta del proyecto web)
Para agregar o cambiar productos, proyectos, lotes o documentos, edite los JSON y vuelva a ejecutarlo.
"""
import json, html, os, datetime, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
D = BASE / "fuente" / "datos"
OUT = BASE / "sitio"
E = json.loads((D / "empresa.json").read_text(encoding="utf-8"))
CATS = json.loads((D / "categorias.json").read_text(encoding="utf-8"))
PROD = json.loads((D / "productos.json").read_text(encoding="utf-8"))
PROY = json.loads((D / "proyectos.json").read_text(encoding="utf-8"))
LOTES = json.loads((D / "lotes.json").read_text(encoding="utf-8"))
DOCS = json.loads((D / "documentos.json").read_text(encoding="utf-8"))
CAT = {c["id"]: c for c in CATS}
for c in CATS:
    c["n"] = sum(1 for p in PROD if c["id"] in p["categorias"])
h = lambda s: html.escape(str(s), quote=True)
TEL = E["telefonos"]

NAV = [("index.html", "Inicio"), ("nosotros.html", "Nosotros"), ("productos.html", "Productos"), ("proyectos.html", "Proyectos"),
       ("lotes.html", "Lotes"), ("brochure.html", "Brochure"), ("documentos.html", "Documentos"), ("contacto.html", "Contacto")]

WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'

IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align:-3px;margin-right:.35rem"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'

ORG_LD = {
    "@context": "https://schema.org", "@type": "Organization", "name": E["nombre"], "url": E["dominio"],
    "logo": E["dominio"] + "/assets/img/logo-marca.png", "slogan": E["lema"], "taxID": E["nit"],
    "email": E["correo_ventas"], "telephone": "+57 " + TEL[0],
    "address": {"@type": "PostalAddress", "streetAddress": "Calle 14 # 13-22", "addressLocality": "Bogotá", "addressRegion": "Bogotá D.C.", "addressCountry": "CO"},
    "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": E["correo_ventas"], "telephone": "+57 " + TEL[0], "areaServed": "CO", "availableLanguage": "es"}],
    "sameAs": [E["instagram"]],
}


def page(path, title, desc, body, active="", ld=None, preview=False):
    depth = path.count("/")
    r = "../" * depth
    nav = "".join(
        f'<a href="{r}{u}"{" aria-current=\"page\"" if u == active else ""}>{h(t)}</a>' for u, t in NAV)
    lds = [ORG_LD] + ([ld] if ld else [])
    ldjson = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    canon = E["dominio"] + "/" + ("" if path == "index.html" else path)
    full_title = title if title.startswith("CoenergiCo") else f"{title} | CoenergiCo"
    head = f"""<title>{h(full_title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{h(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_CO">
<meta property="og:title" content="{h(full_title)}"><meta property="og:description" content="{h(desc)}">
<meta property="og:image" content="{E['dominio']}/assets/img/og.jpg"><meta property="og:url" content="{canon}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0e10">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{r}assets/css/estilos.css">
{ldjson}"""
    year = datetime.date.today().year
    shell = f"""<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{r}index.html" aria-label="CoenergiCo, inicio"><svg class="logo-anim" data-logo="{r}assets/img/logo-marca-sm.png" viewBox="0 0 628 182" width="158" height="46" role="img" aria-label="CoenergiCo S.A.S."><image href="{r}assets/img/logo-marca-sm.png" width="628" height="182"/></svg></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menú</button>
    <nav class="nav" id="nav" aria-label="Principal">{nav}
      <a class="cart-link" href="{r}cotizacion.html"{' aria-current="page"' if active == 'cotizacion.html' else ''}>Cotización <span class="cart-count" data-n="0">0</span></a>
    </nav>
  </div>
</header>
<main id="contenido">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <img src="{r}assets/img/logo-marca-sm.png" alt="CoenergiCo S.A.S." width="170" height="49">
        <p class="tag">{h(E['lema'])}</p>
        <p style="margin-top:1rem">{h(E['subtitulo'])}. Especialistas en redes eléctricas y áreas clasificadas.</p>
      </div>
      <div><h4>Productos</h4><ul>{''.join(f'<li><a href="{r}productos.html#{c["id"]}">{h(c["nombre"])}</a></li>' for c in CATS if not c.get('vacia'))}</ul></div>
      <div><h4>Empresa</h4><ul>
        <li><a href="{r}nosotros.html">Nosotros</a></li><li><a href="{r}proyectos.html">Proyectos</a></li><li><a href="{r}lotes.html">Compraventa de lotes</a></li>
        <li><a href="{r}brochure.html">Brochure</a></li><li><a href="{r}documentos.html">Documentos</a></li><li><a href="{r}privacidad.html">Tratamiento de datos</a></li></ul></div>
      <div><h4>Contacto</h4><ul>
        <li>{h(E['direccion'])}<br><span style="font-size:.82rem">{h(E['zona'])}</span></li>
        {''.join(f'<li><a href="tel:+57{t.replace(" ", "")}">{t}</a></li>' for t in TEL)}
        <li><a href="mailto:{E['correo_ventas']}">{E['correo_ventas']}</a></li>
        <li><a href="mailto:{E['correo_proyectos']}">{E['correo_proyectos']}</a></li>
        <li><a href="{E['instagram']}" target="_blank" rel="noopener" aria-label="Instagram de CoenergiCo">{IG_SVG}@{E['instagram_usuario']}</a></li></ul></div>
    </div>
    <div class="legal"><span>© {year} {h(E['nombre'])} · NIT {h(E['nit'])}. Todos los derechos reservados.</span><span>Las marcas mencionadas pertenecen a sus respectivos dueños.</span></div>
  </div>
</footer>
<a class="wa" href="https://wa.me/{E['whatsapp']}?text={html.escape('Hola CoenergiCo, quiero información sobre')}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{WA_SVG}</a>
<script>window.COE={{root:"{r}",whatsapp:"{E['whatsapp']}",ventas:"{E['correo_ventas']}",proyectos:"{E['correo_proyectos']}"}};</script>
<script src="{r}assets/js/app.js" defer></script>
<script src="{r}assets/js/logo-anim.js" defer></script>"""
    if preview:
        doc = head + "\n" + shell
    else:
        doc = f'<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{head}\n</head>\n<body>\n{shell}\n</body>\n</html>\n'
    return doc


def img(r, name, alt="", cls="", w=None, hgt=None, lazy=True, folder="p"):
    a = f' width="{w}" height="{hgt}"' if w else ""
    return f'<img src="{r}assets/img/{folder}/{name}.webp" alt="{h(alt)}"{a}{" loading=\"lazy\" decoding=\"async\"" if lazy else ""}{f" class=\"{cls}\"" if cls else ""}>'


def add_payload(p, r):
    return h(json.dumps({"id": p["id"], "nombre": p["nombre"], "ref": p.get("referencia", ""),
                         "img": f"{r}assets/img/p/{p['imagen']}.webp", "url": f"{r}productos/{p['id']}.html"}, ensure_ascii=False))


def pcard(p, r):
    cat = CAT[p["categorias"][0]]["nombre"]
    spec = " · ".join(v for k, v in p["specs"][:2])
    return f"""<article class="pcard" data-cats="{' '.join(p['categorias'])}">
  <div class="media">{img(r, p['imagen'], p['nombre'])}</div>
  <div class="body">
    <span class="cat">{h(cat)}{(' · ' + h(p['marca'])) if p['marca'] else ''}</span>
    <h3><a href="{r}productos/{p['id']}.html">{h(p['nombre'])}</a></h3>
    <p class="spec">{h(spec)}</p>
    <div class="actions"><button class="btn btn-ghost btn-sm" type="button" data-add="{add_payload(p, r)}">+ Agregar a cotización</button></div>
  </div>
</article>"""


def dark_hero(r, bg, eyebrow, title, lead, crumbs=None, extra=""):
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Ruta">' + ' <span aria-hidden="true">/</span> '.join(
            f'<a href="{r}{u}">{h(t)}</a>' if u else f'<span aria-current="page">{h(t)}</span>' for u, t in crumbs) + '</nav>'
    return f"""<section class="band-dark page-hero">
  <div class="photo-bg">{img(r, bg, '', folder='bg', lazy=False)}</div>
  <div class="wrap">{cr}
    <p class="eyebrow"><span class="lines"></span>{h(eyebrow)}</p>
    <h1 style="margin-top:.9rem">{title}</h1>
    <p class="lead">{lead}</p>{extra}
  </div>
</section>"""


def cta(r, title="¿Necesita una referencia que no ve en el catálogo?", text="Comercializamos más de 1500 productos de más de 20 marcas, y fabricamos bandejas y soportería a la medida de su proyecto."):
    return f"""<section class="band-dark cta">
  <div class="photo-bg">{img(r, 'cierre', '', folder='bg')}</div>
  <div class="wrap">
    <div><h2>{h(title)}</h2><p class="lead" style="margin-top:.8rem">{h(text)}</p></div>
    <div class="btn-row"><a class="btn btn-primary" href="{r}cotizacion.html">Solicitar cotización</a><a class="btn btn-ghost" href="https://wa.me/{E['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a></div>
  </div>
</section>"""


def sample_banner(what):
    return f"""<div class="sample-banner" role="note"><span class="badge badge-sample">Muestra</span>
<p><strong>Contenido de ejemplo.</strong> Esta sección ya está construida, pero {what} todavía son de ejemplo y no corresponden a datos reales de CoenergiCo. Se reemplazan editando <code>fuente/datos/{'proyectos' if 'proyecto' in what else 'lotes'}.json</code>.</p></div>"""


def form_block(kind, to, title, with_subject=False):
    sub = """<div class="field"><label for="asunto">Asunto</label><select id="asunto" name="asunto">
<option>Información de productos</option><option>Proyectos</option><option>Compraventa de lotes de material</option><option>Proveedores y alianzas</option><option>PQRS</option><option>Trabaje con nosotros</option></select></div>""" if with_subject else ""
    nit = '<div class="field"><label for="nit">NIT (opcional)</label><input id="nit" name="nit" autocomplete="off"></div>' if kind == "cotizacion" else ""
    if kind == "lote":
        sub = """<div class="field"><label for="tipo">Quiero</label><select id="tipo" name="tipo"><option>Vender un lote</option><option>Comprar un lote</option></select></div>"""
        nit = """<div class="field"><label for="estado_lote">Estado del material</label><select id="estado_lote" name="estado_lote"><option>Nuevo</option><option>Usado</option><option>Recuperado</option><option>Para reciclaje</option><option>No sé</option></select></div>"""
        sub += """<div class="two"><div class="field"><label for="material">Material *</label><input id="material" name="material" required placeholder="Ej.: cable de cobre, transformadores"><span class="err" data-err-for="material" hidden>Describa el material.</span></div><div class="field"><label for="cantidad_lote">Cantidad o peso aproximado</label><input id="cantidad_lote" name="cantidad_lote" placeholder="Ej.: 500 kg, 20 unidades"></div></div>"""
    return f"""<div class="panel">
<h2 style="font-size:1.35rem;text-transform:none;font-stretch:100%">{h(title)}</h2>
<form class="form" data-kind="{kind}" data-to="{to}" novalidate style="margin-top:1.2rem">
  <div class="two">
    <div class="field"><label for="nombre">Nombre y apellido *</label><input id="nombre" name="nombre" autocomplete="name" required><span class="err" data-err-for="nombre" hidden>Escriba su nombre.</span></div>
    <div class="field"><label for="empresa">Empresa</label><input id="empresa" name="empresa" autocomplete="organization"></div>
  </div>
  <div class="two">
    <div class="field"><label for="correo">Correo *</label><input id="correo" name="correo" type="email" autocomplete="email" required><span class="err" data-err-for="correo" hidden>Escriba un correo válido, por ejemplo nombre@empresa.com.</span></div>
    <div class="field"><label for="telefono">Celular *</label><input id="telefono" name="telefono" type="tel" autocomplete="tel" required><span class="err" data-err-for="telefono" hidden>Escriba un número de contacto.</span></div>
  </div>
  <div class="two">
    <div class="field"><label for="ciudad">Ciudad</label><input id="ciudad" name="ciudad" autocomplete="address-level2"></div>
    {nit or sub}
  </div>
  {sub if nit else ''}
  <div class="field"><label for="mensaje">{'Comentarios, especificaciones o referencias adicionales' if kind == 'cotizacion' else ('Origen, ubicación y detalles (puede enviar fotos por WhatsApp)' if kind == 'lote' else 'Mensaje')}</label><textarea id="mensaje" name="mensaje" rows="4"></textarea></div>
  <label class="check"><input type="checkbox" id="habeas" required><span>Autorizo a CoenergiCo S.A.S. a tratar mis datos personales para atender esta solicitud, según su <a href="privacidad.html">política de tratamiento de datos</a> (Ley 1581 de 2012).</span></label>
  <span class="err" data-err-for="habeas" hidden>Para continuar, acepte la autorización de tratamiento de datos.</span>
  <div class="btn-row"><button class="btn btn-primary" type="submit">{'Preparar solicitud' if kind == 'cotizacion' else 'Preparar mensaje'}</button></div>
</form>
<div class="result" hidden style="margin-top:1.4rem">
  <p><strong>Su solicitud está lista.</strong> Envíela por el canal que prefiera:</p>
  <pre></pre>
  <div class="btn-row">
    <a class="btn btn-primary wa-send" target="_blank" rel="noopener" href="#">Enviar por WhatsApp</a>
    <a class="btn btn-ghost mail-send" href="#">Enviar por correo</a>
    <button class="btn btn-ghost copy-msg" type="button">Copiar texto</button>
  </div>
  <p class="muted" style="font-size:.85rem">Correo de destino: <span class="mail-to" style="user-select:all"></span></p>
</div>
</div>"""


PAGES = {}

# ---------------- Inicio ----------------
def inicio(r=""):
    feat = ["led-beacon-m", "toma-appleton-adr15034", "reconectadores", "transformador-seco", "aisladores-polimericos", "bandeja-malla-300x100", "led-high-bay", "caja-prueba-explosion"]
    fp = [p for p in PROD if p["id"] in feat]
    fp.sort(key=lambda p: feat.index(p["id"]))
    order = [("areas-clasificadas", "big"), ("transmision", "wide"), ("transformacion", ""), ("bandejas-tuberia", ""), ("iluminacion", "wide"), ("distribucion", ""), ("electrificacion-control", "")]
    tiles = ""
    for cid, cls in order:
        c = CAT[cid]
        cnt = f'<span class="count">{c["n"]} productos</span>' if c["n"] else '<span class="count">Bajo pedido</span>'
        tiles += f'<a class="tile {cls}" href="productos.html#{cid}">{img(r, c["fondo"], "", folder="bg")}{cnt}<h3>{h(c["nombre"])}</h3><p>{h(c["corto"])}</p></a>'
    stats = "".join(f'<div class="stat"><b>{a}</b><span>{h(b)}</span></div>' for a, b in E["cifras"])
    body = f"""<section class="band-dark hero">
  <div class="photo-bg">{img(r, 'hero', '', folder='bg', lazy=False)}</div>
  <div class="wrap">
    <svg class="logo-anim hero-logo rise" data-logo="assets/img/logo-marca.png" viewBox="0 0 628 182" role="img" aria-label="CoenergiCo S.A.S."><image href="assets/img/logo-marca.png" width="628" height="182"/></svg>
    <p class="eyebrow rise" style="margin-top:2rem"><span class="lines"></span>Redes eléctricas y áreas clasificadas</p>
    <h1 class="rise d2" style="margin-top:1rem">Creados para servir con <em>energía</em></h1>
    <p class="lead rise d3">Suministramos equipos certificados a prueba de explosión, materiales para transmisión y transformación, y bandejas portacables fabricadas a la medida de su proyecto.</p>
    <div class="btn-row"><a class="btn btn-primary" href="productos.html">Ver catálogo</a><a class="btn btn-ghost" href="cotizacion.html">Solicitar cotización</a></div>
    <div class="stats">{stats}</div>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Categorías</p><h2>Respaldo técnico para la infraestructura energética</h2></div>
    <div class="bento">{tiles}</div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <div class="section-head row"><div style="display:grid;gap:.9rem"><p class="eyebrow"><span class="lines"></span>Destacados</p><h2>Productos más solicitados</h2></div><a class="btn btn-ghost" href="productos.html">Ver los {len(PROD)} productos</a></div>
    <div class="grid-products">{''.join(pcard(p, r) for p in fp)}</div>
  </div>
</section>
<section class="block" style="background:var(--surface);border-block:1px solid var(--line)">
  <div class="wrap">
    <div class="features">
      <div class="feature"><span class="lines"></span><h3>Productos certificados</h3><p class="muted">Equipos para áreas clasificadas y redes eléctricas que cumplen la normatividad aplicable, con fichas técnicas y certificados disponibles.</p></div>
      <div class="feature"><span class="lines"></span><h3>Fabricación a medida</h3><p class="muted">Bandejas portacables, soportería y soluciones ajustadas a las especificaciones de cada proyecto.</p></div>
      <div class="feature"><span class="lines"></span><h3>Marcas reconocidas</h3><p class="muted">Más de 20 marcas aliadas, entre ellas Appleton, Eaton y Sylvania, con asesoría técnica en la selección.</p></div>
    </div>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Marcas</p><h2>Comercializamos las mejores marcas</h2></div>
    <div class="brands">{''.join(f'<div>{img(r, m, m.capitalize(), folder="marcas")}</div>' for m in ['appleton', 'emerson', 'eaton', 'sylvania', 'soldexel'])}</div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap grid-3">
    <a class="card" href="proyectos.html" style="text-decoration:none;color:inherit"><div class="cover">{img(r, 'industria', '', folder='bg')}</div><div class="body"><p class="eyebrow"><span class="lines"></span>Proyectos</p><h3>Experiencia en campo</h3><p class="muted">Suministros y proyectos para el sector energético e industrial.</p></div></a>
    <a class="card" href="lotes.html" style="text-decoration:none;color:inherit"><div class="cover">{img(r, 'patio', '', folder='bg')}</div><div class="body"><p class="eyebrow"><span class="lines"></span>Lotes de material</p><h3>Compramos y vendemos lotes</h3><p class="muted">Material eléctrico de remates, desmontes y excedentes de obra.</p></div></a>
    <a class="card" href="brochure.html" style="text-decoration:none;color:inherit"><div class="cover">{img(r, 'subestacion', '', folder='bg')}</div><div class="body"><p class="eyebrow"><span class="lines"></span>Brochure</p><h3>Portafolio 2026</h3><p class="muted">Consulte el portafolio en línea o descárguelo en PDF.</p></div></a>
  </div>
</section>
{cta(r)}"""
    return page("index.html", "CoenergiCo S.A.S. | Productos para redes eléctricas y áreas clasificadas",
                "Proveedor en Bogotá de luminarias a prueba de explosión, productos Appleton, reconectadores, aisladores, transformadores y bandejas portacables. Más de 1500 productos y 20 marcas.",
                body, "index.html")

# ---------------- Productos ----------------
def productos(r=""):
    chips = f'<button class="chip" type="button" data-val="todas" aria-pressed="true">Todas <small>{len(PROD)}</small></button>' + "".join(
        f'<button class="chip" type="button" data-val="{c["id"]}" aria-pressed="false">{h(c["nombre"])} <small>{c["n"]}</small></button>' for c in CATS if c["n"])
    body = dark_hero(r, "planta", "Catálogo", "Productos especializados industriales",
                     f"{len(PROD)} referencias del portafolio 2026, organizadas por categoría. Agregue los productos que necesita a su lista y solicite la cotización en un solo paso.",
                     [("index.html", "Inicio"), ("", "Productos")]) + f"""
<section class="block">
  <div class="wrap catalog">
    <aside class="filters" aria-label="Filtros">
      <div><label class="lbl" for="q">Buscar</label><input class="search" id="q" type="search" placeholder="Ej.: Appleton, NEMA 7, 35 kV"></div>
      <div><span class="lbl">Categoría</span><div class="chips">{chips}</div></div>
      <p class="note">¿No encuentra la referencia? Cotizamos materiales de distribución, electrificación y control según su especificación.</p>
    </aside>
    <div>
      <p class="result-info" id="result-info" aria-live="polite"></p>
      <div class="grid-products">{''.join(pcard(p, r) for p in PROD)}</div>
    </div>
  </div>
</section>
{cta(r)}"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{E['dominio']}/productos/{p['id']}.html", "name": p["nombre"]} for i, p in enumerate(PROD)]}
    return page("productos.html", "Catálogo de productos",
                "Catálogo de productos para áreas clasificadas, transmisión eléctrica, transformación y bandejas portacables. Solicite su cotización en línea.",
                body, "productos.html", ld)


def producto(p):
    r = "../"
    c = CAT[p["categorias"][0]]
    gal = [p["imagen"]] + p["galeria"]
    thumbs = ""
    if len(gal) > 1:
        thumbs = '<div class="thumbs">' + "".join(
            f'<button type="button" aria-pressed="{str(i == 0).lower()}" data-src="{r}assets/img/p/{g}.webp" aria-label="Foto {i + 1}">{img(r, g, "")}</button>' for i, g in enumerate(gal)) + "</div>"
    specs = "".join(f"<tr><th scope=\"row\">{h(k)}</th><td>{h(v)}</td></tr>" for k, v in p["specs"])
    if p["referencia"]:
        specs = f"<tr><th scope=\"row\">Referencia</th><td>{h(p['referencia'])}</td></tr>" + specs
    if p["marca"]:
        specs = f"<tr><th scope=\"row\">Marca</th><td>{h(p['marca'])}</td></tr>" + specs
    related = [x for x in PROD if x["id"] != p["id"] and c["id"] in x["categorias"]][:4]
    body = f"""<section class="block" style="padding-top:clamp(1.5rem,4vw,2.5rem)">
  <div class="wrap">
    <nav class="crumbs" aria-label="Ruta" style="color:var(--muted)"><a href="{r}index.html" style="color:var(--fg)">Inicio</a> / <a href="{r}productos.html" style="color:var(--fg)">Productos</a> / <a href="{r}productos.html#{c['id']}" style="color:var(--fg)">{h(c['nombre'])}</a></nav>
    <div class="product">
      <div><div class="gallery"><img id="main-photo" src="{r}assets/img/p/{p['imagen']}.webp" alt="{h(p['nombre'])}"></div>{thumbs}</div>
      <div class="info">
        <p class="eyebrow"><span class="lines"></span>{h(c['nombre'])}</p>
        <h1>{h(p['nombre'])}</h1>
        <p class="lead" style="font-size:1.05rem">{h(p['corto'])}</p>
        <table class="spec-table"><caption class="muted" style="text-align:left;font-size:.8rem;letter-spacing:.1em;text-transform:uppercase;padding-bottom:.4rem">Ficha técnica</caption><tbody>{specs}</tbody></table>
        <div style="display:flex;flex-wrap:wrap;gap:.8rem;align-items:center">
          <div class="qty" data-for="cant"><button type="button" data-step="-1" aria-label="Menos">−</button><input id="cant" type="number" min="1" value="1" aria-label="Cantidad"><button type="button" data-step="1" aria-label="Más">+</button></div>
          <button class="btn btn-primary" type="button" data-qty-input="cant" data-add="{add_payload(p, r)}">Agregar a cotización</button>
          <a class="btn btn-ghost" target="_blank" rel="noopener" href="https://wa.me/{E['whatsapp']}?text={html.escape('Hola, quiero cotizar: ' + p['nombre'])}">Preguntar por WhatsApp</a>
        </div>
        <p class="note">Ficha técnica completa y certificado de conformidad disponibles a solicitud. Pronto se podrán descargar desde esta página.</p>
      </div>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><h2 style="font-size:1.5rem">Más en {h(c['nombre'])}</h2></div>
    <div class="grid-products">{''.join(pcard(x, r) for x in related)}</div>
  </div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "description": p["corto"],
          "image": f"{E['dominio']}/assets/img/p/{p['imagen']}.webp", "category": c["nombre"],
          "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in p["specs"]]}
    if p["marca"]:
        ld["brand"] = {"@type": "Brand", "name": p["marca"]}
    if p["referencia"]:
        ld["mpn"] = p["referencia"]
    return page(f"productos/{p['id']}.html", p["nombre"], f"{p['nombre']}: {p['corto']} Cotice con CoenergiCo en Bogotá.", body, "productos.html", ld)

# ---------------- Cotización ----------------
def cotizacion(r=""):
    body = dark_hero(r, "tablero", "Cotización", "Solicite su cotización",
                     "Revise los productos de su lista, ajuste cantidades y complete sus datos. Le respondemos desde ventas@coenergico.com.",
                     [("index.html", "Inicio"), ("", "Cotización")]) + f"""
<section class="block">
  <div class="wrap quote-layout">
    <div class="panel">
      <div class="section-head row" style="margin-bottom:1.2rem"><h2 style="font-size:1.35rem;text-transform:none;font-stretch:100%">Productos en su lista</h2><a class="btn btn-ghost btn-sm" href="productos.html">+ Agregar más</a></div>
      <div class="qlist" id="qlist"></div>
    </div>
    {form_block('cotizacion', E['correo_ventas'], 'Sus datos')}
  </div>
</section>"""
    return page("cotizacion.html", "Solicitar cotización", "Solicite la cotización de productos para redes eléctricas y áreas clasificadas.", body, "cotizacion.html")

# ---------------- Nosotros ----------------
def nosotros(r=""):
    stats = "".join(f'<div class="stat"><b>{a}</b><span>{h(b)}</span></div>' for a, b in E["cifras"])
    body = dark_hero(r, "subestacion", "Nosotros", "Especialistas en redes eléctricas y áreas clasificadas",
                     "Un portafolio de productos diseñados para garantizar seguridad, confiabilidad y desempeño en proyectos de infraestructura crítica.",
                     [("index.html", "Inicio"), ("", "Nosotros")], f'<div class="stats">{stats}</div>') + f"""
<section class="block">
  <div class="wrap split">
    <div style="display:grid;gap:1.1rem">
      <p class="eyebrow"><span class="lines"></span>Quiénes somos</p>
      <h2>Respaldo técnico para la infraestructura energética</h2>
      <p class="lead">CoenergiCo S.A.S. es una empresa con sede en Bogotá que suministra productos para redes eléctricas, transformación y áreas clasificadas, incluidas soluciones fabricadas a la medida de cada necesidad.</p>
      <p class="muted">Acompañamos a contratistas, operadores de red e industrias en la selección de equipos certificados, con más de 1500 productos y más de 20 marcas aliadas.</p>
    </div>
    {img(r, 'torres', 'Torres de transmisión', folder='bg')}
  </div>
</section>
<section class="block" style="background:var(--surface);border-block:1px solid var(--line)">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Lo que hacemos</p><h2>Seis frentes de trabajo</h2></div>
    <div class="features">{''.join(f'<div class="feature"><span class="lines"></span><h3>{h(c["nombre"])}</h3><p class="muted">{h(c["corto"])}</p></div>' for c in CATS if c['id'] != 'iluminacion')}</div>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Nuestra razón de ser</p><h2>Creados para servir con energía</h2></div>
    <div class="pmv">
      <div class="pmv-item"><h3>Propósito</h3><p>Llevar energía segura y confiable a la industria y las comunidades de Colombia, para que el progreso nunca se detenga.</p></div>
      <div class="pmv-item"><h3>Misión</h3><p>Somos aliados técnicos de la industria y el sector eléctrico: ofrecemos productos especializados certificados, proyectos de ingeniería y compraventa de lotes de material eléctrico con respuesta ágil, cumplimiento RETIE y un servicio cercano que convierte cada necesidad energética en una solución eficiente, segura y sostenible.</p></div>
      <div class="pmv-item"><h3>Visión</h3><p>En 2031 seremos la empresa referente en soluciones eléctricas e industriales de Colombia, reconocida por la innovación, la confiabilidad y el compromiso con la transición energética.</p></div>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Equipo directivo</p><h2>Quienes lideran CoenergiCo</h2></div>
    <div class="team">
      <div class="person"><span class="avatar" aria-hidden="true">AC</span><div><h3>Andrés Camelo Fernández</h3><p class="role">Gerente general · CEO</p><p class="muted">Dirige la estrategia comercial y las relaciones con clientes y aliados.</p></div></div>
      <div class="person"><span class="avatar" aria-hidden="true">JC</span><div><h3>Jean Paul Camelo Fernández</h3><p class="role">Director técnico · CTO</p><p class="muted">Lidera la ingeniería, la selección técnica de productos y la ejecución de proyectos.</p></div></div>
      <div class="person"><span class="avatar" aria-hidden="true">LM</span><div><h3>Leydy Martínez Mora</h3><p class="role">Directora financiera · CFO</p><p class="muted">Responde por las finanzas, la administración y el cumplimiento contable y tributario.</p></div></div>
    </div>
  </div>
</section>
<section class="block" id="politicas" style="background:var(--surface);border-block:1px solid var(--line)">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow"><span class="lines"></span>Políticas</p><h2>Cómo trabajamos</h2></div>
    <div class="features">
      <div class="feature"><span class="lines"></span><h3>Política de calidad</h3><p class="muted">Suministramos productos y soluciones que cumplen los requisitos del cliente, los reglamentos técnicos colombianos (RETIE y RETILAP) y las normas aplicables. Seleccionamos proveedores confiables, verificamos la trazabilidad y los certificados de cada producto, y mejoramos de forma continua nuestros procesos de atención, entrega y servicio posventa.</p></div>
      <div class="feature"><span class="lines"></span><h3>Política de seguridad y salud en el trabajo</h3><p class="muted">Protegemos la vida y la salud de nuestros trabajadores, contratistas y visitantes. Identificamos peligros, evaluamos y controlamos los riesgos, en especial el riesgo eléctrico y el trabajo en alturas, y cumplimos la normatividad vigente del Sistema de Gestión de Seguridad y Salud en el Trabajo (Decreto 1072 de 2015 y Resolución 0312 de 2019).</p></div>
      <div class="feature"><span class="lines"></span><h3>Política ambiental</h3><p class="muted">Prevenimos la contaminación y usamos los recursos de forma responsable. Promovemos productos eficientes en energía, gestionamos adecuadamente los residuos, incluidos los de aparatos eléctricos y electrónicos, y apoyamos la transición energética de nuestros clientes con soluciones de menor consumo.</p></div>
    </div>
  </div>
</section>
<section class="block">
  <div class="wrap split" style="align-items:start">
    <div style="display:grid;gap:1rem">
      <p class="eyebrow"><span class="lines"></span>Cumplimiento</p>
      <h2>Normas y certificaciones</h2>
      <p class="muted">Los productos que comercializamos cuentan con certificado de conformidad RETIE, o RETILAP en iluminación, cuando el reglamento lo exige. Los equipos para áreas clasificadas se suministran con su certificación para atmósferas explosivas. Puede solicitar los certificados de cualquier referencia.</p>
    </div>
    <ul class="cert-list">
      <li><span class="badge badge-ok">Vigente</span><span><strong>Productos con certificado RETIE / RETILAP</strong><br><span class="muted">Según cada referencia y fabricante</span></span></li>
      <li><span class="badge badge-warn">En proceso</span><span><strong>Sistema de gestión de calidad ISO 9001</strong></span></li>
      <li><span class="badge badge-warn">En proceso</span><span><strong>SG-SST: Decreto 1072 y Resolución 0312</strong></span></li>
      <li><span class="badge badge-warn">En proceso</span><span><strong>Registro Único de Proponentes (RUP)</strong></span></li>
    </ul>
  </div>
</section>
{cta(r, '¿Hablamos de su proyecto?', 'Escríbanos a proyectos@coenergico.com o por WhatsApp y un asesor técnico le responde.')}"""
    return page("nosotros.html", "Nosotros", "CoenergiCo S.A.S., empresa de Bogotá especialista en redes eléctricas y áreas clasificadas, con más de 1500 productos y 20 marcas aliadas.", body, "nosotros.html")

# ---------------- Proyectos (muestra) ----------------
def proyectos(r=""):
    cards = ""
    for p in PROY:
        figs = "".join(f"<div><b>{h(a)}</b><span>{h(b)}</span></div>" for a, b in p["cifras"])
        cards += f"""<article class="card"><div class="cover">{img(r, p['imagen'], '', folder='bg')}<span class="badge badge-sample">Muestra</span></div>
<div class="body"><p class="eyebrow">{h(p['sector'])}</p><h3>{h(p['titulo'])}</h3><p class="muted">{h(p['resumen'])}</p>
<dl class="kv"><dt>Cliente</dt><dd>{h(p['cliente'])}</dd><dt>Ubicación</dt><dd>{h(p['ubicacion'])}</dd><dt>Año</dt><dd>{h(p['anio'])}</dd></dl>
<div class="figs">{figs}</div></div></article>"""
    body = dark_hero(r, "industria", "Proyectos", "Proyectos y experiencia",
                     "Casos de suministro e implementación para el sector energético e industrial.",
                     [("index.html", "Inicio"), ("", "Proyectos")]) + f"""
<section class="block"><div class="wrap">
{sample_banner('los proyectos que se ven aquí')}
<div class="grid-3">{cards}</div>
</div></section>
{cta(r, '¿Tiene un proyecto en mente?', 'Cuéntenos el alcance y le preparamos una propuesta técnica y económica.')}"""
    return page("proyectos.html", "Proyectos", "Proyectos de suministro eléctrico y áreas clasificadas ejecutados por CoenergiCo.", body, "proyectos.html")

# ---------------- Lotes de material (muestra) ----------------
def lotes(r=""):
    disp = {"Disponible": "badge-ok", "Reservado": "badge-warn", "Vendido": "badge-off"}
    slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower().translate(str.maketrans("áéíóúñ", "aeioun"))).strip("-")
    estados = ["Nuevo", "Usado", "Recuperado", "Para reciclaje"]
    origenes = sorted({l["origen"] for l in LOTES})
    chips = '<button class="chip-l" type="button" data-val="todas" aria-pressed="true">Todos</button>' + "".join(
        f'<button class="chip-l" type="button" data-val="{slug(v)}" aria-pressed="false">{h(v)}</button>' for v in estados + origenes)
    cards = ""
    for l in LOTES:
        cards += f"""<article class="card lote" data-f="{slug(l['estado'])} {slug(l['origen'])}"><div class="cover cover-white">{img(r, l['imagen'], l['titulo'])}<span class="badge badge-sample">Muestra</span><span class="badge {disp.get(l['disponibilidad'], 'badge-off')}">{h(l['disponibilidad'])}</span></div>
<div class="body"><p class="eyebrow">{h(l['material'])}</p><h3>{h(l['titulo'])}</h3><p class="muted" style="font-size:.9rem">{h(l['detalle'])}</p>
<dl class="kv"><dt>Cantidad</dt><dd>{h(l['cantidad'])}</dd><dt>Estado</dt><dd>{h(l['estado'])}</dd><dt>Origen</dt><dd>{h(l['origen'])}</dd><dt>Ubicación</dt><dd>{h(l['ubicacion'])}</dd><dt>Precio</dt><dd>{h(l['precio'])}</dd></dl>
<div class="btn-row" style="margin-top:.4rem"><a class="btn btn-primary btn-sm" target="_blank" rel="noopener" href="https://wa.me/{E['whatsapp']}?text={html.escape('Hola, me interesa el lote: ' + l['titulo'])}">Me interesa</a></div></div></article>"""
    body = dark_hero(r, "patio", "Compraventa de lotes", "Lotes de material eléctrico",
                     "Compramos y vendemos lotes de material eléctrico e industrial que provienen de remates, desmontes, excedentes de obra y liquidaciones de inventario.",
                     [("index.html", "Inicio"), ("", "Lotes")]) + f"""
<section class="block"><div class="wrap">
{sample_banner('los lotes que se ven aquí')}
<div class="toolbar"><label for="qlote" style="position:absolute;left:-999px">Buscar lote</label><input class="search" id="qlote" type="search" placeholder="Buscar: cobre, transformador, bandeja…"><div class="seg seg-l">{chips}</div></div>
<p class="result-info" id="lote-info" aria-live="polite"></p>
<div class="grid-3">{cards}</div>
</div></section>
<section class="block" id="vender" style="padding-top:0"><div class="wrap quote-layout">
  <div style="display:grid;gap:1.1rem;align-content:start">
    <p class="eyebrow"><span class="lines"></span>Compramos y vendemos su lote</p>
    <h2>¿Tiene material para vender o busca un lote?</h2>
    <p class="lead">Evaluamos lotes de material eléctrico nuevo, usado o recuperado: cables, transformadores, luminarias, tableros, herrajes y chatarra eléctrica. Respondemos con una oferta o con las opciones disponibles.</p>
    <ul class="cert-list steps">
      <li><span class="badge badge-ok">1</span><span>Envíenos la descripción, la cantidad y fotos del material.</span></li>
      <li><span class="badge badge-ok">2</span><span>Lo revisamos y, si hace falta, visitamos el sitio.</span></li>
      <li><span class="badge badge-ok">3</span><span>Acordamos el precio, el retiro y la documentación.</span></li>
    </ul>
  </div>
  {form_block('lote', E['correo_ventas'], 'Cuéntenos de su lote')}
</div></section>"""
    return page("lotes.html", "Compraventa de lotes de material eléctrico", "Compra y venta de lotes de material eléctrico e industrial de remates, desmontes y excedentes de obra: cables, transformadores, luminarias y más.", body, "lotes.html")


# ---------------- Brochure ----------------
def brochure(r=""):
    chapters = ""
    n = 1
    for c in CATS:
        if not c["n"] or c["id"] == "iluminacion":
            continue
        items = [p for p in PROD if c["id"] in p["categorias"]][:8]
        minis = "".join(f'<a href="productos/{p["id"]}.html">{img(r, p["imagen"], "")}{h(p["nombre"])}</a>' for p in items)
        chapters += f"""<div class="chapter"><div class="num">{n:02d}</div><div><h2 style="font-size:1.5rem">{h(c['nombre'])}</h2><p class="muted" style="margin-top:.5rem">{h(c['corto'])}</p><div class="mini-products">{minis}</div><p style="margin-top:1rem"><a href="productos.html#{c['id']}">Ver los {c['n']} productos de esta categoría</a></p></div></div>"""
        n += 1
    body = dark_hero(r, "hero", "Brochure", "Portafolio de productos 2026",
                     "La versión en línea del portafolio, siempre actualizada con el catálogo. También puede descargarla en PDF para compartirla.",
                     [("index.html", "Inicio"), ("", "Brochure")],
                     '<div class="btn-row" style="margin-top:2rem"><a class="btn btn-primary" href="docs/Portafolio-CoenergiCo-2026.pdf" target="_blank" rel="noopener">Abrir PDF (1,9 MB)</a><a class="btn btn-ghost" target="_blank" rel="noopener" href="https://wa.me/?text=' + html.escape('Portafolio CoenergiCo 2026: ' + E['dominio'] + '/brochure.html') + '">Compartir por WhatsApp</a></div>') + f"""
<section class="block"><div class="wrap">
  <div class="section-head"><p class="eyebrow"><span class="lines"></span>Contenido</p><h2>Sobre nosotros</h2><p class="lead">Somos especialistas en redes eléctricas y áreas clasificadas, con un portafolio de productos diseñados para garantizar seguridad, confiabilidad y desempeño en proyectos de infraestructura crítica, incluyendo soluciones fabricadas a la medida de cada necesidad.</p></div>
  {chapters}
</div></section>
{cta(r)}"""
    return page("brochure.html", "Brochure 2026", "Portafolio de productos CoenergiCo 2026 en línea y en PDF.", body, "brochure.html")

# ---------------- Documentos ----------------
def documentos(r=""):
    cats = sorted({d["categoria"] for d in DOCS})
    seg = '<button type="button" data-val="todas" aria-pressed="true">Todos</button>' + "".join(f'<button type="button" data-val="{h(c)}" aria-pressed="false">{h(c)}</button>' for c in cats)
    est = {"Publicado": "badge-ok", "Borrador": "badge-warn", "Pendiente": "badge-off"}
    rows = ""
    for d in DOCS:
        if d["archivo"] and d["acceso"] == "Público":
            act = f'<a class="btn btn-ghost btn-sm" href="{d["archivo"]}" target="_blank" rel="noopener">Abrir</a>'
        elif d["acceso"] != "Público":
            act = '<span class="muted" style="font-size:.85rem">Con usuario</span>'
        else:
            act = '<span class="muted" style="font-size:.85rem">Próximamente</span>'
        rows += f'<tr data-cat="{h(d["categoria"])}"><td><strong>{h(d["titulo"])}</strong></td><td>{h(d["categoria"])}</td><td style="font-family:var(--f-mono);font-size:.82rem">{h(d["formato"])}</td><td>{h(d["acceso"])}</td><td><span class="badge {est[d["estado"]]}">{h(d["estado"])}</span></td><td>{act}</td></tr>'
    body = dark_hero(r, "datacenter", "Documentos", "Repositorio de documentos",
                     "Documentos corporativos, técnicos y comerciales de CoenergiCo. Los públicos se abren desde aquí; los de clientes y aliados requieren usuario.",
                     [("index.html", "Inicio"), ("", "Documentos")]) + f"""
<section class="block"><div class="wrap">
  <div class="toolbar"><label class="sr" for="qdoc" style="position:absolute;left:-999px">Buscar documento</label><input class="search" id="qdoc" type="search" placeholder="Buscar documento"><div class="seg">{seg}</div></div>
  <p class="result-info" id="doc-info" aria-live="polite"></p>
  <div class="table-wrap"><table class="doc-table"><thead><tr><th>Documento</th><th>Categoría</th><th>Formato</th><th>Acceso</th><th>Estado</th><th><span style="position:absolute;left:-999px">Acción</span></th></tr></thead><tbody>{rows}</tbody></table></div>
  <div class="lock"><span class="lines" style="color:var(--accent)"></span><div><h3>Área privada para clientes y aliados</h3><p class="muted">Contratos, certificados de experiencia, documentos de licitación y formatos internos, con usuario, permisos por rol y registro de descargas. Se habilita en la siguiente fase.</p></div><button class="btn btn-ghost" type="button" disabled>Iniciar sesión</button></div>
</div></section>"""
    return page("documentos.html", "Documentos", "Repositorio de documentos corporativos, técnicos y comerciales de CoenergiCo.", body, "documentos.html")

# ---------------- Contacto ----------------
def contacto(r=""):
    body = dark_hero(r, "torres", "Contacto", "Hablemos de su proyecto",
                     "Escríbanos por WhatsApp, correo o el formulario. Respondemos en horario hábil.",
                     [("index.html", "Inicio"), ("", "Contacto")]) + f"""
<section class="block"><div class="wrap quote-layout">
  {form_block('contacto', E['correo_ventas'], 'Envíenos un mensaje', with_subject=True)}
  <div class="panel">
    <dl class="contact-list">
      <div><dt>Dirección</dt><dd>{h(E['direccion'])}</dd><dd style="font-size:.88rem;font-weight:400;color:var(--muted);user-select:auto">{h(E['zona'])}</dd></div>
      <div><dt>Teléfonos y WhatsApp</dt><dd>{' · '.join(TEL)}</dd></div>
      <div><dt>Ventas</dt><dd>{E['correo_ventas']}</dd></div>
      <div><dt>Proyectos</dt><dd>{E['correo_proyectos']}</dd></div>
      <div><dt>Instagram</dt><dd><a href="{E['instagram']}" target="_blank" rel="noopener">@{E['instagram_usuario']}</a></dd></div>
    </dl>
    <div class="btn-row" style="margin-top:1.5rem"><a class="btn btn-primary" target="_blank" rel="noopener" href="https://wa.me/{E['whatsapp']}">Abrir WhatsApp</a><a class="btn btn-ghost" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&amp;query=Calle+14+%2313-22+Bogot%C3%A1+Colombia">Ver en el mapa</a><a class="btn btn-ghost" target="_blank" rel="noopener" href="{E['instagram']}">{IG_SVG}Síganos en Instagram</a></div>
  </div>
</div></section>"""
    return page("contacto.html", "Contacto", "Contacte a CoenergiCo en Bogotá: 322 805 5583, ventas@coenergico.com.", body, "contacto.html")

# ---------------- Privacidad ----------------
def privacidad(r=""):
    body = dark_hero(r, "tablero", "Legal", "Política de tratamiento de datos personales",
                     "Borrador basado en la Ley 1581 de 2012 y el Decreto 1377 de 2013. Debe revisarlo un abogado antes de publicar el sitio.",
                     [("index.html", "Inicio"), ("", "Tratamiento de datos")]) + f"""
<section class="block"><div class="wrap"><div class="prose">
<div class="sample-banner" role="note"><span class="badge badge-warn">Borrador</span><p><strong>Pendiente de revisión jurídica.</strong> Completar la fecha de entrada en vigencia.</p></div>
<h2>1. Responsable del tratamiento</h2><p>{h(E['nombre'])}, NIT {h(E['nit'])}, con domicilio en {h(E['direccion'])}, Colombia. Correo: {E['correo_ventas']}. Teléfono: {TEL[0]}.</p>
<h2>2. Finalidades</h2><ul><li>Atender solicitudes de cotización, información, PQRS y contacto comercial.</li><li>Enviar propuestas, facturas y comunicaciones relacionadas con la relación comercial.</li><li>Enviar información sobre productos y servicios, cuando el titular lo autorice.</li><li>Cumplir obligaciones legales, contables y tributarias.</li></ul>
<h2>3. Derechos del titular</h2><p>Conocer, actualizar, rectificar y suprimir sus datos; solicitar prueba de la autorización; ser informado sobre el uso de sus datos; presentar quejas ante la Superintendencia de Industria y Comercio y revocar la autorización.</p>
<h2>4. Cómo ejercerlos</h2><p>Escriba a {E['correo_ventas']} con el asunto «Datos personales». Las consultas se responden en un máximo de 10 días hábiles y los reclamos en 15 días hábiles, según la ley.</p>
<h2>5. Seguridad</h2><p>CoenergiCo adopta medidas técnicas y administrativas para proteger la información contra pérdida, consulta o uso no autorizado.</p>
<h2>6. Vigencia</h2><p>Esta política rige desde [fecha pendiente]. Los datos se conservan durante el tiempo necesario para cumplir las finalidades descritas.</p>
</div></div></section>"""
    return page("privacidad.html", "Tratamiento de datos personales", "Política de tratamiento de datos personales de CoenergiCo S.A.S. (Ley 1581 de 2012).", body)


def p404(r=""):
    body = dark_hero(r, "cierre", "Error 404", "No encontramos esta página", "Puede que el enlace haya cambiado. Vuelva al inicio o busque en el catálogo.", None,
                     '<div class="btn-row" style="margin-top:2rem"><a class="btn btn-primary" href="index.html">Ir al inicio</a><a class="btn btn-ghost" href="productos.html">Ver catálogo</a></div>')
    return page("404.html", "Página no encontrada", "Página no encontrada.", body)


def build(preview=False):
    global page
    files = {
        "index.html": inicio(), "productos.html": productos(), "cotizacion.html": cotizacion(), "nosotros.html": nosotros(),
        "proyectos.html": proyectos(), "lotes.html": lotes(), "brochure.html": brochure(), "documentos.html": documentos(),
        "contacto.html": contacto(), "privacidad.html": privacidad(), "404.html": p404(),
    }
    for p in PROD:
        files[f"productos/{p['id']}.html"] = producto(p)
    (OUT / "productos").mkdir(parents=True, exist_ok=True)
    for k, v in files.items():
        (OUT / k).write_text(v, encoding="utf-8")
    # SEO: sitemap, robots, llms.txt
    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{E['dominio']}/{'' if k == 'index.html' else k}</loc><lastmod>{today}</lastmod></url>" for k in files if k != "404.html")
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {E['dominio']}/sitemap.xml\n", encoding="utf-8")
    llms = [f"# {E['nombre']}", "", f"> {E['subtitulo']}. Especialistas en redes eléctricas y áreas clasificadas en {E['ciudad']}. Más de 1500 productos y más de 20 marcas aliadas.", "",
            f"Contacto: {E['correo_ventas']} · {E['correo_proyectos']} · {' · '.join(TEL)} · Instagram: {E['instagram']}", "", "## Categorías"]
    for c in CATS:
        llms.append(f"- {c['nombre']}: {c['corto']}")
    llms += ["", "## Productos"] + [f"- [{p['nombre']}]({E['dominio']}/productos/{p['id']}.html): {p['corto']}" for p in PROD]
    (OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
    return files


if __name__ == "__main__":
    f = build()
    print(f"{len(f)} páginas generadas en {OUT}")
