"""Revisa el sitio generado, sin conexión. Uso: python3 _fuente/revisar.py [carpeta de la versión anterior]

Falla si hay enlaces internos rotos, páginas huérfanas, canonical u hreflang incorrectos, títulos repetidos o largos,
datos estructurados que no calzan, botones de Amazon a un ASIN desconocido o precios de Amazon escritos a mano.
Con la carpeta anterior, además compara qué botones de Amazon desaparecieron o cambiaron de etiqueta."""
import glob, html, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); B = "https://seamhorizon.com/"
def paginas(r): return sorted(p for p in glob.glob("*.html", root_dir=r) + glob.glob("cl/*.html", root_dir=r))
T = {p: open(os.path.join(R, p)).read() for p in paginas(R)}
viva = {p: t for p, t in T.items() if "noindex" not in t}
err = []; e = err.append
entra = {p: set() for p in viva}; sal = {}
g = lambda rx, t: (re.search(rx, t, re.S) or [None, None])[1]
for p, t in T.items():
    for a in re.findall(r'(?:href|src|poster)="([^"]+)"', t) + [x.split()[0] for s in re.findall(r'srcset="([^"]+)"', t) for x in s.split(", ")]:
        a = html.unescape(a)
        if re.match(r"(https?:|mailto:|tel:|data:|javascript:)", a): continue
        r, _, h = a.partition("#"); r = r.split("?")[0]
        d = p if not r else (r.lstrip("/") if r.startswith("/") else os.path.normpath(os.path.join(os.path.dirname(p), r)))
        if d in ("", "."): d = "index.html"
        if not os.path.exists(os.path.join(R, d)): e(f"{p}: enlace roto {a}"); continue
        if h and d in T and f'id="{h}"' not in T[d]: e(f"{p}: ancla inexistente {a}")
        if d in entra and d != p: entra[d].add(p)
tit, des = {}, {}
for p, t in viva.items():
    url = B + ("" if p == "index.html" else p)
    if g(r'rel="canonical" href="([^"]+)"', t) != url: e(f"{p}: canonical")
    a, d = html.unescape(g(r"<title>(.*?)</title>", t)), html.unescape(g(r'name="description" content="([^"]*)"', t))
    if len(a) > 60: e(f"{p}: título de {len(a)}")
    if len(d) > 158: e(f"{p}: descripción de {len(d)}")
    for m, v, n in ((tit, a, "título"), (des, d, "descripción")):
        if v in m: e(f"{p}: {n} repetido con {m[v]}")
        m[v] = p
    if len(re.findall(r"<h1[ >]", t)) != 1: e(f"{p}: h1")
    if not entra[p] and p != "index.html": e(f"{p}: huérfana")
    for m in re.findall(r"<img [^>]*>", t):
        if " alt=" not in m or (" width=" not in m and "/rep/" not in m): e(f"{p}: imagen sin alt o tamaño {m[:70]}")
    hl = dict(re.findall(r'rel="alternate" hreflang="([\w-]+)" href="([^"]+)"', t))
    for l, u in hl.items():
        q = u[len(B):] or "index.html"
        if q not in viva or f'hreflang="{g(chr(60) + "html lang=.(..)", t)}" href="{url}"' not in viva[q]: e(f"{p}: hreflang {l} no es recíproco")
    ld = json.loads(g(r'<script type="application/ld\+json">(.*?)</script>', t))
    s = json.dumps(ld, ensure_ascii=False)
    if '"price"' in s and not p.startswith("cl/"): e(f"{p}: precio en datos estructurados")
    vis = html.unescape(re.sub(r"<[^>]+>", " ", t[t.index("<body"):]))
    vis = re.sub(r"\s+", " ", vis)
    for x in ld["@graph"]:
        if x.get("@type") == "FAQPage":
            for q in x["mainEntity"]:
                if re.sub(r"\s+", " ", q["name"]) not in vis: e(f"{p}: pregunta de FAQ no visible: {q['name']}")
    sinpromo = re.sub(r'<p class="promo".*?</p>', "", t)
    if re.search(r"USD ?\d", sinpromo): e(f"{p}: precio en USD escrito a mano")
sm = open(os.path.join(R, "sitemap.xml")).read(); locs = set(re.findall(r"<loc>([^<]+)</loc>", sm))
for p in viva:
    if B + ("" if p == "index.html" else p) not in locs: e(f"{p}: falta en el sitemap")
for l in locs:
    if (l[len(B):] or "index.html") not in viva: e(f"sitemap: sobra {l}")
src = open(os.path.join(R, "_fuente", "build.py")).read()
def amz(r, ps):
    return {(p, *x) for p in ps for x in re.findall(r'href="https://www\.amazon\.[a-z.]+/dp/(\w+)(?:\?maas=(\w+))?[^"#]*" data-clic="amazon" data-libro="([^"]*)" data-formato="([^"]*)"', open(os.path.join(r, p)).read())}
A = amz(R, viva)
for p, a, tag, lib, fm in A:
    if a not in src: e(f"{p}: ASIN desconocido {a}")
    if not lib or not fm: e(f"{p}: botón sin libro o formato {a}")
# Otras tiendas de Amazon: solo fichas comprobadas (PLAZAS en build.py) y nunca con la etiqueta de Estados Unidos
ns = {}; exec(src[src.index("_KINDLE = ["):src.index("PAISES = [")], ns)
otras = set()
for p, t in viva.items():
    for u in re.findall(r'"(https://www\.amazon\.(?!com/)[^"]+)"', t):
        otras.add(html.unescape(u))
        if html.unescape(u) not in {x for d in ns["PLAZAS"].values() for x in d.values()}: e(f"{p}: ficha no comprobada {u}")
    ids = re.findall(r' id="([^"]+)"', t)
    if len(ids) != len(set(ids)): e(f"{p}: id repetido {sorted({x for x in ids if ids.count(x) > 1})}")
faltan = {x for d in ns["PLAZAS"].values() for x in d.values()} - otras
if faltan: print("Aviso, fichas comprobadas que no están en ninguna página:", sorted(faltan))
print(f"{len(otras)} fichas de otras tiendas de Amazon, todas comprobadas")
print(f"{len(viva)} páginas indexables, {len(T) - len(viva)} con noindex, {len(A)} destinos de Amazon distintos por página")
if len(sys.argv) > 1:
    o = sys.argv[1]; O = amz(o, [p for p in paginas(o) if "noindex" not in open(os.path.join(o, p)).read()])
    print("URL que existían y ya no:", sorted(set(paginas(o)) - set(T)) or "ninguna")
    print("Botones que salieron:", sorted({(p, a) for p, a, *_ in O} - {(p, a) for p, a, *_ in A}) or "ninguno")
    print("Botones nuevos:", len({(p, a) for p, a, *_ in A} - {(p, a) for p, a, *_ in O}))
    com = lambda r, ps: {(p, *x) for p in ps for x in re.findall(r'href="https://www\.amazon\.com/dp/(\w+)(?:\?maas=(\w+))?[^"#]*" data-clic="amazon"', open(os.path.join(r, p)).read())}
    tg = {(p, a): t for p, a, t in com(o, {x[0] for x in O})}; print("Etiquetas de Amazon.com cambiadas:", [(p, a) for p, a, t in com(R, viva) if tg.get((p, a), t) != t] or "ninguna")
print("\n".join(err) or "Sin errores"); sys.exit(bool(err))
