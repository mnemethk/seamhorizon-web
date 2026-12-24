import re
import json, html, os, subprocess, datetime
OUT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))  # raíz del repo
BASE = "https://seamhorizon.com"
PRECIOS_CL = "2026-12-22"     # fecha en que se revisaron una por una las fichas de Carlos en librerías
try:
    from zoneinfo import ZoneInfo
    BUILD_DATE = datetime.datetime.now(ZoneInfo("America/Santiago")).date().isoformat()
except Exception:
    BUILD_DATE = datetime.date.today().isoformat()
AMZ = "https://www.amazon.com/dp/"

# Amazon Attribution (campaña "Sitio seamhorizon.com", 1-12-2026): un grupo por libro
_AA = {"es": "maas_adg_69B5CE66A62126DA976047B203DDC56E_afap_abs", "en": "maas_adg_3ACC82BE7373B4F92D2DFD77DCCC78B4_afap_abs",
       "ck": "maas_adg_E358A44AF0476A55A2863C933EE829FE_afap_abs", "emi": "maas_adg_48F0288A1E67DE7BBF1F65379C2C6FE6_afap_abs"}
# Cada ASIN con su grupo. Si un botón nuevo de Amazon trae un ASIN que no está aquí, el build avisa
# y lo deja en el grupo de Emi y Atín: agrégalo a esta tabla con su grupo correcto.
AATAG = {"B0H565MKHJ": _AA["es"], "9560304038": _AA["es"], "B0H54KXNSQ": _AA["en"],
         "B0HRBG9587": _AA["ck"], "B0HQRNYZKK": _AA["ck"], "B0HRBC19RK": _AA["ck"], "_emi": _AA["emi"]}
for _a in ["B0HH9DDPD8", "B0HSXB8J1L", "B0HJL3MC4V", "B0HTDWL8GQ", "B0GYQ9ST4P", "B0HJHYGR52", "B0FV6TZ842", "B0FX521YWJ", "B0HTDVT2GN", "B0HSNJSL1K", "B0HHXSCQ4B", "B0HV2BXQPY", "B0HV28QJ4S", "B0HTRWV9NT", "B0HTK9T337", "B0HVWH6VC1", "B0HVZYKJK9", "B0HTKKH167", "B0HVZX1292"]:
    AATAG[_a] = _AA["emi"]
# Etiquetas por edición (12-12-2026, CSV de Matías "SEAM_Attribution_20"): 20 destinos de Amazon.com con su propia
# etiqueta de Attribution. Solo se usan en las 4 páginas de libros (PAG_ED). Las demás páginas (fichas de cuentos,
# recetas, editorial, portada) siguen con la etiqueta del grupo (AATAG). No reutilizar estas etiquetas en redes sociales.
AATAG_ED = {
    "B0HTK9T337": "maas_adg_FB6657CCE0435C5ECB9C5B7B82492F4B_afap_abs",  # Escuela · Kindle
    "B0GYQ9ST4P": "maas_adg_A44FE65631CFD778C8FBFD74CEBD2CF6_afap_abs",  # Bunny · Kindle
    "B0H54KXNSQ": "maas_adg_FAB9E448F01D8916BECFA3DE0971BC70_afap_abs",  # Budapest EN · Kindle
    "B0HTRWV9NT": "maas_adg_59D162BB59EA0179653AA323FA205546_afap_abs",  # Unicornio · Kindle
    "B0H565MKHJ": "maas_adg_4E793357A593C479E3B665AFDE814D34_afap_abs",  # Budapest ES · Kindle
    "B0HQRNYZKK": "maas_adg_D2B6BE5FE092CB8125770FBE5A683224_afap_abs",  # Cocina · Tapa dura
    "B0HTDWL8GQ": "maas_adg_1F10BC3BF7F5D75E7702F58FD22F063C_afap_abs",  # Reina de los mares · Tapa blanda
    "B0HJHYGR52": "maas_adg_00EE9C56645C111FB4FE153C24815378_afap_abs",  # Futuro · Kindle
    "B0HRBG9587": "maas_adg_F3859C1D30E92E8096DE578261072DD7_afap_abs",  # Cocina · Tapa blanda
    "B0HV2BXQPY": "maas_adg_25E444341D6094C1CB9A85BDE5E13B6A_afap_abs",  # Unicornio · Tapa blanda
    "B0FX521YWJ": "maas_adg_8F087B69AAD9775C021163A9188DA830_afap_abs",  # Saturno · Kindle
    "B0FV6TZ842": "maas_adg_3DCD012ED2AC67D92DBEDA2ABF8FDC2D_afap_abs",  # Crucero · Kindle
    "B0HTDVT2GN": "maas_adg_F28A8055FB20336BD69A1C3BC3765A4B_afap_abs",  # Saturno · Tapa blanda
    "B0HV28QJ4S": "maas_adg_9E63EAA92971DACDED43517E242C7451_afap_abs",  # Escuela · Tapa blanda
    "B0HSNJSL1K": "maas_adg_C5DAFEB199AB9F828243CF8B3499E077_afap_abs",  # Atín se convirtió en Ecosh · Kindle
    "B0HRBC19RK": "maas_adg_111F23FF628381FD9A7B9443BCB0F3C2_afap_abs",  # Cocina · Kindle
    "B0HJL3MC4V": "maas_adg_42716716CDD5E16E1F556CF3075EA805_afap_abs",  # Reina de los mares · Kindle
    "B0HSXB8J1L": "maas_adg_BA30009452FD02047569BDDC9207E864_afap_abs",  # 22 cuentos · Tapa dura
    "9560304038": "maas_adg_E7E6CB35ECB84C61D28B71D5CDC94723_afap_abs",  # Budapest ES · Tapa blanda
    "B0HH9DDPD8": "maas_adg_6D9BA3E4948EB6CC427176FE61AC147A_afap_abs",  # 22 cuentos · Kindle
}
PAG_ED = {"las-amistades-de-emi-y-atin.html", "cocina-hungara-de-familia.html", "el-equilibrista-de-budapest.html",
          "the-budapest-tightrope-walker.html"}
# 16-12-2026 (encargo de Matías): editorial.html, las 8 fichas de cuentos y las 14 recetas usan, por ASIN, la misma URL
# con etiqueta por edición que ya publican las páginas de libros. Un ASIN sin etiqueta propia sigue con la del grupo.
# Etiquetas creadas por Matías el 24-12-2026, solo para la web y solo para Amazon.com. Valen en todas las páginas.
# Las de redes sociales son otras y no van aquí.
AATAG_WEB = {
    "B0HX4W1P8J": "maas_adg_256688FD7CBA9FD869A64D2848B9A6F4_afap_abs",  # Clásicos ES · Kindle
    "B0HTMHBY6T": "maas_adg_A0927E3C6D26A0E0C3520A4E7C934F3B_afap_abs",  # Clásicos EN · Kindle
    "B0HVWH6VC1": "maas_adg_E2ADEF646150ED53F159242CA1CD0E45_afap_abs",  # Escuela EN · Kindle
    "B0HVZYKJK9": "maas_adg_7CBE0DADC2163C45DCEF9BEDB9E9FD25_afap_abs",  # Escuela EN · tapa blanda
    "B0HTKKH167": "maas_adg_13CE73CD4C24B266B0F17BDB47864524_afap_abs",  # Saturno EN · Kindle
    "B0HVZX1292": "maas_adg_85894EBFD86AC86DBE86C2C1785D9400_afap_abs",  # Saturno EN · tapa blanda
}
AATAG.update(AATAG_WEB); AATAG_ED.update(AATAG_WEB)
def usa_ed(fname):
    return (fname in PAG_ED or fname in ("editorial.html", "libros-infantiles.html") or fname.startswith("receta-")
            or fname in {c["slug"] + ".html" for c in globals().get("CUENTOS", [])})
AAWARN = set()
# Ediciones a la venta que todavía no tienen etiqueta de Attribution: su botón sale con el enlace limpio de Amazon.
# Cuando Matías cree la etiqueta, se pasa el ASIN a AATAG y a AATAG_ED y se borra de aquí.
SIN_ETIQUETA = {"B0HX9318N6", "B0HX8MP78K", "B0HXBWGK5H",  # clásicos impresos ES y EN (tapa blanda solo en español, publicada el 22-12-2026)
                "B0DBR2D8ND", "9564184487", "B0DBRDVJWN"}  # Diario de un viajero
# Libro y formato de cada ASIN: van como data-* en cada botón de Amazon para medir clics por libro, formato y tienda
ASINFMT = {"B0H565MKHJ": ("El Equilibrista de Budapest", "ebook"), "9560304038": ("El Equilibrista de Budapest", "tapa-blanda"),
           "B0H54KXNSQ": ("The Budapest Tightrope Walker", "ebook"), "B0HRBG9587": ("Cocina Húngara de Familia", "tapa-blanda"),
           "B0HQRNYZKK": ("Cocina Húngara de Familia", "tapa-dura"), "B0HRBC19RK": ("Cocina Húngara de Familia", "ebook"),
           "B0HH9DDPD8": ("Las Amistades de Emi y Atín, 22 cuentos", "ebook"), "B0HSXB8J1L": ("Las Amistades de Emi y Atín, 22 cuentos", "tapa-dura"),
           "B0HX4W1P8J": ("10 cuentos clásicos ilustrados para niños", "ebook"), "B0HTMHBY6T": ("10 Illustrated Classics for Young Readers", "ebook"),
           "B0HXBWGK5H": ("10 cuentos clásicos ilustrados para niños", "tapa-blanda"),
           "B0DBR2D8ND": ("Diario de un viajero", "ebook"), "9564184487": ("Diario de un viajero", "tapa-blanda"), "B0DBRDVJWN": ("Diario de un viajero", "tapa-dura"),
           "B0HX9318N6": ("10 cuentos clásicos ilustrados para niños", "tapa-dura"), "B0HX8MP78K": ("10 Illustrated Classics for Young Readers", "tapa-dura"),
           "B0HHXSCQ4B": ("Las Amistades de Emi y Atín, serie", "serie")}
def aatag(asin):
    if asin not in AATAG:
        AAWARN.add(asin)
    return AATAG.get(asin, AATAG["_emi"])

# Invitación neutral a opinar (16-12): va a la sección de opiniones de la página del libro en Amazon.com, sin etiqueta
# de Attribution (no es un clic de compra). Solo ASIN ya publicados en el sitio.
def opinion(asin, en=False):
    t = "Already read it? Share your review on Amazon" if en else "¿Ya lo leíste? Comparte tu opinión en Amazon"
    return (f'<p class="opina"><a href="https://www.amazon.com/dp/{asin}#customerReviews" data-clic="opinion" '
            f'data-asin="{asin}" rel="nofollow">{t} →</a></p>')

# Promociones de KDP confirmadas por Kaki (gratis y Countdown, REPORTES 7-12 y 14-12), hora del Pacífico. Cada aviso se muestra solo dentro de sus fechas.
# ini y fin en UTC: 00:00 del Pacífico (UTC-8) del primer día y del día siguiente al último. "ultimo" es el último día gratis.
PROMOS = [
    {"slugs": {"el-dia-que-conocimos-a-bunny", "emi-la-reina-de-los-mares", "ecosh-viaja-a-saturno"},
     "ini": "2026-12-06T08:00:00Z", "fin": "2026-12-11T08:00:00Z", "ultimo": "2026-12-10", "texto": "Gratis en Kindle hasta el 10 de diciembre (Amazon.com, hora del Pacífico)"},
    {"slugs": {"la-escuela-de-los-animales-amigos"},
     "ini": "2026-12-07T08:00:00Z", "fin": "2026-12-12T08:00:00Z", "ultimo": "2026-12-11", "texto": "Gratis en Kindle hasta el 11 de diciembre (Amazon.com, hora del Pacífico)"},
    {"slugs": {"el-unicornio-blanco"},
     "ini": "2026-12-12T08:00:00Z", "fin": "2026-12-17T08:00:00Z", "ultimo": "2026-12-16", "texto": "Gratis en Kindle hasta el 16 de diciembre (Amazon.com, hora del Pacífico)"},
    # Kaki, REPORTES 14-12: Emi viaja al futuro gratis 18 al 20-12 y 26 al 27-12 (programado en KDP).
    {"slugs": {"emi-viaja-al-futuro"},
     "ini": "2026-12-18T08:00:00Z", "fin": "2026-12-21T08:00:00Z", "ultimo": "2026-12-20", "texto": "Gratis en Kindle hasta el 20 de diciembre (Amazon.com, hora del Pacífico)"},
    {"slugs": {"emi-viaja-al-futuro"},
     "ini": "2026-12-26T08:00:00Z", "fin": "2026-12-28T08:00:00Z", "ultimo": "2026-12-27", "texto": "Gratis en Kindle hasta el 27 de diciembre (Amazon.com, hora del Pacífico)"},
    # Kaki, REPORTES 14-12: Kindle Countdown del Equilibrista ES y EN en Amazon.com, USD 0,99 (lista 2,99),
    # del 2-1-2027 08:00 al 5-1-2027 08:00 hora del Pacífico (16:00Z). No es gratis: el texto lo dice.
    {"slugs": {"el-equilibrista-de-budapest"},
     "ini": "2027-01-02T16:00:00Z", "fin": "2027-01-05T16:00:00Z", "ultimo": "2027-01-05", "texto": "Oferta Kindle: USD 0,99 hasta el 5 de enero a las 8:00 (Amazon.com, hora del Pacífico)"},
    {"slugs": {"the-budapest-tightrope-walker"},
     "ini": "2027-01-02T16:00:00Z", "fin": "2027-01-05T16:00:00Z", "ultimo": "2027-01-05", "texto": "Kindle deal: USD 0.99 until January 5, 8:00 a.m. (Amazon.com, Pacific time)"},
]
def promo_html(slug):
    return "".join(f'<p class="promo" data-ini="{p["ini"]}" data-fin="{p["fin"]}">{p["texto"]}</p>'
                   for p in PROMOS if slug in p["slugs"] and BUILD_DATE <= p["ultimo"])
PROMOJS = """<script>(function(){var n=Date.now();[].forEach.call(document.querySelectorAll('.promo[data-fin]'),function(p){if(n<Date.parse(p.dataset.ini)||n>=Date.parse(p.dataset.fin))p.remove()})})();</script>"""

# Fecha real de último cambio de cada página para el sitemap (Google solo usa lastmod si es exacto)
CHANGED = {}
def _git(*a):
    try:
        r = subprocess.run(["git", "-C", OUT, *a], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None
    except Exception:
        return None
# En un clon recortado (shallow) el primer commit parece crear todas las páginas y las fechas salen malas: el build avisa.
SHALLOW = (_git("rev-parse", "--is-shallow-repository") or "").strip() == "true"
def _git_date(path):
    # Fecha del último commit que cambió el contenido. Un commit que solo cambió la versión de styles.css (?v=) no cuenta:
    # el 17-12 ese cambio movía la fecha de las 35 URL aunque solo cambiaron editorial y la serie.
    log = [l.split() for l in (_git("log", "--format=%H %cs", "--", path) or "").splitlines()]
    for i, (h, d) in enumerate(log):
        if i + 1 == len(log): return d
        a, b = _git("show", f"{h}:{path}"), _git("show", f"{log[i + 1][0]}:{path}")
        if a is None or b is None or _norm(a) != _norm(b): return d
    return None
def lastmod(fname):
    if CHANGED.get(fname):
        return BUILD_DATE
    return _git_date(fname) or BUILD_DATE
def _norm(s):
    return re.sub(r'styles\.css\?v=[0-9a-f]+', 'styles.css', s)
def _committed(fname):
    # Versión guardada en git (HEAD). Se compara contra ella y no contra el archivo en disco: si el build corre dos veces
    # antes del commit, la segunda corrida no ve cambios y el sitemap quedaba con la fecha del commit anterior (16-12).
    try:
        r = subprocess.run(["git", "-C", OUT, "show", "HEAD:" + fname], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None
    except Exception:
        return None
def write_page(fname, doc):
    p = os.path.join(OUT, fname)
    old = _committed(fname)
    if old is None:
        old = open(p).read() if os.path.exists(p) else ""
    CHANGED[fname] = _norm(old) != _norm(doc)
    open(p, "w").write(doc)
E = html.escape
IG = {"emi": "https://www.instagram.com/lasamistadesdeemiyatin/", "cocina": "https://www.instagram.com/cocinahungara/",
      "eq": "https://www.instagram.com/elequilibristadebudapest/"}
RECETAS = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "recetas.json")))

ORG = {"@type": "Organization", "@id": BASE + "/#seam", "name": "SEAM Horizon", "alternateName": "Editorial SEAM Horizon",
       "legalName": "SEAM Horizon SpA", "url": BASE + "/", "logo": BASE + "/img/seam-horizon-logo.png",
       "email": "matias@seamhorizon.com", "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": "matias@seamhorizon.com", "areaServed": "CL", "availableLanguage": ["es", "en"]}, {"@type": "ContactPoint", "contactType": "press", "email": "matias@seamhorizon.com"}],
       "knowsAbout": ["Libros infantiles", "Cuentos ilustrados", "Novela histórica", "Cocina húngara", "Publicación en Amazon KDP"],
       "description": "Editorial familiar. SEAM son las iniciales de Stefanie, Emilia, Agustín y Matías; en inglés, seam significa costura o unión.",
       
       "founder": {"@id": BASE + "/#matias"}, "sameAs": list(IG.values())}
MATIAS = {"@type": "Person", "@id": BASE + "/#matias", "name": "Matías Esteban Nemeth", "alternateName": "Matías Nemeth", "birthDate": "1986", "url": BASE + "/matias-esteban-nemeth.html",
          "description": "Escritor e ingeniero civil industrial, nacido en Argentina y criado en Chile. Autor de El Equilibrista de Budapest y de Las Amistades de Emi y Atín.",
          "spouse": {"@type": "Person", "name": "Stefanie"}, "children": [{"@type": "Person", "name": "Emilia"}, {"@type": "Person", "name": "Agustín"}],
          "parent": {"@id": BASE + "/#catalina"}}
CATALINA = {"@type": "Person", "@id": BASE + "/#catalina", "name": "Catalina Kohanszky", "alternateName": "Catalina María Kohanszky", "url": BASE + "/catalina-maria-kohanszky.html",
            "birthPlace": {"@type": "Place", "name": "Buenos Aires, Argentina"},
            "description": "Autora de Cocina Húngara de Familia. Hija de los húngaros Eugenio y Juliana; profesora de inglés en Argentina y paisajista en Chile desde 1990."}

# En las páginas de El hipopótamo Carlos (libro de Editorial Trayecto) va la editorial sin logo de SEAM
ORG_NOLOGO = {"@type": "Organization", "@id": BASE + "/#seam", "name": "SEAM Horizon", "url": BASE + "/editorial.html", "email": "matias@seamhorizon.com"}

# Fichas de Amazon por país, abiertas y vistas por Matías el 24-12-2026. Un ASIN entra en una tienda solo si alguien abrió esa ficha
# ahí: que exista en Amazon.com no basta. Van sin etiqueta de Attribution, porque las de Estados Unidos no sirven en otra tienda.
# Que la ficha exista no significa que se venda en esa cuenta ni a qué precio: el texto de la web no lo promete.
_KINDLE = ["B0HTMHBY6T", "B0HX4W1P8J", "B0HVWH6VC1", "B0HTKKH167", "B0HTK9T337", "B0GYQ9ST4P", "B0FX521YWJ", "B0HJL3MC4V", "B0H54KXNSQ",
           "B0H565MKHJ", "B0HJHYGR52", "B0HTRWV9NT", "B0FV6TZ842", "B0HH9DDPD8", "B0HRBC19RK", "B0HSNJSL1K", "B0DBR2D8ND"]
_CLA_KINDLE = ["B0HX4W1P8J", "B0HTMHBY6T"]
VERIFICADAS = {"amazon.com.mx": _KINDLE, "amazon.es": _KINDLE + ["B0HX9318N6", "B0HXBWGK5H"], "amazon.co.uk": _KINDLE + ["B0HX8MP78K", "B0HXBWGK5H"],
               "amazon.ca": _CLA_KINDLE, "amazon.com.au": _CLA_KINDLE, "amazon.co.jp": _CLA_KINDLE, "amazon.com.br": _CLA_KINDLE}
# Sin comprobar todavía: Alemania, Francia, Italia, Países Bajos e India, y el papel fuera de lo que está arriba.
PLAZAS = {}
for _d, _as in VERIFICADAS.items():
    for _a in _as: PLAZAS.setdefault(_a, {})[_d] = f"https://www.{_d}/dp/{_a}"
PAISES = [("México", "Mexico", "amazon.com.mx"), ("España", "Spain", "amazon.es"), ("Reino Unido", "the UK", "amazon.co.uk"), ("Canadá", "Canada", "amazon.ca"),
          ("Australia", "Australia", "amazon.com.au"), ("Japón", "Japan", "amazon.co.jp"), ("Brasil", "Brazil", "amazon.com.br")]

def isbn13(i):
    if len(i) == 13: return i
    b = "978" + i[:9]
    return b + str(-sum(int(c) * (1 if n % 2 == 0 else 3) for n, c in enumerate(b)) % 10)
def edicion(fmt, asin, lang="es", **extra):
    """Edición de un libro en datos estructurados. Sin precio, disponibilidad ni vendedor: el libro lo vende Amazon y esos
    datos cambian allá. Si algún día se muestra un precio con fuente vigente, se agrega aquí y en el texto visible.
    El ISBN va solo si está confirmado. En los libros impresos con ISBN propio, el código de Amazon es ese mismo ISBN de 10 cifras."""
    d = {"@type": "Book", "bookFormat": "https://schema.org/" + fmt, "inLanguage": lang, "url": AMZ + asin,
         "identifier": {"@type": "PropertyValue", "propertyID": "ASIN", "value": asin}, **extra}
    if asin in ASINFMT: d.setdefault("name", ASINFMT[asin][0].replace(" (English edition)", ""))
    if asin[0] == "9": d["isbn"] = asin
    if "isbn" in d: d["isbn"] = isbn13(d["isbn"])
    if asin in PLAZAS: d["sameAs"] = list(PLAZAS[asin].values())
    return d
def faq_ld(f):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f]}
def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}
# Interruptor de los 10 clásicos. En True desde el 22-12-2026: Matías confirmó índice, créditos y los cuatro formatos.
CLASICOS_ON = True
def cla(si, no=""): return si if CLASICOS_ON else no
CLG_ES, CLG_EN = "clasicos-para-ninos-por-edad.html", "classics-for-kids-by-age.html"

def faq_html(f, title="Preguntas frecuentes"):
    return f'<section class="band"><div class="wrap faq"><h2>{title}</h2>' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in f) + "</div></section>"

TABS = [t for t in [("seam", "Editorial", "editorial.html", None), ("inf", "Infantiles", "libros-infantiles.html", "Cuentos en acuarela"), ("cla", "Clásicos", "clasicos-ilustrados-para-ninos.html", "Niños de 5 a 8"),
        ("eq", "Novela histórica", "el-equilibrista-de-budapest.html", "El Equilibrista"), ("ck", "Cocina", "cocina-hungara-de-familia.html", "Recetas húngaras"),
        ("rep", "Representaciones", "cl/representaciones-comerciales.html", None),
        ("trabajo", "Trabaja con nosotros", "trabaja-con-nosotros.html", None), ("contacto", "Contacto", "contacto.html", None)] if CLASICOS_ON or t[0] != "cla"]
TABS_EN = {"Editorial": "Publishing", "Infantiles": "Children's books", "Novela histórica": "Historical fiction", "Cocina": "Cookbook",
           "Representaciones": "Our brands", "Trabaja con nosotros": "Work with us", "Contacto": "Contact",
           "Clásicos": "Classics", "Niños de 5 a 8": "Ages 5 to 8", "Cuentos en acuarela": "In Spanish", "El Equilibrista": "WWII spy saga", "Recetas húngaras": "In Spanish"}
# En las páginas en inglés, las pestañas llevan a la ficha en inglés cuando existe
TABS_EN_URL = {"cla": "illustrated-classics-for-young-readers.html", "eq": "the-budapest-tightrope-walker.html"}
# Pestaña que queda marcada según la página
SECCION = {"en": "eq", "emi": "inf", "cla": "cla", "claen": "cla", "clg": "cla", "clgen": "cla", "leer": "inf"}

REPW = ("fo", "rep", "cables", "edify")
REPTABS = [("fo", "Inicio", "index.html", None), ("seam", "Editorial", "editorial.html", None), ("rep", "Representaciones", "cl/representaciones-comerciales.html", None),
           ("cables", "Todo Cables", "cl/todo-cables-materiales-electricos.html", "Cables"), ("edify", "Edify", "cl/edify-energia-solar.html", "Energía solar")]

def langsw(cur, lang):
    # El selector de idioma va solo entre páginas equivalentes: la novela y los clásicos, en español y en inglés.
    # En el resto se usa un enlace descriptivo "Leer El Equilibrista en inglés".
    if cur == "eq":
        return '<a class="langsw" href="the-budapest-tightrope-walker.html" lang="en" hreflang="en" title="The Budapest Tightrope Walker, English edition">EN</a>'
    if cur == "cla":
        return '<a class="langsw" href="illustrated-classics-for-young-readers.html" lang="en" hreflang="en" title="10 Illustrated Classics for Young Readers">EN</a>'
    if cur == "clg":
        return f'<a class="langsw" href="{CLG_EN}" lang="en" hreflang="en" title="Classics for kids by age">EN</a>'
    if cur == "clgen":
        return f'<a class="langsw" href="{CLG_ES}" lang="es" hreflang="es" title="Clásicos para niños por edad">ES</a>'
    if cur == "claen":
        return '<a class="langsw" href="clasicos-ilustrados-para-ninos.html" lang="es" hreflang="es" title="10 cuentos clásicos ilustrados para niños">ES</a>'
    if cur == "en":
        return '<a class="langsw" href="el-equilibrista-de-budapest.html" lang="es" hreflang="es" title="Edición en español">ES</a>'
    return ""

def header(cur, dark=False, lang="es"):
    logo = "img/seam-horizon-logo-claro.png" if dark else "img/seam-horizon-logo.png"
    if cur == "fo":
        return f'''<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="bar"><div class="wrap"><a class="logo" href="index.html" aria-label="SEAM Horizon, inicio"><img src="{logo}" alt="SEAM Horizon" width="440" height="173"></a></div><hr class="thread"></header>'''
    if cur in REPW:
        def rtab(k, n, u, sub):
            c = " aria-current=page" if k == cur else ""
            return f'<a class="tab {k}" href="{u}"{c}><span class="tn"><i></i>{n}</span>' + (f'<small class="ta">{sub}</small>' if sub else '<small class="ta" aria-hidden="true">&nbsp;</small>') + '</a>'
        lines = "".join(rtab(*t) for t in REPTABS if t[3])
        rtabs = "".join(rtab(*t) for t in REPTABS[0:3]) + f'<div class="tgroup"><span class="glabel">Representamos</span><div class="gtabs">{lines}</div></div>'
        return f'''<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="bar"><div class="wrap"><a class="logo" href="index.html" aria-label="SEAM Horizon, inicio"><img src="{logo}" alt="SEAM Horizon" width="440" height="173"></a>
<nav class="tabs" aria-label="Secciones">{rtabs}</nav></div><hr class="thread"></header>'''
    def tab(k, n, u, sub):
        if lang == "en":
            n, sub, u = TABS_EN.get(n, n), TABS_EN.get(sub, sub), TABS_EN_URL.get(k, u)
        propia = {"inf": "inf", "eq": "eq", "en": "eq", "claen": "cla"}.get(cur, cur) == k and SECCION.get(cur) in (None, k) and cur not in ("emi", "leer")
        cur_ = " aria-current=page" if propia else (" aria-current=true" if SECCION.get(cur) == k else "")
        return f'<a class="tab {k}" href="{u}"{cur_}><span class="tn"><i></i>{n}</span>' + (f'<small class="ta">{sub}</small>' if sub else '<small class="ta" aria-hidden="true">&nbsp;</small>') + '</a>'
    books = "".join(tab(*t) for t in TABS if t[3])
    # sin pestaña Inicio: el logo lleva al inicio y así entra Representaciones sin cortar el menú (9-12)
    tabs = tab(*TABS[0]) + f'<div class="tgroup"><span class="glabel">{"Libros" if lang == "es" else "Books"}</span><div class="gtabs">{books}</div></div>' + "".join(tab(*t) for t in TABS[1:] if not t[3])
    return f'''<a class="skip" href="#contenido">{"Saltar al contenido" if lang=="es" else "Skip to content"}</a>
<header class="bar"><div class="wrap"><a class="logo" href="index.html" aria-label="SEAM Horizon, inicio"><img src="{logo}" alt="SEAM Horizon" width="440" height="173"></a>
<nav class="tabs" aria-label="{"Secciones" if lang=="es" else "Sections"}">{tabs}</nav>{langsw(cur, lang)}</div><hr class="thread"></header>'''

def footer_rep():
    return f'''<footer class="foot"><div class="wrap cols">
<div><img class="flogo" src="img/seam-horizon-logo-claro.png" alt="SEAM Horizon" width="440" height="173" loading="lazy">
<p>Representaciones comerciales en Chile: abrimos clientes para las marcas que representamos, sin costo fijo y 100% contra éxito.</p></div>
<div><h2>Representaciones</h2><ul><li><a href="cl/representaciones-comerciales.html">Cómo trabajamos</a></li><li><a href="cl/todo-cables-materiales-electricos.html">Todo Cables, materiales eléctricos</a></li><li><a href="cl/edify-energia-solar.html">Edify, energía solar</a></li></ul></div>
<div><h2>Cotizar</h2><ul><li><a href="cl/todo-cables-materiales-electricos.html#cotizar">Cotizar materiales eléctricos</a></li><li><a href="cl/edify-energia-solar.html#evaluacion">Pedir evaluación solar</a></li><li><a href="cl/representaciones-comerciales.html#marca">Quiero que representen mi marca</a></li></ul></div>
<div><h2>Contacto comercial</h2><ul><li>Matías Nemeth</li><li><a href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a></li><li><a href="index.html">SEAM Horizon, inicio</a></li><li><a href="editorial.html">Editorial SEAM Horizon</a></li></ul></div>
</div><div class="wrap legal">© 2026 SEAM Horizon SpA · Representaciones comerciales en Chile</div></footer>'''

def footer(lang="es", simple=False):
    es = lang == "es"
    if simple:
        return '''<footer class="foot simple"><div class="wrap sfoot"><img class="flogo" src="img/seam-horizon-logo-claro.png" alt="SEAM Horizon" width="440" height="173" loading="lazy">
<nav aria-label="Pie de página"><a href="contacto.html">Contáctanos</a><a href="trabaja-con-nosotros.html">Trabaja con nosotros</a><a href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a></nav>
<span class="cp">© 2026 SEAM Horizon SpA</span></div></footer>'''
    cla_pie = cla(f'<li><a href="{"clasicos-ilustrados-para-ninos.html" if es else "illustrated-classics-for-young-readers.html"}">{"10 cuentos clásicos ilustrados" if es else "10 Illustrated Classics"}</a></li>')
    return f'''<footer class="foot"><div class="wrap cols">
<div><img class="flogo" src="img/seam-horizon-logo-claro.png" alt="SEAM Horizon" width="440" height="173" loading="lazy">
<p>{"SEAM son Stefanie, Emilia, Agustín y Matías. Editorial y representaciones comerciales." if es else "SEAM stands for Stefanie, Emilia, Agustín and Matías. A family office with two divisions: publishing and brand representation."}</p></div>
<div><h2>SEAM Horizon</h2><ul><li><a href="index.html">Inicio</a></li><li><a href="editorial.html">{"Editorial" if es else "Publishing"}</a></li><li><a href="matias-esteban-nemeth.html">Matías Esteban Nemeth</a></li><li><a href="catalina-maria-kohanszky.html">Catalina María Kohanszky</a></li><li><a href="cl/representaciones-comerciales.html">{"Representaciones comerciales" if es else "Brand representation"}</a></li><li><a href="cl/todo-cables-materiales-electricos.html">Todo Cables</a></li><li><a href="cl/edify-energia-solar.html">{"Edify, energía solar" if es else "Edify, solar energy"}</a></li></ul></div>
<div><h2>{"Libros" if es else "Books"}</h2><ul><li><a href="libros-infantiles.html">{"Libros infantiles" if es else "Children's books (in Spanish)"}</a></li><li><a href="las-amistades-de-emi-y-atin.html">Las Amistades de Emi y Atín</a></li>{cla_pie}<li><a href="cl/el-hipopotamo-carlos.html">El hipopótamo Carlos</a></li><li><a href="el-equilibrista-de-budapest.html">El Equilibrista de Budapest</a></li><li><a href="the-budapest-tightrope-walker.html">{"El Equilibrista en inglés" if es else "The Budapest Tightrope Walker"}</a></li><li><a href="cocina-hungara-de-familia.html">Cocina Húngara de Familia</a></li></ul></div>
<div><h2>{"Contacto" if es else "Contact"}</h2><ul><li><a href="contacto.html#marcas">{"Representación de marcas" if es else "Brand representation"}</a></li><li><a href="contacto.html#derechos">{"Editoriales y derechos" if es else "Publishers and rights"}</a></li><li><a href="contacto.html#prensa">{"Prensa y publicistas" if es else "Press"}</a></li><li><a href="contacto.html#colegios">{"Librerías y colegios" if es else "Bookstores and schools"}</a></li><li><a href="trabaja-con-nosotros.html">{"Trabaja con nosotros" if es else "Work with us"}</a></li><li><a href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a></li></ul></div>
<div><h2>Instagram</h2><ul><li><a href="{IG['emi']}" rel="me">@lasamistadesdeemiyatin</a></li><li><a href="{IG['eq']}" rel="me">@elequilibristadebudapest</a></li><li><a href="{IG['cocina']}" rel="me">@cocinahungara</a></li></ul></div>
</div><div class="wrap legal">© 2026 SEAM Horizon SpA · {"Los libros de SEAM los vende Amazon: el precio y la disponibilidad se ven allá. Kindle Unlimited es una suscripción de Amazon." if es else "SEAM books are sold by Amazon: price and availability are shown there. Kindle Unlimited is an Amazon subscription."}</div></footer>'''

# ---- Cabecera y pie propios de El hipopótamo Carlos: sin logo de SEAM, con crédito a Editorial Trayecto (Matías, 5-12) ----
CL_TRAYECTO = "https://editorial-trayecto.cl/producto/el-hipopotamo-carlos/"
CL_HEAD_CSS = """<style>
.cbar .wrap{align-items:center}
.cmark{display:flex;flex-direction:column;text-decoration:none;color:#2b5d7e;padding:6px 0 12px;flex:none}
.cmark b{font:600 25px/1 Fredoka,sans-serif}
.cmark small{font:600 11.5px/1.3 Raleway,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#c2490a;margin-top:6px}
.cbar .tabs{align-self:flex-end}
.cbar .cbuy{margin-left:auto;margin-bottom:10px;background:#e2560b;border-color:#e2560b;color:#fff;font:500 15px/1 Fredoka,sans-serif;padding:11px 18px;white-space:nowrap}
.cfoot .cft{font:600 24px/1.1 Fredoka,sans-serif;color:#fff;margin-bottom:10px}
.cfoot .nw{white-space:nowrap}
@media(max-width:720px){.cmark{flex:1 1 auto;min-width:0}.cmark b{font-size:20px}.cbar .cbuy{order:2;margin:0 0 6px auto;font-size:14px;padding:9px 14px}.cbar .cbuy .cp{display:none}.cbar .tabs{order:3;width:100%}}
</style>"""
CL_ICON = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%A6%9B%3C/text%3E%3C/svg%3E"

def header_carlos(fname):
    def tab(k, n, u):
        c = " aria-current=page" if u == fname else ""
        return f'<a class="tab carlos" href="{u}"{c}><span class="tn"><i></i>{n}</span><small class="ta" aria-hidden="true">&nbsp;</small></a>'
    tabs = (tab("fo", "Inicio", "index.html") + tab("libro", "El libro", "cl/el-hipopotamo-carlos.html") +
            tab("guia", "Guía para profes", "cl/cuento-sobre-compartir-para-ninos.html") + tab("vol", "Por volumen", "cl/el-hipopotamo-carlos.html#volumen"))
    return f'''<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="bar cbar"><div class="wrap"><a class="cmark" href="cl/el-hipopotamo-carlos.html" aria-label="El hipopótamo Carlos, Editorial Trayecto"><b>El hipopótamo Carlos</b><small>Editorial Trayecto</small></a>
<nav class="tabs" aria-label="Secciones">{tabs}</nav><a class="btn solid cbuy" href="{CL_TRAYECTO}">Comprar<span class="cp"> · CLP 17.990</span></a></div><hr class="thread"></header>'''

def footer_carlos():
    d = datetime.date.fromisoformat(PRECIOS_CL)
    mes = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"][d.month - 1]
    return f'''<footer class="foot cfoot"><div class="wrap cols">
<div><p class="cft">El hipopótamo Carlos</p><p>Edición y publicación exclusiva de Editorial Trayecto. Texto de Matías Esteban Nemeth, ilustraciones de Carolina Lucero. <span class="nw">ISBN 978-956-406-684-4</span>.</p></div>
<div><h2>Comprar</h2><ul><li><a href="{CL_TRAYECTO}">Editorial Trayecto, sitio oficial</a></li><li><a href="cl/el-hipopotamo-carlos.html#volumen">Compra por volumen</a></li><li><a href="cl/el-hipopotamo-carlos.html#librerias">Otras librerías de Chile</a></li></ul></div>
<div><h2>El libro</h2><ul><li><a href="cl/el-hipopotamo-carlos.html">Hojea las primeras páginas</a></li><li><a href="cl/cuento-sobre-compartir-para-ninos.html">Guía gratis para profes</a></li><li><a href="cl/el-hipopotamo-carlos.html#prensa">Prensa</a></li></ul></div>
<div><h2>Contacto</h2><ul><li><a href="mailto:matias@seamhorizon.com?subject=El%20hipop%C3%B3tamo%20Carlos">matias@seamhorizon.com</a></li><li><a href="index.html">Inicio</a></li></ul></div>
</div><div class="wrap legal">Precios de lista en pesos chilenos, revisados el {d.day} de {mes} de {d.year}.</div></footer>'''

# Medición propia de clics de salida por tienda y formato. Apagada mientras CLIC_EP esté vacío: la dirección sale de publicar
# _fuente/medicion/clics.gs como aplicación web (gratis, instrucciones en ese archivo). No guarda datos personales.
CLIC_EP = ""
CLICJS = "" if not CLIC_EP else """<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-clic]');if(!a||!navigator.sendBeacon)return;
navigator.sendBeacon('""" + CLIC_EP + """',new Blob([JSON.stringify({clic:a.dataset.clic,libro:a.dataset.libro||'',formato:a.dataset.formato||'',tienda:a.dataset.tienda||'',asin:(a.href.match(/\\/dp\\/([A-Z0-9]{10})/)||[])[1]||'',pagina:location.pathname,idioma:document.documentElement.lang})],{type:'text/plain'}))},true);</script>"""

REVEAL = """<script>(function(){if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var els=[].slice.call(document.querySelectorAll('main section .wrap > *:not(.famwrap):not(.ihero-art), .friend, .soon, .tale, .vreel, .acard'));
els.forEach(function(e){var p=e.parentElement,i=[].indexOf.call(p.children,e);e.classList.add('rv');if(/friends|soons|shelf|reels|acards/.test(p.className))e.style.transitionDelay=(i%7)*70+'ms'});
var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target)}})},{rootMargin:'0px 0px -6% 0px'});
els.forEach(function(e){io.observe(e)});
document.querySelectorAll('video[data-auto]').forEach(function(v){var o=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){v.play().catch(function(){})}else{v.pause()}})},{threshold:.35});o.observe(v)});
})();</script>"""

def flip(views, prefix, w, h, alt, endcard, label):
    out = []
    for v in views:
        imgs = "".join(f'<img src="img/prev/{prefix}-{n}.jpg" alt="{alt}, página {n}" width="{w}" height="{h}" loading="lazy">' for n in v)
        out.append(f'<div class="fv{" one" if len(v) == 1 else ""}">{imgs}</div>')
    out.append(f'<div class="fv one"><div class="fend">{endcard}</div></div>')
    return (f'<div class="flip" aria-label="{label}"><div class="ftrack" tabindex="0">' + "".join(out) +
            '</div><div class="fnav"><button class="fb prev" type="button" aria-label="Página anterior">‹</button>'
            '<span class="fcount"></span><button class="fb next" type="button" aria-label="Página siguiente">›</button></div></div>')

FLIPJS = """<script>document.querySelectorAll('.flip').forEach(function(f){var t=f.querySelector('.ftrack'),c=f.querySelector('.fcount'),pv=f.querySelector('.prev'),nx=f.querySelector('.next');
c.setAttribute('aria-live','polite');
function items(){return [].slice.call(t.querySelectorAll(matchMedia('(max-width:720px)').matches?'.fv > *':'.fv'))}
function cur(){var it=items(),r=t.getBoundingClientRect(),mid=r.left+r.width/2,b=0,best=1e9;it.forEach(function(e,i){var q=e.getBoundingClientRect(),d=Math.abs(q.left+q.width/2-mid);if(d<best){best=d;b=i}});return b}
function upd(i){var it=items();if(i==null)i=cur();c.textContent=(i+1)+' / '+it.length;pv.disabled=i<=0;nx.disabled=i>=it.length-1}
function go(d){var it=items(),i=Math.max(0,Math.min(it.length-1,cur()+d)),e=it[i],r=t.getBoundingClientRect(),q=e.getBoundingClientRect();t.scrollBy({left:(q.left+q.width/2)-(r.left+r.width/2),behavior:'smooth'});upd(i)}
pv.onclick=function(){go(-1)};nx.onclick=function(){go(1)};
t.addEventListener('keydown',function(e){if(e.key=='ArrowRight'){go(1);e.preventDefault()}if(e.key=='ArrowLeft'){go(-1);e.preventDefault()}});
t.addEventListener('scroll',function(){clearTimeout(t._u);t._u=setTimeout(function(){upd()},90)});addEventListener('resize',function(){upd()});upd(0)})</script>"""


# ---- Formularios que envían de verdad (FormSubmit, gratis; llegan a seamhorizon@gmail.com) ----
# Ningún dato del formulario va a la analítica. Si el envío falla, los datos quedan en pantalla para reintentar.
FORM_EP = "https://script.google.com/macros/s/AKfycbzss-Z6ALA73MVhw1mLKxVy8nQPUS2a6Uw1dkkB4-RfUfkV3elrQUPMZ3mN2FSGf-Sh/exec"  # Google Apps Script "Formularios web SEAM Horizon" en seamhorizon@gmail.com
def fld(name, label, kind="text", req=False, opts=None, ph="", auto="", rows=5, show=None, help_=""):
    r = " required" if req else ""
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ' <span class="opt">(opcional)</span>'
    fid = "f-" + re.sub(r"[^a-z0-9]+", "-", name.lower())
    a = f' autocomplete="{auto}"' if auto else ""
    p = f' placeholder="{E(ph)}"' if ph else ""
    hid = f' aria-describedby="{fid}-h"' if help_ else ""
    if kind == "textarea":
        ctl = f'<textarea id="{fid}" name="{E(name)}" rows="{rows}"{r}{p}{hid}></textarea>'
    elif kind == "select":
        def o(x):
            if isinstance(x, tuple) and isinstance(x[1], list):
                return f'<optgroup label="{E(x[0])}">' + "".join(o(y) for y in x[1]) + "</optgroup>"
            v, t = x if isinstance(x, tuple) else (x, x)
            return f'<option value="{E(v)}">{E(t)}</option>'
        ctl = f'<select id="{fid}" name="{E(name)}"{r}{hid}>' + "".join(o(x) for x in opts) + "</select>"
    else:
        ctl = f'<input id="{fid}" name="{E(name)}" type="{kind}"{r}{a}{p}{hid}>'
    sh = f' data-show="{show}"' if show else ""
    h = f'<small class="fhelp" id="{fid}-h">{help_}</small>' if help_ else ""
    return f'<div class="fg"{sh}><label for="{fid}">{E(label)}{star}</label>{ctl}{h}<small class="ferr" aria-live="polite"></small></div>'

def lead_form(fid, subject, fields, button, intro="", motivo=None, cls=""):
    mv = f' data-motivo="{motivo}"' if motivo else ""
    return (f'<form class="lead {cls}" id="{fid}" data-subject="{E(subject)}"{mv} novalidate>{intro}'
            '<input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">'
            + "".join(fields) +
            f'<button class="btn solid lsend" type="submit">{button}</button>'
            '<p class="lmsg" role="status" aria-live="polite"></p>'
            '<p class="lalt">¿Prefieres el correo? Escríbenos directo a <a href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a>.</p></form>')

LEADJS = """<script>(function(){var EP='""" + FORM_EP + """';
var q=new URLSearchParams(location.search);
[].forEach.call(document.querySelectorAll('form.lead'),function(f){
var sel=f.querySelector('select[data-key],select[name=Motivo]');
if(sel){var m=q.get('motivo');if(m&&[].some.call(sel.options,function(o){return o.value===m})){sel.value=m}}
[].forEach.call(f.querySelectorAll('[data-preset]'),function(el){var v=q.get(el.dataset.preset);if(v){[].forEach.call(el.options||[],function(o){if(o.value===v||o.text===v)el.value=o.value})}});
function vis(){[].forEach.call(f.querySelectorAll('[data-show]'),function(g){var on=sel&&g.dataset.show.split(' ').indexOf(sel.value)>-1;g.hidden=!on;[].forEach.call(g.querySelectorAll('input,select,textarea'),function(i){i.disabled=!on})})}
if(sel){sel.addEventListener('change',vis);vis()}
var msg=f.querySelector('.lmsg'),btn=f.querySelector('.lsend'),btnt=btn.textContent;
function err(i,t){var g=i.closest('.fg'),e=g&&g.querySelector('.ferr');i.setAttribute('aria-invalid',t?'true':'false');if(e)e.textContent=t||''}
f.addEventListener('submit',function(ev){ev.preventDefault();var bad=null;
[].forEach.call(f.querySelectorAll('input,select,textarea'),function(i){if(i.disabled||i.name==='_honey'||i.type==='hidden')return;var v=i.value.trim(),t='';
if(i.required&&!v)t='Este dato falta.';else if(i.type==='email'&&v&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(v))t='Revisa el correo: parece incompleto.';err(i,t);if(t&&!bad)bad=i});
if(bad){msg.className='lmsg bad';msg.textContent='Falta completar o corregir algunos datos.';bad.focus();return}
if(f._honey&&f._honey.value)return;
var d={};[].forEach.call(f.querySelectorAll('input,select,textarea'),function(i){if(!i.disabled&&i.name&&i.name!=='_honey'&&i.value.trim())d[i.name]=i.value.trim()});
var mot=sel?sel.options[sel.selectedIndex].text:'';d._subject=f.dataset.subject+(mot?' · '+mot:'')+(d.Empresa||d.Marca||d.Nombre?' · '+(d.Empresa||d.Marca||d.Nombre):'');d['Página']=location.href.split('?')[0];
btn.disabled=true;btn.textContent='Enviando…';msg.className='lmsg';msg.textContent='';
var ac=window.AbortController?new AbortController():null;var to=setTimeout(function(){ac&&ac.abort()},20000);
fetch(EP,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(d),signal:ac?ac.signal:undefined}).then(function(r){return r.json().then(function(j){return r.ok&&j.success===true})}).catch(function(){return false}).then(function(ok){clearTimeout(to);
btn.disabled=false;btn.textContent=btnt;
if(ok){msg.className='lmsg ok';msg.textContent='Recibimos tu mensaje. Te respondemos'+(d.email?' a '+d.email:'')+' desde matias@seamhorizon.com.';f.reset();if(sel)vis();msg.focus&&msg.setAttribute('tabindex','-1');msg.focus()}
else{msg.className='lmsg bad';msg.innerHTML='No pudimos enviarlo. Tus datos siguen aquí: vuelve a intentarlo o escríbenos a <a href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a>.'}})})})})();</script>"""

def backbtn(fname, ld, lang):
    if fname in ("index.html", "404.html"):
        return ""
    bc = next((x for x in ld if isinstance(x, dict) and x.get("@type") == "BreadcrumbList"), None)
    items = bc["itemListElement"] if bc else []
    par = items[-2] if len(items) >= 2 else None
    href = (par["item"].replace(BASE + "/", "") or "index.html") if par else "index.html"
    name = ("Inicio" if lang == "es" else "Home") if href == "index.html" else par["name"]
    lab = "Volver" if lang == "es" else "Back"
    return (f'<div class="backbar"><div class="wrap"><a class="back" href="{href}" '
            f'onclick="if(document.referrer.indexOf(location.host)>-1&&history.length>1){{history.back();return false}}">'
            f'<span aria-hidden="true">←</span> {lab}</a></div></div>\n')

# Copias WebP de las ilustraciones (img/w/, las genera _fuente/imagenes.py). La página muestra la copia liviana y del
# tamaño justo; el JPG original sigue en img/ para redes, datos estructurados y sitemap.
LIVIANAS = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "imagenes.json")))
def _liviana(m):
    t = m.group(0)
    f = re.search(r'src="img/([\w/-]+)\.jpg"', t)
    if not f or "srcset=" in t or (f.group(1) + ".webp") not in LIVIANAS: return t
    anchos = LIVIANAS[f.group(1) + ".webp"]
    base = "img/w/" + f.group(1)
    full = max(anchos)
    ss = ", ".join(f"{base}{'' if a == full else '-' + str(a)}.webp {a}w" for a in sorted(anchos))
    sz = re.search(r'data-ancho="([^"]*)"', t)
    sizes = sz.group(1) if sz else "(max-width:760px) 92vw, 620px"
    if 'loading="lazy"' in t: sizes = "auto, " + sizes
    t = re.sub(r' data-ancho="[^"]*"', "", t)
    return t.replace(f.group(0), f'src="{base}.webp" srcset="{ss}" sizes="{sizes}"')

PAISJS = """<script>document.querySelectorAll('[data-pais]').forEach(function(d){var s=d.querySelector('select'),l=d.querySelectorAll('li[data-p]');s.hidden=false;function v(){l.forEach(function(x){x.hidden=x.dataset.p!==s.value})}s.addEventListener('change',v);v()});</script>"""
def selector(filas, lang="es", pregunta="", hid="pais"):
    """Selector de tienda. filas = (formato, idioma, asin). El lector elige su país y ve las fichas comprobadas ahí (PLAZAS).
    Nada redirige solo, Amazon.com queda siempre como respaldo y sin JavaScript se ven todos los países."""
    es = lang == "es"
    us = lambda fs: ", ".join(f'<a href="{AMZ}{a}">{f} ({i})</a>' for f, i, a in fs)
    pais = [("us", "Estados Unidos" if es else "United States", ("En Amazon.com: " if es else "On Amazon.com: ") + us(filas) + ".")]
    for p_es, p_en, dom in PAISES:
        si = [x for x in filas if dom in PLAZAS.get(x[2], {})]
        no = [x for x in filas if x not in si]
        if not si: continue
        p = p_es if es else p_en
        links = "".join(f'<a class="pl" href="{PLAZAS[a][dom]}" data-clic="amazon" data-libro="{E(ASINFMT[a][0])}" data-formato="{ASINFMT[a][1]}" data-tienda="{dom}">'
                        f'{"Ver ficha en Amazon" if es else "View on Amazon"} {p.removeprefix("the ")}: {f} ({i})</a>' for f, i, a in si)
        nota = "Amazon te muestra el precio y si puedes comprarlo desde tu cuenta." if es else "Amazon shows the price and whether you can buy it from your account."
        if no: nota += (" Lo demás está comprobado solo en Amazon.com: " if es else " We have only checked the rest on Amazon.com: ") + us(no) + "."
        pais.append((dom, "United Kingdom" if p == "the UK" else p, f'<span class="pls">{links}</span>{nota}'))
    if es: pais.append(("cl", "Chile", f"No hay tienda de Amazon en Chile. Usa Amazon.com: {us(filas)}. Al poner tu dirección verás si ese formato llega y cuánto cuesta el envío."))
    pais.append(("otro", "Otro país" if es else "Another country", (f"Usa Amazon.com: {us(filas)}. Amazon te dice si ese formato está disponible en tu dirección." if es else f"Use Amazon.com: {us(filas)}. Amazon shows whether that format is available at your address.")))
    op = "".join(f'<option value="{k}">{n}</option>' for k, n, t in pais)
    lis = "".join(f'<li data-p="{k}"><b>{n}</b>. {t}</li>' for k, n, t in pais)
    return (f'<div class="pais" data-pais><label for="{hid}">{pregunta or ("¿Desde qué país compras?" if es else "Which country are you buying from?")}</label>'
            f'<select id="{hid}" hidden><option value="">{"Elige tu país" if es else "Choose your country"}</option>{op}</select><ul aria-live="polite">{lis}</ul></div>')
def compra(filas, lang="es", titulo=None, nota="", extra=""):
    """Tabla de compra: filas = (formato, idioma, asin). El lector elige formato; el país va escrito, sin redirigir a nadie."""
    es = lang == "es"
    h = ("Formato", "Idioma", "Tienda", "Código") if es else ("Format", "Language", "Store", "ASIN")
    tr = "".join(f'<tr><th scope="row">{f}</th><td data-l="{h[1]}">{i}</td><td data-l="{h[2]}">Amazon.com</td><td data-l="{h[3]}">{a}</td>'
                 f'<td><a class="btn" href="{AMZ}{a}" aria-label="{"Ver en Amazon" if es else "View on Amazon"}: {f} ({i})">{"Ver en Amazon" if es else "View on Amazon"}</a></td></tr>' for f, i, a in filas)
    return (f'<div class="compra" id="donde-comprar"><h2>{titulo or ("Dónde comprarlo" if es else "Where to buy it")}</h2>{nota}'
            f'<table><thead><tr>{"".join(f"<th scope=col>{x}</th>" for x in h)}<td></td></tr></thead><tbody>{tr}</tbody></table>'
            f'{selector(filas, lang)}{extra}</div>')

def bk(href, img, w, h, alt, t, sub, meta="", go="Ver el libro", prio=False):
    """Tarjeta de libro con su portada real. Lleva a la ficha, no a la tienda."""
    lz = "" if prio else ' loading="lazy"'
    return (f'<a class="bk" href="{href}"><span class="bkc"><img src="img/{img}" alt="{E(alt)}" width="{w}" height="{h}"{lz} data-ancho="(max-width:760px) 45vw, 260px"></span>'
            f'<b>{E(t)}</b><span>{E(sub)}</span>{f"<small>{E(meta)}</small>" if meta else ""}<em>{go} →</em></a>')
# Portada de los clásicos: se muestra apenas exista el archivo. Mientras no esté, la ficha usa una acuarela de la familia.
CLA_WH = (1000, 1459)
def cla_portada(lang):
    f = f"clasicos-{lang}.jpg"
    return f if os.path.exists(os.path.join(OUT, "img", f)) else None
def cla_card(lang="es", **k):
    if not CLASICOS_ON: return ""
    p, es = cla_portada(lang), lang == "es"
    t = "10 cuentos clásicos ilustrados para niños" if es else "10 Illustrated Classics for Young Readers"
    return bk("clasicos-ilustrados-para-ninos.html" if es else "illustrated-classics-for-young-readers.html", p or "familia-leyendo.jpg", *(CLA_WH if p else (900, 1125)),
              f"Portada de {t}" if p else "Acuarela de una familia leyendo junta", t,
              "Oz, Alicia, Mowgli y siete clásicos más, en versión breve" if es else "Oz, Alice, Mowgli and seven more, in short retellings",
              "5 a 8 años · Kindle y papel · español e inglés" if es else "Ages 5 to 8 · Kindle and hardcover", "Ver el libro" if es else "See the book", **k)

import hashlib
CSSV = hashlib.md5(open(os.path.join(OUT, "styles.css"), "rb").read()).hexdigest()[:8]

BARRAJS = """<script>(function(){var b=document.querySelector('.bcomp');if(!b||!('IntersectionObserver' in window))return;
var n=0,t=document.querySelectorAll('main a[data-clic],#donde-comprar,#librerias,.site-foot,footer'),o=new IntersectionObserver(function(es){es.forEach(function(e){var a=e.target._v;e.target._v=e.isIntersecting;if(e.isIntersecting&&!a)n++;if(!e.isIntersecting&&a)n--});b.classList.toggle('on',n<1)},{rootMargin:'0px 0px -84px 0px'});
t.forEach(function(e){o.observe(e)})})();</script>"""
def barra(body, lang, carlos):
    """Botón fijo abajo, solo en celular: lleva a la compra mientras no haya otro botón de tienda a la vista."""
    ancla = "librerias" if carlos else next((a for a in ("comprar", "donde-comprar") if f'id="{a}"' in body), None)
    if not ancla or f'id="{ancla}"' not in body: return ""
    t, d = (("Comprar", "Editorial Trayecto y librerías") if carlos else ("Comprar", "Formatos y tiendas") if lang == "es" else ("Buy the book", "Formats and stores"))
    return f'<a class="bcomp" href="#{ancla}"><b>{t}</b><span>{d}</span></a>\n{BARRAJS}'

def page(fname, world, title, desc, body, ld, lang="es", alternates=None, og="img/og-seam-horizon.jpg", ogtype="website", dark=False, script="", brand=None):
    url = BASE + "/" + ("" if fname == "index.html" else fname)
    carlos = brand == "carlos"
    # La imagen principal (la primera del contenido que no es diferida) carga con prioridad: mejora el LCP
    body = re.sub(r'<img (?![^>]*loading="lazy")(?![^>]*fetchpriority)', '<img fetchpriority="high" ', body, count=1)
    alts = "".join(f'<link rel="alternate" hreflang="{k}" href="{BASE}/{"" if v=="index.html" else v}">\n' for k, v in (alternates or {}).items())
    bodycls = {"en": "eq", "inf": "emi", "cla": "emi", "claen": "emi", "clg": "emi", "clgen": "emi", "leer": "emi", "autor": "seam", "contacto": "seam w-contacto", "trabajo": "seam w-contacto", "carlos": "emi w-carlos", "fo": "seam w-fo", "rep": "seam w-rep", "cables": "seam w-rep w-cables", "edify": "seam w-rep w-edify"}.get(world, world)
    doc = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
{alts}<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="google-site-verification" content="zEWXPBHauHtJSIRMeeMJytP6P_dpaLmtE9rSgmXxpJw">
<meta name="msvalidate.01" content="59EA06694E40116AE5458A96D0A45271">
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="{"El hipopótamo Carlos" if carlos else "SEAM Horizon"}">
<meta property="og:locale" content="{"es_LA" if lang=="es" else "en_US"}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{"#0d0a08" if dark else "#ffffff"}">
{f'<link rel="icon" type="image/svg+xml" href="{CL_ICON}">' if carlos else '<link rel="icon" type="image/png" href="favicon.png">'}
<link rel="preload" href="fonts/raleway-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css?v={CSSV}">
{CL_HEAD_CSS if carlos else ""}
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "613945128c9e4caba29ff8b9c3f9b894"}}'></script>
</head>
<body class="w-{bodycls}">
{header_carlos(fname) if carlos else header(world, dark, lang)}
<main id="contenido">
{backbtn(fname, ld, lang)}{body}
</main>
{footer_carlos() if carlos else (footer_rep() if world in ("rep", "cables", "edify") else footer(lang, simple=(world == "fo")))}
{REVEAL.replace("main section .wrap", "main section:not(.edh) .wrap") if "hero edh" in body else REVEAL}
{FLIPJS if 'class="flip"' in body else ""}
{LEADJS if 'class="lead' in body else ""}
{PAISJS if 'data-pais' in body else ""}
{script}{barra(body, lang, carlos)}
{CLICJS}
</body>
</html>
'''
    def _amz(m):
        a = m.group(1)
        lib, fm = ASINFMT.get(a, ("", ""))
        if not lib: AAWARN.add(a + " (sin libro en ASINFMT)")
        if a in SIN_ETIQUETA:
            return f'href="https://www.amazon.com/dp/{a}" data-clic="amazon" data-libro="{E(lib)}" data-formato="{fm}" data-tienda="amazon.com"'
        tg = AATAG_ED[a] if (usa_ed(fname) and a in AATAG_ED) else aatag(a)
        return (f'href="https://www.amazon.com/dp/{a}?maas={tg}&amp;ref_=aa_maas&amp;tag=maas" data-clic="amazon" '
                f'data-libro="{E(lib)}" data-formato="{fm}" data-tienda="amazon.com"')
    doc = re.sub(r'href="https://www\.amazon\.com/dp/([A-Z0-9]{10})"', _amz, doc)
    for n, u in [(x[0], x[3]) for x in globals().get("STORES", [])] + globals().get("STORES_MAS", []):
        doc = doc.replace(f'href="{u}"', f'href="{u}" data-clic="libreria" data-libro="El hipopótamo Carlos" data-formato="impreso" data-tienda="{E(n.split(" · ")[0])}"')
    doc = re.sub(r'<img [^>]*>', _liviana, doc)
    doc = doc.replace('href="index.html"', 'href="/"')   # el inicio se enlaza siempre por su URL canónica
    doc = re.sub(r'<image href="img/([\w-]+)\.jpg"', lambda m: f'<image href="img/w/{m.group(1)}.webp"' if (m.group(1) + ".webp") in LIVIANAS else m.group(0), doc)
    if "/" in fname:
        up = "../" * fname.count("/")
        def fix(m):
            v = m.group(2)
            if re.match(r'(https?:|mailto:|tel:|data:|javascript:|#|/|\.\./)', v): return m.group(0)
            return f'{m.group(1)}="{up}{v}"'
        doc = re.sub(r'(href|src)="([^"]*)"', fix, doc)
        doc = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + ", ".join(up + x.strip() for x in m.group(1).split(",")) + '"', doc)
        doc = re.sub(r'url\((img/[^)]+)\)', lambda m: f"url({up}{m.group(1)})", doc)
        os.makedirs(os.path.join(OUT, os.path.dirname(fname)), exist_ok=True)
    write_page(fname, doc)

# ======================================================================
# SEAM (home)
# Ediciones en inglés de los cuentos (título EN, título ES, edad, ASIN Kindle, ASIN tapa blanda).
# Va aquí arriba porque editorial.html se arma antes que CUENTOS; más abajo se comprueba que calce.
EN_CUENTOS = [("The Animal Friends' School", "La escuela de los animales amigos", "4 a 8 años", "B0HVWH6VC1", "B0HVZYKJK9"),
              ("Ecosh Travels to Saturn", "Ecosh viaja a Saturno", "4 a 8 años", "B0HTKKH167", "B0HVZX1292")]

for _en, _t, _age, _k, _p in EN_CUENTOS:
    ASINFMT[_k] = (_t + " (English edition)", "ebook"); ASINFMT[_p] = (_t + " (English edition)", "tapa-blanda")

def en_block(hid="en-ingles"):
    """Cuentos que ya están en inglés. Se usa en la página de la serie."""
    li = [f'<li><div><b lang="en">{E(en_t)}</b><span>{E(t)} · cuento · {age}</span></div>'
          f'<div class="btns"><a class="btn" href="{AMZ}{k}">Kindle</a><a class="btn" href="{AMZ}{p}">Tapa blanda</a></div></li>' for en_t, t, age, k, p in EN_CUENTOS]
    return (f'<div class="enlist" id="{hid}"><h3>Ya en inglés: {len(li)} cuentos</h3>'
            f'<p>Estos son los únicos que hoy tienen edición en inglés, en Amazon.com. El resto está solo en español.</p><ul>{"".join(li)}</ul></div>')

# ======================================================================
FAM = [("S", "Stefanie", 190), ("E", "Emilia", 440), ("A", "Agustín", 680), ("M", "Matías", 935)]
letters = "".join(f'''<g class="lt"><text class="letter" x="{x}" y="560">{L}</text><text class="who" x="{x}" y="608">{n}</text><line class="drop" x1="{x}" y1="630" x2="{x}" y2="700"/></g>''' for L, n, x in FAM)
fam_svg = f'''<svg class="famsvg" viewBox="0 380 1100 1270" role="img" aria-labelledby="famt famd">
<title id="famt">SEAM: Stefanie, Emilia, Agustín y Matías</title>
<desc id="famd">Acuarela de una familia de cuatro caminando de la mano por un campo. Sobre cada persona aparece la inicial de su nombre, S, E, A y M, unidas por un hilo de color.</desc>
<defs><linearGradient id="seamgrad" x1="0" x2="1"><stop offset="0" stop-color="#574A8E"/><stop offset=".55" stop-color="#B9506A"/><stop offset="1" stop-color="#2E8CA0"/></linearGradient></defs>
{letters}
<path class="stitch" d="M40 545 C120 470 150 560 190 518 S330 470 440 520 S600 560 680 515 S860 470 935 520 S1040 560 1080 500"/>
</svg>'''

TRAYECTO = "https://editorial-trayecto.cl/producto/el-hipopotamo-carlos/"
BOOKSTORE = "https://www.trayectobookstore.cl/el-hipopotamo-carlos"
LEO = "https://leolibros.cl/products/el-hipopotamo-carlos-9789564066844"

home_faqs = [
    ("¿Qué significa SEAM?", "SEAM son las iniciales de Stefanie, Emilia, Agustín y Matías, la familia detrás de la editorial. En inglés, seam significa costura o unión: el hilo que los une. Horizon es hacia donde avanzan juntos."),
    ("¿Qué libros publica SEAM Horizon?", "Publica libros infantiles (Las Amistades de Emi y Atín" + cla(" y 10 cuentos clásicos ilustrados para niños") + "), la saga de espionaje histórico El Equilibrista de Budapest y el recetario Cocina Húngara de Familia."),
    ("¿Dónde se compran?", "Los libros de SEAM, en Amazon, en eBook para Kindle y en papel. El hipopótamo Carlos, el primer cuento de Emi y Atín, es una edición exclusiva de Editorial Trayecto: se compra en su sitio y en librerías de Chile como Antártica, Buscalibre y Trayecto Bookstore, además de Falabella, Líder y Mercado Libre. No se compra en Amazon."),
    ("¿Se pueden leer con Kindle Unlimited?", "Sí. Kindle Unlimited es una suscripción mensual de Amazon. Los eBooks en español de Emi y Atín, El Equilibrista de Budapest y Cocina Húngara de Familia están incluidos en ella."),
    ("¿Cómo contacto a la editorial?", "Escribiendo a matias@seamhorizon.com o desde la página de contacto. Atendemos a editoriales, productoras, prensa, publicistas, librerías y colegios."),
]
# ======================================================================
# EL EQUILIBRISTA
# ======================================================================
TOMOS = ["El Banquero", "La Agente", "La Purga", "El Cuarto de Guerra", "La Loba", "La Alianza de la Bestia", "El Fuego de Dios", "El Caballo de Troya", "El Equilibrista"]
TOMOS_EN = ["The Banker", "The Agent", "The Purge", "The War Room", "The She-Wolf", "The Alliance of the Beast", "The Fire of God", "The Trojan Horse", "The Tightrope Walker"]
pitch = '''<svg class="pitch" viewBox="0 0 600 420" role="img" aria-label="Esquema de un arco de fútbol con las trayectorias que Matt calcula antes del disparo">
<g fill="none" stroke="#a79a7a" stroke-width="2.4" opacity=".75"><rect x="40" y="30" width="520" height="360"/><rect x="150" y="190" width="300" height="200"/><rect x="225" y="300" width="150" height="90"/><path d="M215 190 A90 90 0 0 1 385 190"/></g>
<circle cx="300" cy="330" r="12" fill="none" stroke="#a79a7a" stroke-width="2.4"/>
<g stroke="#c9a35a" stroke-width="2.4" stroke-dasharray="9 8" fill="none"><path d="M196 120 L268 386"/><path d="M196 120 L298 330"/></g>
<circle cx="196" cy="120" r="14" fill="#c9a35a"/>
<text x="60" y="68" fill="#c9a35a" font-family="Elite, monospace" font-size="18" letter-spacing="3">ÚJPEST FC</text>
</svg>'''
eq_faqs = [
    ("¿Qué es una ucronía?", "Una novela que imagina qué habría pasado si la historia hubiera tomado otro camino. El Equilibrista de Budapest parte de la Segunda Guerra Mundial real, en Budapest en 1940, y cambia su curso desde las finanzas: cinco millonarios intentan detener la carrera hacia la bomba atómica con dinero."),
    ("¿Es una novela de la Segunda Guerra Mundial?", "Sí. Es una novela histórica de espionaje que parte en Budapest en 1940, en plena Segunda Guerra Mundial, y la sigue a lo largo de nueve tomos."),
    ("¿Dónde comprar El Equilibrista de Budapest?", "En Amazon, la edición integral con los nueve tomos: eBook Kindle (incluido en Kindle Unlimited, la suscripción de Amazon) y tapa blanda. El precio del día se ve en Amazon. También en inglés como The Budapest Tightrope Walker."),
    ("¿De qué trata El Equilibrista de Budapest?", "Budapest, 1940. Cinco de los hombres más ricos del planeta entran a la oficina de Matt István, el banquero más discreto de Europa y custodio de la Cuenta Cero. Quieren frenar la carrera hacia la bomba atómica con el dinero y necesitan a Matt para el mayor magnicidio jamás planeado."),
    ("¿Cuántos tomos tiene?", "Nueve: El Banquero, La Agente, La Purga, El Cuarto de Guerra, La Loba, La Alianza de la Bestia, El Fuego de Dios, El Caballo de Troya y El Equilibrista. Se venden juntos en la edición integral, un solo libro; los tomos no se venden por separado."),
    ("¿Qué género es?", "Thriller histórico de espionaje con ucronía: parte de la Segunda Guerra Mundial real y cambia su curso."),
    ("¿Está en Kindle Unlimited?", "Sí. Kindle Unlimited es una suscripción mensual de Amazon; la edición integral en español y la edición en inglés están incluidas."),
    ("¿Hay versión en inglés?", "Sí: The Budapest Tightrope Walker, Complete Edition."),
    ("¿A quién está dedicada?", "A Stefanie, la señora del autor: «Para Stefanie, mi compañera de vida»."),
]
eq_book = {"@type": "Book", "@id": BASE + "/el-equilibrista-de-budapest.html#libro", "name": "El Equilibrista de Budapest: Edición Integral", "author": {"@id": BASE + "/#matias"},
           "publisher": {"@id": BASE + "/#seam"}, "inLanguage": "es", "genre": ["Thriller histórico", "Espionaje", "Ucronía", "Novela de la Segunda Guerra Mundial"],
           "about": ["Budapest", "Segunda Guerra Mundial", "Hungría", "Espionaje"], "image": BASE + "/img/eq-portada.jpg",
           "description": "Budapest, 1940. Cinco millonarios, un banquero y un plan para frenar la Segunda Guerra Mundial. Saga de espionaje histórico y ucronía en nueve tomos.",
           "character": [{"@type": "Person", "name": "Matt István"}, {"@type": "Person", "name": "Stef Nikolett"}, {"@type": "Person", "name": "Lenke Kovács"}],
           "workExample": [edicion("EBook", "B0H565MKHJ"),
                           edicion("Paperback", "9560304038", isbn="9560304038")],
           "workTranslation": {"@id": BASE + "/the-budapest-tightrope-walker.html#book"},
           "hasPart": [{"@type": "Book", "name": f"Tomo {i+1}: {t}", "position": i + 1} for i, t in enumerate(TOMOS)]}
vols = "".join(f"<li><b>Tomo {['I','II','III','IV','V','VI','VII','VIII','IX'][i]}</b><span>{t}</span></li>" for i, t in enumerate(TOMOS))
eq_flip = flip([[3], [9, 10], [13, 14], [15, 16], [17, 18]], "eq", 720, 1080, "El Equilibrista de Budapest, edición impresa",
    f'<span class="elite">Sigue en el libro</span><h3>Matt István acaba de empezar su día.</h3><p>Lee el resto en Kindle o en tapa blanda.</p><div class="btns"><a class="btn solid" href="{AMZ}B0H565MKHJ">eBook Kindle</a><a class="btn" href="{AMZ}9560304038">Tapa blanda</a></div>',
    "Hojeador de las primeras páginas de El Equilibrista de Budapest")
eq_body = f'''<section class="ehero grain eqhero"><img src="img/eq-hero.jpg" alt="Una explosión sobre Budapest en llamas, con el Parlamento y el Puente de las Cadenas sobre el Danubio" width="1600" height="1000" style="object-position:70% 50%">
<div class="wrap"><div class="copy">
<span class="elite">Thriller histórico · Espionaje · Ucronía</span>
<h1 style="margin-top:18px"><span>Budapest, 1940</span>El Equilibrista de Budapest</h1>
<p class="lede">Cinco millonarios le encargan a un banquero matar a los líderes de la guerra. Antes de que alguno llegue a la bomba.</p>
<div class="buy" id="comprar">
<a href="{AMZ}B0H565MKHJ"><span>eBook Kindle</span><b>Ver precio</b><span>Incluido en Kindle Unlimited (suscripción)</span></a>
<a href="{AMZ}9560304038"><span>Tapa blanda</span><b>Ver precio</b><span>Los 9 tomos en un libro</span></a>
<a href="the-budapest-tightrope-walker.html" lang="en"><span>English edition</span><b>See details</b><span>The Budapest Tightrope Walker</span></a>
</div>
{promo_html("el-equilibrista-de-budapest")}
<p class="ku">Se vende la edición integral: los nueve tomos en un solo libro, en eBook y en tapa blanda. Los tomos no se venden por separado.</p>
<p class="readfirst"><a href="#hojea">Leer el comienzo →</a></p>
{opinion("B0H565MKHJ")}
</div>
<img class="eqcover" src="img/eq-portada.jpg" alt="Portada de El Equilibrista de Budapest: un lobo sobre una roca frente a Budapest en llamas" width="390" height="624">
</div></section>

<section class="band grain eqstory"><div class="wrap">
<h2>La historia</h2>
<div class="dossier"><div class="head"><span>Expediente N.º 1940-BUD</span><span>Banco Nacional de Crédito de Hungría</span><span>3 de septiembre de 1940 · 07:00</span></div>
<div class="stamp">Confidencial</div>
<p>Budapest, 1940. Mientras Europa se convierte en un incendio de balas y bombas, cinco de los hombres más ricos del planeta entran sin avisar en la oficina de Matt István, el banquero más discreto de Europa y custodio de la Cuenta Cero, el oro secreto de los gobiernos en guerra.</p>
<p>No vienen a negociar. Han decidido frenar la carrera hacia la bomba atómica con la única arma capaz de doblegar a un imperio: el dinero. Y necesitan a Matt para el mayor magnicidio jamás planeado: eliminar a los líderes de las potencias que empujan al mundo al abismo.</p>
<p>La cuenta es simple y monstruosa: sacar del tablero a los hombres exactos para que nadie gane la guerra ni llegue a la bomba. Si sobra uno, el mundo se cae. Si falta uno, también. Por ese alambre camina Matt István.</p>
</div>
<h3 class="eqh3">Nueve tomos, una sola historia, un solo libro</h3>
<ol class="volumes">{vols}</ol>
</div></section>

<div class="eqmarq" aria-label="Catorce líderes en la mira. · ¿Y si la plata hubiera frenado la bomba? · Cinco millonarios. Un banquero. Cero margen. · Si sobra uno, el mundo se cae. Si falta uno, también."><div class="mt"><span>Catorce líderes en la mira.</span><i aria-hidden="true">✦</i><span>¿Y si la plata hubiera frenado la bomba?</span><i aria-hidden="true">✦</i><span>Cinco millonarios. Un banquero. Cero margen.</span><i aria-hidden="true">✦</i><span>Si sobra uno, el mundo se cae. Si falta uno, también.</span><i aria-hidden="true">✦</i><span>Catorce líderes en la mira.</span><i aria-hidden="true">✦</i><span>¿Y si la plata hubiera frenado la bomba?</span><i aria-hidden="true">✦</i><span>Cinco millonarios. Un banquero. Cero margen.</span><i aria-hidden="true">✦</i><span>Si sobra uno, el mundo se cae. Si falta uno, también.</span><i aria-hidden="true">✦</i></div></div>

<section class="band eqpeople"><div class="wrap">
<h2>Los personajes</h2>
<p class="eqintro">La guerra no se gana en el frente. Se gana en una bóveda de Budapest.</p>
<h3 class="eqh3">Los nuestros</h3>
<div class="cast four">
<article class="file"><span class="tabl">Ficha 01</span><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 40 Q32 46 60 40"/><path d="M10 26 L54 26"/><circle cx="32" cy="14" r="4"/><path d="M32 18 V32 M32 32 L26 42 M32 32 L38 42 M32 22 L22 26 M32 22 L42 26"/></svg></div><h3>Matt István</h3><dl><dt>Cargo</dt><dd>Director del Banco Nacional de Crédito de Hungría</dd><dt>Antes</dt><dd>Arquero del Újpest y de la selección. La prensa lo llamaba «El Halcón de Hungría»</dd><dt>Custodia</dt><dd>La Cuenta Cero</dd></dl></article>
<article class="file"><span class="tabl">Ficha 02</span><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 54 L46 14"/><circle cx="49" cy="10" r="5"/><path d="M45 22 C52 18 56 24 52 30 M38 30 C44 28 46 34 42 38"/><path d="M14 54 l-4 4"/></svg></div><h3>Stef Nikolett</h3><dl><dt>Oficio</dt><dd>Espía</dd><dt>Ubicación</dt><dd>Infiltrada en las SS</dd><dt>Arma</dt><dd>Un pinche de acero en el moño</dd></dl></article>
<article class="file"><span class="tabl">Ficha 03</span><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 10 L22 26 L32 22 L42 26 L50 10 L48 34 L40 48 L32 54 L24 48 L16 34 Z"/><path d="M24 34 l4 2 M40 34 l-4 2"/><path d="M29 46 L32 49 L35 46"/></svg></div><h3>Lenke Kovács</h3><dl><dt>Apariencia</dt><dd>Una anciana a la que nadie mira</dd><dt>Nota</dt><dd>Más peligrosa que una loba</dd><dt>Base</dt><dd>Budapest</dd></dl></article>
<article class="file"><span class="tabl">Ficha 04</span><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="32" cy="32" r="22"/><circle cx="32" cy="32" r="15"/><path d="M32 10 v5 M32 49 v5 M10 32 h5 M49 32 h5"/><ellipse cx="32" cy="32" rx="5" ry="7"/></svg></div><h3>La COM</h3><dl><dt>Qué es</dt><dd>La Congregación de Millonarios</dd><dt>Quiénes</dt><dd>Cinco de los hombres más ricos del planeta. Thorne, Davies y Liu entre ellos</dd><dt>Arma</dt><dd>El dinero</dd></dl></article>
</div>

<h3 class="eqh3">En la mira</h3>
<p class="eqintro">Hitler, Stalin, Roosevelt, Churchill y Mussolini como nunca los viste: más bizarros, más maléficos y más tiranos que en los libros de historia. Catorce nombres en la lista de la COM.</p>
<div class="targets">
<article class="tgt"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 12 C14 24 20 28 24 30 M52 12 C50 24 44 28 40 30"/><path d="M20 30 C20 44 26 54 32 54 C38 54 44 44 44 30 Z"/><path d="M26 38 l4 2 M38 38 l-4 2"/><path d="M28 48 h8"/></svg></div><span class="tcountry">Alemania</span><h3>Adolf Hitler</h3><p>La Bestia. Quiere territorio, sangre y adoración, y Europa no le alcanza.</p></article>
<article class="tgt"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="16" width="48" height="34" rx="3"/><path d="M8 18 L32 36 L56 18"/><path d="M34 6 L28 20 H36 L30 32"/></svg></div><span class="tcountry">Unión Soviética</span><h3>Iósif Stalin</h3><p>Mueve cables falsos para aterrar a sus propios aliados. Su plan maestro tiene doble fondo.</p></article>
<article class="tgt"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M32 6 V58 M10 19 L54 45 M54 19 L10 45"/><path d="M26 10 L32 16 L38 10 M26 54 L32 48 L38 54"/><path d="M44 4 L38 18 H46 L40 30" stroke-width="2"/></svg></div><span class="tcountry">Estados Unidos</span><h3>Franklin D. Roosevelt</h3><p>El más peligroso de todos. Sueña con un mundo de cinco megaprovincias, con él de único árbitro y cárceles de hielo en el Ártico para sus rivales.</p></article>
<article class="tgt"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M8 30 H34 L40 26 H48 C54 26 56 32 56 36 C56 46 48 50 42 50 C36 50 34 44 34 38 V34 H8 Z"/><path d="M44 20 c0 -4 4 -4 4 -8 M50 20 c0 -4 4 -4 4 -8"/></svg></div><span class="tcountry">Reino Unido</span><h3>Winston Churchill</h3><p>Dirige la guerra desde un búnker bajo Londres, pipa en mano, a semanas de tener un proyectil atómico.</p></article>
<article class="tgt"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="12" y="22" width="40" height="30" rx="4"/><path d="M24 22 V16 H40 V22"/><path d="M32 30 V44 M25 37 H39"/></svg></div><span class="tcountry">Italia</span><h3>Benito Mussolini</h3><p>El Duce. El primer nombre de la lista.</p></article>
<article class="tgt more"><div class="fico"><svg class="ico" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="32" cy="32" r="22"/><path d="M32 4 V16 M32 48 V60 M4 32 H16 M48 32 H60"/><circle cx="32" cy="32" r="3"/></svg></div><span class="tcountry">Y más</span><h3>Nueve nombres más</h3><p>Primeros ministros, generales y jefes de Estado. Catorce en total.</p></article>
</div>
</div></section>

<section class="band hojea dark eqread" id="hojea"><div class="wrap">
<h2>Así empieza</h2>
<div class="eqquote"><blockquote style="margin-top:18px">Budapest, 1940. Matt István, a sus treinta y cinco años, no era un hombre; era una máquina de medir y optimizar riesgos. Medía 185 centímetros, una torre de disciplina y acero húngaro, con una complexión atlética que la sastrería inglesa apenas lograba disimular.<br><br>La hora exacta eran las 7:00 de la mañana del 3 de septiembre de 1940. La precisión era su religión, el sustituto exacto de la adrenalina y la gloria que había perdido. Su vida entera, ahora, era un algoritmo.<cite>El Equilibrista de Budapest · Prólogo</cite></blockquote></div>
<p class="eqintro" style="margin-top:34px">Sigue leyendo: la portadilla, el índice y el comienzo del Prólogo, tal como salen en la edición impresa.</p>
{eq_flip}
</div></section>

<section class="band eqscenes"><div class="wrap">
<h2>Tres escenas</h2>
<div class="reels">
<figure class="vreel"><video data-auto muted loop playsinline preload="none" poster="vid/eq-lenke.jpg" width="540" height="960"><source src="vid/eq-lenke.mp4" type="video/mp4"></video><figcaption>Lenke en la antesala</figcaption></figure>
<figure class="vreel"><video data-auto muted loop playsinline preload="none" poster="vid/eq-carta-davies.jpg" width="540" height="960"><source src="vid/eq-carta-davies.mp4" type="video/mp4"></video><figcaption>La carta a Davies</figcaption></figure>
<figure class="vreel"><video data-auto muted loop playsinline preload="none" poster="vid/eq-dos-ramas.jpg" width="540" height="960"><source src="vid/eq-dos-ramas.mp4" type="video/mp4"></video><figcaption>Antes de la novela: las dos ramas de la familia</figcaption></figure>
</div>
</div></section>

<section class="band grain" style="background:#15110d"><div class="wrap author">
<img src="img/eq-puente.jpg" alt="Un hombre con abrigo y sombrero cruza un puente de Budapest en la niebla" width="720" height="700" loading="lazy">
<div><h2>Para Stefanie</h2>
<p>Matías Esteban Nemeth nació en Argentina en 1986 y creció en Chile. Es ingeniero civil industrial. Por una línea, sus abuelos escaparon de la caída del Imperio Austro-Húngaro; por la otra, huyeron del régimen comunista después de la Segunda Guerra Mundial.</p>
<p>De esa herencia nació la pregunta que mueve la saga: qué vivieron, qué callaron, y qué habría pasado si alguien hubiera tenido el poder de detener la barbarie. Es su primera novela. <a href="matias-esteban-nemeth.html">Conoce al autor</a>.</p>
<p class="sig">Para Stefanie, mi compañera de vida.</p>
<p style="font-size:16px;font-family:Raleway,sans-serif;color:#b8ab95">Stefanie es la S de <a href="index.html">SEAM</a>.</p>
<p class="eqrights">¿Editorial, productora o agente? Los derechos de traducción y adaptación audiovisual están disponibles. <a href="contacto.html">Escríbenos</a>.</p></div></div></section>


<section class="band eqctx" id="historia"><div class="wrap"><h2>Qué es historia y qué es ficción</h2>
<p class="eqintro">La novela parte de hechos reales y después cambia el curso de la guerra. Estos son los datos del punto de partida.</p>
<ul class="ctx"><li><b>30 de agosto de 1940.</b> El Segundo Arbitraje de Viena le entrega a Hungría el norte de Transilvania. La novela abre cuatro días después. <a href="https://honvedelem.hu/hirek/second-vienna-award-decision-august-30-1940-1940.html">Honvédelem, Hungría</a></li>
<li><b>Noviembre de 1940.</b> Hungría se suma al Eje. En septiembre, cuando Matt entra a su oficina, todavía no era aliada formal de Alemania. <a href="https://encyclopedia.ushmm.org/content/en/article/hungary-before-the-german-occupation">Museo del Holocausto de EE. UU.</a></li>
<li><b>Agosto de 1939.</b> Einstein y Szilard le advierten a Roosevelt que Alemania podría construir una bomba atómica. La carrera que la novela quiere frenar existió. <a href="https://ahf.nuclearmuseum.org/ahf/history/einstein-szilard-letter/">Atomic Heritage Foundation</a></li>
<li><b>Es ficción.</b> Matt István, la Cuenta Cero, la COM y el plan contra los catorce líderes. Los personajes históricos aparecen reinventados.</li></ul></div></section>
<section class="band"><div class="wrap">{compra([("Kindle", "Español", "B0H565MKHJ"), ("Tapa blanda", "Español", "9560304038"), ("Kindle", "Inglés", "B0H54KXNSQ")], nota="<p>Edición integral: los nueve tomos en un libro.</p>")}</div></section>
{faq_html(eq_faqs)}'''
page("el-equilibrista-de-budapest.html", "eq", "El Equilibrista de Budapest: ucronía de la Segunda Guerra",
     "Budapest, 1940: cinco millonarios y un banquero intentan frenar la Segunda Guerra con dinero. Los 9 tomos en un solo libro, en Kindle y tapa blanda.",
     eq_body, [ORG, MATIAS, eq_book, crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("El Equilibrista de Budapest", "/el-equilibrista-de-budapest.html")]), faq_ld(eq_faqs)],
     alternates={"es": "el-equilibrista-de-budapest.html", "en": "the-budapest-tightrope-walker.html"}, og="img/eq-lobo.jpg", ogtype="book", dark=True, script=PROMOJS)

# ---------------- ENGLISH ----------------
en_faqs = [
    ("What is The Budapest Tightrope Walker about?", "Budapest, 1940. Five of the richest men on the planet walk into the office of Matt István, Europe's most discreet banker and keeper of the Zero Account. They want to stop the race for the atomic bomb with money, and they need Matt for the greatest assassination plot ever conceived."),
    ("How many volumes?", "Nine, collected in one Complete Edition. The volumes are not sold separately; the English edition is the Kindle eBook."),
    ("What genre is it?", "Historical spy thriller and alternate history of World War II."),
    ("Is it on Kindle Unlimited?", "Yes. Kindle Unlimited is a monthly Amazon subscription, and the Complete Edition is included in it."),
    ("Who is the author?", "Matías Esteban Nemeth, born in Argentina in 1986 and raised in Chile. His grandparents fled the collapse of the Austro-Hungarian Empire and the communist regime after World War II. This is his first novel, dedicated to his wife Stefanie."),
]
en_book = {"@type": "Book", "@id": BASE + "/the-budapest-tightrope-walker.html#book", "name": "The Budapest Tightrope Walker: Complete Edition", "author": {"@id": BASE + "/#matias"},
           "publisher": {"@id": BASE + "/#seam"}, "inLanguage": "en", "genre": ["Historical thriller", "Spy fiction", "Alternate history", "World War II fiction"],
           "image": BASE + "/img/eq-lobo.jpg", "translationOfWork": {"@id": BASE + "/el-equilibrista-de-budapest.html#libro"},
           "workExample": [edicion("EBook", "B0H54KXNSQ", "en")],
           "description": "Budapest, 1940. Five millionaires, one banker and a plan to stop World War II. A nine-volume historical spy thriller and alternate history."}
vols_en = "".join(f"<li><b>Vol. {['I','II','III','IV','V','VI','VII','VIII','IX'][i]}</b><span>{t}</span></li>" for i, t in enumerate(TOMOS_EN))
en_body = f'''<section class="ehero grain"><img src="img/eq-hero.jpg" alt="An explosion over burning Budapest, with Parliament and the Chain Bridge on the Danube" width="1600" height="1000" style="object-position:70% 50%">
<div class="wrap"><div class="copy"><span class="elite">Historical thriller · Espionage · Alternate history</span>
<h1 style="margin-top:18px"><span>Budapest, 1940</span>The Budapest Tightrope Walker</h1>
<p class="lede">One banker, five visitors and a tightrope stretched across World War II. Nine volumes in one Complete Edition.</p>
<div class="btns"><a class="btn solid" href="{AMZ}B0H54KXNSQ">Kindle eBook</a></div>
{promo_html("the-budapest-tightrope-walker")}
<p class="ku">Sold as the Complete Edition: all nine volumes in one book. Included with Kindle Unlimited (Amazon subscription) · <a href="el-equilibrista-de-budapest.html" lang="es" hreflang="es">Leer en español</a></p>
{opinion("B0H54KXNSQ", en=True)}</div></div></section>
<section class="band grain"><div class="wrap"><div class="dossier"><div class="head"><span>File No. 1940-BUD</span><span>National Credit Bank of Hungary</span><span>September 3, 1940 · 7:00 a.m.</span></div><div class="stamp">Classified</div>
<p>Budapest, 1940. While Europe burns under bullets and bombs, five of the richest men on the planet walk unannounced into the office of Matt István, Europe's most discreet banker and keeper of the Zero Account, the secret gold of the nations at war.</p>
<p>They have not come to negotiate. They have decided to stop the race for the atomic bomb with the only weapon able to bring an empire to its knees: money. And they need Matt for the greatest assassination plot ever conceived.</p>
<p>It is not revenge or ideology. It is arithmetic: remove exactly the right men so that no power wins the war or gets the bomb, and hold the world in an impossible balance with no margin for error. That is the tightrope Matt István walks.</p></div></div></section>
<section class="claims grain"><div class="wrap">
<p class="claim c1">"The boldest alternate history of World War II."</p>
<p class="claim c2">"What if money could have stopped the atomic bomb?"</p>
<p class="claim c3">"Five millionaires. One banker. No margin for error."</p>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap"><span class="elite">The players</span><h2 style="margin-top:12px">On this board, every alliance hides a betrayal</h2>
<div class="cast"><article class="file"><span class="tabl">File 01</span><h3>Matt István</h3><dl><dt>Role</dt><dd>Head of the National Credit Bank of Hungary</dd><dt>Before</dt><dd>Goalkeeper for Újpest and Hungary, "The Falcon of Hungary"</dd><dt>Keeps</dt><dd>The Zero Account</dd></dl></article>
<article class="file"><span class="tabl">File 02</span><h3>Stef</h3><dl><dt>Trade</dt><dd>Spy</dd><dt>Location</dt><dd>At the heart of the enemy</dd><dt>Threat</dt><dd>Lethal</dd></dl></article>
<article class="file"><span class="tabl">File 03</span><h3>Lenke Kovács</h3><dl><dt>Looks like</dt><dd>An old woman nobody notices</dd><dt>Note</dt><dd>More dangerous than a she-wolf</dd><dt>Base</dt><dd>Budapest</dd></dl></article></div></div></section>
<section class="band"><div class="wrap"><span class="elite">The saga</span><h2 style="margin-top:12px">Nine volumes, one Complete Edition</h2><ol class="volumes">{vols_en}</ol></div></section>
<section class="band grain" style="background:#15110d"><div class="wrap author"><img src="img/eq-puente.jpg" alt="A man in a coat and hat crosses a Budapest bridge in the fog" width="720" height="700" loading="lazy">
<div><span class="elite">The author</span><h2 style="margin-top:12px">About the author</h2>
<p>Matías Esteban Nemeth was born in Argentina in 1986 and grew up in Chile. On one side, his grandparents fled the collapse of the Austro-Hungarian Empire; on the other, they escaped the communist regime after World War II. The saga grows out of that inheritance: what they lived through, what they never said, and what might have happened if someone had the power to stop it.</p>
<p class="sig">For Stefanie, my partner in life.</p>
<p style="font-family:Raleway,sans-serif;font-size:16px;color:#b8ab95;margin-top:20px">Publishers, producers and agents: translation, print and film or TV rights are available. <a href="mailto:matias@seamhorizon.com?subject=Rights%20The%20Budapest%20Tightrope%20Walker">Write to us</a>.</p></div></div></section>
<section class="band eqctx" id="history"><div class="wrap"><h2>What is history and what is fiction</h2>
<p class="eqintro">The saga starts from real events and then changes the course of the war.</p>
<ul class="ctx"><li><b>August 30, 1940.</b> The Second Vienna Award gives northern Transylvania to Hungary. The story opens four days later. <a href="https://honvedelem.hu/hirek/second-vienna-award-decision-august-30-1940-1940.html">Honvédelem, Hungary</a></li>
<li><b>November 1940.</b> Hungary joins the Axis. On the September morning when the book begins, it was not yet a formal ally of Germany. <a href="https://encyclopedia.ushmm.org/content/en/article/hungary-before-the-german-occupation">US Holocaust Memorial Museum</a></li>
<li><b>August 1939.</b> Einstein and Szilard warn Roosevelt that Germany might build an atomic bomb. The race the characters try to stop was real. <a href="https://ahf.nuclearmuseum.org/ahf/history/einstein-szilard-letter/">Atomic Heritage Foundation</a></li>
<li><b>Fiction.</b> Matt István, the Zero Account and the plot against the leaders. Historical figures are reimagined.</li></ul></div></section>
<section class="band"><div class="wrap">{compra([("Kindle", "English", "B0H54KXNSQ"), ("Kindle", "Spanish", "B0H565MKHJ"), ("Paperback", "Spanish", "9560304038")], lang="en", nota="<p>The English edition is a Kindle eBook. The paperback is in Spanish.</p>")}</div></section>
{faq_html(en_faqs, "Frequently asked questions")}'''
page("the-budapest-tightrope-walker.html", "en", "The Budapest Tightrope Walker: WWII alternate history",
     "Budapest, 1940. Five millionaires, one banker and a plan to stop World War II. Nine volumes in one Complete Edition, on Kindle and in Kindle Unlimited.",
     en_body, [ORG, MATIAS, en_book, crumbs([("SEAM Horizon", "/"), ("El Equilibrista de Budapest", "/el-equilibrista-de-budapest.html"), ("The Budapest Tightrope Walker", "/the-budapest-tightrope-walker.html")]), faq_ld(en_faqs)], lang="en",
     alternates={"en": "the-budapest-tightrope-walker.html", "es": "el-equilibrista-de-budapest.html"}, og="img/eq-lobo.jpg", ogtype="book", dark=True, script=PROMOJS)

# ======================================================================
# COCINA
# ======================================================================
CATS = [("all", "Todas"), ("ap", "Aperitivos y panes"), ("so", "Sopas"), ("pl", "Platos principales"), ("po", "Postres y masitas")]
rx_items = ""
rx_n = len(RECETAS)
for r in RECETAS:
    main, sub = (r["es"], r["hu"]) if r["es"] else (r["hu"], "")
    rx_items += f'<li data-c="{r["c"]}"><b>{E(main)}</b>{f"<i lang=hu>{E(sub)}</i>" if sub else ""}</li>'
chips = "".join(f'<button class="chip" type="button" data-f="{k}" aria-pressed="{"true" if k=="all" else "false"}">{n}</button>' for k, n in CATS)
ck_faqs = [
    ("¿Hacen clases de cocina húngara?", "Sí. Hacemos clases presenciales de cocina húngara en Santiago y en Concepción, con las recetas del libro, para grupos de amigos, familias y empresas. Escribe a matias@seamhorizon.com y te contamos las próximas fechas y valores."),
    ("¿Dónde comprar un libro de cocina húngara en español?", "Cocina Húngara de Familia está en Amazon en tapa blanda, tapa dura y Kindle (incluido en Kindle Unlimited, la suscripción de Amazon). Son recetas típicas húngaras escritas en español."),
    ("¿Trae la receta del goulash húngaro?", "Sí. Trae el gulyás, que es el goulash húngaro original, junto al pörkölt, el paprikás csirke y otros platos típicos de la cocina húngara."),
    ("¿Qué recetas trae Cocina Húngara de Familia?", "Más de cien recetas caseras: aperitivos y panes como lángos y pogácsa, sopas, platos como gulyás, pörkölt, paprikás csirke y repollo relleno, y una gran sección de postres con dobos torta, Rigó Jancsi, beigli y krémes."),
    ("¿Quién es Catalina Kohanszky?", "La autora. Nació en Buenos Aires en 1960, hija de los húngaros Eugenio y Juliana, y vive en Chile desde 1990. Aprendió estas recetas acompañando a su madre y a su abuela en la cocina."),
    ("¿Las recetas están en español?", "Sí. Cada receta tiene su nombre en español y en húngaro, ingredientes, preparación paso a paso y los secretos de la familia."),
    ("¿Sirve para regalar?", "Es un libro pensado para regalar: a color, en tapa blanda y tapa dura. Es especialmente cercano para familias con raíces húngaras o centroeuropeas."),
    ("¿En qué formatos está?", "Tapa blanda, tapa dura y eBook Kindle, en Amazon. Es la segunda edición."),
    ("¿Está en Kindle Unlimited?", "Sí. Kindle Unlimited es una suscripción mensual de Amazon y el eBook está incluido en ella."),
]
ck_book = {"@type": "Book", "@id": BASE + "/cocina-hungara-de-familia.html#libro", "name": "Cocina Húngara de Familia", "bookEdition": "2.ª edición",
           "author": {"@id": BASE + "/#catalina"}, "contributor": {"@id": BASE + "/#matias"}, "publisher": {"@id": BASE + "/#seam"}, "inLanguage": "es",
           "genre": ["Libro de cocina", "Cocina húngara", "Recetas familiares"], "image": BASE + "/img/ck-portada.jpg",
           "about": ["Cocina húngara", "Gulyás", "Pörkölt", "Paprikás csirke", "Dobos torta", "Pogácsa", "Repostería húngara"],
           "description": "Más de cien recetas caseras húngaras de la familia de Catalina Kohanszky, en español y con sus nombres en húngaro.",
           "workExample": [edicion("Paperback", "B0HRBG9587"),
                           edicion("Hardcover", "B0HQRNYZKK"),
                           edicion("EBook", "B0HRBC19RK")]}
recipe_ld = {"@type": "Recipe", "name": "Uborkasaláta, ensalada húngara de pepino", "author": {"@id": BASE + "/#catalina"}, "recipeCuisine": "Húngara",
             "description": "Ensalada húngara de pepino en rodajas finas, con vinagre, crema o yogur y paprika dulce. Del libro Cocina Húngara de Familia, de Catalina Kohanszky.",
             "keywords": "uborkasaláta, ensalada de pepino, ensalada húngara, receta húngara, cocina húngara",
             "recipeCategory": "Ensalada", "image": BASE + "/img/ck-uborkasalata.jpg", "isPartOf": {"@id": BASE + "/cocina-hungara-de-familia.html#libro"},
             "recipeIngredient": ["2 a 3 pepinos frescos", "1 cucharadita de sal", "3 cucharadas de vinagre blanco", "½ cucharadita de azúcar", "Pimienta a gusto", "½ taza de crema de leche o yogur natural", "Paprika dulce para terminar"],
             "recipeInstructions": [{"@type": "HowToStep", "name": f"Paso {k}", "text": t, "url": f"{BASE}/cocina-hungara-de-familia.html#pepino-paso-{k}"} for k, t in enumerate(["Pelar los pepinos y cortarlos en rodajas muy finas, casi transparentes.", "Ponerlos en un bol con la sal y dejarlos reposar unos minutos hasta que suelten agua. Escurrir.", "Mezclar el vinagre con el azúcar y la pimienta.", "Incorporar las rodajas escurridas y revolver para que se impregnen.", "Antes de servir, añadir la crema o el yogur.", "Espolvorear paprika dulce y servir frío."], 1)]}
ck_flip = flip([[1], [9], [12, 13], [14, 15]], "ck", 720, 932, "Cocina Húngara de Familia",
    f'<span class="hand" style="font-size:26px">y más de cien recetas</span><h3>Gulyás, pörkölt, paprikás csirke, lángos, pogácsa…</h3><p>El libro completo en tapa blanda, tapa dura o Kindle.</p><div class="btns"><a class="btn solid" href="{AMZ}B0HRBG9587">Tapa blanda</a><a class="btn" href="{AMZ}B0HRBC19RK">Kindle</a></div>',
    "Hojeador de las primeras páginas de Cocina Húngara de Familia")
ck_body = f'''<div class="folkband" aria-hidden="true"></div>
<section class="band" style="padding-top:40px"><div class="wrap khero">
<div><span class="hand" style="font-size:28px">recetas de familia, en español</span>
<h1 style="margin-top:6px">Cocina Húngara de Familia</h1>
<p class="lede">Más de cien recetas húngaras de casa, paso a paso y en español. Del gulyás a la dobos torta.</p>
<ul class="ckpoints"><li>Cada receta con su nombre en español y en húngaro</li><li>A color, con fotos e ilustraciones</li><li>Escrito por <a href="catalina-maria-kohanszky.html">Catalina María Kohanszky</a>, con las recetas de su madre y sus abuelas</li></ul>
<div class="btns"><a class="btn solid" href="{AMZ}B0HRBG9587">Tapa blanda</a><a class="btn" href="{AMZ}B0HQRNYZKK">Tapa dura</a><a class="btn" href="{AMZ}B0HRBC19RK">eBook</a></div>
<p style="font-size:15px;margin-top:12px">El eBook está incluido en Kindle Unlimited, la suscripción de Amazon.</p>
{opinion("B0HRBG9587")}
<p class="cknav"><a href="#recetas-gratis">Cocina una receta ahora</a> · <a href="#recetas">Explora el índice del libro</a> · <a href="#clases">Clases presenciales</a></p>
<div class="flags"><span class="flag hu"><i></i><i></i><i></i></span><span class="flag ar"><i></i><i></i><i></i></span><span class="flag cl"><i></i><i></i><i></i></span><span>Hungría, Argentina y Chile · 2.ª edición</span></div></div>
<div class="art"><img class="cover" src="img/ck-portada.jpg" alt="Portada de Cocina Húngara de Familia: Catalina Kohanszky con delantal y cuchara de palo, rodeada de flores húngaras pintadas" width="760" height="1013"></div>
</div></section>




<section class="band hojea"><div class="wrap">
<span class="hand kick" style="font-size:28px">hojea el libro</span><h2>Las primeras páginas</h2><p style="font-size:19px;max-width:60ch">La portada, la entrada de Aperitivos y dos recetas con su foto, tal como salen en el libro.</p>
{ck_flip}
</div></section>

<section class="band story"><div class="wrap storygrid">
<img src="img/ck-catalina-foto.jpg" alt="Catalina Kohanszky con delantal y cuchara de palo, la foto de la portada del libro" width="427" height="427" loading="lazy">
<div><span class="hand kick" style="font-size:26px">detrás del libro</span>
<h2>Catalina Kohanszky</h2>
<p class="quote">«Quien no sabe de abuela, no sabe de cosa buena.»</p>
<p>Catalina nació en Buenos Aires, hija de húngaros, y vive en Chile desde 1990.</p>
<p>Sus hijos le pidieron que escribiera las recetas de la casa. Ella juntó las de su madre, sus abuelas y la familia de su marido, y a cada una le dejó el nombre de quien se la enseñó.</p>
<p style="margin-top:24px">Su hijo Matías, la M de <a href="index.html">SEAM</a>, diseñó el libro.</p></div>
</div></section>

@@CKTABS@@

<section class="band" id="recetas"><div class="wrap">
<span class="hand kick" style="font-size:28px">el índice completo</span>
<h2>Explora el índice del libro</h2>
<p style="font-size:19px">Las {rx_n} recetas del libro. Busca por nombre en español o en húngaro.</p>
<div class="rx-tools">{chips}<input class="rx-search" type="search" placeholder="Buscar: gulyás, torta, pogácsa..." aria-label="Buscar receta"><span class="rx-count" aria-live="polite"></span></div>
<ul class="rx" id="rx">{rx_items}</ul>
<div class="btns" style="justify-content:center"><button class="btn" id="rx-more" type="button" hidden style="background:#fff;cursor:pointer;font-family:Nunito,sans-serif">Ver todas las recetas</button></div>
</div></section>




<section class="band clases" id="clases"><div class="wrap clgrid">
<div class="clph"><img src="img/ck-csipetke.jpg" alt="Ilustración: una mano echa csipetke a una olla de gulyás" width="720" height="450" loading="lazy"></div>
<div><span class="hand kick" style="font-size:28px">a cocinar juntos</span><h2>Clases de cocina húngara presenciales en Santiago y Concepción</h2>
<p style="font-size:19px;max-width:52ch">Aprende en persona las recetas de la familia: gulyás, lángos, paprikás csirke y los dulces de la abuela. Para grupos de amigos, familias y empresas.</p>
<div class="clcities"><a class="clcity" href="contacto.html?motivo=clases&amp;ciudad=Santiago#formulario"><b>Santiago</b><span>Consultar fechas →</span></a><a class="clcity" href="contacto.html?motivo=clases&amp;ciudad=Concepci%C3%B3n#formulario"><b>Concepción</b><span>Consultar fechas →</span></a></div>
<p class="clnote">Escríbenos y te contamos las próximas fechas y valores.</p></div>
</div></section>

<section class="band"><div class="wrap">{compra([("Tapa blanda", "Español", "B0HRBG9587"), ("Tapa dura", "Español", "B0HQRNYZKK"), ("Kindle", "Español", "B0HRBC19RK")])}</div></section>
{faq_html(ck_faqs)}
<div class="folkband" aria-hidden="true"></div>'''
ck_script = '''<script>
(function(){var list=document.getElementById('rx');if(!list)return;var items=[].slice.call(list.children),chips=[].slice.call(document.querySelectorAll('.chip')),q=document.querySelector('.rx-search'),count=document.querySelector('.rx-count'),f='all';
function norm(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()}
var more=document.getElementById('rx-more'),open=false,LIM=24;
function run(){var t=norm(q.value.trim()),n=0,shown=0,cut=(f==='all'&&!t&&!open);items.forEach(function(li){var ok=(f==='all'||li.dataset.c===f)&&(!t||norm(li.textContent).indexOf(t)>-1);if(ok)n++;var vis=ok&&(!cut||shown<LIM);if(vis)shown++;li.hidden=!vis});count.textContent=n+(n===1?' receta':' recetas');more.hidden=!(cut&&n>LIM);more.textContent='Ver las '+n+' recetas'}
more.addEventListener('click',function(){open=true;run()});
chips.forEach(function(c){c.addEventListener('click',function(){f=c.dataset.f;chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});run()})});q.addEventListener('input',run);run()})();
</script>'''
# ======================================================================
# RECETAS SUELTAS (SEO)
# ======================================================================
RECIPES = [
 dict(slug="receta-gulyas-goulash-hungaro", img="rec-gulyas.jpg", page=66, name="Gulyás", hu="Gulyás",
      h1="Gulyás, el goulash húngaro original",
      title="Goulash húngaro (gulyás): receta casera original",
      desc="Cómo hacer goulash húngaro casero (gulyás o gulash): sopa de carne con paprika, papas, verduras y galuska. Receta de familia de Cocina Húngara de Familia.",
      intro="El guiso húngaro por excelencia. Un plato de pastores que se convirtió en símbolo nacional: carne, paprika, verduras y galuska, servido humeante con crema y picante al gusto. El favorito de mi hija menor Mayu. <i lang=\"hu\">A legkisebb lányom, Mayu kedvence.</i>",
      yld="4 personas", cat="Plato principal",
      groups=[("Ingredientes (para 4 personas)", ["½ kg de carne (posta, cortada en cubos)", "2 cebollas (idealmente moradas)", "Paprika", "Tocino", "Caldo (hecho con carne para sopa y verduras)", "2 zanahorias (en cubos)", "Perejil", "3 papas (en cubos)", "2 morrones (en tiras)"]),
              ("Ingredientes galuska", ["1 huevo", "Sal", "Harina (cantidad necesaria para una masa muy dura)"])],
      steps=[("Preparación", ["Dorar la cebolla en una cacerola, agregar la paprika y la carne en cubos junto con las verduras.", "En otra cacerola, dorar el tocino. Agregar la carne ya dorada y cubrir con el caldo.", "Cocinar lentamente hasta que la carne esté tierna.", "Antes de servir, incorporar las papas en cubos y los morrones en tiras.", "Preparar la masa de galuska con huevo, sal y harina muy dura. Cortar con los dedos y cocinarlos dentro de la sopa."])],
      secrets=["El gulyás admite prepararse con antelación: las papas y morrones se añaden al final para mantener su textura.", "Se suele acompañar con crema de leche servida aparte y un picantito casero."],
      faq=[("¿Cuál es la diferencia entre gulyás y goulash?", "Es el mismo plato. Gulyás es el nombre húngaro y goulash es como se conoce en el resto del mundo. En Hungría es un guiso caldoso de carne, paprika y verduras, más sopa que estofado."),
           ("¿Con qué se acompaña el gulyás?", "En esta receta familiar se sirve con galuska cocida dentro de la sopa, crema de leche aparte y un picantito casero.")]),
 dict(slug="receta-langos-pan-frito-hungaro", img="rec-langos.jpg", page=22, name="Lángos", hu="Lángos",
      h1="Lángos, el pan frito húngaro",
      title="Lángos: receta de pan frito húngaro con ajo, paso a paso",
      desc="Cómo hacer lángos, el pan frito húngaro: masa con levadura y leche, dorado en sartén y frotado con ajo. Receta casera del libro Cocina Húngara de Familia.",
      intro="Un pan frito húngaro, crujiente por fuera y suave por dentro. Tradicionalmente se sirve frotado con ajo, aunque hoy también se acompaña con crema agria y queso rallado.",
      yld="", cat="Aperitivo",
      groups=[("Ingredientes", ["20 gramos de levadura (diluir en leche tibia con 1 cucharadita de azúcar y dejar levar)", "½ litro de leche tibia", "Sal", "Harina (cantidad necesaria)"])],
      steps=[("Preparación", ["Diluir la levadura en leche tibia con azúcar y dejar levar.", "Mezclar con la leche restante, la sal y la harina hasta formar una masa suave.", "Dejar levar hasta que duplique volumen.", "Formar bollitos y uslerear en discos finos.", "Cocinar en sartén con apenas aceite, dorando de ambos lados.", "Servir frotados con diente de ajo a gusto."])],
      secrets=["Se disfrutan mejor recién hechos, aún tibios.", "Además de ajo, pueden servirse con crema agria, queso rallado o incluso mermelada, para la versión moderna."],
      faq=[("¿Qué es el lángos?", "Un pan frito típico de Hungría, de masa con levadura. Se come caliente, frotado con ajo, y hoy también con crema agria y queso rallado."),
           ("¿Con qué se come el lángos?", "La forma tradicional es frotado con ajo. También con crema agria, queso rallado o, en versión moderna, mermelada.")]),
 dict(slug="receta-paprikas-csirke-pollo-a-la-paprika", img="rec-paprikas.jpg", page=72, name="Pollo a la paprika", hu="Paprikás csirke",
      h1="Paprikás csirke, el pollo a la paprika húngaro",
      title="Pollo a la paprika húngaro (paprikás csirke): receta",
      desc="Cómo hacer pollo a la paprika o al pimentón a la húngara (paprikás csirke), en salsa cremosa con nokedli caseros. Receta de Cocina Húngara de Familia.",
      intro="Un clásico indiscutible de la cocina húngara: pollo tierno en salsa de paprika, acompañado de nokedli caseros. Un plato reconfortante y lleno de tradición.",
      yld="", cat="Plato principal",
      groups=[("Ingredientes (pollo a la paprika)", ["Presas de pollo (con o sin hueso)", "1 cebolla (cortada en cuadraditos)", "1 pimiento rojo grande (cortado en cuadraditos)", "2 tomates (picados)", "1 cucharadita de paprika o pimentón", "Mantequilla (para freír)", "Agua (cantidad necesaria para formar la salsa)", "1 cucharada de maicena (disuelta en crema de leche fresca)", "Sal (a gusto)", "Perejil picado (para espolvorear)"]),
              ("Ingredientes (nokedli)", ["½ kg de harina", "1 huevo", "Leche (cantidad necesaria)", "Sal (a gusto)", "2 cucharadas de sémola (opcional)"])],
      steps=[("Preparación (pollo a la paprika)", ["Freír la cebolla en mantequilla hasta dorar.", "Agregar las presas de pollo saladas y dorarlas bien por todos lados.", "Incorporar la paprika, el pimiento y los tomates.", "Añadir agua en cantidad suficiente para formar la salsa.", "Cocinar a fuego medio hasta que el pollo esté tierno.", "Antes de servir, espesar con maicena disuelta en crema de leche.", "Espolvorear con perejil picado."]),
             ("Preparación (nokedli)", ["Hacer una masa más espesa que la mezcla de panqueques.", "Pasar la mezcla por la maquinita para hacer spaetzli, o en su defecto, colocarla sobre una tabla y cortar trocitos rústicos que se dejen caer en agua hirviendo.", "Cocinar hasta que suban a la superficie.", "Escurrir y reservar.", "Si se preparan con antelación, calentar a baño María antes de servir."])],
      secrets=["El equilibrio está en la salsa: cremosa, con el aroma del pimentón y el frescor del perejil.", "El nokedli hecho a mano, aunque rústico, tiene un encanto único.", "Servir todo junto, bien caliente, para sentir el espíritu de la mesa húngara."],
      faq=[("¿Qué es el paprikás csirke?", "El pollo a la paprika húngaro: presas de pollo en una salsa cremosa de paprika, pimiento y tomate, que se sirve con nokedli, unos ñoquis chicos hechos a mano."),
           ("¿Qué son los nokedli?", "Unos trocitos de masa de harina, huevo y leche que se cuecen en agua hirviendo. Son parecidos al spätzle alemán y acompañan el paprikás csirke.")]),
 dict(slug="receta-porkolt-guiso-hungaro", img="rec-porkolt.jpg", page=60, name="Carne guisada en cuadraditos", hu="Pörkölt",
      h1="Pörkölt, el guiso húngaro de carne y paprika",
      title="Pörkölt: receta del guiso húngaro de carne y paprika",
      desc="Receta casera del pörkölt, el guiso húngaro de carne con paprika, cebolla y pimiento, cocinado lento. Del libro Cocina Húngara de Familia.",
      intro="El pörkölt es uno de los guisos más representativos de Hungría. Preparado con carne, paprika y una cocción lenta que concentra todos los sabores, es un plato de reunión familiar y de orgullo nacional. Suele confundirse con el gulyás, pero mientras este es una sopa espesa, el pörkölt es un guiso robusto y lleno de carácter. Es el plato favorito de mi esposo Alex, y también el mío. <i lang=\"hu\">Ez a férjem, Alex kedvenc étele, és az enyém is.</i>",
      yld="", cat="Plato principal",
      groups=[("Ingredientes", ["2 kilos de carne (½ posta de vaca y ½ lomo de cerdo, lo más sabroso)", "2 a 3 cebollas (cortadas en cuadraditos)", "Aceite o grasa de cerdo (para dorar)", "Paprika (generosamente)", "1 a 2 tomates (frescos en cuadrados o de lata)", "2 pimientos o morrones frescos (en cuadraditos)", "Agua (solo si hiciera falta)", "Crema de leche (opcional, al final)", "Sal y pimienta (a gusto)"])],
      steps=[("Preparación", ["Cortar la carne en cubos de 3 x 3 cm.", "En una cacerola, calentar el aceite o la grasa de cerdo.", "Dorar las cebollas hasta transparentar.", "Agregar la carne y dorar bien.", "Incorporar la paprika con generosidad, los tomates y los pimientos.", "Cocinar a fuego lento, sin prisa, hasta que la carne esté tierna y la salsa haya espesado por sí sola. Agregar agua únicamente si es necesario: lo ideal es que se concentre con sus propios jugos.", "Al final, si se desea, suavizar con crema de leche."])],
      secrets=["La mezcla de carnes (mitad vaca, mitad cerdo) da una textura y sabor incomparables.", "No apurar la cocción: el secreto está en la lentitud, que deja que la salsa se espese de manera natural.", "La paprika no es un condimento, es el alma del plato: debe sentirse en aroma y color.", "Se sirve con nokedli (ñoquicitos de harina, parecidos al spaetzli alemán), fideos, papas hervidas o tarhonya (fideítos tipo granizo, muy húngaros)."],
      faq=[("¿Cuál es la diferencia entre pörkölt y gulyás?", "El gulyás es una sopa espesa; el pörkölt es un guiso robusto, de salsa concentrada, que se cocina lento con carne, cebolla y paprika."),
           ("¿Con qué se acompaña el pörkölt?", "Con nokedli, fideos, papas hervidas o tarhonya, unos fideítos tipo granizo muy húngaros.")]),
 dict(slug="receta-toltott-kaposzta-repollo-relleno-hungaro", img="rec-toltott-kaposzta.jpg", page=82, name="Repollo relleno", hu="Töltött káposzta",
      h1="Töltött káposzta, el repollo relleno húngaro",
      title="Töltött káposzta: receta del repollo relleno húngaro",
      desc="Receta casera del töltött káposzta: repollo fermentado relleno de carne, arroz y panceta, cocido con chucrut. Del libro Cocina Húngara de Familia.",
      intro="Un plato festivo y contundente de la cocina húngara: hojas de repollo fermentado rellenas con carne, arroz y panceta, cocidas en capas con chucrut y costillas ahumadas. Una preparación que siempre reúne a la familia en torno a la mesa.",
      yld="", cat="Plato principal",
      groups=[("Ingredientes", ["2 paquetes de chucrut", "1 repollo fermentado (hojas pasadas por agua hirviendo)", "600 gramos de carne picada o molida", "1 paquete de panceta o tocino ahumado (pasado por procesadora)", "Sal, pimienta y paprika (a gusto)", "2 yemas", "1 taza grande de arroz crudo", "Costillas de cerdo ahumadas", "Maicena (para espesar)", "Crema de leche (para terminar)", "Paprika extra (para la salsa)", "Salchichas (opcional, para acompañar)"])],
      steps=[("Preparación", ["Pasar las hojas de repollo fermentado por agua hirviendo para suavizarlas.", "Mezclar la carne molida con la panceta, sal, pimienta, paprika, yemas y arroz crudo.", "Rellenar cada hoja de repollo con la mezcla y formar paquetitos.", "En una cacerola grande apta para fuego directo, colocar capas de chucrut y repollo fermentado.", "Acomodar los paquetitos de repollo relleno en el interior y cubrir con más chucrut.", "Aparte, dar un hervor a las costillas de cerdo ahumadas, enfriar y desgrasar el caldo.", "Verter el caldo sobre el chucrut hasta cubrir la preparación.", "Cocinar la cacerola sobre un difusor, lentamente.", "Espesar el jugo de cocción con maicena, paprika y crema de leche.", "Agitar suavemente la cacerola tapada para emparejar la mezcla.", "Incorporar las costillitas y, si se desea, salchichas."])],
      secrets=["El repollo fermentado casero intensifica el sabor, aunque también puede usarse comprado.", "El arroz crudo en el relleno se cocina dentro del paquetito, absorbiendo los jugos y especias.", "Reposar la preparación mejora aún más su sabor: ideal recalentarla al día siguiente."],
      faq=[("¿Qué es el töltött káposzta?", "El repollo relleno húngaro: hojas de repollo fermentado rellenas de carne molida, panceta y arroz, cocidas lento en capas de chucrut con costillas ahumadas."),
           ("¿Se puede preparar el día antes?", "Sí. Reposar la preparación mejora su sabor y es ideal recalentarla al día siguiente.")]),
 dict(slug="receta-beigli-arrollado-de-nuez-y-amapola", img="rec-beigli.jpg", page=90, name="Arrollado de nuez y amapola", hu="Mákos és diós bejgli",
      h1="Beigli, el arrollado de nuez y amapola de Navidad",
      title="Beigli: receta del arrollado húngaro de nuez y amapola",
      desc="Receta casera del beigli, el arrollado de nuez o amapola que no falta en la Navidad húngara. Masa, relleno y horneado. Del libro Cocina Húngara de Familia.",
      intro="El postre de Navidad por excelencia en Hungría. Ninguna mesa festiva estaba completa sin estos arrollados, que las abuelas preparaban con paciencia, aunque siempre apareciera la «mala jugada»: que se quiebren al hornearse. Tradición pura.",
      yld="4 rollos", cat="Postre",
      groups=[("Ingredientes de la masa (para 4 rollos)", ["500 gramos de harina", "200 gramos de mantequilla", "60 gramos de azúcar", "3 yemas", "1 huevo", "Pizca de sal", "30 gramos de levadura levada en leche tibia con poca azúcar"]),
              ("Ingredientes del relleno", ["250 gramos de nuez o amapola (según el relleno elegido)", "250 gramos de azúcar", "150 cc de agua", "Pasas", "Ron (solo para el de nuez)", "Trocito de cáscara de limón (se retira luego)", "2 cucharadas de pan rallado"])],
      steps=[("Preparación de la masa", ["Amasar los ingredientes y formar 4 bollitos.", "Dejar descansar 10 minutos."]),
             ("Preparación del relleno", ["Hacer un almíbar con el agua y el azúcar, a punto de pelo.", "Agregar las nueces, pasas, ron y cáscara de limón. Cocinar unos instantes.", "Para el relleno de amapola, seguir el mismo procedimiento pero sin ron.", "A ambos rellenos se les agrega el pan rallado."]),
             ("Armado y cocción", ["Estirar cada bollito y rellenar con la preparación elegida.", "Enrollar, pintar con huevo y pinchar varias veces con un tenedor.", "Hornear hasta dorar."])],
      secrets=["La tradición dice que siempre se quiebran un poco: no hay que desmotivarse, el sabor lo compensa.", "Se comen fríos o a temperatura ambiente, en tajadas finas.", "Con esta misma receta se pueden preparar Pozsonyi kifli (48 medialunas)."],
      faq=[("¿Qué es el beigli?", "El arrollado húngaro de Navidad: una masa con levadura enrollada con relleno de nuez o de amapola. En Hungría no falta en la mesa de fiestas."),
           ("¿Es normal que el beigli se quiebre?", "Sí. La tradición dice que siempre se quiebra un poco al hornearse; el sabor lo compensa.")]),
 dict(slug="receta-pogacsa-pancitos-hungaros", img="rec-pogacsa.jpg", page=42, name="Pancitos húngaros", hu="Pogácsa",
      h1="Pogácsa, los pancitos húngaros de papa y queso",
      title="Pogácsa: receta de los pancitos húngaros de papa y queso",
      desc="Receta casera de pogácsa, los pancitos húngaros con papa y queso rallado, suaves y fáciles. Receta de la abuela Márta, del libro Cocina Húngara de Familia.",
      intro="Receta de Nagymama para los clásicos pogácsa húngaros. Con papa en la masa y un toque de queso, resultan suaves, sabrosos y muy versátiles.",
      yld="", cat="Aperitivo",
      groups=[("Ingredientes", ["Igual cantidad de mantequilla, papa cocida pasada por cedazo y harina", "La mitad de esa cantidad de queso rallado", "1 huevo (para pintar, opcional)", "Queso rallado, comino o paprika (para espolvorear, opcional)"])],
      steps=[("Preparación", ["Amasar la mantequilla, la papa y la harina hasta obtener una masa homogénea.", "Incorporar el queso rallado.", "Estirar y cortar círculos con cortapastas, o bien formar palitos.", "Opcional: pintar con huevo batido y espolvorear con queso rallado, comino o paprika.", "Hornear hasta dorar."])],
      secrets=["Pueden hornearse el mismo día o reposar tapados en el refrigerador hasta el siguiente.", "La papa aporta suavidad y hace que se conserven tiernos por más tiempo."],
      faq=[("¿Qué son los pogácsa?", "Unos pancitos salados típicos de Hungría, que se sirven como aperitivo o para acompañar. Esta versión lleva papa en la masa y queso rallado."),
           ("¿Se pueden dejar listos el día antes?", "Sí. Pueden reposar tapados en el refrigerador y hornearse al día siguiente.")]),
 dict(slug="receta-turos-palacsinta-panqueques-de-ricota", img="rec-turos-palacsinta.jpg", page=188, name="Panqueques de ricota", hu="Túrós palacsinta",
      h1="Túrós palacsinta, los panqueques húngaros de ricota",
      title="Túrós palacsinta: receta de panqueques húngaros de ricota",
      desc="Receta casera de túrós palacsinta: panqueques rellenos de ricota con pasas y limón, gratinados con crema. Del libro Cocina Húngara de Familia.",
      intro="Un clásico de la abuela: panqueques suaves rellenos de ricota cremosa con pasas y ralladura de limón. Se terminan en el horno bañados en crema de leche, irresistibles.",
      yld="", cat="Postre",
      groups=[("Ingredientes de los panqueques", ["1 cucharada de azúcar", "2 tazas de harina", "2 yemas", "Pizca de sal", "Leche y agua con gas (cantidad necesaria para la mezcla)"]),
              ("Ingredientes del relleno", ["300 a 400 gramos de ricota", "3 yemas", "3 cucharadas de azúcar", "100 gramos de pasas remojadas", "Ralladura de limón", "3 claras batidas a nieve", "Crema de leche (si la ricota está seca)"])],
      steps=[("Preparación", ["Preparar los panqueques con los ingredientes de la primera mezcla.", "Para el relleno, deshacer la ricota con un tenedor.", "Agregar las yemas, el azúcar, las pasas y la ralladura de limón.", "Incorporar suavemente las claras batidas a nieve.", "Rellenar los panqueques con esta mezcla.", "Disponerlos en una fuente para horno, tipo pyrex.", "Bañar con crema de leche y hornear 15 a 20 minutos. Servir calientes."])],
      secrets=["El agua con gas en la mezcla de panqueques les da ligereza.", "El horneado con crema los vuelve aún más cremosos y dorados."],
      faq=[("¿Qué es la túrós palacsinta?", "Panqueques húngaros rellenos de ricota (túró) con pasas y limón, que se terminan en el horno con crema de leche."),
           ("¿Por qué lleva agua con gas?", "El agua con gas en la mezcla les da ligereza a los panqueques.")]),
 dict(slug="receta-torta-dobos-hungara", img="rec-dobos-torta.jpg", page=228, name="Torta Dobos", hu="Dobos torta",
      h1="Torta Dobos, la reina de la pastelería húngara",
      title="Torta Dobos: receta casera de la dobos torta húngara",
      desc="Receta casera de la torta Dobos: finas capas de bizcochuelo, crema de chocolate y cubierta de caramelo. Del libro Cocina Húngara de Familia.",
      intro="La reina de la pastelería húngara, con sus finas capas de bizcochuelo, crema de chocolate y la clásica cubierta de caramelo brillante. Aunque en Hungría suele hacerse redonda, en casa siempre se preparó rectangular, como la hacía Nagymama. Es la torta favorita de mi marido Alex. <i lang=\"hu\">Kedvenc sütije az én férjemnek, Alexnek.</i>",
      yld="", cat="Postre",
      groups=[("Ingredientes de la masa", ["7 huevos", "130 gramos de azúcar", "1 copita chica de agua", "170 gramos de harina"]),
              ("Ingredientes de la crema", ["80 gramos de chocolate cobertura", "350 gramos de azúcar", "400 gramos de mantequilla sin sal", "2 yemas pasteurizadas", "Esencia de vainilla", "Un chorrito de café (para fundir el chocolate)", "Azúcar extra (para el caramelo)"])],
      steps=[("Masa", ["Batir las claras a nieve con 100 gramos de azúcar.", "Batir aparte las yemas con 30 gramos de azúcar y el agua.", "Integrar ambas preparaciones suavemente y añadir la harina tamizada.", "Extender capas finas (1 cucharón) en placas rectangulares enmantequilladas y enharinadas.", "Hornear de a una, hasta que queden doradas. Reservar 6 a 8 capas separadas con papel mantequilla."]),
             ("Crema de chocolate", ["Derretir el chocolate con un poco de café.", "Hacer un almíbar a punto de hilo con el azúcar y un poco de agua.", "Batir las yemas con el almíbar en hilo hasta enfriar; añadir la mantequilla blanda y el chocolate tibio.", "Aromatizar con esencia de vainilla.", "Llevar al refrigerador y batir cada tanto hasta que la crema aclare y tome cuerpo."]),
             ("Armado", ["Reservar una capa y rellenar las demás con crema.", "Fundir el azúcar extra hasta que tome color ámbar y cubrir la capa reservada.", "Marcar las porciones con un cuchillo aceitado antes de que endurezca y montar."])],
      secrets=["Si bien la forma tradicional es circular, la versión rectangular mantiene intacto su sabor y es más práctica para cortar porciones.", "El batido intermitente de la crema en frío es clave para lograr su textura aterciopelada."],
      faq=[("¿Qué es la torta Dobos?", "Una torta húngara de finas capas de bizcochuelo con crema de chocolate y una cubierta de caramelo. Se la llama la reina de la pastelería húngara."),
           ("¿Por qué rectangular?", "En Hungría suele hacerse redonda, pero en esta familia siempre se preparó rectangular, como la hacía Nagymama: es más práctica para cortar porciones.")]),
 dict(slug="receta-tiroli-retes-strudel-de-avellanas", img="rec-tiroli-retes.jpg", page=212, name="Strudel tirolés", hu="Tiroli rétes",
      h1="Tiroli rétes, el strudel tirolés de avellanas",
      title="Tiroli rétes: receta de strudel tirolés de avellanas",
      desc="Receta casera del tiroli rétes, un strudel de masa mantecosa con relleno de avellanas, pasas y limón. Del libro Cocina Húngara de Familia.",
      intro="Un pastel de influencia centroeuropea que llegó también a las mesas húngaras. Masa mantecosa que envuelve un relleno de avellanas, pasas y ralladura de limón, con ese aire casero que recuerda a la pastelería de las abuelas.",
      yld="", cat="Postre",
      groups=[("Ingredientes de la masa", ["160 gramos de mantequilla", "200 gramos de harina", "2 huevos", "1 cucharadita de polvo de hornear", "1 pizca de sal", "2 cucharadas de vino"]),
              ("Ingredientes del relleno", ["3 huevos", "150 gramos de azúcar", "50 gramos de pasas", "100 gramos de avellanas molidas", "Ralladura de 1 limón"])],
      steps=[("Preparación", ["Hacer una masa con los ingredientes y dividirla en dos partes.", "Con la primera mitad, forrar un molde enmantequillado, acomodando la masa con las manos.", "Batir los huevos con el azúcar; luego agregar las pasas, las avellanas molidas y la ralladura de limón.", "Verter la mezcla sobre la base de masa.", "Cubrir con la otra mitad de la masa, pintar con huevo batido y pinchar con tenedor.", "Hornear a fuego bajo hasta que esté cocido y dorado.", "Espolvorear con azúcar flor al desmoldar."])],
      secrets=["El vino en la masa le da un sabor sutil y la vuelve más elástica.", "Mejor servir frío, cuando los sabores se asientan."],
      faq=[("¿Qué es el tiroli rétes?", "Un strudel de influencia centroeuropea que también se hace en Hungría: masa mantecosa con un relleno de avellanas, pasas y ralladura de limón."),
           ("¿Se sirve frío o caliente?", "Mejor frío, cuando los sabores se asientan.")]),
 dict(slug="receta-gerbeaud-szelet-torta-hungara", img="rec-gerbeaud.jpg", page=130, name="Gerbeaud", hu="Gerbeaud szelet",
      h1="Gerbeaud szelet, la torta de la confitería Gerbeaud",
      title="Gerbeaud szelet: receta de torta húngara de nuez y damasco",
      desc="Receta casera del Gerbeaud szelet: capas de masa con nuez molida y mermelada de damasco, cubiertas de chocolate. Del libro Cocina Húngara de Familia.",
      intro="Una de las tortas más famosas de Hungría, creada en la célebre confitería Gerbeaud de Budapest. Capas de masa suave con nueces, azúcar y mermelada de damasco, terminadas con cobertura de chocolate.",
      yld="", cat="Postre",
      groups=[("Ingredientes de la masa", ["400 gramos de harina", "200 gramos de mantequilla", "100 gramos de azúcar", "3 yemas", "15 a 20 gramos de levadura (mezclada con leche, sin dejar levar)", "Crema (opcional, si la masa lo requiere)"]),
              ("Relleno", ["Mermelada de damasco", "Nuez molida", "Azúcar"])],
      steps=[("Preparación", ["Deshacer la harina con la mantequilla usando los dedos.", "Agregar el resto de los ingredientes y formar una masa.", "Dividir en 5 partes iguales.", "Estirar rectángulos del mismo tamaño.", "Colocar sobre cada capa mermelada de damasco, nueces molidas y azúcar.", "Repetir hasta completar las 5 capas.", "Hornear hasta que esté cocida y levemente dorada.", "Una vez fría, cubrir con chocolate derretido."])],
      secrets=["La combinación de damasco, nuez y chocolate es el sello de esta torta clásica.", "Conviene dejarla reposar unas horas antes de cortar, para que las capas se asienten."],
      faq=[("¿Qué es el Gerbeaud szelet?", "Una torta húngara de capas de masa con nuez molida y mermelada de damasco, cubierta de chocolate. Nació en la confitería Gerbeaud de Budapest."),
           ("¿Cuándo se corta?", "Conviene dejarla reposar unas horas antes de cortar, para que las capas se asienten.")]),
 dict(slug="receta-mezes-masitas-de-miel-hungaras", img="rec-mezes.jpg", page=162, name="Masitas de miel", hu="Mézes",
      h1="Mézes, las masitas de miel de la abuela Márta",
      title="Mézes: receta de masitas húngaras de miel y nuez",
      desc="Receta casera de mézes, las masitas húngaras de miel, canela y cítricos con nueces. Receta de la abuela Márta, del libro Cocina Húngara de Familia.",
      intro="Una receta entrañable de la Márta Nagymama. Masitas suaves y aromáticas con miel, canela y cítricos, coronadas con nueces crocantes.",
      yld="", cat="Postre",
      groups=[("Ingredientes", ["280 gramos de harina", "140 gramos de azúcar", "2 cucharaditas de bicarbonato", "Canela", "Ralladura de limón", "Ralladura de naranja", "2 huevos", "2 cucharadas de miel tibia", "Azúcar (para espolvorear)", "Nueces picadas (para espolvorear)"])],
      steps=[("Preparación", ["Formar la masa con los ingredientes, salvo los indicados para espolvorear.", "Colocar en una placa enmantequillada.", "Acomodar la masa con las manos mojadas en agua.", "Espolvorear con azúcar y nueces picadas.", "Hornear hasta que esté dorada.", "Cortar en cuadraditos una vez fría."])],
      secrets=["Las manos mojadas en agua ayudan a estirar y acomodar la masa sin que se pegue.", "El perfume de la canela y los cítricos le da el carácter único a estas masitas."],
      faq=[("¿Qué es el mézes?", "Mézes significa «de miel» en húngaro. Son unas masitas suaves de miel, canela y ralladura de limón y naranja, con nueces encima."),
           ("¿Cómo se estira la masa sin que se pegue?", "Con las manos mojadas en agua, directo sobre la placa enmantequillada.")]),
 dict(slug="receta-linzer-masitas-con-mermelada", img="rec-linzer.jpg", page=166, name="Masitas Linzer", hu="Linzer karika",
      h1="Linzer karika, las masitas con mermelada",
      title="Linzer: receta de masitas húngaras rellenas de mermelada",
      desc="Receta casera de linzer karika: dos masitas de limón unidas con mermelada y espolvoreadas con azúcar flor. Del libro Cocina Húngara de Familia.",
      intro="Un clásico de la repostería húngara y centroeuropea: dos masitas unidas con mermelada y espolvoreadas con azúcar flor. Crocantes y delicadas, ideales para la hora del té.",
      yld="", cat="Postre",
      groups=[("Ingredientes", ["250 gramos de harina", "120 gramos de mantequilla", "Ralladura de cáscara de limón", "80 gramos de azúcar", "1 yema", "1 cucharada de jugo de limón", "Mermelada (para rellenar)", "Azúcar flor o impalpable (para espolvorear)"])],
      steps=[("Preparación", ["Formar una masa uslereable, sin la mermelada ni el azúcar flor de terminación.", "Cortar círculos con cortapastas.", "A la mitad de ellos hacerles un círculo pequeño en el centro.", "Hornear todos los círculos hasta dorar levemente.", "Unir de a dos, uno entero con uno calado, rellenando con mermelada.", "Espolvorear con azúcar flor."])],
      secrets=["La mermelada de damasco o frambuesa es la más tradicional para este linzer.", "Conviene rellenarlas una vez frías para que no se humedezca la masa."],
      faq=[("¿Qué mermelada lleva el linzer?", "La más tradicional es la de damasco o la de frambuesa."),
           ("¿Cuándo se rellenan?", "Una vez frías, para que la masa no se humedezca.")]),
 dict(slug="receta-puspok-kenyer-pan-del-obispo", img="rec-puspok-kenyer.jpg", page=182, name="Pan del obispo", hu="Püspök kenyér",
      h1="Püspök kenyér, el pan del obispo húngaro",
      title="Püspök kenyér: receta del pan del obispo con frutas y nueces",
      desc="Receta del püspök kenyér, el pan del obispo: bizcocho húngaro con fruta abrillantada, pasas, nueces y chocolate. Del libro Cocina Húngara de Familia.",
      intro="Un bizcocho festivo húngaro, cargado de frutas abrillantadas, nueces y chocolate. Se servía en celebraciones, cortado en rebanadas que muestran sus colores y texturas.",
      yld="", cat="Postre",
      groups=[("Ingredientes", ["6 yemas", "250 gramos de azúcar", "500 gramos de harina", "6 claras batidas a nieve", "¼ kilo de pasas", "Pedacitos de chocolate", "Fruta abrillantada", "Nueces o almendras picadas"])],
      steps=[("Preparación", ["Batir las yemas con el azúcar hasta que estén espumosas.", "Agregar la harina tamizada, mezclando suavemente.", "Incorporar las claras batidas a nieve.", "Añadir las pasas, el chocolate, la fruta abrillantada y las nueces o almendras.", "Verter la mezcla en un molde rectangular enmantequillado y enharinado.", "Hornear a temperatura moderada hasta que esté cocido y dorado."])],
      secrets=["Al cortarlo, debe lucir los trocitos de fruta, nueces y chocolate en cada rebanada.", "Se conserva varios días, lo que lo hace ideal para prepararlo con anticipación a una fiesta."],
      faq=[("¿Qué es el püspök kenyér?", "El pan del obispo: un bizcocho húngaro de fiesta con fruta abrillantada, pasas, nueces o almendras y chocolate."),
           ("¿Se puede hacer con anticipación?", "Sí. Se conserva varios días, así que se puede preparar antes de una fiesta.")]),
]
# Palabras clave de cada receta (las mismas que usan su título y su texto)
RKW = {"receta-gulyas-goulash-hungaro": ["goulash", "goulash húngaro", "gulash", "receta de goulash", "sopa húngara de carne", "galuska"], "receta-langos-pan-frito-hungaro": ["pan frito húngaro", "receta de lángos", "langos con ajo"],
       "receta-paprikas-csirke-pollo-a-la-paprika": ["pollo a la paprika", "pollo al pimentón", "pollo a la húngara", "nokedli"],
       "receta-porkolt-guiso-hungaro": ["guiso húngaro", "pörkölt de carne"], "receta-toltott-kaposzta-repollo-relleno-hungaro": ["repollo relleno", "repollo relleno húngaro"],
       "receta-beigli-arrollado-de-nuez-y-amapola": ["beigli", "bejgli", "arrollado de nuez", "postre de navidad húngaro"], "receta-pogacsa-pancitos-hungaros": ["pancitos húngaros", "pogacsa"],
       "receta-turos-palacsinta-panqueques-de-ricota": ["panqueques húngaros", "palacsinta"], "receta-torta-dobos-hungara": ["dobos torta", "torta dobos"],
       "receta-tiroli-retes-strudel-de-avellanas": ["strudel", "rétes"],
       "receta-gerbeaud-szelet-torta-hungara": ["gerbeaud", "torta gerbeaud"], "receta-mezes-masitas-de-miel-hungaras": ["masitas de miel", "galletas de miel húngaras"],
       "receta-linzer-masitas-con-mermelada": ["linzer", "galletas linzer"], "receta-puspok-kenyer-pan-del-obispo": ["pan del obispo", "bizcocho de frutas"]}
CK_BUY = f'<div class="btns"><a class="btn solid" href="{AMZ}B0HRBG9587">Tapa blanda</a><a class="btn" href="{AMZ}B0HQRNYZKK">Tapa dura</a><a class="btn" href="{AMZ}B0HRBC19RK">Kindle</a></div>'
for r in RECIPES:
    url = f"{r['slug']}.html"
    ing = "".join(f'<h3>{E(t)}</h3><ul>' + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>" for t, items in r["groups"])
    _n = [0]
    def _li(i):
        _n[0] += 1
        return f'<li id="paso-{_n[0]}">{E(i)}</li>'
    stp = "".join(f'<h3>{E(t)}</h3><ol>' + "".join(_li(i) for i in items) + "</ol>" for t, items in r["steps"])
    sec = "<ul class=\"sec\">" + "".join(f"<li>{E(s)}</li>" for s in r["secrets"]) + "</ul>"
    others = "".join(f'<a class="rlink" href="{o["slug"]}.html"><img src="img/{o["img"]}" alt="{E(o["h1"])}" width="794" height="1185" loading="lazy"><span>{E(o["h1"])}</span></a>' for o in RECIPES if o is not r)
    body = f'''<div class="folkband" aria-hidden="true"></div>
<section class="band"><div class="wrap rcp">
<figure class="rimg"><img src="img/{r['img']}" alt="{E(r['h1'])}, foto del libro Cocina Húngara de Familia" width="794" height="1185"></figure>
<div class="rtxt"><nav class="bc"><a href="cocina-hungara-de-familia.html">Cocina Húngara de Familia</a> · Recetas</nav>
<span class="hand kick" style="font-size:26px">receta de familia</span>
<h1>{E(r['h1'])}</h1>
<p class="rintro"><em>{r['intro']}</em></p>
<p class="rmeta">De <b>Cocina Húngara de Familia</b>, de Catalina Kohanszky, página {r['page']}. <a class="rbuy-top" href="{AMZ}B0HRBG9587">Ver el libro en Amazon →</a></p>
<div class="rcols"><div>{ing}</div><div>{stp}<h3>Secretos</h3>{sec}</div></div>
</div></div></section>
<section class="band" style="background:#f4e6cf"><div class="wrap rbuy">
<img src="img/ck-portada.jpg" alt="Portada de Cocina Húngara de Familia de Catalina Kohanszky" width="600" height="776" loading="lazy">
<div><span class="hand kick" style="font-size:26px">esta es una de más de cien</span><h2>El libro completo de la familia</h2>
<p>Esta receta sale de <b>Cocina Húngara de Familia</b>, un libro a color con más de cien recetas típicas húngaras en español: gulyás, pörkölt, paprikás csirke, lángos, pogácsa y la repostería de las abuelas. Lo escribió Catalina Kohanszky. El eBook está incluido en Kindle Unlimited, la suscripción de Amazon.</p>
{CK_BUY}<p style="margin-top:14px"><a href="cocina-hungara-de-familia.html">Ver el libro y hojear sus páginas</a> · <a href="cocina-hungara-de-familia.html#donde-comprar">Elegir la tienda de tu país</a></p></div>
</div></section>
<section class="band"><div class="wrap"><h2>Más recetas del libro</h2><div class="rlinks">{others}</div></div></section>
{faq_html(r['faq'])}'''
    rld = {"@type": "Recipe", "@id": BASE + "/" + url + "#receta", "name": r["h1"], "alternateName": r["hu"], "author": {"@id": BASE + "/#catalina"},
           "image": BASE + "/img/" + r["img"], "description": r["desc"], "recipeCuisine": "Húngara", "recipeCategory": r["cat"],
           "recipeIngredient": [i for _, items in r["groups"] for i in items],
           "recipeInstructions": [{"@type": "HowToStep", "name": f"Paso {k}", "text": s, "url": f"{BASE}/{url}#paso-{k}"} for k, s in enumerate([x for _, items in r["steps"] for x in items], 1)],
           "isPartOf": {"@id": BASE + "/cocina-hungara-de-familia.html#libro"}, "inLanguage": "es", "datePublished": "2026-12-01",
           "keywords": ", ".join(dict.fromkeys([r["hu"].lower(), r["name"].lower()] + RKW.get(r["slug"], []) + ["receta húngara", "cocina húngara"]))}
    if r["yld"]: rld["recipeYield"] = r["yld"]
    page(url, "ck", r["title"], r["desc"], body, [ORG, CATALINA, rld, crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Cocina Húngara de Familia", "/cocina-hungara-de-familia.html"), (r["h1"], "/" + url)]), faq_ld(r["faq"])],
         og="img/" + r["img"], ogtype="article")


# ---- Cocina: selector de cuatro recetas gratis ----
PEPINO = dict(key="pepino", img="ck-uborkasalata.jpg", w=900, h=583, tab="Ensalada de pepino", hu="Uborkasaláta", sub="Ensalada húngara de pepino, lista en diez minutos", page=None, link=None,
    ing=[("Ingredientes", ["2 a 3 pepinos frescos", "1 cucharadita de sal", "3 cucharadas de vinagre blanco", "½ cucharadita de azúcar", "Pimienta a gusto", "½ taza de crema de leche o yogur natural", "Paprika dulce para terminar"])],
    steps=["Pela los pepinos y córtalos en rodajas muy finas.", "Ponlas en un bol con la sal hasta que suelten agua. Escúrrelas.", "Mezcla el vinagre con el azúcar y la pimienta.", "Incorpora las rodajas y revuelve.", "Antes de servir, añade la crema o el yogur.", "Espolvorea paprika dulce y sirve frío."],
    note="Catalina corta el pepino hasta que una rodaja, a contraluz, queda casi transparente.")
KEKSZ = dict(key="keksz", img="ck-citrom-keksz.jpg", w=720, h=594, tab="Galletitas de limón", hu="Citrom keksz", sub="Las galletitas de limón de Catalina", page=124, link=None,
    ing=[("Ingredientes", ["500 g de harina con polvo de hornear", "250 g de margarina", "250 g de azúcar", "1 huevo entero y 1 yema", "Ralladura y jugo de ½ limón"])],
    steps=["Ralla el medio limón y después exprímelo. Guarda la ralladura y el jugo.", "Amasa todos los ingredientes hasta que la masa esté uniforme.", "Estírala con un rodillo y corta las galletitas con los moldes que quieras.", "Hornéalas hasta que estén apenas doradas.", "Cuando estén frías, puedes espolvorearlas con azúcar flor."],
    note="El limón entra dos veces: rallado y exprimido.")

def from_r(slug, key, tab, sub, note):
    r = next(x for x in RECIPES if x["slug"] == slug)
    return dict(key=key, img=r["img"], w=794, h=1185, tab=tab, hu=r["hu"], sub=sub, page=r["page"], link=slug + ".html",
                ing=r["groups"], steps=[i for _, items in r["steps"] for i in items], note=note)

CKT = [PEPINO,
       from_r("receta-langos-pan-frito-hungaro", "langos", "Lángos", "El pan frito húngaro, frotado con ajo", "Se disfrutan mejor recién hechos, aún tibios."),
       from_r("receta-paprikas-csirke-pollo-a-la-paprika", "paprikas", "Pollo a la paprika", "Paprikás csirke, el pollo a la paprika", None),
       KEKSZ]

def ck_card(t, i):
    ing = "".join(f"<strong>{E(h)}</strong><ul>" + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>" for h, items in t["ing"])
    st = "<strong>Preparación</strong><ol>" + "".join(f'<li id="{t["key"]}-paso-{k}">{E(x)}</li>' for k, x in enumerate(t["steps"], 1)) + "</ol>"
    note = f'<p class="note">{E(t["note"])}</p>' if t["note"] else ""
    more = f'<div class="btns"><a class="btn" href="{t["link"]}">Ver la receta completa →</a></div>' if t["link"] else ""
    pg = f'<p class="rpg">Cocina Húngara de Familia{", página " + str(t["page"]) if t["page"] else ""}</p>'
    return (f'<article class="card-recipe ckpanel" id="ck-{t["key"]}" role="tabpanel"{" hidden" if i else ""}>'
            f'<div class="ph"><img src="img/{t["img"]}" alt="{E(t["hu"])}: {E(t["sub"])}" width="{t["w"]}" height="{t["h"]}" loading="lazy"></div>'
            f'<div class="body"><h3 lang="hu">{E(t["hu"])}</h3><div class="hu">{E(t["sub"])}</div>{ing}{st}{note}{pg}{more}</div></article>')

ck_tabs = ('<section class="band" id="recetas-gratis" style="background:#f4e6cf"><div class="wrap">\n'
    '<span class="hand kick" style="font-size:28px">prueba en tu casa</span><h2>Cocina una receta ahora</h2>'
    '<p style="font-size:19px;max-width:60ch">Cuatro recetas rápidas aquí mismo, y ' + str(len(RECIPES)) + ' más con su página completa.</p>'
    '<div class="cksel" role="tablist" aria-label="Recetas gratis">' + "".join(
        f'<button type="button" role="tab" class="ckt" aria-selected="{"true" if i == 0 else "false"}" aria-controls="ck-{t["key"]}">'
        f'<img src="img/{t["img"]}" alt="" width="{t["w"]}" height="{t["h"]}" loading="lazy"><span>{E(t["tab"])}</span></button>'
        for i, t in enumerate(CKT)) + '</div>\n'
    + "\n".join(ck_card(t, i) for i, t in enumerate(CKT))
    + '\n@@CKRLINKS@@'
    + '\n</div></section>')

CKTJS = """<script>(function(){var bs=[].slice.call(document.querySelectorAll('.ckt'));bs.forEach(function(b){b.addEventListener('click',function(){bs.forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false');document.getElementById(x.getAttribute('aria-controls')).hidden=(x!==b)})})})})();</script>"""

ck_body = ck_body.replace("@@CKTABS@@", ck_tabs)
ck_body = ck_body.replace("@@CKRLINKS@@", '<h3 style="margin-top:40px">' + str(len(RECIPES)) + ' recetas con su página completa</h3><p style="font-size:17px">Cada una con su página, ingredientes y paso a paso, tal como las escribió Catalina.</p><div class="rlinks">' + "".join(
    f'<a class="rlink" href="{r["slug"]}.html"><img src="img/{r["img"]}" alt="{E(r["h1"])}, foto del libro" width="794" height="1185" loading="lazy"><span>{E(r["h1"])}</span></a>' for r in RECIPES) + '</div>')
ck_book["hasPart"] = [{"@id": f'{BASE}/{r["slug"]}.html#receta'} for r in RECIPES]
page("cocina-hungara-de-familia.html", "ck", "Cocina Húngara de Familia: libro de recetas húngaras",
     "Más de cien recetas húngaras caseras en español: gulyás (goulash), paprikás csirke, lángos, pogácsa y dobos torta. A color, en Amazon en papel y Kindle.",
     ck_body, [ORG, CATALINA, MATIAS, ck_book, recipe_ld, crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Cocina Húngara de Familia", "/cocina-hungara-de-familia.html")]), faq_ld(ck_faqs)],
     og="img/ck-portada.jpg", ogtype="book", script=ck_script + CKTJS)

# ======================================================================
# EMI Y ATÍN
# ======================================================================
# ---- Catálogo de Emi y Atín: un registro por cuento y por edición (Matías, 6-12) ----
# Solo llevan botón las ediciones verificadas (ASIN visto en KDP o en un correo de KDP).
# ebook=None: el eBook está publicado pero su ASIN todavía no está verificado.  pb=None: la tapa blanda no está a la venta.
CUENTOS = [
    dict(slug="el-unicornio-blanco", pv=True, t="El unicornio blanco", age="4 a 8 años", amin=4, amax=8, ebook="B0HTRWV9NT", pb="B0HV2BXQPY", nuevo=True,
         corto="Emi recuerda haber conocido a un unicornio, pero olvidó cómo. Con su cuaderno, Atín y una pista de Toto, vuelve al campo.",
         sinopsis="Emi recuerda haber conocido a un unicornio, pero ha olvidado cómo. Con su cuaderno, Atín y una pista de Toto, vuelve al campo. Allí alguien recuerda una lengua húmeda en el pelo y un animal que no hacía ni guau, ni muu, ni oinc.",
         quienes="Emi, Atín, Toto el perro y el unicornio blanco", donde="El campo, siguiendo las pistas del cuaderno de Emi"),
    dict(slug="la-escuela-de-los-animales-amigos", t="La escuela de los animales amigos", age="4 a 8 años", amin=4, amax=8, ebook="B0HTK9T337", pb="B0HV28QJ4S", nuevo=True, en=("B0HVWH6VC1", "B0HVZYKJK9"), en_t="The Animal Friends' School",
         desc="Una tormenta llena de barro la escuela de Trompita y cada amigo descubre qué puede aportar. Cuento en acuarela para leer en voz alta, de 4 a 8 años.",
         pregunta="¿qué sabes hacer tú que podría ayudar a tus amigos?", sigue="el-dia-que-conocimos-a-bunny",
         corto="Una tormenta deja la escuela de Trompita llena de barro y cada amigo descubre lo que puede aportar.",
         sinopsis="Trompita tiene una memoria estupenda para dar clases. Pero cuando una tormenta deja barro por todas partes, su escuela necesita algo que ningún maestro puede hacer solo. Pinky sale a buscar un camino, Toto tiene frío y Manesa descubre que desde lo alto puede ver más lejos. Una aventura para conversar con los niños sobre lo que cada uno puede aportar.",
         quienes="Trompita el elefante, Pinky el flamenco, Toto el perro y Manesa el chanchito", donde="La escuela de los animales, después de una tormenta"),
    dict(slug="el-dia-que-conocimos-a-bunny", t="El día que conocimos a Bunny", age="3 a 7 años", amin=3, amax=7, ebook="B0GYQ9ST4P", pb=None,
         corto="Un paseo por el cerro termina con papá sentado en el suelo y un tobillo que le duele. Entonces aparece un conejo que solo conversa con niños.",
         sinopsis="Un paseo por el cerro termina con papá sentado en el suelo y un tobillo que le duele. Entonces aparece un conejo que solo conversa con niños.",
         quienes="Emi, Atín, papá y Bunny, el conejo que solo conversa con niños", donde="Un paseo por el cerro"),
    dict(slug="emi-la-reina-de-los-mares", t="Emi, la reina de los mares", age="4 a 8 años", amin=4, amax=8, ebook="B0HJL3MC4V", pb="B0HTDWL8GQ",
         corto="Emi mete los pies en el agua y le aparece una cola de sirena. Sobre el lomo de la ballena Morfeo parte hacia un mar sin luz.",
         sinopsis="Emi mete los pies en el agua y le aparece una cola de sirena. Sobre el lomo de la ballena Morfeo, y con Tinta el pulpo, parte hacia un mar sin luz.",
         quienes="Emi, Morfeo la ballena y Tinta el pulpo", donde="El mar, rumbo a un mar sin luz"),
    dict(slug="emi-viaja-al-futuro", pv=True, t="Emi viaja al futuro", age="4 a 8 años", amin=4, amax=8, gancho="¿Puede Emi ser astronauta y veterinaria a la vez?", ebook="B0HJHYGR52", pb=None,
         corto="Emi quiere ser astronauta y también veterinaria. Una cápsula del tiempo la lleva a 2110, cuando los animales ya viven en la Luna.",
         sinopsis="Emi quería ser astronauta a los tres años. A los seis también quiere ser veterinaria. ¿Tendrá que elegir? Una cápsula del tiempo la lleva hasta 2110, cuando los animales ya viven en la Luna. Allí la esperan una patita lastimada, un pez de lo más extraño y un chichón que su hermano insiste en llamar «de meteorito».",
         quienes="Emi, su hermano Atín y los animales que viven en la Luna", donde="La Luna, en el año 2110"),
    dict(slug="emi-de-crucero", t="Emi de crucero", age="5 a 8 años", amin=5, amax=8, ebook="B0FV6TZ842", pb=None,
         corto="Emi solo puede llevar a un amigo en el crucero y elige a Toto. Los demás encuentran su propia manera de viajar.",
         sinopsis="Emi solo puede llevar a un amigo en el crucero, así que elige a Toto. Lo que ella ignora es que los demás han encontrado su propia manera de viajar. Cuando el barco se detiene en pleno mar, cada uno tendrá algo que aportar.",
         quienes="Emi, Toto el perro y la pandilla de amigos", donde="Un crucero que se detiene en pleno mar"),
    dict(slug="ecosh-viaja-a-saturno", t="Ecosh viaja a Saturno", age="4 a 8 años", amin=4, amax=8, ebook="B0FX521YWJ", pb="B0HTDVT2GN", en=("B0HTKKH167", "B0HVZX1292"), en_t="Ecosh Travels to Saturn",
         desc="Con cartones, tubos y una rueda de bicicleta, la pandilla arma una nave rumbo a los anillos de Saturno. Cuento en acuarela para leer en voz alta, 4 a 8.",
         pregunta="si armaras una nave con cosas de la casa, ¿qué usarías y a dónde irías?", sigue="emi-viaja-al-futuro",
         corto="Con cartones, tubos y una rueda de bicicleta, la pandilla arma una nave y despega rumbo a los anillos de Saturno.",
         sinopsis="Ecosh echa de menos a sus amigos los ratones. ¿Y si se hubieran ido de vacaciones tan lejos que hiciera falta una nave para visitarlos? Emi junta cartones, tubos y una rueda de bicicleta. Con Toto a bordo y la ayuda de toda la pandilla, despegan rumbo a Saturno, donde unas lucecitas corren y juegan entre los anillos.",
         quienes="Ecosh la serpiente, Emi, Toto y la pandilla", donde="Una nave de cartón, rumbo a los anillos de Saturno"),
    dict(slug="el-dia-que-atin-se-convirtio-en-ecosh", t="El día que Atín se convirtió en Ecosh", age="3 a 7 años", amin=3, amax=7, ebook="B0HSNJSL1K", pb=None,
         corto="Una tarde de playa, Atín huele unas plantas y de pronto tiene cola, escamas y una larga lengua rosada.",
         sinopsis="Una tarde de playa en Punta Cana, Atín huele unas plantas y de pronto tiene cola, escamas y una larga lengua rosada. Emi reconoce enseguida a su hermanito. Pero ¿cómo se llama a un hermano que también es serpiente? Entre caricias, fútbol y palabras que solo ellos entienden, los dos descubren una nueva manera de jugar juntos.",
         quienes="Atín, que se convierte en Ecosh la serpiente, y su hermana Emi", donde="Una playa de Punta Cana"),
]
# Índice real de la edición con los 22 cuentos (EPUB "Las Amistades de Emi y Atín", revisado el 6-12). No incluye a Carlos.
COMP_IDX = ["El día que conocimos a Bunny", "El unicornio blanco", "Cómo Manesa encontró su nombre", "El misterio de la Granja del Gran Amarillo",
            "La búsqueda del tesoro escondido", "El poder secreto de Emi", "Atín se convierte en auto", "Emi, la reina de los mares", "Morfeo, la ballena perdida",
            "Emi de crucero", "El día que Atín se convirtió en Ecosh", "La escuela de los animales amigos", "Emi y el dragón de Komodo", "La laguna de Pinky",
            "Tun, tun, tun: el misterio del ruido", "Aventura en las islas Galápagos", "El lobo confundido", "Emi viaja al futuro", "Ecosh viaja a Saturno",
            "Emi y Atín: viaje espacial a Júpiter", "Emi y Atín en las pirámides de Egipto", "Manesa en el desierto de Atacama"]
# Descripción propia, pregunta para conversar y siguiente cuento de las fichas que no los traen en CUENTOS (13-12). Salen de la sinopsis publicada.
_EXTRA = {'el-unicornio-blanco': ('Emi recuerda a un unicornio, pero olvidó cómo lo conoció. Con su cuaderno, Atín y Toto vuelve al campo. Cuento en acuarela para leer en voz alta, 4 a 8.', '¿te ha pasado recordar algo y no saber cómo ocurrió? ¿Cómo lo averiguarías?', 'la-escuela-de-los-animales-amigos'), 'el-dia-que-conocimos-a-bunny': ('Un paseo por el cerro, papá con el tobillo adolorido y un conejo que solo conversa con niños. Cuento en acuarela para leer en voz alta, de 3 a 7 años.', 'si un animal pudiera conversar solo contigo, ¿qué le preguntarías?', 'el-unicornio-blanco'), 'emi-la-reina-de-los-mares': ('A Emi le aparece una cola de sirena y parte con la ballena Morfeo hacia un mar sin luz. Cuento en acuarela para leer en voz alta, de 4 a 8 años.', 'si te saliera una cola de sirena, ¿a dónde nadarías primero?', 'emi-de-crucero'), 'emi-viaja-al-futuro': ('Emi quiere ser astronauta y veterinaria. Una cápsula del tiempo la lleva a 2110, con animales en la Luna. Cuento en acuarela para leer en voz alta, 4 a 8.', '¿qué quieres ser cuando grande? ¿Y si pudieras ser dos cosas a la vez?', 'ecosh-viaja-a-saturno'), 'emi-de-crucero': ('Emi solo puede llevar a un amigo al crucero y elige a Toto. Los demás buscan cómo viajar. Cuento en acuarela para leer en voz alta, de 5 a 8 años.', 'si solo pudieras llevar a un amigo de viaje, ¿a quién elegirías y por qué?', 'emi-la-reina-de-los-mares'), 'el-dia-que-atin-se-convirtio-en-ecosh': ('Una tarde de playa, Atín huele unas plantas y le salen cola y escamas. Cuento en acuarela sobre dos hermanos, para leer en voz alta, de 3 a 7 años.', 'si te convirtieras en un animal por un día, ¿cuál serías y a qué jugarías?', 'ecosh-viaja-a-saturno')}
for c in CUENTOS:
    if c["slug"] in _EXTRA: c["desc"], c["pregunta"], c["sigue"] = _EXTRA[c["slug"]]
COMP_ID = BASE + "/las-amistades-de-emi-y-atin.html#22-cuentos"
for c in CUENTOS:
    c["n"] = COMP_IDX.index(c["t"]) + 1
    for a, f in ((c["ebook"], "ebook"), (c["pb"], "tapa-blanda")):
        if a: ASINFMT[a] = (c["t"], f)
    if c.get("en"):
        ASINFMT[c["en"][0]] = (c["t"] + " (English edition)", "ebook")
        ASINFMT[c["en"][1]] = (c["t"] + " (English edition)", "tapa-blanda")

for _c in CUENTOS:  # la lista EN_CUENTOS de arriba tiene que calzar con CUENTOS
    if _c.get("en"): assert (_c["en_t"], _c["t"], _c["age"], _c["en"][0], _c["en"][1]) in EN_CUENTOS, _c["t"]
assert len(EN_CUENTOS) == sum(1 for _c in CUENTOS if _c.get("en"))

def cuento_en(c):
    if not c.get("en"): return ""
    k, p = c["en"]
    return (f'<div class="cfen" lang="en"><h3>English edition</h3><p>This story is also available in English on Amazon.com.</p>'
            f'<div class="btns"><a class="btn" href="{AMZ}{k}">Kindle eBook in English</a><a class="btn" href="{AMZ}{p}">Paperback in English</a></div></div>')

def cuento_btns(c, comp=True):
    b = []
    if c["ebook"]:
        b.append(f'<a href="{AMZ}{c["ebook"]}"><span>eBook Kindle</span><b>Ver precio</b><i>Amazon.com, en español · incluido en Kindle Unlimited (suscripción)</i></a>')
    else:
        b.append('<span class="off"><span>eBook Kindle</span><b>Ya publicado</b><i>Enlace directo en camino: búscalo en «Otros formatos» de la tapa blanda</i></span>')
    if c["pb"]:
        b.append(f'<a href="{AMZ}{c["pb"]}"><span>Tapa blanda</span><b>Ver precio</b><i>Amazon.com, en español · libro impreso a color</i></a>')
    else:
        b.append('<span class="off"><span>Tapa blanda</span><b>Pronto</b><i>Todavía no está a la venta</i></span>')
    if comp:
        b.append(f'<a href="{AMZ}B0HH9DDPD8"><span>El libro de los 22</span><b>Ver precio</b><i>eBook Kindle · Amazon.com · trae este cuento, es el N.º {c["n"]}</i></a>')
    return '<div class="fmtbig cfbtns">' + "".join(b) + '</div>'

def cuento_pills(c):
    e = (f'<a href="{AMZ}{c["ebook"]}"><b>eBook Kindle</b> Ver precio en Amazon</a>') if c["ebook"] else '<span><b>eBook Kindle</b> enlace pronto</span>'
    p = f'<a href="{AMZ}{c["pb"]}"><b>Tapa blanda</b> Ver precio en Amazon</a>' if c["pb"] else '<span><b>Tapa blanda</b> pronto</span>'
    return f'<div class="fmt">{e}{p}<a class="ficha" href="{c["slug"]}.html">Ver el cuento →</a></div>'

def cuento_book_ld(c):
    url = f'{BASE}/{c["slug"]}.html'
    ex = [edicion("EBook", c["ebook"])] if c["ebook"] else []
    if c["pb"]: ex.append(edicion("Paperback", c["pb"]))
    if c.get("en"): ex += [edicion("EBook", c["en"][0], "en", name=c["en_t"]), edicion("Paperback", c["en"][1], "en", name=c["en_t"])]
    return {"@type": "Book", "@id": url + "#libro", "name": c["t"], "url": url, "author": {"@id": BASE + "/#matias"}, "publisher": {"@id": BASE + "/#seam"},
            "inLanguage": "es", "image": f'{BASE}/img/{c["slug"]}.jpg', "description": c["sinopsis"], "genre": ["Cuento infantil", "Libro ilustrado"],
            "audience": {"@type": "PeopleAudience", "suggestedMinAge": c["amin"], "suggestedMaxAge": c["amax"]},
            "isPartOf": [{"@id": BASE + "/las-amistades-de-emi-y-atin.html#serie"}, {"@id": COMP_ID}], "workExample": ex}
ASINFMT["B0HTDWL8GQ"] = ("Emi, la reina de los mares", "tapa-blanda")

SOON = [["la-escuela-de-los-animales-amigos", "La escuela de los animales amigos", "4 a 8 años", "Trompita tiene una memoria estupenda para dar clases. Pero cuando una tormenta deja barro por todas partes, su escuela necesita algo que ningún maestro puede hacer solo. Pinky sale a buscar un camino, Toto tiene frío y Manesa descubre que desde lo alto puede ver más lejos. Una aventura para conversar con los niños sobre lo que cada uno puede aportar."], ["el-unicornio-blanco", "El unicornio blanco", "4 a 8 años", "Emi recuerda haber conocido a un unicornio, pero ha olvidado cómo. Con su cuaderno, Atín y una pista de Toto, vuelve al campo. Allí alguien recuerda una lengua húmeda en el pelo y un animal que no hacía ni guau, ni muu, ni oinc."], ["emi-y-atin-viaje-espacial-a-jupiter", "Emi y Atín: viaje espacial a Júpiter", "5 a 8 años", "Faltan diez segundos para cerrar las alianzas del colegio y Emi y Atín vuelven con una piedra extraordinaria. Para descubrir de dónde salió, hay que subir a un cohete con una serpiente astronauta y dos hermanos que se animaron a pedir un favor inmenso."], ["emi-y-el-dragon-de-komodo", "Emi y el dragón de Komodo", "4 a 8 años", "Una linterna, unas tizas y tres silbidos para volver a casa. Eso llevan Emi y Atín a una isla de Indonesia donde esperan conocer a un dragón de Komodo. Al caer la noche, algo enorme se acerca. Emi saca una tiza y decide empezar por una pregunta."], ["morfeo-la-ballena-perdida", "Morfeo, la ballena perdida", "4 a 8 años", "Desde el avión, Emi ve una isla que se mueve. Mira de nuevo y distingue unas letras. Allá abajo, Morfeo necesita ayuda. Atín llama a los únicos amigos capaces de mandar a un diminuto cangrejo en el viaje más disparatado de su vida."], ["como-manesa-encontro-su-nombre", "Cómo Manesa encontró su nombre", "3 a 7 años", "Toto ha encontrado un chanchito tan pequeño que puede llevarlo sobre el lomo. Tiene hambre, un juguete favorito y ganas de jugar, pero todavía le falta un nombre. Emi y Atín reúnen tres pistas. ¿Podrás juntarlas antes que ellos?"], ["emi-y-atin-en-las-piramides-de-egipto", "Emi y Atín en las pirámides de Egipto", "5 a 8 años", "Cuando llegan a las pirámides, Atín tiene miedo de entrar y Emi le toma la mano. Después es ella quien agradece la linterna de su hermano. Una momia que mueve un brazo y un eco entre pasillos pondrán a prueba la promesa de cuidarse."], ["atin-se-convierte-en-auto", "Atín se convierte en auto", "3 a 7 años", "Atín quiere sorprender a su mamá con su comida favorita. La cocina queda patas arriba y su teléfono de juguete no llama a nadie. Por suerte, se le ocurre decir unas palabras que sí funcionan. ¡Brum! El viaje a buscar la cena está a punto de empezar."], ["manesa-en-el-desierto-de-atacama", "Manesa en el desierto de Atacama", "5 a 8 años", "Manesa vende bayas durante un año para pagarse su primer vuelo. Cuando llega a San Pedro encuentra casas de adobe y cerros donde esperaba una plaza enorme y pizza. Todos le aseguran que llegó al lugar correcto. ¿Cómo puede ser?"], ["la-laguna-de-pinky", "La laguna de Pinky", "4 a 8 años", "Emi recorre la cancha de golf en busca de un destello rosa. Cuando por fin encuentra a Pinky, aparecen una jirafa de dos colores, burbujas gigantes y un contratiempo. Su amiga tendrá que decidir cuándo es hora de dejar el juego y pedir ayuda."], ["el-misterio-de-la-granja-del-gran-amarillo", "El misterio de la Granja del Gran Amarillo", "4 a 8 años", "En la granja se oye un «¡guau!» y Toto contesta. Hasta ahí, todo normal. Pero quien ladró primero fue Manesa, el chanchito. Emi y Atín siguen las pistas de los animales para descubrir qué le pasó a su amigo."], ["la-busqueda-del-tesoro-escondido", "La búsqueda del tesoro escondido", "4 a 8 años", "Emi les pide algo extraño a un conejo, un cangrejo y un perro. Cada uno debe abrir un camino distinto para una sorpresa que espera a Atín. Dos hermanos, tres túneles y un último paquete que da sentido a todo el plan."], ["tun-tun-tun-el-misterio-del-ruido", "Tun, tun, tun: el misterio del ruido", "3 a 7 años", "Fex escucha un «tun, tun, tun» que no la deja dormir. Al día siguiente reúne a sus amigos. ¿Piedras que caen, un avión o un animal desconocido? Cada pista los acerca a una respuesta mucho más graciosa de lo que imaginan."], ["aventura-en-las-islas-galapagos", "Aventura en las islas Galápagos", "5 a 8 años", "Una sandalia que no cabe, un neceser que huele a perro y una maleta con pinzas. Las vacaciones de Emi y Atín empiezan con tres polizones y se vuelven una investigación cuando Escamas, una pequeña lagartija, necesita encontrar a su familia."], ["el-lobo-confundido", "El lobo confundido", "3 a 6 años", "Durante un camping con su papá, Emi y Atín inventan un nombre para un lobo. Cuando lo llaman desde la montaña, una voz les contesta. Un cuento para aullar en familia, equivocarse de nombre y oír qué devuelve el eco."], ["el-poder-secreto-de-emi", "El poder secreto de Emi", "4 a 8 años", "Papá sale al parque con Emi y con Atín, que todavía viaja en coche. Cuando levanta la vista, su hija ha desaparecido y un conejo le habla por su nombre. Así empieza la tarde en que papá conocerá el secreto mejor guardado de Emi."]]
SOON = [x for x in SOON if x[0] not in {c["slug"] for c in CUENTOS}]
_bt = {c["t"]: c for c in CUENTOS}
comp_lista = "".join(f'<li>{("<a href=" + chr(34) + _bt[t]["slug"] + ".html" + chr(34) + ">" + E(t) + "</a>") if t in _bt else E(t)}</li>' for t in COMP_IDX)
# Rutas para elegir cuento (13-12). Solo cuentos con ficha; los temas salen del título y la sinopsis publicada. La edad es la de cada ficha.
RUTAS = [("Animales y amigos", ["la-escuela-de-los-animales-amigos", "el-dia-que-conocimos-a-bunny", "el-unicornio-blanco"]),
         ("Espacio y futuro", ["emi-viaja-al-futuro", "ecosh-viaja-a-saturno"]),
         ("La ruta de Ecosh", ["el-dia-que-atin-se-convirtio-en-ecosh", "ecosh-viaja-a-saturno"]),
         ("Mar y viajes", ["emi-la-reina-de-los-mares", "emi-de-crucero", "el-dia-que-atin-se-convirtio-en-ecosh"]),
         ("Desde los 3 años", [c["slug"] for c in CUENTOS if c["amin"] <= 3]),
         ("Cada uno aporta lo suyo", ["la-escuela-de-los-animales-amigos", "emi-de-crucero"])]
_bs = {c["slug"]: c for c in CUENTOS}
rutas_html = "".join(f'<div class="ruta"><h3>{E(n)}</h3><ul>' + "".join(f'<li><a href="{s}.html">{E(_bs[s]["t"])}</a> <span>{_bs[s]["age"]}</span></li>' for s in sl) + '</ul></div>' for n, sl in RUTAS)
emi_faqs = [
    ("¿Son cuentos de animales?", "Sí. En cada cuento Emi y Atín, dos hermanos, conocen a un animal nuevo: una ballena, un pulpo, un conejo, un chanchito, un flamenco, una jirafa y muchos más."),
    ("¿De dónde salieron estos cuentos?", "Matías los inventaba en la noche para hacer dormir a sus hijos, Emilia y Agustín. Los grababa y después los pasaba a papel."),
    ("¿Sirven como cuentos para dormir?", "Sí. Son cuentos cortos, pensados para leer en voz alta con los niños, y nacieron justamente como cuentos para dormir."),
    ("¿Dónde comprar los cuentos de Emi y Atín?", f"En Amazon. La edición con los 22 cuentos está en eBook y tapa dura. Además, {len(CUENTOS)} cuentos ya salen por separado: en Kindle y, los que ya tienen versión impresa, en tapa blanda. El hipopótamo Carlos no está en Amazon: es una edición exclusiva de Editorial Trayecto y se compra en su sitio y en librerías de Chile."),
    ("¿El libro de los 22 cuentos incluye a Carlos?", "No. Reúne los 22 cuentos de la serie que publica SEAM. El hipopótamo Carlos es un libro aparte, de Editorial Trayecto."),
    ("¿Cuál fue el primer cuento?", "El hipopótamo Carlos, publicado por Editorial Trayecto. Es el único que está en librerías de Chile: en el sitio de Editorial Trayecto (CLP 17.990), Trayecto Bookstore, LeoLibros y otras. Los demás cuentos se compran en Amazon."),
    ("¿Para qué edad son?", "Para niños de 3 a 8 años. Los más chicos los disfrutan leídos en voz alta y los más grandes pueden leerlos solos."),
    ("¿Hay que leerlos en orden?", "No. Cada cuento es independiente."),
    ("¿Qué cuento leer esta noche?", "Depende de lo que quiera el niño: " + "; ".join(n.lower() + ": " + ", ".join(_bs[x]["t"] for x in sl) for n, sl in RUTAS) + "."),
    ("¿Qué incluye el libro de los 22 cuentos?", "Los 22 cuentos de la serie en un solo libro: " + ", ".join(COMP_IDX) + f". Trae los {len(CUENTOS)} que también se venden sueltos, así que quien compra el libro no necesita comprarlos aparte."),
    ("¿Sirve para regalar?", "Sí. El libro de los 22 reúne toda la serie y está en eBook Kindle y en tapa dura. Para un regalo más chico, varios cuentos sueltos están en tapa blanda."),
    ("¿Quiénes son Emi y Atín?", "Emilia y Agustín, los hijos del autor, Matías Esteban Nemeth, y de Stefanie. Los cuentos están dedicados a ellos."),
    ("¿Cuánto cuestan?", "Depende del formato y del día. El precio vigente se ve en la página de cada libro en Amazon.com, donde también aparecen las promociones."),
    ("¿Están en Kindle Unlimited?", "Sí. Kindle Unlimited es una suscripción mensual de Amazon; los eBooks en español de la serie están incluidos en ella."),
    ("¿Cómo son las ilustraciones?", "Acuarelas a página completa, con el texto sobre la ilustración. Se ven mejor en tablet, en Kindle a color o en papel."),
]
comp_ld = {"@type": "Book", "@id": COMP_ID, "name": "Las Amistades de Emi y Atín: edición con los 22 cuentos de la serie", "author": {"@id": BASE + "/#matias"},
           "publisher": {"@id": BASE + "/#seam"}, "inLanguage": "es", "image": BASE + "/img/las-amistades-de-emi-y-atin.jpg", "isPartOf": {"@id": BASE + "/las-amistades-de-emi-y-atin.html#serie"},
           "description": "Los 22 cuentos de la serie en un solo libro. No incluye El hipopótamo Carlos, que es un libro de Editorial Trayecto.",
           "hasPart": [({"@id": f'{BASE}/{next(c["slug"] for c in CUENTOS if c["t"] == t)}.html#libro'} if any(c["t"] == t for c in CUENTOS) else {"@type": "CreativeWork", "name": t, "position": i})
                       for i, t in enumerate(COMP_IDX, 1)],
           "workExample": [edicion("EBook", "B0HH9DDPD8"), edicion("Hardcover", "B0HSXB8J1L")]}
emi_series = {"@type": "BookSeries", "@id": BASE + "/las-amistades-de-emi-y-atin.html#serie", "name": "Las Amistades de Emi y Atín", "author": {"@id": BASE + "/#matias"},
              "publisher": {"@id": BASE + "/#seam"}, "inLanguage": "es", "genre": ["Cuentos infantiles", "Libros ilustrados"],
              "audience": {"@type": "PeopleAudience", "suggestedMinAge": 3, "suggestedMaxAge": 8},
              "character": [{"@type": "Person", "name": "Emi"}, {"@type": "Person", "name": "Atín"}],
              "hasPart": [{"@id": BASE + "/cl/el-hipopotamo-carlos.html#libro"}] + [{"@type": "Book", "@id": f'{BASE}/{c["slug"]}.html#libro', "name": c["t"], "url": f'{BASE}/{c["slug"]}.html'} for c in CUENTOS] + [{"@id": COMP_ID}]}
shelf = "".join(f'''<article class="tale"><a href="{c["slug"]}.html"><img src="img/{c["slug"]}.jpg" alt="Portada de {E(c["t"])}" width="480" height="720" loading="lazy"></a>
<div><span class="age">{c["age"]}</span>{'<span class="age nuevo">Nuevo</span>' if c.get("nuevo") else ''}{'<span class="age eng">También en inglés</span>' if c.get("en") else ''}<h3><a href="{c["slug"]}.html">{E(c["t"])}</a></h3><p>{E(c["corto"])}</p>{promo_html(c["slug"])}{cuento_pills(c)}</div></article>''' for c in CUENTOS)
pronto_strip = "".join(f'<li><img src="img/{k}.jpg" alt="Portada de {E(t)}" title="{E(t)}" width="360" height="540" loading="lazy"><span>{E(t)}</span></li>' for k, t, ag, d in SOON)
emi_flip = flip([[1], [8, 9], [10, 11], [12, 13], [14, 15], [16, 17]], "emi", 613, 925, "Emi, la reina de los mares",
    f'<span class="hand" style="font-size:26px;color:var(--pink)">¿cómo sigue?</span><h3>Emi, Morfeo y Tinta todavía no llegan al mar sin luz.</h3><p>El cuento completo está en Kindle y en tapa blanda.</p><div class="btns"><a class="btn solid" href="{AMZ}B0HJL3MC4V">eBook Kindle</a><a class="btn" href="{AMZ}B0HTDWL8GQ">Tapa blanda</a></div>',
    "Hojeador de las primeras páginas de Emi, la reina de los mares")
emi_body = f'''<section class="band wc"><div class="wrap ihero">
<div><span class="eyebrow" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Cuentos ilustrados en acuarela · 3 a 8 años</span>
<h1>Las Amistades de Emi y Atín</h1>
<p class="lede">Cuentos que Matías inventaba en la noche para hacer dormir a sus hijos, Emilia y Agustín. En cada uno, Emi y Atín conocen a un animal nuevo y se van juntos a una aventura.</p>
<div class="btns"><a class="btn solid" href="{AMZ}B0HH9DDPD8">Los 22 cuentos en Kindle</a><a class="btn" href="#cuentos">Elegir un cuento</a><a class="btn" href="cl/el-hipopotamo-carlos.html">Comprar a Carlos en Chile</a></div></div>
<div class="art compil"><img class="bg" src="img/emi-ballena.jpg" alt="Acuarela de Emi con cola de sirena, recostada sobre una ballena en el mar, con un cangrejo en la cabeza" width="900" height="1350"><img class="book" src="img/las-amistades-de-emi-y-atin.jpg" alt="Portada de Las Amistades de Emi y Atín: Emi y Atín leen un libro en un prado junto a un conejo" width="480" height="720"><span class="sticker">22 cuentos</span></div>
</div></section>

<section class="band" id="destacado"><div class="wrap"><a class="cfnext destacado" href="emi-viaja-al-futuro.html"><img src="img/emi-viaja-al-futuro.jpg" alt="Portada de Emi viaja al futuro" width="480" height="720" loading="lazy">
<span><small>Cuento destacado · {_bs["emi-viaja-al-futuro"]["age"]}</small><b>Emi viaja al futuro</b><i>{E(_bs["emi-viaja-al-futuro"]["gancho"])} Una cápsula del tiempo la lleva a 2110, cuando los animales ya viven en la Luna.</i></span></a>
<div class="btns" style="margin-top:-24px"><a class="btn solid" href="{AMZ}B0HJHYGR52">Ver Kindle en Amazon</a><a class="btn" href="emi-viaja-al-futuro.html">Ver el cuento</a></div></div></section>

<section class="band" id="esta-noche"><div class="wrap">
<span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Elige un cuento</span>
<h2>¿Qué leemos esta noche?</h2><p class="lede">Elige por lo que tu hijo quiere hoy. Todos son cuentos cortos para leer en voz alta.</p>
<div class="rutas">{rutas_html}</div></div></section>

<section class="band" id="leer"><div class="wrap">
<span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Dónde comprarlos</span>
<h2>Emi y Atín, en Amazon. Carlos, en librerías de Chile</h2>
<div class="ways">
<article class="way kindle" id="22-cuentos"><span class="wtag">En Amazon.com</span><h3>Los cuentos de la serie</h3>
<p>Los 22 cuentos juntos en un libro, en Kindle o tapa dura. Por separado ya salieron {len(CUENTOS)}: todos en Kindle y {sum(1 for c in CUENTOS if c["pb"])} también en tapa blanda. Los demás van saliendo de a poco. El libro de los 22 no incluye a Carlos. <a href="#en-ingles">{sum(1 for c in CUENTOS if c.get("en"))} cuentos ya están también en inglés</a>.</p>
<div class="fmtbig">
<a href="{AMZ}B0HH9DDPD8"><span>Los 22 cuentos</span><b>Ver precio</b><i>eBook Kindle</i></a>
<a href="{AMZ}B0HSXB8J1L"><span>Los 22 en papel</span><b>Ver precio</b><i>Tapa dura</i></a>
<a href="#cuentos"><span>Cada cuento</span><b>Elegir cuento</b><i>eBook Kindle · {len(CUENTOS)} cuentos</i></a>
<a href="#cuentos"><span>Algunos en papel</span><b>Elegir cuento</b><i>Tapa blanda · {sum(1 for c in CUENTOS if c["pb"])} cuentos</i></a>
</div>
<p class="small" style="margin-top:12px">Los eBooks en español están incluidos en Kindle Unlimited, la suscripción de lectura de Amazon.</p>
{opinion("B0HH9DDPD8")}
<div class="regalo"><h4>El libro de los 22, para regalar</h4><p>Un solo libro con todos los cuentos de la serie: los {len(CUENTOS)} que se venden sueltos y {len(COMP_IDX) - len(CUENTOS)} que por ahora solo están aquí. Si ya compraste un cuento suelto, ese cuento viene también dentro del libro.</p>
<p><a href="{AMZ}B0HSXB8J1L">Ver el libro de los 22 en tapa dura en Amazon.com →</a></p>
<details><summary>Ver los 22 cuentos que incluye</summary><ol>{comp_lista}</ol></details></div></article>
<article class="way print" id="carlos"><span class="wtag">En librerías de Chile · no está en Amazon</span><h3>El hipopótamo Carlos</h3>
<p>El primer cuento de Emi y Atín es una edición y publicación exclusiva de Editorial Trayecto. Carlos es un hipopótamo grande que quiere toda la comida para él. Nació de una pelea de Emi y Atín por los dulces de una piñata y habla del egoísmo.</p>
<p class="small">Editorial Trayecto Comunicaciones · ISBN 9789564066844 · despacho en Chile</p>
<div class="btns"><a class="btn solid" href="cl/el-hipopotamo-carlos.html">Dónde comprarlo <small>desde CLP 17.990</small></a><a class="btn" href="cl/el-hipopotamo-carlos.html#volumen">Compra por volumen</a></div>
<p class="small" style="margin-top:12px"><a href="cl/cuento-sobre-compartir-para-ninos.html">Guía gratis para trabajar Carlos en el jardín o el colegio →</a></p></article>
</div></div></section>

<section class="band wc"><div class="wrap">
<span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">01 · De qué se trata</span>
<h2>Los amigos de Emi y Atín</h2>
<p class="lede">Emi es una hermana mayor curiosa y Atín, un hermano chico que siempre se suma a la aventura. Estos son los amigos que van conociendo.</p>
<div class="friends row"><article class="friend"><img src="img/bunny.jpg" alt="Bunny, conejo, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">conejo</span><h3>Bunny</h3><p>Solo conversa con niños.</p></div></article><article class="friend"><img src="img/pj-toto.jpg" alt="Toto, perro, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">perro</span><h3>Toto</h3><p>Viaja con Emi en el crucero.</p></div></article><article class="friend"><img src="img/pj-manesa.jpg" alt="Manesa, chanchito, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">chanchito</span><h3>Manesa</h3><p>Cabe en el lomo de Toto.</p></div></article><article class="friend"><img src="img/morfeo.jpg" alt="Morfeo, ballena, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">ballena</span><h3>Morfeo</h3><p>Lleva a Emi sobre su lomo.</p></div></article><article class="friend"><img src="img/pulpo.jpg" alt="Tinta, pulpo, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">pulpo</span><h3>Tinta</h3><p>Deja un rastro en el mar sin luz.</p></div></article><article class="friend"><img src="img/pj-ecosh.jpg" alt="Ecosh, serpiente, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">serpiente</span><h3>Ecosh</h3><p>Es Atín por una tarde.</p></div></article><article class="friend"><img src="img/pj-trompita.jpg" alt="Trompita, elefante, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">elefante</span><h3>Trompita</h3><p>Da clases en la escuela de los animales.</p></div></article><article class="friend"><img src="img/pj-pinky.jpg" alt="Pinky, flamenco, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">flamenco</span><h3>Pinky</h3><p>Un destello rosa en la laguna.</p></div></article><article class="friend"><img src="img/pj-fex.jpg" alt="Fex, jirafa, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">jirafa</span><h3>Fex</h3><p>Un «tun, tun, tun» no la deja dormir.</p></div></article><article class="friend"><img src="img/pj-escamas.jpg" alt="Escamas, lagartija, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">lagartija</span><h3>Escamas</h3><p>Busca a su familia en las Galápagos.</p></div></article><article class="friend"><img src="img/pj-unicornio.jpg" alt="El unicornio, unicornio blanco, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">unicornio blanco</span><h3>El unicornio</h3><p>Emi lo conoció, pero olvidó cómo.</p></div></article><article class="friend"><img src="img/pj-dragon.jpg" alt="El dragón, dragón de Komodo, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">dragón de Komodo</span><h3>El dragón</h3><p>Lo esperan en una isla de Indonesia.</p></div></article><article class="friend"><img src="img/pj-lobo.jpg" alt="El lobo, lobo, en una acuarela de los cuentos" width="480" height="480" loading="lazy"><div><span class="what">lobo</span><h3>El lobo</h3><p>Contesta desde la montaña.</p></div></article><article class="friend more"><div><span class="what">y muchos más</span><h3>La pandilla</h3><p>Pinzas el cangrejo, Arcoíris y Carlos, el hipopótamo. Son cerca de treinta personajes.</p></div></article></div></div></section>

<section class="band hojea"><div class="wrap">
<span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Hojea un cuento</span>
<h2>Emi, la reina de los mares</h2><p class="lede">Las primeras páginas, tal como salen en el libro. Pasa las hojas con las flechas o deslizando. <a href="emi-la-reina-de-los-mares.html">Ver el cuento</a>.</p>
{emi_flip}
</div></section>

<section class="band" id="cuentos"><div class="wrap">
<span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">02 · Adentro de la serie</span>
<h2>Cada cuento por separado</h2><p class="lede">Cada uno se lee solo, en el orden que quieran. Toca un cuento para ver su ficha, sus formatos y dónde comprarlo.</p>
<div class="shelf">{shelf}</div>
{en_block()}
<div class="prontos"><h3>Por ahora, solo en el libro de los 22</h3><p>Estos {len(SOON)} cuentos ya están en la <a href="{AMZ}B0HH9DDPD8">edición con los 22 cuentos</a>. Por separado van saliendo de a poco.</p><ul>{pronto_strip}</ul></div>
</div></section>

<section class="band wc"><div class="wrap real">
<img src="img/familia-leyendo.jpg" alt="Acuarela de Matías, Stefanie, Emilia y Agustín leyendo juntos un libro de animales" width="900" height="1125" loading="lazy" style="aspect-ratio:4/5;object-fit:cover">
<div><span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">03 · Detrás de los cuentos</span>
<h2>Para Emilia y Agustín</h2>
<p class="big">Emi y Atín son Emilia y Agustín, los hijos de Matías y Stefanie.</p>
<p>Los cuentos nacieron como historias para hacerlos dormir. Matías las inventaba en la noche, las grababa y después las pasaba a papel. Fue Stefanie la que lo empujó a mandar uno a una editorial: así salió El hipopótamo Carlos, con Editorial Trayecto.</p>
<p>Emilia es la E y Agustín la A de <a href="index.html">SEAM</a>.</p></div>
</div></section>
<section class="band"><div class="wrap">{compra([("22 cuentos, Kindle", "Español", "B0HH9DDPD8"), ("22 cuentos, tapa dura", "Español", "B0HSXB8J1L")], titulo="Dónde comprar el libro de los 22", nota='<p>Para un cuento suelto, entra a <a href="#cuentos">su ficha</a>: ahí está cada formato.' + cla(' ¿Buscas clásicos? Mira <a href="clasicos-ilustrados-para-ninos.html">10 cuentos clásicos ilustrados para niños</a>.') + '</p>')}</div></section>
{faq_html(emi_faqs)}'''

page("las-amistades-de-emi-y-atin.html", "emi", "Las Amistades de Emi y Atín: cuentos infantiles de animales",
     "Cuentos en acuarela para leer en voz alta a niños de 3 a 8 años. Elige por tema o edad: los 22 juntos en un libro o cada cuento suelto, en Amazon.",
     emi_body, [ORG, MATIAS, emi_series, comp_ld, {"@type": "ItemList", "@id": BASE + "/las-amistades-de-emi-y-atin.html#cuentos", "name": "Cuentos de Las Amistades de Emi y Atín con edición propia", "numberOfItems": len(CUENTOS), "itemListElement": [{"@type": "ListItem", "position": i, "url": f'{BASE}/{c["slug"]}.html', "name": c["t"]} for i, c in enumerate(CUENTOS, 1)]}, crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Libros infantiles", "/libros-infantiles.html"), ("Las Amistades de Emi y Atín", "/las-amistades-de-emi-y-atin.html")]), faq_ld(emi_faqs)],
     og="img/las-amistades-de-emi-y-atin.jpg", ogtype="book", script=PROMOJS)

# ---- Una ficha por cuento publicado ----
for c in CUENTOS:
    url = f'{c["slug"]}.html'
    formatos = "en Kindle" + (" y en tapa blanda" if c["pb"] else "")
    fq = [(f"¿De qué se trata {c['t']}?", c["sinopsis"]),
          (f"¿Para qué edad es {c['t']}?", f"Para niños de {c['age']}. Es un cuento corto para leer en voz alta en familia."),
          (f"¿Dónde se compra {c['t']}?", f"En Amazon.com, {formatos}." + ("" if c["ebook"] else " El eBook ya está publicado; mientras agregamos su enlace directo, aparece en «Otros formatos» de la página de la tapa blanda.")
           + ("" if c["pb"] else " La tapa blanda todavía no está a la venta.") + f" También está en la edición con los 22 cuentos, donde es el cuento N.º {c['n']}."),
          ("¿Está en Kindle Unlimited?", f"Sí. Kindle Unlimited es una suscripción mensual de Amazon y el eBook{' en español' if c.get('en') else ''} está incluido en ella."),
          *([(f"¿{c['t']} está en inglés?", "Sí. Tiene edición en inglés en Amazon.com, en Kindle y en tapa blanda.")] if c.get("en") else []),
          (f"¿Conviene comprar {c['t']} suelto o el libro de los 22?", f"Este cuento ya viene dentro del libro de los 22, donde es el N.º {c['n']}. Si solo quieren este cuento, sirve el suelto; si van a querer varios, el libro los trae todos y no hace falta comprar este aparte.")]
    otros = "".join(f'<a class="cfo" href="{o["slug"]}.html"><img src="img/{o["slug"]}.jpg" alt="Portada de {E(o["t"])}" width="480" height="720" loading="lazy"><span>{E(o["t"])}</span></a>' for o in CUENTOS if o is not c)
    hojea = (f'<section class="band hojea"><div class="wrap"><span class="eyebrow kick" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Hojea el cuento</span>'
             f'<h2>Las primeras páginas</h2><p class="lede">Tal como salen en el libro. Pasa las hojas con las flechas o deslizando.</p>{emi_flip}</div></section>') if c["slug"] == "emi-la-reina-de-los-mares" else ""
    preg = f'<p class="cfpreg"><b>Para conversar después:</b> {E(c["pregunta"])}</p>' if c.get("pregunta") else ""
    sg = next((o for o in CUENTOS if o["slug"] == c.get("sigue")), None)
    sigue = (f'<a class="cfnext" href="{sg["slug"]}.html"><img src="img/{sg["slug"]}.jpg" alt="Portada de {E(sg["t"])}" width="480" height="720" loading="lazy">'
             f'<span><small>Si les gustó, sigan con</small><b>{E(sg["t"])}</b><i>{E(sg["corto"])}</i></span></a>') if sg else ""
    gancho = (f'<div class="cfhook"><img src="img/{c["slug"]}.jpg" alt="" width="480" height="720"><div><p class="cfq">{E(c["gancho"])}</p>'
              f'<a class="btn solid" href="{AMZ}{c["ebook"]}">Ver Kindle en Amazon</a></div></div>') if c.get("gancho") and c["ebook"] else ""
    body = f'''<section class="band wc"><div class="wrap cf{' cfg' if gancho else ''}">
<figure class="cfcover"><img src="img/{c['slug']}.jpg" alt="Portada de {E(c['t'])}, cuento de Las Amistades de Emi y Atín" width="480" height="720"></figure>
<div class="cftxt"><nav class="bc"><a href="libros-infantiles.html">Libros infantiles</a> · <a href="las-amistades-de-emi-y-atin.html">Las Amistades de Emi y Atín</a> · Cuentos</nav>
<span class="eyebrow" style="color:var(--pink);font-family:Fredoka,sans-serif;letter-spacing:.12em">Cuento ilustrado en acuarela · {c['age']}</span>
<h1>{E(c['t'])}</h1>
{gancho}<p class="cfby">De <a href="matias-esteban-nemeth.html">Matías Esteban Nemeth</a> · serie <a href="las-amistades-de-emi-y-atin.html">Las Amistades de Emi y Atín</a></p>
<p class="lede">{E(c['sinopsis'])}</p>
{promo_html(c['slug'])}
<div class="cfbuy" id="comprar"><h2>Elige formato</h2>{cuento_btns(c)}
{selector([("Kindle", "Español", c["ebook"])] + ([("Tapa blanda", "Español", c["pb"])] if c["pb"] else []) + ([("Kindle", "Inglés", c["en"][0]), ("Tapa blanda", "Inglés", c["en"][1])] if c.get("en") else []), pregunta="¿Compras en Amazon de otro país?")}
<p class="small">Los botones de formato llevan a Amazon.com, edición en español. El precio del día y las promociones se ven en Amazon. Este cuento ya viene dentro del libro de los 22: si compras el libro, no necesitas comprarlo suelto. Kindle Unlimited es una suscripción de Amazon.</p>
{cuento_en(c)}{opinion(c['ebook']) if c['ebook'] else ''}</div>
</div></div></section>

<section class="band"><div class="wrap cfdet"><h2>En este cuento</h2>
<dl><div><dt>Quiénes aparecen</dt><dd>{E(c['quienes'])}</dd></div><div><dt>Dónde pasa</dt><dd>{E(c['donde'])}</dd></div>
<div><dt>Para qué edad</dt><dd>{c['age']}, para leer en voz alta</dd></div><div><dt>En el libro de los 22</dt><dd>Es el cuento N.º {c['n']} de la <a href="las-amistades-de-emi-y-atin.html#leer">edición con los 22 cuentos</a></dd></div></dl>
{preg}<p class="cforig">Como todos los cuentos de la serie, nació como un cuento para dormir: Matías lo inventó en la noche para sus hijos, Emilia y Agustín, los Emi y Atín de verdad.</p>
</div></section>
{hojea}
<section class="band wc"><div class="wrap">{sigue}<h2>Más cuentos de Emi y Atín</h2><div class="cfmore">{otros}</div>
<p style="margin-top:20px"><a href="las-amistades-de-emi-y-atin.html#cuentos">Ver toda la serie y los cuentos que vienen →</a></p></div></section>
{faq_html(fq)}'''
    title = f"{c['t']}: cuento infantil de Emi y Atín"
    if len(title) > 60: title = f"{c['t']}: cuento de Emi y Atín"
    desc = c.get("desc") or f"{c['corto']} Cuento ilustrado en acuarela para {c['age']}, de Matías Esteban Nemeth. En Amazon, {formatos}."
    page(url, "emi", title, desc, body,
         [ORG, MATIAS, cuento_book_ld(c), crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Libros infantiles", "/libros-infantiles.html"), ("Las Amistades de Emi y Atín", "/las-amistades-de-emi-y-atin.html"), (c["t"], "/" + url)]), faq_ld(fq)],
         og=f"img/{c['slug']}.jpg", ogtype="book", script=PROMOJS)


# ======================================================================
# EL HIPOPÓTAMO CARLOS (Trayecto)
# ======================================================================
STORES = [
    ("Editorial Trayecto", "sitio oficial de la editorial", "17.990", TRAYECTO),
    ("Trayecto Bookstore", "la librería de la editorial", "17.990", BOOKSTORE),
    ("Buscalibre Chile", "despacho a todo Chile", "17.990", "https://www.buscalibre.cl/libro-el-hipopotamo-carlos/9789564066844/p/68527873"),
    ("Antártica", "librerías y tienda online", "17.990", "https://www.antartica.cl/el-hipopotamo-carlos-9789564066844.html"),
    ("LeoLibros · Qué Leo Copiapó", "tienda online", "18.000", LEO),
    ("Librería Lolita", "librería independiente", "18.000", "https://www.librerialolita.com/el-hipopotamo-carlos-nemeth-matias"),
    ("Libra Independent Bookstore", "librería independiente", "18.200", "https://librabooks.cl/hipopotamo-carlos-el"),
]
# Fichas revisadas una por una el 22-12 (título, ISBN, precio y botón de compra). ok=False: se muestra como referencia sin enlace.
# STORES_STOCK: tiendas que ese día decían tener el libro disponible. Editorial Trayecto tenía botón de compra, sin indicar stock.
# STORES_OFERTA: el precio de lista es 17.990, pero ese día la tienda lo vendía rebajado; por eso no va precio en datos estructurados.
STORES_STOCK = {"Trayecto Bookstore", "Antártica", "LeoLibros · Qué Leo Copiapó", "Librería Lolita", "Libra Independent Bookstore"}
STORES_OFERTA = {"Buscalibre Chile"}
STORES_CHECK = {}
# Abiertas una por una el 24-12: título, ISBN, precio y botón de compra. Sin precio en la web, porque en las grandes tiendas cambia seguido.
# En Falabella y Líder vende De Cea Libros; en Mercado Libre, la tienda oficial de Antártica.
STORES_MAS = [
    ("Falabella", "https://www.falabella.com/falabella-cl/product/161401487/el-hipopotamo-carlos/161401488"),
    ("Líder", "https://www.lider.cl/ip/El-Hipopotamo-Carlos/00978956406684"),
    ("Mercado Libre", "https://www.mercadolibre.cl/el-hipopotamo-carlos--nemeth-matias/up/MLCU5137112470"),
    ("Feria Chilena del Libro", "https://feriachilenadellibro.cl/producto/9789564066844-el-hipopotamo-carlos/"),
    ("Librería Piedra Roja", "https://libreriadesenlace.cl/el-hipopotamo-carlos"),
    ("Librolia", "https://librolia.cl/el-hipopotamo-carlos"),
]
N_TIENDAS = len(STORES) + len(STORES_MAS)
STORES_OK = [(n, d, p, u, STORES_CHECK.get(n, True)) for n, d, p, u in STORES]
TRAYECTO_BLOG = "https://editorial-trayecto.cl/el-hipopotamo-carlos-el-cuento-de-matias-nemeth-que-ensena-sobre-las-consecuencias-del-egoismo/"
stores_html = "".join(f'<a class="store" href="{u}"><b>{n}</b><span>{d}</span><i>CLP {p}</i><em>Comprar →</em></a>' for n, d, p, u in STORES)
PRESS = [
    ("cp-1", "1 de diciembre de 2026", "El hipopótamo Carlos, el cuento chileno sobre el egoísmo, ya está en las principales librerías del país",
     ["El hipopótamo Carlos, primer libro de la serie Las Amistades de Emi y Atín, escrito por Matías Esteban Nemeth e ilustrado por Carolina Lucero, se vende en Antártica, Buscalibre, Trayecto Bookstore, Librería Lolita, Libra, LeoLibros y en el sitio de Editorial Trayecto, que lo publicó.",
      "Carlos es un hipopótamo grande y fuerte que vive en un pantano y decide quedarse con toda la comida. La historia muestra a los niños, sin sermones, que ser egoísta trae consecuencias. El cuento no tiene un final feliz, y es a propósito.",
      "El libro cuesta desde CLP 17.990 y tiene el ISBN 978-956-406-684-4."]),
    ("cp-2", "1 de diciembre de 2026", "De un cuento para dormir a las librerías: la historia detrás de El hipopótamo Carlos",
     ["Matías Esteban Nemeth inventaba cuentos para hacer dormir a sus hijos, Emilia y Agustín. Los improvisaba en la noche, los grababa y después los pasaba a papel. Su señora, Stefanie, lo empujó a mandar uno a una editorial.",
      "Ese cuento fue El hipopótamo Carlos, inspirado en una pelea de los niños por los dulces de una piñata. Lo publicó Editorial Trayecto y hoy los hijos del autor usan «hipopótamo Carlos» para decirle egoísta al hermano.",
      "Detrás de Carlos hay más de veinte cuentos escritos, con cerca de treinta personajes, que forman la serie Las Amistades de Emi y Atín."]),
    ("cp-3", "1 de diciembre de 2026", "El hipopótamo Carlos abre ventas por volumen para colegios, librerías y empresas",
     ["SEAM Horizon, la editorial familiar del autor, recibe pedidos por volumen de El hipopótamo Carlos para colegios, jardines infantiles, bibliotecas, librerías, regalos corporativos y fiestas de fin de año.",
      "También busca revendedores en todo Chile. Los interesados pueden escribir a matias@seamhorizon.com con la cantidad de ejemplares y la comuna de entrega.",
      "El libro sirve para trabajar en sala el compartir y las consecuencias del egoísmo con niños de primeros años."]),
]
press_html = "".join(f'<article class="press" id="{k}"><span class="pdate">Comunicado de prensa · {d}</span><h3>{E(t)}</h3>' + "".join(f"<p>{E(x)}</p>" for x in ps) + '<p class="pcontact">Contacto de prensa: <a href="mailto:matias@seamhorizon.com?subject=Prensa%20El%20hipop%C3%B3tamo%20Carlos">matias@seamhorizon.com</a></p></article>' for k, d, t, ps in PRESS)
cl_faqs = [
    ("¿Sirve para enseñar a compartir?", "Sí. Es un cuento sobre el egoísmo y sus consecuencias: Carlos se queda con toda la comida del pantano y descubre que compartir es mejor que quererlo todo. Sirve para conversar con niños en la casa, el jardín o el colegio."),
    ("¿Dónde comprar El hipopótamo Carlos?", f"En el sitio oficial de Editorial Trayecto, a CLP 17.990. También está en Trayecto Bookstore, Buscalibre Chile, Antártica, LeoLibros, Librería Lolita y Libra Independent Bookstore, con precios entre CLP {min(s[2] for s in STORES)} y CLP {max(s[2] for s in STORES)}. Además se vende en {", ".join(n for n, u in STORES_MAS[:-1])} y {STORES_MAS[-1][0]}, al precio que fija cada tienda."),
    ("¿Quién publica El hipopótamo Carlos?", "Es una edición y publicación exclusiva de Editorial Trayecto (Trayecto Comunicaciones), de Santiago de Chile, que también lo distribuye en librerías del país."),
    ("¿Está postulado a algún premio?", "Sí. En diciembre de 2026 fue postulado al Premio a la Edición 2026 de la Cámara Chilena del Libro, en la categoría Libros para niñas y niños. El premio se entrega hace 21 años para reconocer la labor editorial en Chile."),
    ("¿Cuándo se lanzó?", "Tuvo preventa en julio de 2026 y su lanzamiento fue el 9 de septiembre de 2026 en el espacio de Trayecto, en Santiago."),
    ("¿De qué trata?", "Carlos es un hipopótamo grande y fuerte que vive en un pantano y decide quedarse con toda la comida para él. Su plan le trae consecuencias. Es un cuento sobre el egoísmo para conversar con los niños."),
    ("¿Quién lo escribió y quién lo ilustró?", "Lo escribió Matías Esteban Nemeth y lo ilustró Carolina Lucero."),
    ("¿Para qué edad es?", "Para niños pequeños que leen acompañados y primeros lectores."),
    ("¿Qué relación tiene con Emi y Atín?", "Es el primer cuento de la serie Las Amistades de Emi y Atín."),
    ("¿Se puede comprar por volumen?", "Sí. Colegios, librerías, empresas y revendedores pueden escribir a matias@seamhorizon.com; el pedido se coordina con Editorial Trayecto."),
    ("¿Cuál es el ISBN?", "978-956-406-684-4."),
]
cl_book = {"@type": "Book", "@id": BASE + "/cl/el-hipopotamo-carlos.html#libro", "name": "El hipopótamo Carlos", "isbn": "9789564066844", "url": BASE + "/cl/el-hipopotamo-carlos.html",
           "author": {"@id": BASE + "/#matias"}, "illustrator": {"@type": "Person", "name": "Carolina Lucero"},
           "publisher": {"@type": "Organization", "name": "Trayecto Comunicaciones", "url": "https://www.trayecto.cl"},
           "inLanguage": "es", "genre": ["Cuento infantil", "Libro álbum", "Emociones y valores"],
           "about": ["El egoísmo", "Compartir", "Consecuencias"], "image": [BASE + "/img/carlos-portada.jpg", BASE + "/img/carlos-mockup.jpg"], "datePublished": "2026-09",
           "audience": {"@type": "PeopleAudience", "suggestedMinAge": 3},
           "isPartOf": {"@id": BASE + "/las-amistades-de-emi-y-atin.html#serie"},
           "description": "Carlos es un hipopótamo grande y fuerte que vive en un pantano y decide quedarse con toda la comida para él. Un cuento sobre el egoísmo y sus consecuencias.",
           "offers": [{"@type": "Offer", "url": u, "price": p.replace(".", ""), "priceCurrency": "CLP", "seller": {"@type": "Organization", "name": n},
                       **({"availability": "https://schema.org/InStock"} if n in STORES_STOCK else {})} for n, d, p, u in STORES if n not in STORES_OFERTA]}
cl_press_ld = [{"@type": "NewsArticle", "@id": BASE + f"/cl/el-hipopotamo-carlos.html#{k}", "headline": t, "datePublished": "2026-12-01", "articleSection": "Comunicado de prensa",
                "author": {"@id": BASE + "/#seam"}, "publisher": {"@id": BASE + "/#seam"}, "about": {"@id": BASE + "/cl/el-hipopotamo-carlos.html#libro"}, "inLanguage": "es",
                "image": BASE + "/img/carlos-portada.jpg"} for k, d, t, ps in PRESS]
CL_CRUMBS = [("Inicio", "/"), ("El hipopótamo Carlos", "/cl/el-hipopotamo-carlos.html")]
cl_flip = flip([[1], [6], [7], [8], [9], [10]], "carlos", 823, 697, "El hipopótamo Carlos, edición de Editorial Trayecto",
    f'<span class="eyebrow" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">¿Y ahora qué pasa?</span><h3>Llega la sequía y Carlos tiene toda la comida.</h3><p>El final está en el libro impreso, en {N_TIENDAS} tiendas y librerías de Chile.</p><div class="btns"><a class="btn solid" href="{TRAYECTO}">Editorial Trayecto <small>CLP 17.990</small></a><a class="btn" href="#librerias">Ver las otras librerías</a></div>',
    "Hojeador de las primeras páginas de El hipopótamo Carlos")
cl_body = f'''<section class="band chero"><div class="wrap chgrid">
<div><span class="excl">Edición y publicación exclusiva de Editorial Trayecto</span> <span class="excl prem">Postulado al Premio a la Edición 2026 · Cámara Chilena del Libro</span>
<h1>El hipopótamo Carlos</h1>
<p class="ttag">«Una aventura que enseña que compartir siempre es mejor que quererlo todo.»<span>Editorial Trayecto</span></p>
<p class="lede">Carlos es un hipopótamo grande y fuerte que decide quedarse con toda la comida para él. Un cuento sobre el egoísmo para leer con los niños y conversar después.</p>
<div class="buyin" id="librerias"><a class="btn solid big tbuy" href="{TRAYECTO}">Cómpralo en Editorial Trayecto <small>CLP 17.990</small></a>
<div class="alsoin"><p>También en estas librerías, con su ficha del libro:</p><ul class="stl">{"".join(f'<li><a href="{u}">{n.split(" · ")[0]}</a> <span>{"lista " if n in STORES_OFERTA else ""}CLP {p}</span></li>' if ok else f'<li>{n.split(" · ")[0]} <span>consulta en la librería</span></li>' for n, d, p, u, ok in STORES_OK[1:])}</ul>
<p class="masp">Y en estas tiendas, al precio que fija cada una:</p><ul class="stl">{"".join(f'<li><a href="{u}">{n}</a></li>' for n, u in STORES_MAS)}</ul></div>
<a class="vol" href="#volumen">¿Necesitas varios? Compra por volumen →</a></div>
<p class="meta">Texto de Matías Esteban Nemeth · Ilustraciones de Carolina Lucero · ISBN 978-956-406-684-4</p></div>
<div class="cbook"><img src="img/carlos-mockup.jpg" alt="Libro El hipopótamo Carlos de Matías Nemeth, ilustrado por Carolina Lucero, Editorial Trayecto" width="920" height="780"></div>
</div></section>


<section class="band hojea"><div class="wrap">
<span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Hojea el libro</span>
<h2>Así parte la historia de Carlos</h2><p class="lede">Las primeras páginas de la edición de Editorial Trayecto, con las ilustraciones de Carolina Lucero.</p>
{cl_flip}
</div></section>

<section class="band cwarm"><div class="wrap gband"><div><span class="eyebrow" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Para profes y educadoras</span><h2>Guía gratis para trabajar el cuento</h2><p>Preguntas para antes, durante y después de leer, y tres actividades sobre compartir.</p></div><a class="btn solid" href="cl/cuento-sobre-compartir-para-ninos.html">Ver la guía</a></div></section>

<section class="band cwarm" id="volumen"><div class="wrap vgrid">
<div><span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Por volumen</span>
<h2>Para colegios, librerías y empresas</h2>
<p class="lede">¿Necesitas varios ejemplares o quieres venderlo en tu tienda? Escríbenos y coordinamos tu pedido con Editorial Trayecto.</p>
<ul class="vlist"><li>Colegios, jardines y bibliotecas</li><li>Librerías y tiendas que quieran revenderlo</li><li>Regalos corporativos y de fin de año</li><li>Cumpleaños y eventos infantiles</li></ul></div>
{lead_form("form-volumen", "El hipopótamo Carlos", [fld("Motivo", "¿Qué necesitas?", "select", req=True, opts=[("volumen", "Compra por volumen"), ("revendedor", "Quiero ser revendedor")]), fld("Institución o tienda", "Colegio, empresa o tienda", req=True, auto="organization"), fld("Nombre", "Tu nombre", auto="name"), fld("email", "Correo", "email", req=True, auto="email"), fld("Cantidad de ejemplares", "Cantidad de ejemplares", "number", show="volumen"), fld("Comuna de entrega", "Comuna de entrega", show="volumen"), fld("Ciudad y sitio o redes", "Ciudad y sitio web o redes de la tienda", show="revendedor"), fld("Mensaje", "Algo más que debamos saber", "textarea", rows=3)], "Enviar solicitud", cls="vform")}
</div></section>

<section class="band"><div class="wrap real">
<img src="img/familia-leyendo.jpg" alt="Acuarela de Matías, Stefanie, Emilia y Agustín leyendo juntos un libro de animales" width="900" height="1125" loading="lazy" style="aspect-ratio:4/5;object-fit:cover">
<div><span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">De dónde salió</span>
<h2>Una pelea por los dulces de una piñata</h2>
<p class="big" style="color:#e2560b">Carlos nació de una pelea entre Emilia y Agustín, los hijos del autor.</p>
<p>Matías inventaba cuentos para hacerlos dormir. Eligió un hipopótamo porque es grande, manda y come de todo. El cuento no tiene final feliz, a propósito: actuar mal deja consecuencias.</p>
<p>Stefanie lo empujó a mandarlo a una editorial y Trayecto lo publicó. En la casa, «hipopótamo Carlos» ya es la forma de decirle egoísta al hermano.</p>
<p>Carlos es el primer cuento de la serie <a href="las-amistades-de-emi-y-atin.html">Las Amistades de Emi y Atín</a>.</p></div>
</div></section>

<section class="band"><div class="wrap">
<div class="premio">
<div class="prodcard"><span class="pstar">★</span><div><span class="eyebrow" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Diciembre 2026</span>
<h2>Postulado al Premio a la Edición 2026</h2>
<p>La Cámara Chilena del Libro entrega este premio hace 21 años para reconocer la labor editorial en Chile. El hipopótamo Carlos compite en la categoría <b>Libros para niñas y niños</b>.</p></div></div>
<a class="pcard p2" href="#librerias"><span class="pnum">{N_TIENDAS}</span><div><span class="eyebrow" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Hoy</span>
<h2>En {N_TIENDAS} tiendas y librerías de Chile</h2>
<p>Físicas y online, desde CLP 17.990. Ver dónde comprarlo →</p></div></a>
</div>
</div></section>

<section class="band cwarm" id="prensa"><div class="wrap">
<span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Prensa</span>
<h2>Notas y comunicados</h2>
<div class="pgrid">
<a class="pfeat" href="{TRAYECTO_BLOG}"><img src="img/carlos-nota-prensa.jpg" alt="Gráfica de prensa de Editorial Trayecto: El hipopótamo Carlos, el cuento de Matías Nemeth que enseña sobre las consecuencias del egoísmo" width="800" height="1000" loading="lazy"><span>Editorial Trayecto · octubre 2026</span><b>El cuento de Matías Nemeth que enseña sobre las consecuencias del egoísmo</b><em>Leer la nota en el blog de Trayecto →</em></a>
<div class="plist">{press_html}</div>
</div>
<p style="margin-top:30px">¿Eres periodista o creador de contenido? Te mandamos ejemplares, fotos y entrevistas: <a href="contacto.html#prensa">contacto de prensa</a>.</p>
</div></section>
{faq_html(cl_faqs)}'''
page("cl/el-hipopotamo-carlos.html", "carlos", "El hipopótamo Carlos, cuento infantil: dónde comprarlo",
     "Cuento infantil de Matías Esteban Nemeth con ilustraciones de Carolina Lucero. Cómpralo en Editorial Trayecto o en librerías de Chile.",
     cl_body, [ORG_NOLOGO, MATIAS, cl_book] + cl_press_ld + [crumbs(CL_CRUMBS), faq_ld(cl_faqs)],
     og="img/carlos-portada.jpg", ogtype="book", brand="carlos")

# ======================================================================
# CONTACTO
# ======================================================================
JOB_HASTA = "31 de marzo de 2027"   # igual a validThrough de las dos vacantes
def mt(subj): return "mailto:matias@seamhorizon.com?subject=" + subj.replace(" ", "%20")
CGROUPS = [
    ("Representaciones", [
        ("marcas", "Quiero que representen mi marca", "Representamos tu marca en Chile y te conseguimos clientes. Cero costo fijo, 100% variable contra éxito.", "cl/representaciones-comerciales.html#marca"),
        ("cables", "Cotizar materiales eléctricos", "Cables, materiales eléctricos, canalizaciones y mallas de tierra con Todo Cables.", "cl/todo-cables-materiales-electricos.html#cotizar"),
        ("edify", "Evaluación de energía solar", "Paneles solares, bombas de calor, cargadores y baterías con Edify, para casas y empresas.", "cl/edify-energia-solar.html#evaluacion")]),
    ("Editorial", [
        ("derechos", "Editoriales y agentes", "Derechos de traducción, ediciones impresas en otros países y coediciones de cualquiera de las tres colecciones.", None),
        ("productoras", "Productoras", "Adaptación a cine, series, animación, podcast o audiolibro. El Equilibrista y Emi y Atín tienen material visual listo para mostrar.", None),
        ("prensa", "Prensa y medios", "Entrevistas, reseñas y ejemplares para reseñar. Hablamos de la familia detrás de SEAM y de cada libro.", None),
        ("publicistas", "Publicistas y marcas", "Colaboraciones, campañas, contenidos con los personajes y regalos corporativos con nuestros libros.", None),
        ("librerias", "Librerías y distribuidores", "Venta de ejemplares en tiendas físicas y online, en Chile y en otros países.", None),
        ("colegios", "Colegios y bibliotecas", "Lecturas de Emi y Atín, cuentacuentos y visitas para hablar de cómo se hace un libro.", None),
        ("volumen", "Compra por volumen de El hipopótamo Carlos", "Para colegios, jardines, empresas y revendedores. Se coordina con Editorial Trayecto.", "cl/el-hipopotamo-carlos.html#volumen")]),
    ("Otras consultas", [
        ("clases", "Clases de cocina húngara", "Clases presenciales en Santiago y Concepción con las recetas de Cocina Húngara de Familia, para amigos, familias y empresas.", None),
        ("lectores", "Lectores", "Preguntas, comentarios o fotos leyendo nuestros libros. Nos encanta recibirlas.", None)]),
]
def _card(k, t, d, u):
    href = u or f"contacto.html?motivo={k}#formulario"
    go = "Ir al formulario →" if not u else "Ver y cotizar →"
    return f'<a class="acard" id="{k}" href="{href}"><h3>{t}</h3><p>{d}</p><span class="go">{go}</span></a>'
acards = "".join(f'<div class="cgroup"><h2 class="cgh">{g}</h2><div class="acards">' + "".join(_card(*c) for c in cs) + "</div></div>" for g, cs in CGROUPS)
motivos = [(g, [(k, t) for k, t, d, u in cs]) for g, cs in CGROUPS]
ct_faqs = [
    ("¿Cómo contacto a SEAM Horizon?", "Con el formulario de esta página o escribiendo a matias@seamhorizon.com. Responde Matías Esteban Nemeth directamente."),
    ("¿Qué derechos están disponibles?", "Traducción, edición impresa en otros países y adaptación audiovisual de El Equilibrista de Budapest, Cocina Húngara de Familia y Las Amistades de Emi y Atín. Los derechos de El hipopótamo Carlos son de la editorial Trayecto."),
    ("¿Hacen lecturas en colegios?", "Sí, de los cuentos de Emi y Atín. Escríbenos con el curso, la comuna y la fecha que buscan."),
    ("¿Están buscando gente?", "Sí, dos personas freelance: un experto en redes sociales y Amazon (KDP y Amazon Ads) y un experto en redes sociales para la difusión y las campañas de El hipopótamo Carlos. Los detalles están en Trabaja con nosotros."),
]
ct_body = f'''<section class="band ctop"><div class="wrap">
<span class="eyebrow" style="color:var(--rose)">Contacto</span>
<h1>Escríbenos</h1>
<p class="lede">Elige tu motivo y envíanos el formulario. Te respondemos desde matias@seamhorizon.com.</p>
<div class="btns"><a class="btn solid" href="#formulario">Ir al formulario</a><a class="btn" href="cl/representaciones-comerciales.html">Representaciones y cotizaciones</a></div>
</div></section>
<section class="band" style="padding-top:20px"><div class="wrap">{acards}</div></section>
<section class="band" id="formulario" style="background:#f6f3f9"><div class="wrap cform">
<div><h2>Cuéntanos aquí</h2><p class="lede" style="font-size:19px">El mensaje llega directo a nuestro correo. Si algo falla, tus datos quedan en pantalla para reintentar.</p>
<div class="rbox light"><b>Derechos disponibles</b><ul><li>Las Amistades de Emi y Atín · 22 cuentos ilustrados · español</li><li>El Equilibrista de Budapest · saga de 9 tomos · español e inglés</li><li>Cocina Húngara de Familia · recetario a color · español</li></ul></div></div>
{lead_form("cf", "Contacto SEAM Horizon", [fld("Nombre", "Tu nombre", req=True, auto="name"), fld("email", "Correo", "email", req=True, auto="email"), fld("Organización", "Organización", auto="organization"), fld("Motivo", "Escribes por", "select", req=True, opts=motivos), fld("Ciudad", "Ciudad de la clase", "select", opts=["Santiago", "Concepción"], show="clases").replace("<select ", '<select data-preset="ciudad" '), fld("Mensaje", "Mensaje", "textarea", req=True, rows=6)], "Enviar mensaje")}
</div></section>
<section class="band" style="background:#211e33;color:#f1eef6"><div class="wrap rights"><div><span class="eyebrow" style="color:#d9a3b3">Trabaja con nosotros</span><h2 style="color:#fff">Dos posiciones abiertas en redes sociales</h2><p class="lede" style="color:#d8d4e2">Freelance y remoto. Postulaciones hasta el {JOB_HASTA}.</p></div><div><div class="btns"><a class="btn solid" style="background:#fff;color:var(--ink);border-color:#fff" href="trabaja-con-nosotros.html">Ver las dos vacantes</a></div></div></div></section>
{faq_html(ct_faqs)}'''
ct_script = ""
page("contacto.html", "contacto", "Contacto SEAM Horizon: marcas, derechos, prensa y colegios",
     "Escríbele a SEAM Horizon: representación de marcas, cotizaciones, derechos de traducción y adaptación, prensa, librerías, colegios y lectores.",
     ct_body, [ORG, {"@type": "ContactPage", "url": BASE + "/contacto.html", "name": "Contacto SEAM Horizon", "about": {"@id": BASE + "/#seam"}}, crumbs([("SEAM Horizon", "/"), ("Contacto", "/contacto.html")]), faq_ld(ct_faqs)], script=ct_script)

# ======================================================================
# TRABAJA CON NOSOTROS
# ======================================================================
MAILJOB = "mailto:matias@seamhorizon.com?subject=Postulaci%C3%B3n%3A%20Experto%20en%20redes%20sociales%20y%20Amazon&body=Nombre%3A%0APortafolio%20o%20casos%3A%0ADisponibilidad%3A"
MAILJOB2 = "mailto:matias@seamhorizon.com?subject=Postulaci%C3%B3n%3A%20Difusi%C3%B3n%20y%20campa%C3%B1as%20El%20hipop%C3%B3tamo%20Carlos&body=Nombre%3A%0APortafolio%20o%20casos%3A%0ADisponibilidad%3A"
tj_faqs = [
    ("¿Qué posiciones están abiertas?", "Dos, ambas freelance y remotas: experto en redes sociales y Amazon (KDP y Amazon Ads) para Emi y Atín, El Equilibrista y Cocina Húngara, y experto en redes sociales para la difusión y las campañas de marketing de El hipopótamo Carlos."),
    ("¿Es un trabajo de jornada completa?", "No. Es freelance y remoto."),
    ("¿Cómo se paga?", "Igual en las dos posiciones: pago 100% variable por resultados, sin tope, hasta el 50% del ingreso neto que recibe la editorial por cada venta que generes (lo que deposita Amazon o la librería, no el precio del libro). No hay sueldo fijo."),
    ("¿Desde dónde se puede trabajar?", "Remoto. Preferimos a alguien en Chile por el huso horario y por El hipopótamo Carlos, que se vende en librerías chilenas."),
    ("¿Cómo postulo?", "Escribe a matias@seamhorizon.com con tu portafolio o casos con resultados, tu disponibilidad y tu tarifa."),
]
tj_body = f'''<section class="band ctop"><div class="wrap">
<span class="eyebrow" style="color:var(--rose)">Trabaja con nosotros</span>
<h1>Buscamos dos personas</h1>
<p class="jvig">Dos vacantes abiertas · postulaciones hasta el {JOB_HASTA}</p>
<p class="lede">Somos una editorial familiar con libros para niños y para adultos en Amazon y en librerías de Chile. Queremos que más familias los encuentren.</p>
</div></section>
<section class="band" style="padding-top:10px"><div class="wrap jobs2">
<article class="jobcard">
<div class="jhead"><span class="jopen">Posición abierta</span><h2>Experto en redes sociales y Amazon</h2>
<div class="jtags"><span>Freelance</span><span>Remoto</span><span>Pago variable por resultados</span><span>Chile</span></div></div>
<p class="jpay"><b>Cómo se paga.</b> Pago 100% variable por resultados, sin tope: hasta el 50% del ingreso neto que recibe la editorial por cada venta que generes (lo que deposita Amazon o la librería, no el precio del libro).</p>
<div class="jcols">
<div><h3>Qué vas a hacer</h3><ul><li>Manejar Instagram y TikTok de Emi y Atín, El Equilibrista y Cocina Húngara</li><li>Crear y optimizar campañas en Amazon Ads</li><li>Mejorar las fichas en Amazon KDP: títulos, descripciones, palabras clave y contenido A+</li><li>Reportar resultados cada semana</li></ul></div>
<div><h3>Qué buscamos</h3><ul><li>Experiencia demostrable en Amazon KDP o Amazon Ads</li><li>Experiencia en redes sociales de marcas, autores o productos infantiles</li><li>Que mida todo y lo cuente simple</li><li>Ganas de trabajar con una editorial chica y familiar</li></ul></div>
</div>
<div class="japply"><a class="btn solid big" href="{MAILJOB}">Postular a esta posición</a><p>Mándanos tu portafolio o casos con resultados y tu disponibilidad a <a href="{MAILJOB}">matias@seamhorizon.com</a>.</p></div>
</article>
<article class="jobcard" id="carlos">
<div class="jhead"><span class="jopen">Posición abierta</span><h2>Difusión y campañas de marketing para El hipopótamo Carlos</h2>
<div class="jtags"><span>Freelance</span><span>Remoto</span><span>Pago variable por resultados</span><span>Chile</span></div></div>
<p class="jpay"><b>Cómo se paga.</b> Pago 100% variable por resultados, sin tope: hasta el 50% del ingreso neto que recibe la editorial por cada venta que generes (lo que deposita la librería, no el precio del libro).</p>
<div class="jcols">
<div><h3>Qué vas a hacer</h3><ul><li>Diseñar y ejecutar campañas para que más familias conozcan a Carlos</li><li>Manejar el contenido de Carlos en Instagram y TikTok, en colaboración con Editorial Trayecto</li><li>Conseguir alianzas con colegios, jardines, cuentacuentos y cuentas de crianza</li><li>Llevar la gente a las 13 tiendas y librerías donde está el libro</li><li>Reportar resultados cada semana</li></ul></div>
<div><h3>Qué buscamos</h3><ul><li>Experto en redes sociales con campañas que hayan vendido</li><li>Experiencia con libros infantiles, crianza o educación</li><li>Que mida todo y lo cuente simple</li><li>Que viva en Chile</li></ul></div>
</div>
<div class="japply"><a class="btn solid big" href="{MAILJOB2}">Postular a esta posición</a><p>Mándanos tu portafolio o casos con resultados y tu disponibilidad a <a href="{MAILJOB2}">matias@seamhorizon.com</a>.</p></div>
</article>
</div></section>
{faq_html(tj_faqs)}'''
JOB = {"@type": "JobPosting", "@id": BASE + "/trabaja-con-nosotros.html#experto-redes-amazon", "title": "Experto en redes sociales y Amazon (freelance)",
       "description": "<p>SEAM Horizon, editorial familiar, busca un experto freelance en redes sociales y Amazon.</p><p>Pago 100% variable por resultados, sin tope: hasta el 50% del ingreso neto que recibe la editorial por cada venta que generes (lo que deposita Amazon o la librería, no el precio del libro).</p><p>Qué vas a hacer: manejar Instagram y TikTok de los libros, crear y optimizar campañas en Amazon Ads, mejorar las fichas en Amazon KDP (títulos, descripciones, palabras clave y A+), apoyar las ventas de El hipopótamo Carlos en librerías de Chile y reportar resultados cada semana.</p><p>Qué buscamos: experiencia demostrable en Amazon KDP o Amazon Ads y en redes sociales de marcas, autores o productos infantiles.</p><p>Modalidad: freelance, remoto, por proyecto o por horas.</p>",
       "datePosted": "2026-12-01", "validThrough": "2027-03-31", "employmentType": ["CONTRACTOR", "PART_TIME"],
       "hiringOrganization": {"@id": BASE + "/#seam"}, "jobLocationType": "TELECOMMUTE",
       "applicantLocationRequirements": {"@type": "Country", "name": "Chile"}, "directApply": False,
       "occupationalCategory": "Marketing digital", "skills": "Amazon KDP, Amazon Ads, Instagram, TikTok, marketing de libros"}
JOB2 = {"@type": "JobPosting", "@id": BASE + "/trabaja-con-nosotros.html#carlos", "title": "Experto en redes sociales: difusión y campañas de marketing para El hipopótamo Carlos (freelance)",
        "description": "<p>SEAM Horizon busca un experto freelance en redes sociales para la difusión y las campañas de marketing del cuento infantil El hipopótamo Carlos (Editorial Trayecto), que se vende en 13 tiendas y librerías de Chile.</p><p>Pago 100% variable por resultados, sin tope: hasta el 50% del ingreso neto que recibe la editorial por cada venta que generes (lo que deposita la librería, no el precio del libro).</p><p>Qué vas a hacer: campañas de difusión, contenido en Instagram y TikTok en colaboración con Editorial Trayecto, alianzas con colegios, jardines, cuentacuentos y cuentas de crianza, y reportes semanales.</p><p>Modalidad: freelance y remoto, en Chile.</p>",
        "datePosted": "2026-12-02", "validThrough": "2027-03-31", "employmentType": ["CONTRACTOR", "PART_TIME"],
        "hiringOrganization": {"@id": BASE + "/#seam"}, "jobLocationType": "TELECOMMUTE",
        "applicantLocationRequirements": {"@type": "Country", "name": "Chile"}, "directApply": False,
        "occupationalCategory": "Marketing digital", "skills": "Instagram, TikTok, campañas de marketing, libros infantiles"}
page("trabaja-con-nosotros.html", "trabajo", "Trabaja con nosotros: redes sociales y Amazon | SEAM Horizon",
     "Buscamos dos freelance en redes sociales: uno para Amazon (KDP y Amazon Ads) y otro para El hipopótamo Carlos. Remoto, pago variable por resultados.",
     tj_body, [ORG, JOB, JOB2, crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Trabaja con nosotros", "/trabaja-con-nosotros.html")]), faq_ld(tj_faqs)])

# ======================================================================
# GUÍA PARA PROFES: CUENTO SOBRE COMPARTIR
# ======================================================================
gu_faqs = [
    ("¿Qué cuento sirve para enseñar a compartir?", "El hipopótamo Carlos cuenta la historia de un hipopótamo que se queda con toda la comida del pantano y descubre lo que le pasa a los demás y a él mismo. Sirve para conversar sobre compartir, el egoísmo y las consecuencias de lo que hacemos."),
    ("¿Para qué edad es esta guía?", "Para niños de jardín infantil y primeros años de colegio, leyendo el cuento en voz alta con un adulto."),
    ("¿La guía es gratis?", "Sí. Las preguntas y actividades de esta página se pueden usar libremente en la sala o en la casa. El libro se compra en el sitio de Editorial Trayecto (CLP 17.990) y en librerías de Chile."),
    ("¿Se puede comprar el libro para todo un curso?", "Sí. Para colegios, jardines y bibliotecas hay compra por volumen coordinada con Editorial Trayecto. Escribe a matias@seamhorizon.com."),
]
gu_body = f'''<section class="band chero"><div class="wrap">
<span class="excl">Guía gratis para profes, educadoras y familias</span>
<h1 style="max-width:18ch">Un cuento sobre compartir para niños</h1>
<p class="lede" style="max-width:60ch">Preguntas y actividades para trabajar <b>El hipopótamo Carlos</b> en el jardín, el colegio o la casa. Un cuento sobre el egoísmo y sus consecuencias, en edición y publicación exclusiva de Editorial Trayecto.</p>
<div class="btns"><a class="btn solid" href="{TRAYECTO}">Cómpralo en Editorial Trayecto <small>CLP 17.990</small></a><a class="btn" href="cl/el-hipopotamo-carlos.html">Hojear las primeras páginas</a></div>
</div></section>

<section class="band"><div class="wrap gu">
<div><span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">De qué se trata</span>
<h2>Carlos lo quería todo para él</h2>
<p>Carlos es un hipopótamo grande y fuerte, el líder de su especie en un pantano africano. Tenía un gran defecto: no sabía compartir. Un día decidió que toda la comida del pantano sería solo para él y empezó a guardarla en una cueva secreta. Los demás animales empezaron a pasar hambre y algunos tuvieron que irse a otra sabana. El cuento muestra, sin sermones, qué pasa cuando alguien se queda con todo, y deja a los niños pensando en por qué compartir es mejor que quererlo todo.</p>
<p class="meta">Texto de Matías Esteban Nemeth · Ilustraciones de Carolina Lucero · Editorial Trayecto · ISBN 978-956-406-684-4</p></div>
<img src="img/prev/carlos-9.jpg" alt="Página de El hipopótamo Carlos: Carlos lleva la comida a su cueva secreta" width="823" height="697" loading="lazy">
</div></section>

<section class="band cwarm"><div class="wrap">
<span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Para conversar</span>
<h2>Preguntas antes, durante y después de leer</h2>
<div class="gcols">
<div class="gcard"><h3>Antes de leer</h3><ul><li>Mira la portada. ¿Quién crees que es Carlos? ¿Cómo se ve?</li><li>¿Qué animales aparecen? ¿Dónde crees que viven?</li><li>¿Alguna vez te costó compartir algo que te gustaba mucho?</li></ul></div>
<div class="gcard"><h3>Durante la lectura</h3><ul><li>¿Por qué crees que Carlos quería toda la comida para él?</li><li>¿Cómo se sienten los demás animales cuando no tienen qué comer?</li><li>Si fueras amigo de Carlos, ¿qué le dirías?</li></ul></div>
<div class="gcard"><h3>Después de leer</h3><ul><li>¿Qué aprendió Carlos al final del cuento?</li><li>¿Qué cosas podemos compartir en la sala o en la casa?</li><li>¿Cómo nos sentimos cuando alguien comparte con nosotros?</li></ul></div>
</div></div></section>

<section class="band"><div class="wrap">
<span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Para hacer</span>
<h2>Tres actividades con el cuento</h2>
<ol class="gacts">
<li><b>El pantano que comparte.</b> Cada niño dibuja un animal del pantano y una fruta para regalarle a otro. Después se arma un mural entre todos.</li>
<li><b>La fruta repartida.</b> Con frutas de papel, el grupo juega a repartir de forma que a todos les toque. ¿Qué pasa si uno se queda con todas?</li>
<li><b>Si yo fuera Carlos.</b> En ronda, cada niño cuenta qué haría distinto si fuera Carlos. Sirve para hablar de lo que sentimos y de cómo arreglar las cosas.</li>
</ol>
</div></section>

<section class="band cwarm"><div class="wrap vgrid">
<div><span class="eyebrow kick" style="color:#e2560b;font-family:Fredoka,sans-serif;letter-spacing:.12em">Para tu sala o biblioteca</span>
<h2>Libros para todo el curso</h2>
<p>Colegios, jardines y bibliotecas pueden pedir el libro por volumen. El pedido se coordina con Editorial Trayecto.</p></div>
<div class="vbox"><a class="btn solid" href="{mt("Compra por volumen: El hipopótamo Carlos para colegio")}">Pedir cotización por volumen</a><a class="btn" href="{TRAYECTO}">Un ejemplar en Editorial Trayecto</a></div>
</div></section>
{faq_html(gu_faqs)}'''
page("cl/cuento-sobre-compartir-para-ninos.html", "carlos", "Cuento sobre compartir para niños: guía gratis para profes",
     "Preguntas y actividades gratis para trabajar El hipopótamo Carlos, un cuento sobre el egoísmo, en el jardín, el colegio o la casa. Editorial Trayecto.",
     gu_body, [ORG_NOLOGO, MATIAS, {"@type": "LearningResource", "@id": BASE + "/cl/cuento-sobre-compartir-para-ninos.html#guia", "name": "Guía para trabajar el cuento El hipopótamo Carlos: compartir y egoísmo", "url": BASE + "/cl/cuento-sobre-compartir-para-ninos.html", "inLanguage": "es", "educationalLevel": "Educación parvularia y primer ciclo básico", "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"}, "learningResourceType": "Guía de lectura", "isAccessibleForFree": True, "teaches": ["Compartir", "Consecuencias del egoísmo"], "about": {"@id": BASE + "/cl/el-hipopotamo-carlos.html#libro"}, "author": {"@id": BASE + "/#seam"}},
               crumbs(CL_CRUMBS + [("Guía para profes", "/cl/cuento-sobre-compartir-para-ninos.html")]), faq_ld(gu_faqs)],
     og="img/carlos-mockup.jpg", brand="carlos")

# ======================================================================
# CLÁSICOS ILUSTRADOS (una colección, dos ediciones, dos formatos cada una)
# ======================================================================
# Orden y títulos: cotejados por Matías con los EPUB de ambas ediciones (22-12-2026). Cuatro son episodios seleccionados.
# (título ES, título EN, autor, año de la primera edición en libro, qué cuenta ES, EN, pregunta ES, EN,
#  episodio, extensión del original ES, EN, n.º en Project Gutenberg). Extensiones contadas en el índice de Gutenberg el 22-12-2026.
CLASICOS = [
    ("El maravilloso mago de Oz", "The Wonderful Wizard of Oz", "L. Frank Baum", 1900, "La historia en versión breve.", "The story in a short retelling.",
     "¿Qué le pedirías tú al mago?", "What would you ask the Wizard for?", False, "24 capítulos", "24 chapters", 55),
    ("Alicia en el país de las maravillas", "Alice's Adventures in Wonderland", "Lewis Carroll", 1865, "La historia en versión breve.", "The story in a short retelling.",
     "¿Seguirías al conejo blanco?", "Would you follow the White Rabbit?", False, "12 capítulos", "12 chapters", 11),
    ("La isla del tesoro", "Treasure Island", "Robert Louis Stevenson", 1883, "La aventura en versión breve.", "The adventure in a short retelling.",
     "¿Qué meterías en tu cofre?", "What would you keep in your chest?", False, "34 capítulos", "34 chapters", 120),
    ("El jardín secreto", "The Secret Garden", "Frances Hodgson Burnett", 1911, "La historia en versión breve.", "The story in a short retelling.",
     "¿Qué plantarías en un jardín que solo tú conoces?", "What would you plant in a garden only you knew about?", False, "27 capítulos", "27 chapters", 113),
    ("Ana de las Tejas Verdes: Una casa para Ana", "Anne of Green Gables: A Home for Anne", "L. M. Montgomery", 1908, "Un episodio seleccionado: la llegada de Ana.", "One selected episode: Anne's arrival.",
     "¿Qué te haría sentir en casa en un lugar nuevo?", "What would make a new place feel like home?", True, "38 capítulos", "38 chapters", 45),
    ("El libro de la selva: Mowgli y las voces de la selva", "The Jungle Book: Mowgli and the Voices of the Jungle", "Rudyard Kipling", 1894, "Un episodio seleccionado, con Mowgli.", "One selected episode, with Mowgli.",
     "¿Qué saludo le harías a cada animal?", "How would you greet each animal?", True, "7 relatos y sus canciones", "7 stories and their songs", 236),
    ("Mujercitas: Un desayuno de Navidad", "Little Women: A Christmas Breakfast", "Louisa May Alcott", 1868, "Un episodio seleccionado: la Navidad de las hermanas March.", "One selected episode: Christmas with the March sisters.",
     "¿Qué compartirías tú de tu desayuno?", "What would you share from your breakfast?", True, "47 capítulos, en dos partes", "47 chapters, in two parts", 37106),
    ("El viento en los sauces: El primer paseo de Topo", "The Wind in the Willows: Mole's First Ride", "Kenneth Grahame", 1908, "Un episodio seleccionado: Topo sale de paseo.", "One selected episode: Mole's first ride.",
     "¿A quién llevarías a pasear?", "Who would you take along for the ride?", True, "12 capítulos", "12 chapters", 289),
    ("Belleza Negra", "Black Beauty", "Anna Sewell", 1877, "La vida del caballo en versión breve.", "The horse's life in a short retelling.",
     "¿Cómo sabes si un animal está contento?", "How can you tell when an animal is happy?", False, "49 capítulos", "49 chapters", 271),
    ("El príncipe feliz", "The Happy Prince", "Oscar Wilde", 1888, "El cuento en versión breve.", "The tale in a short retelling.",
     "¿Qué ve el Príncipe que los demás no ven?", "What does the Prince see that nobody else does?", False, "Un cuento", "One short tale", 902),
]
CLA_ES, CLA_EN = "clasicos-ilustrados-para-ninos.html", "illustrated-classics-for-young-readers.html"
CLA_ED = {"es": ("B0HX4W1P8J", "B0HX9318N6", "9798155442752"), "en": ("B0HTMHBY6T", "B0HX8MP78K", "9798155442820")}  # Kindle, tapa dura, ISBN de la tapa dura
CLA_TB = "B0HXBWGK5H"  # tapa blanda en español. Su ISBN y sus páginas no están confirmados: no escribirlos. La inglesa sigue en borrador: no anunciarla.
CLA_T = {"es": ("10 cuentos clásicos ilustrados para niños", "Adaptaciones en acuarela para leer en voz alta"), "en": ("10 Illustrated Classics for Young Readers", "Watercolor retellings to read aloud")}
def cla_ld(lang):
    es = lang == "es"
    yo, (k, d_, isbn), (t, sub) = CLA_ES if es else CLA_EN, CLA_ED[lang], CLA_T[lang]
    d = {"@type": "Book", "@id": f"{BASE}/{yo}#libro", "url": f"{BASE}/{yo}", "name": t, "alternateName": f"{t}: {sub}",
         "publisher": {"@id": BASE + "/#seam"}, "inLanguage": lang, "genre": ["Cuentos clásicos", "Libro ilustrado"] if es else ["Classic stories", "Illustrated book"],
         "audience": {"@type": "PeopleAudience", "suggestedMinAge": 5, "suggestedMaxAge": 8},
         "description": "Diez clásicos de la literatura adaptados y abreviados para leer en voz alta. Cuatro son episodios seleccionados." if es else "Ten literary classics adapted and abridged for reading aloud. Four are selected episodes.",
         "isBasedOn": [{"@type": "Book", "name": c[1].split(":")[0], "author": {"@type": "Person", "name": c[2]}, "datePublished": str(c[3])} for c in CLASICOS],
         "workExample": [edicion("EBook", k, lang), edicion("Hardcover", d_, lang, isbn=isbn, numberOfPages=286)] + ([edicion("Paperback", CLA_TB)] if es else []),
         "sameAs": [AMZ + k, AMZ + d_] + ([AMZ + CLA_TB] if es else [])}
    if cla_portada(lang): d["image"] = f"{BASE}/img/{cla_portada(lang)}"
    return d
def cla_lista(lang):
    es = lang == "es"
    return {"@type": "ItemList", "@id": f"{BASE}/{CLA_ES if es else CLA_EN}#{'indice' if es else 'contents'}", "name": "Los 10 clásicos del libro" if es else "The 10 classics in the book", "numberOfItems": 10,
            "itemListElement": [{"@type": "ListItem", "position": n, "name": c[0 if es else 1]} for n, c in enumerate(CLASICOS, 1)]}
def cla_indice(lang):
    es = lang == "es"
    return '<ol class="clx">' + "".join(
        f'<li><b>{E(c[0 if es else 1])}</b><span>{"Obra original de" if es else "Original work by"} {E(c[2])}, {c[3]}</span><p>{E(c[4 if es else 5])}</p><i>{E(c[6 if es else 7])}</i></li>'
        for c in CLASICOS) + "</ol>"
def cla_hero(lang):
    p, es = cla_portada(lang), lang == "es"
    if p: return f'<figure class="cfcover"><img src="img/{p}" alt="{"Portada de" if es else "Cover of"} {CLA_T[lang][0]}" width="{CLA_WH[0]}" height="{CLA_WH[1]}" data-ancho="(max-width:900px) 240px, 340px"></figure>'
    return ""
def cla_y(xs, y): return ", ".join(xs[:-1]) + f" {y} " + xs[-1]

cla_faqs = [
    ("¿Son las novelas completas?", "No. Son cuentos clásicos adaptados y abreviados para leer en voz alta. Seis cuentan la historia en versión breve y cuatro son episodios seleccionados: Ana de las Tejas Verdes, El libro de la selva, Mujercitas y El viento en los sauces."),
    ("¿Para qué edad es?", "La edad orientativa es de 5 a 8 años, con un adulto que lee en voz alta. También sirve a quienes empiezan a leer solos."),
    ("¿Qué diez clásicos trae?", "Trae " + cla_y([c[0].split(":")[0] for c in CLASICOS], "y") + "."),
    ("¿En qué formatos está?", "En español, en Kindle, tapa blanda y tapa dura. En inglés, en Kindle y tapa dura. La tapa dura tiene 286 páginas, mide 7 × 10 pulgadas (17,8 × 25,4 cm) y va impresa en color premium."),
    ("¿El libro es bilingüe?", "No. Son dos ediciones separadas, una en español y otra en inglés, con los mismos diez clásicos."),
    ("¿Se venden los cuentos por separado?", "No. Los diez vienen juntos en un solo libro."),
    ("¿Por cuál cuento conviene empezar?", "Por uno que hable de algo que ya le gusta. Si prefiere animales, están Mowgli, Belleza Negra y Topo. Si le gustan los mundos raros, Oz y Alicia. Si quiere aventura, La isla del tesoro. No hay que seguir el orden del libro."),
    ("¿Lo encuentro en Amazon de mi país?", "El Kindle tiene ficha en Amazon de Estados Unidos, México, España, Reino Unido, Canadá, Australia, Japón y Brasil. La tapa blanda en español tiene ficha en Estados Unidos, España y Reino Unido, y la tapa dura en español, en Estados Unidos y España. El precio y si puedes comprarlo desde tu cuenta los muestra cada tienda."),
]
cla_body = f'''<section class="band wc"><div class="wrap{' cf' if cla_portada("es") else ''} clah">
{cla_hero("es")}
<div class="cftxt"><nav class="bc" aria-label="Ruta"><a href="editorial.html">Editorial</a> · <a href="libros-infantiles.html">Libros infantiles</a> · Clásicos</nav>
<h1>{CLA_T["es"][0]}</h1><p class="sub1">{CLA_T["es"][1]}</p>
<p class="lede">Diez clásicos en un solo libro, contados en versión breve para niños de 5 a 8 años. Tú lees en voz alta, ellos miran las ilustraciones y cada noche eligen un cuento distinto.</p>
<div class="btns"><a class="btn solid" href="{AMZ}B0HX9318N6">Tapa dura en Amazon.com</a><a class="btn solid" href="{AMZ}{CLA_TB}">Tapa blanda en Amazon.com</a><a class="btn solid" href="{AMZ}B0HX4W1P8J">Kindle en Amazon.com</a></div>
<p class="cfby"><a href="#indice">Ver los 10 clásicos</a> · <a href="#donde-comprar">Elegir país</a> · <a href="{CLA_EN}" lang="en" hreflang="en">English edition</a></p>
<p class="cla-aviso"><b>Qué son:</b> adaptaciones abreviadas, no las novelas completas. Cuatro cuentan un episodio seleccionado de la obra.</p>
</div></div></section>

<section class="band" id="indice"><div class="wrap"><h2>Los 10 clásicos del libro</h2>
<p class="lede">Quién escribió cada obra, qué cuenta esta versión y una pregunta para conversar después.</p>
{cla_indice("es")}</div></section>

<section class="band wc"><div class="wrap cla2">
<div><h2>Para qué familias sirve</h2><ul class="lim"><li>Leen un cuento antes de dormir y quieren historias cortas, cada una con su final.</li><li>Quieren presentar a Alicia, Mowgli o Dorothy antes de llegar a la novela.</li><li>Hablan español e inglés en casa: los mismos diez clásicos están en las dos ediciones.</li></ul><p><a href="{CLG_ES}">¿Adaptación o novela completa? Clásicos por edad →</a></p></div>
<div><h2>Cómo leerlo en voz alta</h2><ul class="lim"><li>Partan por cualquiera. Cada cuento se entiende solo.</li><li>Antes de empezar, miren juntos la primera ilustración y adivinen dónde ocurre.</li><li>Al terminar, usen la pregunta del índice.</li></ul><p><a href="leer-cuentos-en-voz-alta.html">Guía para leer en voz alta en familia →</a></p></div>
</div></section>

<section class="band" id="formatos"><div class="wrap"><h2>¿Tapa dura, tapa blanda o Kindle?</h2><div class="fmts tres">
<div><h3>Tapa dura</h3><p>286 páginas a color premium, 7 × 10 pulgadas (17,8 × 25,4 cm). Para tenerlo en el velador, mirar las ilustraciones en grande o regalarlo. ISBN 9798155442752.</p><a class="btn" href="{AMZ}B0HX9318N6">Tapa dura en español</a></div>
<div><h3>Tapa blanda</h3><p>Los mismos diez cuentos en papel, con cubierta flexible. Está disponible en la edición en español.</p><a class="btn" href="{AMZ}{CLA_TB}">Tapa blanda en español</a></div>
<div><h3>Kindle</h3><p>Se lee en la app Kindle del teléfono o la tablet, a color. En un lector Kindle de tinta en blanco y negro, las ilustraciones se ven en grises.</p><a class="btn" href="{AMZ}B0HX4W1P8J">Kindle en español</a></div>
</div></div></section>

<section class="band wc"><div class="wrap">{compra([("Tapa dura", "Español", "B0HX9318N6"), ("Tapa blanda", "Español", CLA_TB), ("Kindle", "Español", "B0HX4W1P8J"), ("Tapa dura", "Inglés", "B0HX8MP78K"), ("Kindle", "Inglés", "B0HTMHBY6T")], nota="<p>En español hay Kindle, tapa blanda y tapa dura. En inglés, Kindle y tapa dura. El idioma del libro no depende del país donde compras: revísalo antes de pagar.</p>")}
<p class="small" style="margin-top:22px">Obras originales de los autores nombrados en el índice. Edición de SEAM Horizon.</p></div></section>

<section class="band"><div class="wrap"><h2>Otros libros para leer con niños</h2><div class="bks">
{bk("las-amistades-de-emi-y-atin.html", "las-amistades-de-emi-y-atin.jpg", 480, 720, "Portada de Las Amistades de Emi y Atín", "Las Amistades de Emi y Atín", "22 cuentos originales de animales y aventuras", "3 a 8 años")}
{bk("la-escuela-de-los-animales-amigos.html", "la-escuela-de-los-animales-amigos.jpg", 480, 720, "Portada de La escuela de los animales amigos", "La escuela de los animales amigos", "Un cuento suelto, también en inglés", "4 a 8 años")}
{bk("cl/el-hipopotamo-carlos.html", "carlos-portada.jpg", 841, 700, "Portada de El hipopótamo Carlos", "El hipopótamo Carlos", "Un cuento sobre el egoísmo, de Editorial Trayecto", "En librerías de Chile")}
</div><p style="margin-top:22px">Los cuentos de Emi y Atín y el texto de Carlos son de <a href="matias-esteban-nemeth.html">Matías Esteban Nemeth</a>. Compara edades y formatos en <a href="libros-infantiles.html">libros infantiles</a> o mira <a href="editorial.html">todas las colecciones de la editorial</a>.</p></div></section>
{faq_html(cla_faqs)}'''
if CLASICOS_ON: page(CLA_ES, "cla", "10 cuentos clásicos ilustrados para niños de 5 a 8 años",
     "Oz, Alicia, Mowgli, Mujercitas y seis clásicos más, adaptados para leer en voz alta. Índice completo, edad, y dónde comprarlo en Kindle o en papel.",
     cla_body, [ORG, cla_ld("es"), cla_lista("es"), crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Libros infantiles", "/libros-infantiles.html"), (CLA_T["es"][0], "/" + CLA_ES)]), faq_ld(cla_faqs)],
     alternates={"es": CLA_ES, "en": CLA_EN}, og="img/" + (cla_portada("es") or "og-seam-horizon.jpg"), ogtype="book")

claen_faqs = [
    ("Are these the complete novels?", "No. They are classics adapted and abridged for reading aloud. Six tell the story in short form and four are selected episodes: Anne of Green Gables, The Jungle Book, Little Women and The Wind in the Willows."),
    ("What age is it for?", "We suggest ages 5 to 8, with an adult reading aloud. It also works for children starting to read on their own."),
    ("Which ten classics are included?", cla_y([c[1].split(":")[0] for c in CLASICOS], "and") + "."),
    ("What formats are available?", "In English, Kindle and hardcover. The Spanish edition also comes in paperback. The hardcover has 286 pages, measures 7 × 10 inches and is printed in premium color."),
    ("Is the book bilingual?", "No. There are two separate editions, one in English and one in Spanish, with the same ten classics."),
    ("Are the stories sold separately?", "No. All ten come together in one book."),
    ("Which story should we start with?", "One about something your child already likes. For animals, try Mowgli, Black Beauty or Mole. For strange worlds, Oz or Alice. For adventure, Treasure Island. You do not have to follow the order of the book."),
    ("Is it on Amazon in my country?", "The Kindle edition has a product page on Amazon in the United States, Mexico, Spain, the United Kingdom, Canada, Australia, Japan and Brazil. The English hardcover has one in the United States and the United Kingdom. Each store shows the price and whether you can buy it from your account."),
]
claen_body = f'''<section class="band wc"><div class="wrap{' cf' if cla_portada("en") else ''} clah">
{cla_hero("en")}
<div class="cftxt"><nav class="bc" aria-label="Breadcrumb"><a href="index.html">SEAM Horizon</a> · Children's books in English</nav>
<h1>{CLA_T["en"][0]}</h1><p class="sub1">{CLA_T["en"][1]}</p>
<p class="lede">Ten classics in one book, retold in short form for children ages 5 to 8. You read aloud, they follow the pictures, and each night they pick a different story.</p>
<div class="btns"><a class="btn solid" href="{AMZ}B0HX8MP78K">Hardcover on Amazon.com</a><a class="btn solid" href="{AMZ}B0HTMHBY6T">Kindle on Amazon.com</a></div>
<p class="cfby"><a href="#contents">See all 10 classics</a> · <a href="#donde-comprar">Choose your country</a> · <a href="{CLA_ES}" lang="es" hreflang="es">Edición en español</a>, also in <a href="{AMZ}{CLA_TB}">paperback</a></p>
<p class="cla-aviso"><b>What they are:</b> abridged retellings, not the full novels. Four tell one selected episode from the original book.</p>
</div></div></section>

<section class="band" id="contents"><div class="wrap"><h2>The 10 classics in the book</h2>
<p class="lede">Who wrote each work, what this version tells, and a question to talk about afterwards.</p>
{cla_indice("en")}</div></section>

<section class="band wc"><div class="wrap cla2">
<div><h2>Which families it suits</h2><ul class="lim"><li>You read at bedtime and want short stories, each with its own ending.</li><li>You want your child to meet Alice, Mowgli or Dorothy before the full novel.</li><li>You speak English and Spanish at home: both editions have the same ten classics.</li></ul><p><a href="{CLG_EN}">Retelling or full novel? Classics by age →</a></p></div>
<div><h2>Reading it aloud</h2><ul class="lim"><li>Start with any of them. Each story stands alone.</li><li>Before you begin, look at the first picture together and guess where it takes place.</li><li>When you finish, use the question from the contents list.</li></ul></div>
</div></section>

<section class="band" id="formats"><div class="wrap"><h2>Hardcover or Kindle?</h2><div class="fmts tres">
<div><h3>Hardcover</h3><p>286 pages in premium color, 7 × 10 inches. For the nightstand, for looking at the pictures in a larger size, or as a gift. ISBN 9798155442820.</p><a class="btn" href="{AMZ}B0HX8MP78K">Hardcover in English</a></div>
<div><h3>Kindle</h3><p>Reads in color in the Kindle app on a phone or tablet. On a black and white Kindle e-reader, the pictures appear in gray.</p><a class="btn" href="{AMZ}B0HTMHBY6T">Kindle in English</a></div>
<div><h3>Paperback, in Spanish</h3><p>The same ten classics on paper with a soft cover. The paperback is the Spanish edition, so choose it only if you want to read in Spanish.</p><a class="btn" href="{AMZ}{CLA_TB}">Paperback in Spanish</a></div>
</div></div></section>

<section class="band wc"><div class="wrap">{compra([("Hardcover", "English", "B0HX8MP78K"), ("Kindle", "English", "B0HTMHBY6T"), ("Hardcover", "Spanish", "B0HX9318N6"), ("Paperback", "Spanish", CLA_TB), ("Kindle", "Spanish", "B0HX4W1P8J")], lang="en", nota="<p>The English edition comes in Kindle and hardcover. The Spanish edition comes in Kindle, paperback and hardcover. The language of the book does not depend on the country you buy from, so check it before you pay.</p>")}
<p class="small" style="margin-top:22px">Original works by the authors named in the contents list. Published by SEAM Horizon.</p></div></section>

<section class="band"><div class="wrap"><h2>More SEAM Horizon books in English</h2>
<ul class="enbk"><li><b>The Animal Friends' School</b><span>Picture book from the Emi and Atín series, ages 4 to 8</span><span class="btns"><a class="btn" href="{AMZ}B0HVWH6VC1">Kindle</a><a class="btn" href="{AMZ}B0HVZYKJK9">Paperback</a></span></li>
<li><b>Ecosh Travels to Saturn</b><span>Picture book from the Emi and Atín series, ages 4 to 8</span><span class="btns"><a class="btn" href="{AMZ}B0HTKKH167">Kindle</a><a class="btn" href="{AMZ}B0HVZX1292">Paperback</a></span></li>
<li><b>The Budapest Tightrope Walker</b><span>For adults. A WWII spy thriller and alternate history</span><span class="btns"><a class="btn" href="the-budapest-tightrope-walker.html">See the book</a></span></li></ul>
{selector([("The Animal Friends' School, Kindle", "English", "B0HVWH6VC1"), ("Ecosh Travels to Saturn, Kindle", "English", "B0HTKKH167")], "en", "Buying the two picture books from another country?", "pais2")}
<p style="margin-top:18px">The Emi and Atín stories and the novel are by <a href="matias-esteban-nemeth.html" hreflang="es">Matías Esteban Nemeth</a> (author page in Spanish).</p></div></section>
{faq_html(claen_faqs, "Frequently asked questions")}'''
if CLASICOS_ON: page(CLA_EN, "claen", "10 Illustrated Classics for Young Readers, Ages 5 to 8",
     "Oz, Alice, Mowgli, Little Women and six more classics, retold to read aloud. Full contents list, suggested age, and where to buy in Kindle and hardcover.",
     claen_body, [ORG, cla_ld("en"), cla_lista("en"), crumbs([("SEAM Horizon", "/"), (CLA_T["en"][0], "/" + CLA_EN)]), faq_ld(claen_faqs)], lang="en",
     alternates={"es": CLA_ES, "en": CLA_EN}, og="img/" + (cla_portada("en") or "og-seam-horizon.jpg"), ogtype="book")

# ---- Guía: clásicos por edad, adaptación u original (ES y EN) ----
def clg_tabla(lang):
    es = lang == "es"
    h = ("Obra original", "Autor", "Extensión del original", "En nuestra colección") if es else ("Original work", "Author", "Length of the original", "In our collection")
    corta = lambda c: c[0 if es else 1].split(":")[0]
    return (f'<table class="obras"><thead><tr>{"".join(f"<th scope=col>{x}</th>" for x in h)}</tr></thead><tbody>' + "".join(
        f'<tr><th scope="row"><a href="https://www.gutenberg.org/ebooks/{c[11]}">{E(corta(c))}</a></th><td data-l="{h[1]}">{E(c[2])}, {c[3]}</td><td data-l="{h[2]}">{c[9 if es else 10]}</td>'
        f'<td data-l="{h[3]}">{("Un episodio" if es else "One episode") if c[8] else ("La historia, abreviada" if es else "The story, abridged")}</td></tr>' for c in CLASICOS) + "</tbody></table>")
clg_faqs = [
    ("¿Leer una adaptación arruina la novela?", "No tiene por qué. Muchos niños vuelven con gusto a una historia que ya conocen, y llegar con los personajes claros ayuda a seguir un libro largo."),
    ("¿Cómo sé si un libro es una adaptación?", "Busca las palabras adaptación, versión o abreviado en la portada, la ficha o la página de créditos. Si no aparecen, compara el número de capítulos con el original."),
    ("¿Dónde puedo leer los originales?", "Los diez están en inglés y gratis en Project Gutenberg, que los publica como obras de dominio público en Estados Unidos. En otros países, revisa la ley local. En español, pregunta en tu biblioteca por una traducción completa."),
]
clg_body = f'''<section class="band wc"><div class="wrap"><nav class="bc" aria-label="Ruta"><a href="libros-infantiles.html">Libros infantiles</a> · <a href="{CLA_ES}">Clásicos</a> · Guía por edad</nav>
<h1 class="h1m">Clásicos para niños: ¿adaptación o novela completa?</h1>
<p class="lede">Para leer en voz alta con niños de 5 a 8 años, una adaptación breve suele calzar mejor, porque la historia es corta y se sigue sin perder el hilo. La novela completa puede esperar a que el niño siga un relato por varios días.</p></div></section>
<section class="band"><div class="wrap cla2">
<div><h2>Qué cambia en una adaptación</h2><ul class="lim"><li><b>Abreviada:</b> cuenta la historia entera con menos escenas.</li><li><b>Episodio seleccionado:</b> cuenta un solo momento de la obra, de principio a fin.</li><li><b>Texto íntegro:</b> es la obra completa, sin cortes. En otro idioma, es una traducción completa.</li></ul></div>
<div><h2>Cómo elegir según el niño</h2><ul class="lim"><li><b>Desde los 5 años:</b> cuentos que se terminan el mismo día y con una ilustración a la que volver.</li><li><b>Hacia los 7 u 8:</b> prueben un capítulo por noche de una obra corta, como Alicia, que tiene 12.</li><li><b>Más adelante:</b> las novelas largas, solos o con alguien que lea con ellos.</li></ul><p>Son edades orientativas. Manda el interés de cada niño.</p></div></div></section>
<section class="band wc"><div class="wrap"><h2>Diez clásicos y qué tan largo es el original</h2>
<p class="lede">El enlace de cada obra lleva al texto original en inglés, en Project Gutenberg. La última columna dice qué cuenta nuestra versión.</p>
{clg_tabla("es")}
<p class="small" style="margin-top:14px">Capítulos contados en las ediciones de Project Gutenberg, diciembre de 2026.</p></div></section>
<section class="band"><div class="wrap"><h2>Tres pasos para pasar de la adaptación al libro</h2><ol class="pasos"><li><b>Lean la versión breve.</b> Pregunten qué personaje le gustó más.</li><li><b>Busquen esa escena en el original.</b> Un adulto lee una página y comparan qué cambió.</li><li><b>Dejen la novela a mano.</b> Que el niño decida cuándo empezarla.</li></ol>
<div class="btns" style="margin-top:22px"><a class="btn solid" href="{CLA_ES}">Ver el libro de los 10 clásicos</a><a class="btn" href="leer-cuentos-en-voz-alta.html">Cómo leer en voz alta</a></div></div></section>
{faq_html(clg_faqs)}'''
clgen_faqs = [
    ("Does a retelling spoil the novel?", "It does not have to. Many children enjoy going back to a story they already know, and knowing the characters helps them follow a longer book."),
    ("How do I know if a book is a retelling?", "Look for adapted, retold or abridged on the cover, the product page or the copyright page. If you find none of them, compare the number of chapters with the original."),
    ("Where can I read the originals?", "All ten are free in English at Project Gutenberg, which lists them as public domain in the United States. In other countries, check local law."),
]
clgen_body = f'''<section class="band wc"><div class="wrap"><nav class="bc" aria-label="Breadcrumb"><a href="{CLA_EN}">10 Illustrated Classics</a> · Guide by age</nav>
<h1 class="h1m">Classics for kids: retelling or full novel?</h1>
<p class="lede">For reading aloud to children ages 5 to 8, a short retelling is usually the better fit, because the story is brief and easy to follow. The full novel can wait until your child can follow a story over several days.</p></div></section>
<section class="band"><div class="wrap cla2">
<div><h2>What a retelling changes</h2><ul class="lim"><li><b>Abridged:</b> tells the whole story with fewer scenes.</li><li><b>Selected episode:</b> tells one moment of the book from start to finish.</li><li><b>Unabridged:</b> the complete text, with nothing cut.</li></ul></div>
<div><h2>How to choose for your child</h2><ul class="lim"><li><b>From age 5:</b> stories that end the same day, with a picture to come back to.</li><li><b>Around 7 or 8:</b> try one chapter a night of a shorter book, such as Alice, which has 12.</li><li><b>Later on:</b> the long novels, alone or with someone reading along.</li></ul><p>These ages are a guide. Your child's interest comes first.</p></div></div></section>
<section class="band wc"><div class="wrap"><h2>Ten classics and how long the original is</h2>
<p class="lede">Each title links to the original text at Project Gutenberg. The last column says what our version tells.</p>
{clg_tabla("en")}
<p class="small" style="margin-top:14px">Chapters counted in the Project Gutenberg editions, December 2026.</p></div></section>
<section class="band"><div class="wrap"><h2>Three steps from the retelling to the book</h2><ol class="pasos"><li><b>Read the short version.</b> Ask which character they liked best.</li><li><b>Find that scene in the original.</b> An adult reads one page and you compare what changed.</li><li><b>Leave the novel within reach.</b> Let your child decide when to start it.</li></ol>
<div class="btns" style="margin-top:22px"><a class="btn solid" href="{CLA_EN}">See 10 Illustrated Classics</a></div></div></section>
{faq_html(clgen_faqs, "Frequently asked questions")}'''
def clg_ld(lang, h, faqs):
    u = CLG_ES if lang == "es" else CLG_EN
    return [ORG, {"@type": "Article", "@id": f"{BASE}/{u}#guia", "headline": h, "inLanguage": lang, "datePublished": "2026-12-22", "author": {"@id": BASE + "/#seam"}, "publisher": {"@id": BASE + "/#seam"},
            "mainEntityOfPage": f"{BASE}/{u}", "about": {"@id": f"{BASE}/{CLA_ES if lang == 'es' else CLA_EN}#libro"}}, faq_ld(faqs),
            crumbs([("SEAM Horizon", "/")] + ([("Libros infantiles", "/libros-infantiles.html"), ("Clásicos ilustrados", "/" + CLA_ES)] if lang == "es" else [("10 Illustrated Classics", "/" + CLA_EN)]) + [(h, "/" + u)])]
if CLASICOS_ON:
    page(CLG_ES, "clg", "Clásicos para niños por edad: ¿adaptación o completo?", "Cuándo conviene una adaptación y cuándo la novela completa. Tabla con 10 clásicos, su autor, cuántos capítulos tiene el original y dónde leerlo.",
         clg_body, clg_ld("es", "Clásicos para niños: ¿adaptación o novela completa?", clg_faqs), alternates={"es": CLG_ES, "en": CLG_EN}, ogtype="article")
    page(CLG_EN, "clgen", "Classics for Kids by Age: Retelling or Full Novel?", "When a retelling works better than the full novel. A table of 10 classics with author, length of the original and where to read it for free.",
         clgen_body, clg_ld("en", "Classics for kids: retelling or full novel?", clgen_faqs), lang="en", alternates={"es": CLG_ES, "en": CLG_EN}, ogtype="article")

# ======================================================================
# LIBROS INFANTILES (sección)
# ======================================================================
inf_faqs = cla([
    ("¿Qué diferencia hay entre Emi y Atín y los 10 clásicos?", "Emi y Atín son cuentos originales de Matías Esteban Nemeth. Los 10 clásicos son adaptaciones breves de obras conocidas, como Alicia en el país de las maravillas."),
], []) + [
    ("¿Cuáles están en inglés?", cla("Hay tres libros infantiles en inglés: 10 Illustrated Classics for Young Readers, ", "Dos cuentos de Emi y Atín: ") + "The Animal Friends' School y Ecosh Travels to Saturn."),
    ("¿Cuál se compra en librerías de Chile?", "El hipopótamo Carlos, de Editorial Trayecto. Los demás se compran en Amazon."),
    ("¿Qué elegir para un niño de 3 años?", "El día que conocimos a Bunny y El día que Atín se convirtió en Ecosh están recomendados desde los 3 años." + cla(" Los clásicos son para 5 a 8.")),
]
def _fila(t, u, q, ed, idi, fmt, ti): return f'<tr><th scope="row"><a href="{u}">{t}</a></th><td data-l="Qué es">{q}</td><td data-l="Edad">{ed}</td><td data-l="Idioma">{idi}</td><td data-l="Formato">{fmt}</td><td data-l="Dónde">{ti}</td></tr>'
inf_body = f'''<section class="band wc"><div class="wrap"><nav class="bc" aria-label="Ruta"><a href="editorial.html">Editorial</a> · Libros infantiles</nav>
<h1 class="h1m">Libros infantiles ilustrados</h1>
<p class="lede">Cuentos en acuarela para leer en voz alta con niños de 3 a 8 años. Hay {cla("historias originales, clásicos en versión breve", "22 historias de Emi y Atín")} y un cuento chileno sobre el egoísmo.</p>
<div class="bks">
{bk("las-amistades-de-emi-y-atin.html", "las-amistades-de-emi-y-atin.jpg", 480, 720, "Portada de Las Amistades de Emi y Atín: Emi y Atín leen en un prado junto a un conejo", "Las Amistades de Emi y Atín", "22 cuentos originales de dos hermanos y sus amigos animales", "3 a 8 años · Amazon", prio=True)}
{cla_card("es", prio=True)}
{bk("cl/el-hipopotamo-carlos.html", "carlos-portada.jpg", 841, 700, "Portada de El hipopótamo Carlos", "El hipopótamo Carlos", "Un cuento sobre el egoísmo. Edición exclusiva de Editorial Trayecto", "Librerías de Chile", prio=True)}
</div></div></section>

<section class="band"><div class="wrap"><h2>Compara antes de elegir</h2>
<div class="compra"><table class="cmp"><thead><tr><th scope="col">Libro</th><th scope="col">Qué es</th><th scope="col">Edad</th><th scope="col">Idioma</th><th scope="col">Formato</th><th scope="col">Dónde</th></tr></thead><tbody>
{_fila("Las Amistades de Emi y Atín", "las-amistades-de-emi-y-atin.html", "Los 22 cuentos de la serie en un libro", "3 a 8", "Español", "Kindle y tapa dura", "Amazon.com")}
{_fila("Cuentos sueltos de Emi y Atín", "las-amistades-de-emi-y-atin.html#cuentos", f"{len(CUENTOS)} cuentos por separado", "Según el cuento", "Español, dos también en inglés", "Kindle y algunos en tapa blanda", "Amazon.com")}
{cla(_fila("10 cuentos clásicos ilustrados", CLA_ES, "Diez adaptaciones breves", "5 a 8", "Español e inglés, en ediciones separadas", "Kindle, tapa dura y, en español, tapa blanda", "Amazon"))}
{_fila("El hipopótamo Carlos", "cl/el-hipopotamo-carlos.html", "Un cuento sobre el egoísmo y compartir", "Primeros años", "Español", "Impreso", f"{N_TIENDAS} tiendas y librerías de Chile")}
</tbody></table></div></div></section>

<section class="band wc"><div class="wrap"><h2>Cuentos sueltos de Emi y Atín</h2><div class="cfmore">{"".join(f'<a class="cfo" href="{c["slug"]}.html"><img src="img/{c["slug"]}.jpg" alt="Portada de {E(c["t"])}" width="480" height="720" loading="lazy" data-ancho="140px"><span>{E(c["t"])} · {c["age"]}</span></a>' for c in CUENTOS)}</div>
<p style="margin-top:18px"><a href="leer-cuentos-en-voz-alta.html">Guía para leer en voz alta en familia</a>{cla(f' · <a href="{CLG_ES}">Clásicos para niños por edad</a>')} · <a href="cl/cuento-sobre-compartir-para-ninos.html">Guía gratis para profes con El hipopótamo Carlos</a></p></div></section>
{faq_html(inf_faqs)}'''
page("libros-infantiles.html", "inf", "Libros infantiles ilustrados para niños de 3 a 8 años",
     cla("Compara los libros infantiles de SEAM Horizon: los cuentos de Emi y Atín, 10 clásicos en versión breve y El hipopótamo Carlos. Edad, idioma y dónde comprar.",
         "Compara los libros infantiles de SEAM Horizon: Las Amistades de Emi y Atín, sus cuentos sueltos y El hipopótamo Carlos. Edad, idioma y dónde comprar."),
     inf_body, [ORG, {"@type": "CollectionPage", "@id": BASE + "/libros-infantiles.html", "url": BASE + "/libros-infantiles.html", "name": "Libros infantiles ilustrados", "inLanguage": "es",
                      "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "url": f"{BASE}/{u}"} for i, (n, u) in enumerate([("Las Amistades de Emi y Atín", "las-amistades-de-emi-y-atin.html"), *cla([("10 cuentos clásicos ilustrados para niños", CLA_ES)], []), ("El hipopótamo Carlos", "cl/el-hipopotamo-carlos.html")], 1)]}},
                crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Libros infantiles", "/libros-infantiles.html")]), faq_ld(inf_faqs)],
     og="img/las-amistades-de-emi-y-atin.jpg")

# ======================================================================
# GUÍA PARA LEER EN VOZ ALTA
# ======================================================================
leer_faqs = [
    ("¿Hay que leer el cuento completo de una vez?", "No. Si el niño se cansa, paren al final de una escena y pídanle que recuerde qué pasó cuando retomen."),
    ("¿Sirve leer el mismo cuento muchas veces?", "Sí. Cuando ya lo conoce, puede adelantarse, completar frases y contarlo con sus palabras mirando los dibujos."),
    ("¿Qué hago si interrumpe con preguntas?", "Responde y sigue. También puedes devolverle la pregunta: ¿y tú qué crees que va a pasar?"),
]
_preg = "".join(f'<li><a href="{c["slug"]}.html">{E(c["t"])}</a> <small>{c["age"]}</small><span>{E(c["pregunta"][:1].upper() + c["pregunta"][1:] if not c["pregunta"].startswith("¿") else "¿" + c["pregunta"][1:2].upper() + c["pregunta"][2:])}</span></li>' for c in sorted(CUENTOS, key=lambda c: c["amin"]))
_pregc = "".join(f'<li><b>{E(c[0])}</b><span>{E(c[6])}</span></li>' for c in CLASICOS)
_pregcla = cla(f'<div><h2>Preguntas para los 10 clásicos</h2><ul class="pregs">{_pregc}</ul><p><a href="{CLA_ES}">Ver el libro de los 10 clásicos →</a></p><p><a href="{CLG_ES}">¿Adaptación o novela completa? Clásicos por edad →</a></p></div>')
leer_body = f'''<section class="band wc"><div class="wrap leer"><div><nav class="bc" aria-label="Ruta"><a href="libros-infantiles.html">Libros infantiles</a> · Guía de lectura</nav>
<h1 class="h1m">Cómo leer cuentos en voz alta con niños de 3 a 8 años</h1>
<p class="lede">Elige un cuento corto, mira los dibujos antes de empezar, lee sin apuro y termina con una sola pregunta. Aquí va cada paso, con preguntas listas para {len(CUENTOS)} cuentos{cla(" y 10 clásicos")}.</p></div>
<img src="img/familia-leyendo.jpg" alt="Acuarela de Matías, Stefanie, Emilia y Agustín leyendo juntos un libro de animales" width="900" height="1125"></div></section>
<section class="band"><div class="wrap"><h2>Paso a paso</h2><ol class="pasos">
<li><b>Deja que elija.</b> Ofrece dos o tres títulos, no toda la repisa.</li>
<li><b>Parte por la portada.</b> Pregunta quién aparece y qué cree que va a pasar.</li>
<li><b>Lee más lento de lo que hablas.</b> Da tiempo para mirar cada ilustración antes de pasar la hoja.</li>
<li><b>Cambia la voz en un personaje.</b> Con uno basta para saber quién habla.</li>
<li><b>Para una vez, en un momento de duda.</b> ¿Qué harías tú?</li>
<li><b>Termina con una pregunta abierta.</b> No busques la moraleja ni corrijas la respuesta.</li></ol></div></section>
<section class="band wc"><div class="wrap"><h2>Qué cambia con la edad</h2><div class="cla2">
<div><h3>De 3 a 5 años</h3><ul class="lim"><li>Cuentos con pocos personajes y muchos dibujos.</li><li>Que nombre animales, colores y ruidos.</li><li>Está bien contar la página con tus palabras y no leer todo el texto.</li></ul></div>
<div><h3>De 5 a 8 años</h3><ul class="lim"><li>Historias con un problema que resolver.</li><li>Que lea una frase o un personaje completo.</li>{cla("<li>Las versiones breves de clásicos sirven para conocer a los personajes antes de la novela.</li>")}</ul></div></div></div></section>
<section class="band" id="preguntas"><div class="wrap{cla(" cla2")}"><div><h2>Preguntas para los cuentos de Emi y Atín</h2><ul class="pregs">{_preg}</ul></div>
{_pregcla}</div></section>
<section class="band wc"><div class="wrap"><h2>Para la sala de clases</h2><p>Si trabajas con un curso, la <a href="cl/cuento-sobre-compartir-para-ninos.html">guía gratis de El hipopótamo Carlos</a> trae preguntas y tres actividades sobre compartir. El libro es una edición de Editorial Trayecto.</p></div></section>
{faq_html(leer_faqs)}'''
page("leer-cuentos-en-voz-alta.html", "leer", "Cómo leer cuentos en voz alta a niños de 3 a 8 años",
     "Guía corta para familias: seis pasos, qué cambia con la edad y preguntas listas para conversar después de " + cla("8 cuentos y 10 clásicos infantiles.", "8 cuentos de Emi y Atín."),
     leer_body, [ORG, MATIAS, {"@type": "Article", "@id": BASE + "/leer-cuentos-en-voz-alta.html#guia", "headline": "Cómo leer cuentos en voz alta con niños de 3 a 8 años", "inLanguage": "es", "datePublished": "2026-12-22",
                         "author": {"@id": BASE + "/#seam"}, "publisher": {"@id": BASE + "/#seam"}, "image": BASE + "/img/familia-leyendo.jpg", "mainEntityOfPage": BASE + "/leer-cuentos-en-voz-alta.html"},
                 crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), ("Libros infantiles", "/libros-infantiles.html"), ("Leer cuentos en voz alta", "/leer-cuentos-en-voz-alta.html")]), faq_ld(leer_faqs)],
     og="img/familia-leyendo.jpg", ogtype="article")

# ======================================================================
# AUTORES
# ======================================================================
def autor(fname, nombre, ld, foto, w, h, alt, rol, parrafos, libros, title, desc, otro="", otro_ld=()):
    body = f'''<section class="band"><div class="wrap leer autor"><div><nav class="bc" aria-label="Ruta"><a href="editorial.html">Editorial SEAM Horizon</a> · Autores</nav>
<h1 class="h1m">{E(nombre)}</h1><p class="lede">{rol}</p>{"".join(f"<p>{p}</p>" for p in parrafos)}
<p>Entrevistas, lecturas y derechos: <a href="contacto.html#prensa">contacto</a>.</p></div>
<img src="img/{foto}" alt="{E(alt)}" width="{w}" height="{h}"></div></section>
<section class="band" style="background:#f6f3f9"><div class="wrap"><h2>{"Su libro y sus recetas" if ld is CATALINA else "Sus libros"}</h2><div class="bks">{"".join(libros)}</div></div></section>{otro}'''
    page(fname, "autor", title, desc, body, [ORG, {"@type": "ProfilePage", "@id": f"{BASE}/{fname}", "url": f"{BASE}/{fname}", "name": nombre, "inLanguage": "es", "mainEntity": {"@id": ld["@id"]}}, ld] + ([CATALINA] if ld is MATIAS else []) + list(otro_ld) +
         [crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html"), (nombre, "/" + fname)])], og="img/" + foto, ogtype="profile")
# Diario de un viajero: va solo aquí, no es una quinta colección (Matías, 24-12-2026). Subtítulo, fechas y tema salen de la portadilla del libro.
# Falta que Matías mande la portada y una sinopsis; con eso puede pasar a tarjeta con imagen.
DIARIO_ON = False  # Matías, 24-12-2026: no publicarlo hasta tener portada y sinopsis. En True vuelve a su página de autor.
DIARIO = [("Kindle", "Español", "B0DBR2D8ND"), ("Tapa blanda", "Español", "9564184487"), ("Tapa dura", "Español", "B0DBRDVJWN")]
diario_html = f'''
<section class="band" id="diario-de-un-viajero"><div class="wrap"><h2>También escribió: Diario de un viajero</h2>
<p class="lede">La historia de un universitario que sale por primera vez de su casa.</p>
<p>Matías lo escribió día a día entre el 7 de enero y el 5 de marzo de 2010, durante los dos meses de su práctica profesional, a miles de kilómetros de su familia. Lo publicó más de una década después. Está en español.</p>
{compra(DIARIO, titulo="Dónde comprar Diario de un viajero").replace("<h2>", "<h3>").replace("</h2>", "</h3>")}</div></section>'''
diario_ld = {"@type": "Book", "@id": BASE + "/matias-esteban-nemeth.html#diario-de-un-viajero", "name": "Diario de un viajero", "alternateName": "Diario de un viajero: La historia de un universitario que sale por primera vez de su casa",
             "url": BASE + "/matias-esteban-nemeth.html#diario-de-un-viajero", "author": {"@id": BASE + "/#matias"}, "inLanguage": "es", "genre": "Diario de viaje",
             "description": "Diario de los dos meses de práctica profesional de un universitario que sale por primera vez de su casa, entre enero y marzo de 2010.",
             "workExample": [edicion("EBook", DIARIO[0][2]), edicion("Paperback", DIARIO[1][2]), edicion("Hardcover", DIARIO[2][2])]}
autor("matias-esteban-nemeth.html", "Matías Esteban Nemeth", MATIAS, "seam-familia.jpg", 1100, 1650, "Acuarela de Matías, Stefanie, Emilia y Agustín caminando de la mano",
      "Escritor e ingeniero civil industrial. Autor de El Equilibrista de Budapest, de Las Amistades de Emi y Atín y del texto de El hipopótamo Carlos.",
      ["Nació en Argentina en 1986 y creció en Chile. Por un lado, sus abuelos escaparon de la caída del Imperio Austro-Húngaro; por el otro, huyeron del régimen comunista después de la Segunda Guerra Mundial. De esa herencia salió su primera novela, <a href=\"el-equilibrista-de-budapest.html\">El Equilibrista de Budapest</a>, dedicada a Stefanie.",
       "Los cuentos de <a href=\"las-amistades-de-emi-y-atin.html\">Emi y Atín</a> partieron como historias para hacer dormir a sus hijos, Emilia y Agustín. Las grababa y después las pasaba a papel. La primera en publicarse fue <a href=\"cl/el-hipopotamo-carlos.html\">El hipopótamo Carlos</a>, con Editorial Trayecto e ilustraciones de Carolina Lucero.",
       "También diseñó <a href=\"cocina-hungara-de-familia.html\">Cocina Húngara de Familia</a>, el libro de recetas de su madre, <a href=\"catalina-maria-kohanszky.html\">Catalina María Kohanszky</a>."],
      [bk("el-equilibrista-de-budapest.html", "eq-portada.jpg", 780, 1248, "Portada de El Equilibrista de Budapest", "El Equilibrista de Budapest", "Novela de espionaje y ucronía. Español e inglés"),
       bk("las-amistades-de-emi-y-atin.html", "las-amistades-de-emi-y-atin.jpg", 480, 720, "Portada de Las Amistades de Emi y Atín", "Las Amistades de Emi y Atín", "22 cuentos para niños de 3 a 8 años"),
       bk("cl/el-hipopotamo-carlos.html", "carlos-portada.jpg", 841, 700, "Portada de El hipopótamo Carlos", "El hipopótamo Carlos", "Texto. Ilustraciones de Carolina Lucero, Editorial Trayecto")],
      "Matías Esteban Nemeth, autor de novela y cuentos", "Autor de El Equilibrista de Budapest, Las Amistades de Emi y Atín y El hipopótamo Carlos. Su historia y sus libros.", diario_html if DIARIO_ON else "", [diario_ld] if DIARIO_ON else [])
autor("catalina-maria-kohanszky.html", "Catalina María Kohanszky", CATALINA, "ck-catalina-foto.jpg", 427, 427, "Catalina Kohanszky con delantal y cuchara de palo",
      "Autora de Cocina Húngara de Familia, un recetario con más de cien recetas húngaras de casa, en español.",
      ["Nació en Buenos Aires en 1960, hija de los húngaros Eugenio y Juliana, y vive en Chile desde 1990. Fue profesora de inglés en Argentina y es paisajista en Chile.",
       "Aprendió a cocinar acompañando a su madre y a su abuela. Sus hijos le pidieron que escribiera las recetas de la casa. Ella juntó las de su madre, sus abuelas y la familia de su marido, y a cada una le dejó el nombre de quien se la enseñó.",
       f"En esta web hay <a href=\"cocina-hungara-de-familia.html#recetas-gratis\">{len(RECIPES)} recetas completas del libro</a>, tal como las escribió. También hace <a href=\"cocina-hungara-de-familia.html#clases\">clases presenciales</a> en Santiago y Concepción."],
      [bk("cocina-hungara-de-familia.html", "ck-portada.jpg", 760, 1013, "Portada de Cocina Húngara de Familia", "Cocina Húngara de Familia", "Más de cien recetas, en papel y Kindle"),
       bk("receta-gulyas-goulash-hungaro.html", "rec-gulyas.jpg", 794, 1185, "Gulyás, foto del libro", "Gulyás, el goulash húngaro", "Receta completa del libro", go="Ver la receta"),
       bk("receta-langos-pan-frito-hungaro.html", "rec-langos.jpg", 794, 1185, "Lángos, foto del libro", "Lángos, pan frito húngaro", "Receta completa del libro", go="Ver la receta")],
      "Catalina María Kohanszky, autora de Cocina Húngara", "Autora de Cocina Húngara de Familia. Hija de húngaros, nacida en Buenos Aires y residente en Chile desde 1990. Conoce su historia y sus recetas gratis.")

# ---------------- 404, robots, sitemap, llms, CNAME ----------------
open(f"{OUT}/404.html", "w").write('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Página no encontrada | SEAM Horizon</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/styles.css"><link rel="icon" href="/favicon.png"></head><body class="w-seam"><main class="band"><div class="wrap"><img src="/img/seam-horizon-logo.png" alt="SEAM Horizon" width="240" style="margin-bottom:30px"><h1>Esta página no existe</h1><p class="lede">Puede que el enlace haya cambiado.</p><div class="btns"><a class="btn solid" href="/">Volver a SEAM</a></div></div></main></body></html>')

# ======================================================================
# EDITORIAL: cuatro colecciones. Va aquí porque usa CUENTOS y RECIPES.
# Regla de Matías (22-12-2026): cuadrícula de cuatro tarjetas y después un bloque por colección, en este orden.
# Un libro es una sola ficha: sus idiomas y formatos van agrupados dentro, nunca como títulos distintos.
# ======================================================================
COLECCIONES = [  # id, título, portada, ancho, alto, texto, dato, enlace, botón
    ("emi", "Las Amistades de Emi y Atín", "las-amistades-de-emi-y-atin.jpg", 480, 720, "Dos hermanos y sus amigos animales, en 22 cuentos ilustrados en acuarela.", "Infantil · 3 a 8 años", "las-amistades-de-emi-y-atin.html", "Ver colección"),
    ("eq", "El Equilibrista de Budapest", "eq-portada.jpg", 780, 1248, "Budapest, 1940: cinco millonarios, un banquero y un plan para frenar la guerra.", "Novela histórica", "el-equilibrista-de-budapest.html", "Ver libro"),
    ("cla", "Clásicos ilustrados para niños", "clasicos-es.jpg", *CLA_WH, "Oz, Alicia, Mowgli y siete clásicos más, en versiones breves para leer en voz alta.", "Infantil · 5 a 8 años", "clasicos-ilustrados-para-ninos.html", "Ver colección"),
    ("ck", "Cocina Húngara de Familia", "ck-portada.jpg", 760, 1013, "Más de cien recetas de Catalina María Kohanszky, su madre y sus abuelas.", "Recetario", "cocina-hungara-de-familia.html", "Ver libro"),
]
if not CLASICOS_ON: COLECCIONES = [c for c in COLECCIONES if c[0] != "cla"]
def col_card(n, c):
    k, t, img, w, h, txt, dato, u, b = c
    fp = ' fetchpriority="high"' if n < 2 else ""
    return (f'<article class="col c-{k}"><div class="colp"><img src="img/{img}" alt="Portada de {E(t)}" width="{w}" height="{h}" data-ancho="(max-width:760px) 110px, 200px"{fp}></div>'
            f'<div class="colt"><small>{dato}</small><h3>{E(t)}</h3><p>{E(txt)}</p><a class="btn solid" href="{u}">{b}<span class="vh">: {E(t)}</span></a></div></article>')
def ediciones(t, filas):
    '''Idiomas y formatos de un mismo libro. filas = (idioma, nota, [(formato, asin)]).'''
    return '<dl class="eds">' + "".join(
        f'<div><dt>{i}{f"<small>{nota}</small>" if nota else ""}</dt><dd>' + "".join(f'<a href="{AMZ}{a}">{f}<span class="vh"> de {E(t)}, {i.lower()}, en Amazon.com</span></a>' for f, a in fs) + '</dd></div>' for i, nota, fs in filas) + '</dl>'
def ficha(t, u, img, w, h, txt, eds, mas="", titulo=True):
    return (f'<article class="fic"><a class="ficp" href="{u}"><img src="img/{img}" alt="Portada de {E(t)}" width="{w}" height="{h}" loading="lazy" data-ancho="(max-width:760px) 110px, 190px"></a>'
            f'<div>{f"""<h3><a href="{u}">{E(t)}</a></h3>""" if titulo else ""}<p>{txt}</p>{eds}{f"""<p class="mas">{mas}</p>""" if mas else ""}</div></article>')
def cuento_li(c):
    fs = lambda k, p: [("Kindle", k)] + ([("Tapa blanda", p)] if p else [])
    eds = [("Español", "", fs(c["ebook"], c.get("pb")))] + ([("Inglés", "", fs(*c["en"]))] if c.get("en") else [])
    return (f'<li><a class="cup" href="{c["slug"]}.html"><img src="img/{c["slug"]}.jpg" alt="Portada de {E(c["t"])}" width="{im_wh(c["slug"])[0]}" height="{im_wh(c["slug"])[1]}" loading="lazy" data-ancho="96px"></a>'
            f'<div><h4><a href="{c["slug"]}.html">{E(c["t"])}</a></h4><span>{c["age"]}{f""" · en inglés: <i lang="en">{E(c["en_t"])}</i>""" if c.get("en") else ""}</span>{ediciones(c["t"], eds)}</div></li>')
def im_wh(slug):
    from PIL import Image
    return Image.open(os.path.join(OUT, "img", slug + ".jpg")).size
def bloque(k, t, intro, cuerpo, link=""):
    return f'<section class="cat c-{k}" id="{dict(emi="emi-y-atin", eq="equilibrista", cla="clasicos", ck="cocina")[k]}" aria-labelledby="t-{k}"><div class="cath"><h2 id="t-{k}">{t}</h2>{link}</div>{f"<p>{intro}</p>" if intro else ""}{cuerpo}</section>'

cat_emi = bloque("emi", "Las Amistades de Emi y Atín", "",
    ficha("Las Amistades de Emi y Atín, los 22 cuentos", "las-amistades-de-emi-y-atin.html", "las-amistades-de-emi-y-atin.jpg", 480, 720, "La serie completa en un solo libro, para niños de 3 a 8 años.",
          ediciones("Las Amistades de Emi y Atín", [("Español", "", [("Kindle", "B0HH9DDPD8"), ("Tapa dura", "B0HSXB8J1L")])]))
    + f'<h3 class="subt">Cuentos por separado</h3><ul class="cus">{"".join(cuento_li(c) for c in CUENTOS)}</ul>'
    + ficha("El hipopótamo Carlos", "cl/el-hipopotamo-carlos.html", "carlos-portada.jpg", 841, 700, "El primer cuento de Emi y Atín, sobre el egoísmo. Edición y publicación exclusiva de Editorial Trayecto.",
            '<dl class="eds"><div><dt>Español</dt><dd><a href="cl/el-hipopotamo-carlos.html#librerias">Impreso, en librerías de Chile</a></dd></div></dl>'),
    '<a href="libros-infantiles.html">Comparar los libros infantiles por edad</a>')
cat_eq = bloque("eq", "El Equilibrista de Budapest", "",
    ficha("El Equilibrista de Budapest", "el-equilibrista-de-budapest.html", "eq-portada.jpg", 780, 1248, "La saga completa, de nueve tomos, en un solo libro. Novela de espionaje de Matías Esteban Nemeth, ambientada en la Segunda Guerra Mundial.",
          ediciones("El Equilibrista de Budapest", [("Español", "", [("Kindle", "B0H565MKHJ"), ("Tapa blanda", "9560304038")]), ("Inglés", '<i lang="en">The Budapest Tightrope Walker</i>', [("Kindle", "B0H54KXNSQ")])]),
          '<a href="el-equilibrista-de-budapest.html">Leer sobre la novela</a> <a href="the-budapest-tightrope-walker.html" lang="en" hreflang="en">Read about the English edition</a>', titulo=False))
cat_cla = cla(bloque("cla", "Clásicos ilustrados para niños", "",
    ficha("10 cuentos clásicos ilustrados para niños", "clasicos-ilustrados-para-ninos.html", "clasicos-es.jpg", *CLA_WH, "Diez clásicos en un solo libro, adaptados y abreviados para niños de 5 a 8 años.",
          ediciones("10 cuentos clásicos ilustrados para niños", [("Español", "", [("Kindle", "B0HX4W1P8J"), ("Tapa blanda", CLA_TB), ("Tapa dura", "B0HX9318N6")]), ("Inglés", '<i lang="en">10 Illustrated Classics for Young Readers</i>', [("Kindle", "B0HTMHBY6T"), ("Tapa dura", "B0HX8MP78K")])]),
          f'<a href="{CLA_ES}#indice">Ver los 10 cuentos</a> <a href="{CLA_EN}" lang="en" hreflang="en">See the English edition</a> <a href="{CLG_ES}">Qué clásico leer según la edad</a>')))
cat_ck = bloque("ck", "Cocina Húngara de Familia", "",
    ficha("Cocina Húngara de Familia", "cocina-hungara-de-familia.html", "ck-portada.jpg", 760, 1013, "Recetario de Catalina María Kohanszky, con la cocina húngara de su madre y sus abuelas.",
          ediciones("Cocina Húngara de Familia", [("Español", "", [("Kindle", "B0HRBC19RK"), ("Tapa blanda", "B0HRBG9587"), ("Tapa dura", "B0HQRNYZKK")])]),
          '<a href="cocina-hungara-de-familia.html">Ver el libro por dentro</a>', titulo=False)
    + f'<h3 class="subt">{len(RECIPES)} recetas del libro para cocinar gratis</h3><ul class="recl">{"".join(f"""<li><a href="{x["slug"]}.html">{x["name"]}</a></li>""" for x in RECIPES)}</ul>')

home_body = f'''<section class="hero edh"><div class="wrap band">
<h1>Editorial <b>SEAM</b> Horizon</h1>
<p class="lede">Los libros que escribe nuestra familia, en {"cuatro" if CLASICOS_ON else "tres"} colecciones.</p>
<h2 class="vh" id="libros">Nuestras colecciones</h2>
<div class="cols">{"".join(col_card(n, c) for n, c in enumerate(COLECCIONES))}</div>
</div></section>
<div class="wrap cats"><p class="catn">Catálogo completo, con idiomas y formatos. Los botones de Kindle y papel abren Amazon.com. En la ficha de cada libro puedes elegir la tienda de tu país.</p>
{cat_emi}{cat_eq}{cat_cla}{cat_ck}</div>

<section class="band somos"><div class="wrap intro">
<div><h2>Somos SEAM: Stefanie, Emilia, Agustín y Matías</h2>
<p class="lede">Las iniciales de nuestros nombres forman SEAM. En inglés, <em>seam</em> significa costura: el hilo que une. Cada libro está dedicado a alguien de la familia.</p>
<p class="autl">Autores: <a href="matias-esteban-nemeth.html">Matías Esteban Nemeth</a> · <a href="catalina-maria-kohanszky.html">Catalina María Kohanszky</a></p>
<div class="btns"><a class="btn" href="contacto.html">Escríbenos</a></div></div>
<div class="famwrap"><img src="img/seam-familia.jpg" alt="Acuarela de la familia SEAM caminando de la mano" width="1100" height="1650" loading="lazy" data-ancho="(max-width:900px) 92vw, 560px">{fam_svg}</div>
</div></section>

<section class="band" style="background:#211e33;color:#f1eef6"><div class="wrap rights">
<div><span class="eyebrow" style="color:#d9a3b3">Editoriales, productoras, prensa y colegios</span><h2 style="color:#fff">¿Quieres trabajar con nosotros?</h2>
<p class="lede" style="color:#d8d4e2">Derechos de traducción y adaptación, entrevistas, colaboraciones y lecturas en colegios.</p></div>
<div><div class="btns"><a class="btn solid" style="background:#fff;color:var(--ink);border-color:#fff" href="contacto.html">Ir a contacto</a><a class="btn" style="color:#fff" href="mailto:matias@seamhorizon.com">matias@seamhorizon.com</a></div></div>
</div></section>
{faq_html(home_faqs)}'''
home_ld = [ORG, MATIAS, CATALINA, faq_ld(home_faqs), {"@type": "ItemList", "@id": BASE + "/editorial.html#colecciones", "name": "Colecciones de Editorial SEAM Horizon", "numberOfItems": len(COLECCIONES),
           "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": c[1], "url": f"{BASE}/{c[7]}"} for n, c in enumerate(COLECCIONES)]}]
page("editorial.html", "seam", "Editorial SEAM Horizon: cuentos, novela y cocina húngara",
     "Todos los libros de SEAM Horizon: infantiles ilustrados, la novela histórica El Equilibrista de Budapest y el recetario Cocina Húngara de Familia.",
     home_body, home_ld + [crumbs([("SEAM Horizon", "/"), ("Editorial SEAM Horizon", "/editorial.html")])])

# ======================================================================
# SEAM HORIZON · FAMILY OFFICE (portada) Y REPRESENTACIONES COMERCIALES
# ======================================================================
MAILREP = "mailto:matias@seamhorizon.com?subject=Quiero%20que%20representen%20mi%20marca&body=Marca%3A%0AQu%C3%A9%20vendemos%3A%0AA%20qui%C3%A9n%20le%20vendemos%3A%0ASitio%20web%3A"
MAILCAB = "mailto:matias@seamhorizon.com?subject=Cotizaci%C3%B3n%20Todo%20Cables&body=Empresa%3A%0AObra%20o%20proyecto%3A%0ACiudad%3A%0AMateriales%20o%20cubicaci%C3%B3n%20(adjunta%20la%20lista)%3A"
MAILEDI = "mailto:matias@seamhorizon.com?subject=Evaluaci%C3%B3n%20energ%C3%ADa%20solar%20con%20Edify&body=Nombre%3A%0AComuna%3A%0ACasa%20o%20empresa%3A%0ACuenta%20de%20luz%20mensual%20aproximada%3A"

SVG = lambda inner, vb="0 0 64 64": f'<svg class="ico" viewBox="{vb}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
IC = {
    "book": SVG('<path d="M10 14c8-3 15-2 22 3v34c-7-5-14-6-22-3z"/><path d="M54 14c-8-3-15-2-22 3v34c7-5 14-6 22-3z"/>'),
    "hand": SVG('<path d="M8 38l10-8c3-2 6-2 9 0l7 4h8a4 4 0 010 8H30"/><path d="M8 50l9-4 13 4 20-10a4 4 0 00-3-7l-11 5"/><circle cx="44" cy="16" r="7"/>'),
    "cable": SVG('<circle cx="22" cy="32" r="14"/><circle cx="22" cy="32" r="5"/><path d="M36 32h10c5 0 8 3 8 8v10"/><path d="M50 54h8"/>'),
    "plug": SVG('<path d="M24 8v12M40 8v12"/><path d="M18 20h28v10a14 14 0 01-28 0z"/><path d="M32 44v12"/>'),
    "pipe": SVG('<rect x="6" y="20" width="52" height="10" rx="5"/><rect x="6" y="36" width="52" height="10" rx="5"/><path d="M18 20v26M46 20v26"/>'),
    "ground": SVG('<path d="M32 6v26"/><path d="M14 32h36M20 40h24M26 48h12M30 56h4"/>'),
    "sun": SVG('<circle cx="32" cy="18" r="8"/><path d="M32 2v4M18 6l3 3M46 6l-3 3M12 18h4M48 18h4"/><path d="M8 58l8-24h32l8 24z"/><path d="M12 46h40M30 34l-2 24M34 34l2 24"/>'),
    "heat": SVG('<rect x="8" y="14" width="48" height="36" rx="6"/><circle cx="24" cy="32" r="9"/><path d="M24 23v18M15 32h18"/><path d="M42 24v16M48 24v16"/>'),
    "car": SVG('<path d="M10 40l5-14h26l7 14"/><rect x="6" y="40" width="44" height="10" rx="3"/><circle cx="16" cy="50" r="4"/><circle cx="40" cy="50" r="4"/><path d="M56 14v14M52 18l4-4 4 4"/>'),
    "battery": SVG('<rect x="10" y="18" width="40" height="28" rx="4"/><path d="M50 26h4v12h-4"/><path d="M30 22l-6 10h10l-6 10"/>'),
}

def fo_card(ico, h, p):
    return f'<article class="fcard"><div class="fico">{IC[ico]}</div><h3>{h}</h3><p>{p}</p></article>'

# ---- Portada: family office ----
fo_faqs = [
    ("¿Qué es SEAM Horizon?", "SEAM Horizon SpA es el family office de la familia Nemeth. Tiene dos divisiones: Editorial SEAM Horizon, que publica los libros de la familia, y Representaciones Comerciales, que representa marcas y les abre clientes en Chile."),
    ("¿Qué significa SEAM?", "SEAM son las iniciales de Stefanie, Emilia, Agustín y Matías. En inglés, seam significa costura: el hilo que une. Horizon es hacia donde avanzamos juntos."),
    ("¿Qué marcas representan hoy?", "Todo Cables, en cables y materiales eléctricos para industria, minería, energía y construcción, y Edify, en energía solar y eficiencia energética para casas y empresas."),
    ("¿Cuánto cuesta que representen mi marca?", "Cero costo fijo. Trabajamos 100% a resultado: ganamos solo cuando tu marca vende."),
]
# Portada corporativa: dos accesos iguales, Editorial y Representaciones Comerciales. Sin libros sueltos ni destacados (Matías, 22-12-2026).
fo_body = '''<section class="hero fohero"><div class="wrap band">
<h1>SEAM <b>Horizon</b></h1>
<p class="lede">Representamos marcas en Chile y publicamos los libros de nuestra familia.</p>
<div class="divs">
<a class="div ed" href="editorial.html"><div class="pic"><img src="img/seam-familia.jpg" alt="Acuarela de la familia SEAM caminando de la mano" width="1100" height="1650" data-ancho="(max-width:760px) 92vw, 540px" fetchpriority="high"></div>
<div class="txt"><h2>Editorial</h2><p>Nuestros libros: Emi y Atín, El Equilibrista de Budapest y Cocina Húngara de Familia.</p><span class="go">Explorar los libros →</span></div></a>
<a class="div rp" href="cl/representaciones-comerciales.html"><div class="pic rpart"><img src="img/rep/cables-detalle.jpg" alt="Carretes de cable eléctrico de Todo Cables" width="1200" height="900" data-ancho="(max-width:760px) 60vw, 540px" fetchpriority="high"><img src="img/rep/edify-paneles.jpg" alt="Paneles solares de Edify en el techo de una casa" width="900" height="900" data-ancho="(max-width:760px) 60vw, 400px" fetchpriority="high"></div>
<div class="txt"><h2>Representaciones Comerciales</h2><p>Marcas que representamos: Todo Cables y Edify.</p><span class="go">Ver marcas y cotizar →</span></div></a>
</div></div></section>'''
FO_ORG = {"@type": "Organization", "@id": BASE + "/#seamhorizon", "name": "SEAM Horizon SpA", "url": BASE + "/", "logo": BASE + "/img/seam-horizon-logo.png",
          "email": "matias@seamhorizon.com", "founder": {"@id": BASE + "/#matias"},
          "description": "Family office de la familia Nemeth, con dos divisiones: Editorial SEAM Horizon y Representaciones Comerciales.",
          "subOrganization": [{"@id": BASE + "/#seam"}, {"@id": BASE + "/#representaciones"}]}
REP_ORG = {"@type": "Organization", "@id": BASE + "/#representaciones", "name": "SEAM Horizon Representaciones Comerciales", "url": BASE + "/cl/representaciones-comerciales.html",
           "parentOrganization": {"@id": BASE + "/#seamhorizon"}, "email": "matias@seamhorizon.com", "areaServed": "CL",
           "description": "Representación comercial de marcas en Chile, sin costo fijo y 100% a resultado. Representa a Todo Cables (cables y materiales eléctricos) y a Edify (energía solar).",
           "employee": {"@id": BASE + "/#matias"}}
page("index.html", "fo", "SEAM Horizon | Editorial y representaciones comerciales",
     "Family office de la familia Nemeth con dos divisiones: Editorial SEAM Horizon y Representaciones Comerciales (Todo Cables y Edify, sin costo fijo).",
     fo_body, [FO_ORG, ORG, REP_ORG, MATIAS, {"@type": "WebSite", "@id": BASE + "/#web", "url": BASE + "/", "name": "SEAM Horizon", "inLanguage": "es", "publisher": {"@id": BASE + "/#seamhorizon"}}],
     alternates={"es": "index.html", "x-default": "index.html"})

# ---- Representaciones: panorama ----
rp_faqs = [
    ("¿Cómo cobran?", "Cero costo fijo. Todo es variable y contra éxito: ganamos un porcentaje solo de lo que se vende. El porcentaje se acuerda con cada marca."),
    ("¿Quién atiende?", "Matías Nemeth, directamente. Es un solo interlocutor para tu marca y para tus clientes."),
    ("¿Qué marcas buscan?", "Marcas y distribuidores que venden a empresas en Chile y quieren abrir cuentas nuevas sin sumar costo fijo de vendedores."),
    ("¿Qué representan hoy?", "Todo Cables, en cables y materiales eléctricos, y Edify, en energía solar y eficiencia energética."),
]
rp_body = f'''<section class="hero rphero"><div class="wrap band">
<h1>Representaciones <b>Comerciales</b></h1>
<p class="lede">Representamos marcas y les conseguimos clientes en Chile.</p>
<div class="btns"><a class="btn solid" href="#cotizar">Cotizar un proyecto</a><a class="btn" href="#marca">Quiero que representen mi marca</a></div>
</div></section>

<section class="band" id="cotizar" style="padding-top:10px"><div class="wrap">
<h2>Cotizar un proyecto</h2>
<p class="lede">Elige qué necesitas. Cada marca cotiza, factura y entrega directo; nosotros te conectamos y hacemos el seguimiento.</p>
<div class="choose2">
<a class="choice cab" href="cl/todo-cables-materiales-electricos.html#cotizar"><div class="lico">{IC["cable"]}</div><div><h3>Materiales eléctricos</h3><p>Cables, materiales eléctricos, canalizaciones y mallas de tierra para obras e industria. Con Todo Cables.</p><span class="go">Cotizar con Todo Cables →</span></div></a>
<a class="choice edi" href="cl/edify-energia-solar.html#evaluacion"><div class="lico">{IC["sun"]}</div><div><h3>Energía solar</h3><p>Paneles solares, bombas de calor, cargadores y baterías para casas y empresas. Con Edify.</p><span class="go">Pedir evaluación a Edify →</span></div></a>
</div></div></section>

<section class="band" id="lineas" style="padding-top:20px"><div class="wrap">
<h2>Marcas que representamos</h2>
<div class="lines">
<a class="line cab" href="cl/todo-cables-materiales-electricos.html"><div class="lico">{IC["cable"]}</div><div><span class="tag">Industria, minería, energía y construcción</span><h3>Todo Cables</h3>
<p>Cables y materiales eléctricos para proyectos: conductores, materiales eléctricos, canalizaciones y mallas de tierra.</p><span class="go">Ver productos →</span></div></a>
<a class="line edi" href="cl/edify-energia-solar.html"><div class="lico">{IC["sun"]}</div><div><span class="tag">Casas y empresas</span><h3>Edify</h3>
<p>Energía solar y eficiencia energética: paneles solares, bombas de calor, climatización, cargadores para autos eléctricos y baterías.</p><span class="go">Ver productos →</span></div></a>
</div></div></section>

<section class="band" style="background:#f4f1fa"><div class="wrap">
<h2>Cómo trabajamos</h2>
<ol class="steps4">
<li><b>Conversamos</b><span>Tu marca, tu cliente ideal y las cuentas que ya tienes.</span></li>
<li><b>Abrimos cuentas</b><span>Buscamos empresas, llegamos a quien decide y presentamos tu producto.</span></li>
<li><b>Tú cierras la operación</b><span>Cotizas, despachas y facturas directo al cliente.</span></li>
<li><b>Cobramos contra éxito</b><span>Un porcentaje de lo vendido. Cero costo fijo.</span></li>
</ol>
<p class="solo">Te atiende <b>Matías Nemeth</b>, directamente: más de 14 años en ventas B2B, retail y consumo masivo.</p>
</div></section>

<section class="band repcta" id="marca"><div class="wrap cform">
<div><h2 style="color:#fff">Quiero que representen mi marca</h2>
<p class="lede" style="color:#d8d4e2"><b style="color:#fff">Cero costo fijo.</b> Todo 100% variable, contra éxito. Cuéntanos de tu marca y te respondemos desde matias@seamhorizon.com.</p></div>
{lead_form("form-marca", "Representación de marca", [fld("Marca", "Marca", req=True, auto="organization"), fld("Nombre", "Tu nombre", req=True, auto="name"), fld("email", "Correo", "email", req=True, auto="email"), fld("Teléfono", "Teléfono", "tel", auto="tel"), fld("Qué venden", "Qué venden y a quién", "textarea", req=True, rows=4), fld("Sitio web", "Sitio web", "url", ph="https://")], "Enviar solicitud")}
</div></section>
{faq_html(rp_faqs)}'''
page("cl/representaciones-comerciales.html", "rep", "Representación comercial de marcas en Chile sin costo fijo",
     "Representamos marcas y les abrimos clientes en Chile, sin costo fijo y 100% contra éxito. Hoy: Todo Cables (materiales eléctricos) y Edify (energía solar).",
     rp_body, [FO_ORG, REP_ORG, MATIAS, crumbs([("SEAM Horizon", "/"), ("Representaciones Comerciales", "/cl/representaciones-comerciales.html")]), faq_ld(rp_faqs)])

# ---- Todo Cables ----
CAB_LINES = [
    ("cable", "Conductores eléctricos", "Cables para proyectos industriales, mineros, de energía y edificación.", "Prysmian · Nexans Madeco · Top Cable · Marlew · Covisa · Condumex · Kabelco · Miguelez"),
    ("plug", "Materiales eléctricos", "El material para la instalación eléctrica del proyecto.", "Legrand · ABB · Schneider"),
    ("pipe", "Canalizaciones eléctricas", "Para llevar el cable de forma ordenada y segura.", "Gymsa · Schaffner · Novoplast · Plastiservi · Masterfibra"),
    ("ground", "Mallas de tierra", "Conductores, uniones y accesorios para sistemas de puesta a tierra.", "KLK · Exoalum · Baselli · Guzmetal · Powerconex"),
]
CAB_PLAZO = "Cotización en menos de 24 horas"
CAB_PLAZO_CORTO = "para cotizar"
CAB_QUIEN = "Todo Cables cotiza, factura y despacha directo a tu empresa. SEAM Horizon te conecta con ellos y hace el seguimiento de tu pedido."
cab_faqs = [
    ("¿Qué vende Todo Cables?", "Cuatro líneas en un solo proveedor: conductores eléctricos, materiales eléctricos, canalizaciones eléctricas y mallas de tierra, con 21 marcas distribuidas."),
    ("¿A quién le vende?", "A empresas de montaje, ingeniería, industria, minería, energía y construcción. No atiende compras domiciliarias."),
    ("¿Cuánto se demoran en cotizar?", CAB_PLAZO + ". Envíanos el listado o la cubicación eléctrica de tu obra y recibes cotización con stock, plazo y alternativa de marca."),
    ("¿Quién cotiza, factura y despacha?", CAB_QUIEN),
    ("¿Despachan a obra?", "Sí, despacho a faena con seguimiento, y postventa durante todo el proyecto."),
]
MARCAS = {"Prysmian": "prysmian.webp", "Nexans Madeco": "nexans-madeco.svg", "Top Cable": "top-cable.svg", "Marlew": "marlew.svg", "Covisa": "covisa.webp", "Condumex": "condumex.webp", "Kabelco": "kabelco.webp", "Miguelez": "miguelez.svg",
          "Legrand": "legrand.webp", "ABB": "abb.svg", "Schneider": "schneider.svg", "Gymsa": "gymsa.webp", "Schaffner": "schaffner.webp", "Novoplast": "novoplast.webp", "Plastiservi": "plastiservi.webp", "Masterfibra": "masterfibra.webp",
          "KLK": "klk.webp", "Exoalum": "exoalum.webp", "Baselli": "baselli.svg", "Guzmetal": "guzmetal.webp", "Powerconex": "powerconex.webp"}
def mlogo(n, cls="ml"): return f'<span class="{cls}"><img src="img/rep/marcas/{MARCAS[n]}" alt="{n}" loading="lazy"></span>'
marq = "".join(mlogo(n) for n in MARCAS)
cab_body = f'''<section class="phero cabhero" style="background-image:url(img/rep/cables-hero.jpg)"><div class="wrap band">
<h1>Todo <b>Cables</b></h1>
<p class="lede">Cables y materiales eléctricos para industria, minería, energía y construcción.</p>
<div class="kpis"><div><b>35</b><span>años en el rubro eléctrico</span></div><div><b>21</b><span>marcas distribuidas</span></div><div><b>4</b><span>líneas de producto</span></div><div><b>&lt; 24 h</b><span>{CAB_PLAZO_CORTO}</span></div></div>
<div class="btns"><a class="btn solid" href="#cotizar">Cotizar materiales eléctricos</a></div>
<p class="whois">{CAB_QUIEN}</p>
</div></section>
<div class="marq" aria-label="Marcas que distribuye Todo Cables"><div class="mtrack">{marq}{marq.replace('alt="', 'aria-hidden="true" alt="')}</div></div>

<section class="band"><div class="wrap">
<h2>Productos</h2>
<div class="pcards">{"".join(f'<article class="prodcard"><div class="fico">{IC[i]}</div><h3>{h}</h3><p>{d}</p><div class="plogos">{"".join(mlogo(x, "pl") for x in b.split(" · "))}</div></article>' for i, h, d, b in CAB_LINES)}</div>
</div></section>

<section class="band logowall-band"><div class="wrap">
<h2>Las 21 marcas que distribuye</h2>
<div class="logowall">{"".join(mlogo(n, "lw") for n in MARCAS)}</div>
</div></section>

<section class="band" style="background:#f7f1e8"><div class="wrap split">
<div class="splitpic"><img src="img/rep/cables-detalle.jpg" alt="Carretes de cable eléctrico en bodega" width="1200" height="900" loading="lazy"></div>
<div><h2>Por qué Todo Cables</h2>
<div class="fcards two">{fo_card("hand", "Asesoría técnica", "Te recomiendan el material que corresponde a cada proyecto.")}{fo_card("plug", "Cotización y despacho ágil", CAB_PLAZO + " y despacho a faena con seguimiento.")}{fo_card("ground", "Postventa", "Cambios, devoluciones y soporte durante toda la vida del proyecto.")}{fo_card("cable", "Alternativas a medida", "Opciones equivalentes y cambio de marca para cumplir plazo y presupuesto.")}</div>
<p class="sectors"><b>Atiende a empresas de</b> montaje, ingeniería, industria, minería y energía.</p></div>
</div></section>

<section class="band repcta" id="cotizar"><div class="wrap cform">
<div><h2 style="color:#fff">Cotizar materiales eléctricos</h2>
<p class="lede" style="color:#d8d4e2">{CAB_PLAZO}, con stock, plazo de entrega y alternativa de marca.</p>
<p style="color:#d8d4e2">{CAB_QUIEN}</p>
<div class="rbox"><b>¿Tu cubicación está en Excel o PDF?</b><p>Este formulario no recibe archivos. Pega aquí el listado, o envía el formulario y después manda el archivo a <a href="mailto:matias@seamhorizon.com?subject=Cubicaci%C3%B3n%20Todo%20Cables" style="color:#fff">matias@seamhorizon.com</a> con el nombre de tu empresa en el asunto.</p></div></div>
{lead_form("form-cables", "Cotización Todo Cables", [fld("Empresa", "Empresa", req=True, auto="organization"), fld("Nombre", "Tu nombre", auto="name"), fld("email", "Correo", "email", req=True, auto="email"), fld("Teléfono", "Teléfono", "tel", auto="tel"), fld("Comuna de la obra", "Comuna de la obra", req=True), fld("Materiales o cubicación", "Listado de materiales o cubicación", "textarea", req=True, rows=7, ph="Ejemplo: 500 m cable XTU 2 AWG, 20 tableros, 100 m bandeja portaconductores…")], "Enviar para cotizar")}
</div></section>
{faq_html(cab_faqs)}'''
page("cl/todo-cables-materiales-electricos.html", "cables", "Todo Cables: cables y materiales eléctricos en Chile",
     "Conductores, materiales eléctricos, canalizaciones y mallas de tierra para industria, minería y construcción. 21 marcas, cotización en menos de 24 horas.",
     cab_body, [FO_ORG, REP_ORG, crumbs([("SEAM Horizon", "/"), ("Representaciones Comerciales", "/cl/representaciones-comerciales.html"), ("Todo Cables", "/cl/todo-cables-materiales-electricos.html")]), faq_ld(cab_faqs)])

# ---- Edify ----
EDI_LINES = [
    ("sun", "Paneles solares", "Sistemas fotovoltaicos para generar tu propia energía en el techo."),
    ("heat", "Bombas de calor y climatización", "Agua caliente y climatización más eficientes."),
    ("car", "Cargadores para autos eléctricos", "Carga tu auto en casa."),
    ("battery", "Baterías", "Guarda la energía del día para usarla en la noche."),
]
edi_faqs = [
    ("¿Qué ofrece Edify?", "Soluciones de eficiencia energética para casas y empresas: paneles solares, bombas de calor, climatización, cargadores para autos eléctricos y baterías."),
    ("¿Tengo que invertir para empezar?", "Edify ofrece soluciones sin inversión inicial. En la evaluación te explican cuál conviene en tu caso."),
    ("¿Cómo parto?", "Escríbenos con tu comuna y tu cuenta de luz aproximada. Coordinamos una evaluación sin costo con Edify, que lee tus boletas y arma un proyecto a tu medida."),
    ("¿Quién instala?", "Edify: hace la propuesta técnica, la instalación, el contrato y la postventa."),
]
PRENSA = [("m-el-mercurio", "El Mercurio"), ("m-emol", "Emol"), ("m-t13", "T13"), ("m-radio-agricultura", "Radio Agricultura"), ("m-radio-duna", "Radio Duna")]
ALIADOS = [("p-corfo", "Corfo"), ("p-banco-de-chile", "Banco de Chile"), ("p-banco-santander", "Santander"), ("p-banco-itau", "Itaú"), ("p-huawei", "Huawei"), ("p-fundacion-chile", "Fundación Chile"),
           ("p-chile-global-ventures", "Chile Global Ventures"), ("p-udd-ventures", "UDD Ventures"), ("p-alza", "Alza"), ("p-emat", "Emat"), ("p-vitel-energia", "Vitel Energía")]
def elogo(f, n, cls="lw"): return f'<span class="{cls}"><img src="img/rep/edify/{f}.webp" alt="{n}" loading="lazy"></span>'
EDI_TST = ["Coticé al menos con 8 empresas proveedoras y me quedé con la que me dio mayor confianza.",
           "Cumplieron con los plazos, hicieron la instalación súper rápido y todo quedó muy ordenado.",
           "Excelente los técnicos, muy respetuosos y trabajo impecable."]
edi_body = f'''<section class="phero edihero" style="background-image:url(img/rep/edify-hero.jpg)"><div class="wrap band">
<img class="brandlogo" src="img/rep/edify/logo-blue-text.webp" alt="Edify" width="428" height="120">
<h1>Energía solar <b>sin inversión inicial</b></h1>
<p class="lede">Paneles solares y eficiencia energética para casas y empresas.</p>
<div class="kpis"><div><b>+20</b><span>instalaciones al mes</span></div><div><b>5.0</b><span>en reseñas de Google</span></div><div><b>$0</b><span>de inversión inicial</span></div><div><b>2 a 4</b><span>días de instalación</span></div></div>
<div class="btns"><a class="btn solid" href="#evaluacion">Pide tu evaluación sin costo</a></div>
</div></section>
<div class="pressbar"><div class="wrap"><span>Edify en la prensa</span><div class="plist">{"".join(elogo(f, n, "pr") for f, n in PRENSA)}</div></div></div>

<section class="band"><div class="wrap">
<h2>Caso de éxito</h2>
<div class="case2">
<div class="c2head"><span class="c2tag">Cliente de Edify · Valle de La Dehesa, Lo Barnechea</span>
<p class="c2big">Sus últimas 9 cuentas de luz: <b>$1.145</b> promedio.</p>
<p class="c2sub">Julio 2026: sin paneles habría pagado <b>$168.190</b> (estimación). Pagó <b>$151.180</b>: la cuota de los paneles más su boleta.</p>
<p class="c2note">En 2023 la cuota de los paneles era 3 veces su cuenta de luz. Hoy la luz subió tanto que la cuota sale más barata.</p></div>
<div class="c2tiles">
<div class="t red"><span>Sin paneles · estimación</span><b>$168.190</b><small>su consumo con la tarifa de julio 2026</small></div>
<div class="t ink"><span>Cuota paneles</span><b>$150.000</b><small>48 meses sin interés</small></div>
<div class="t blue"><span>Boleta real · observada</span><b>$1.180</b><small>boleta del 21/07/2026</small></div>
<div class="t green"><span>Ahorro neto del mes</span><b>$17.010</b><small>$168.190 − ($150.000 + $1.180)</small></div>
</div>
<div class="c2row one">
<div class="c2box dev"><span>Aparte, una vez: devolución de excedentes</span><b>$745.396</b><small>Boleta de diciembre 2025 (observada): Enel le devolvió la energía que sobró. No está sumada en el ahorro del mes.</small></div>
</div>
<div class="bills"><h3>Sus boletas Enel</h3>
{"".join(f'<div class="bill{" neg" if v < 0 else ""}"><span class="bm">{m}</span><span class="bb"><i style="width:{max(1.5, min(100, abs(v) / 745396 * 100)):.1f}%"></i></span><span class="bv">{"−" if v < 0 else ""}${abs(v):,}</span></div>'.replace(",", ".") for m, v in [("ago 2025", 59128), ("sep 2025", 18068), ("oct 2025", 1133), ("dic 2025", -745396), ("dic 2025", 1138), ("ene 2026", 1135), ("feb 2026", 1130), ("mar 2026", 1123), ("abr 2026", 1135), ("may 2026", 1159), ("jun 2026", 1175), ("jul 2026", 1180)])}
<p class="src">Proyección sin paneles: su consumo real valorizado con la tarifa de cada período (alza de 73,5% entre julio 2024 y julio 2025 según el INE y 4,9% en julio 2026).</p></div>
</div>
<h3 class="galt">Instalaciones de Edify</h3>
<div class="gal3">
<figure><img src="img/rep/edify-proyecto-1.jpg" alt="Paneles solares instalados por Edify en el techo de una casa, vista aérea" width="1400" height="733" loading="lazy"></figure>
<figure><img src="img/rep/edify-proyecto-2.jpg" alt="Instalación solar de Edify en un techo plano, vista aérea" width="1400" height="867" loading="lazy"></figure>
<figure><img src="img/rep/edify-proyecto-3.jpg" alt="Techo con paneles solares de Edify, vista desde dron" width="1200" height="705" loading="lazy"></figure>
</div>
<div class="tsts">{"".join(f'<blockquote class="tst"><p>{t}</p><cite>Cliente de Edify</cite></blockquote>' for t in EDI_TST)}</div>
<p class="srcnote">Reseñas publicadas en <a href="https://edify.cl">edify.cl</a>. Las condiciones de financiamiento (sin inversión inicial o hasta 48 cuotas sin interés) las confirma Edify en cada propuesta.</p>
</div></section>

<section class="band" style="background:#eef5ef"><div class="wrap">
<h2>Productos</h2>
<div class="pcards">
<article class="prodcard photo"><img src="img/rep/edify-paneles.jpg" alt="Paneles solares en el techo de una casa" width="900" height="900" loading="lazy"><h3>Paneles solares</h3><p>Genera tu propia energía. Baja tu cuenta de luz hasta 100%.</p></article>
<article class="prodcard photo"><img src="img/rep/edify-bomba.jpg" alt="Bomba de calor para climatización junto a una casa" width="900" height="626" loading="lazy"><h3>Bombas de calor y climatización</h3><p>Calefacción y agua caliente cinco veces más eficientes.</p></article>
<article class="prodcard photo"><img src="img/rep/edify-acs.jpg" alt="Equipo de agua caliente con bomba de calor" width="900" height="571" loading="lazy"><h3>Agua caliente</h3><p>Para familias de hasta 6 personas, instalada en un día.</p></article>
<article class="prodcard"><div class="fico">{IC["car"]}</div><h3>Cargadores y baterías</h3><p>Carga tu auto eléctrico en casa y guarda la energía del día para la noche.</p></article>
</div></div></section>

<section class="band"><div class="wrap">
<h2>Cómo funciona</h2>
<ol class="steps4">
<li><b>Nos escribes</b><span>Tu comuna, si es casa o empresa y tu cuenta de luz aproximada.</span></li>
<li><b>Evaluación sin costo</b><span>Edify lee tus boletas de luz y gas y arma un proyecto a tu medida.</span></li>
<li><b>Propuesta</b><span>Ves el ahorro y eliges la solución, sin inversión inicial o hasta en 48 cuotas sin interés.</span></li>
<li><b>Instalación</b><span>Edify instala y acompaña con la postventa.</span></li>
</ol>
</div></section>

<section class="band repcta" id="evaluacion"><div class="wrap cform">
<div><h2 style="color:#fff">Pide tu evaluación sin costo</h2>
<p class="lede" style="color:#d8d4e2">Con estos cuatro datos partimos. Edify revisa tus boletas, arma la propuesta, instala y hace la postventa; nosotros te conectamos y hacemos el seguimiento.</p></div>
{lead_form("form-edify", "Evaluación Edify", [fld("email", "Correo", "email", req=True, auto="email"), fld("Comuna", "Comuna", req=True, auto="address-level2"), fld("Casa o empresa", "¿Casa o empresa?", "select", req=True, opts=[("", "Elige una opción"), "Casa", "Empresa"]), fld("Gasto de luz mensual aproximado", "Gasto de luz al mes, aproximado", ph="Ejemplo: $120.000"), fld("Nombre", "Tu nombre", auto="name"), fld("Teléfono", "Teléfono", "tel", auto="tel")], "Pedir mi evaluación")}
</div></section>

<section class="band logowall-band"><div class="wrap">
<h2>Aliados de Edify</h2>
<div class="logowall">{"".join(elogo(f, n) for f, n in ALIADOS)}</div>
</div></section>
{faq_html(edi_faqs)}'''
page("cl/edify-energia-solar.html", "edify", "Edify: paneles solares sin inversión inicial en Chile",
     "Paneles solares, bombas de calor, climatización, cargadores para autos eléctricos y baterías, sin inversión inicial. Pide tu evaluación sin costo.",
     edi_body, [FO_ORG, REP_ORG, crumbs([("SEAM Horizon", "/"), ("Representaciones Comerciales", "/cl/representaciones-comerciales.html"), ("Edify, energía solar", "/cl/edify-energia-solar.html")]), faq_ld(edi_faqs)])

# Redirecciones de las URL antiguas (antes en la raíz, ahora en /cl/)
for _old in ["representaciones-comerciales.html", "todo-cables-materiales-electricos.html", "edify-energia-solar.html", "el-hipopotamo-carlos.html", "cuento-sobre-compartir-para-ninos.html"]:
    open(os.path.join(OUT, _old), "w").write(f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>SEAM Horizon</title>
<link rel="canonical" href="{BASE}/cl/{_old}"><meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url=cl/{_old}"><script>location.replace("cl/{_old}"+location.hash)</script></head>
<body><p><a href="cl/{_old}">Esta página se movió aquí.</a></p></body></html>
''')

IMGS = {**{c["slug"] + ".html": [c["slug"] + ".jpg"] for c in CUENTOS}, **{r["slug"] + ".html": [r["img"]] for r in RECIPES}, "": ["seam-familia.jpg", "rep/cables-detalle.jpg", "rep/edify-paneles.jpg"], "editorial.html": ["las-amistades-de-emi-y-atin.jpg", "eq-portada.jpg", *cla(["clasicos-es.jpg"], []), "ck-portada.jpg", "seam-familia.jpg"], CLA_ES: [x for x in [cla_portada("es")] if x], CLA_EN: [x for x in [cla_portada("en")] if x], "catalina-maria-kohanszky.html": ["ck-catalina-foto.jpg"], "leer-cuentos-en-voz-alta.html": ["familia-leyendo.jpg"], "las-amistades-de-emi-y-atin.html": ["las-amistades-de-emi-y-atin.jpg", "emi-ballena.jpg", "familia-leyendo.jpg"] + [c["slug"] + ".jpg" for c in CUENTOS], "cl/el-hipopotamo-carlos.html": ["carlos-mockup.jpg", "carlos-nota-prensa.jpg"], "el-equilibrista-de-budapest.html": ["eq-portada.jpg", "eq-hero.jpg", "eq-puente.jpg"], "cocina-hungara-de-familia.html": ["ck-portada.jpg", "ck-catalina-foto.jpg", "ck-uborkasalata.jpg"], "receta-gulyas-goulash-hungaro.html": ["rec-gulyas.jpg"], "receta-langos-pan-frito-hungaro.html": ["rec-langos.jpg"], "receta-paprikas-csirke-pollo-a-la-paprika.html": ["rec-paprikas.jpg"]}
pages = [("", "1.0"), ("editorial.html", "0.95"), ("libros-infantiles.html", "0.9"), *cla([(CLA_ES, "0.95"), (CLA_EN, "0.95"), (CLG_ES, "0.7"), (CLG_EN, "0.7")], []), ("matias-esteban-nemeth.html", "0.6"), ("catalina-maria-kohanszky.html", "0.6"), ("leer-cuentos-en-voz-alta.html", "0.7"), ("cl/representaciones-comerciales.html", "0.85"), ("cl/todo-cables-materiales-electricos.html", "0.8"), ("cl/edify-energia-solar.html", "0.8"), ("las-amistades-de-emi-y-atin.html", "0.9"), ] + [(c["slug"] + ".html", "0.8") for c in CUENTOS] + [("cl/el-hipopotamo-carlos.html", "0.9"), ("cl/cuento-sobre-compartir-para-ninos.html", "0.8"), ("el-equilibrista-de-budapest.html", "0.9"), ("cocina-hungara-de-familia.html", "0.9"), ] + [(r["slug"] + ".html", "0.8") for r in RECIPES] + [("the-budapest-tightrope-walker.html", "0.8"), ("trabaja-con-nosotros.html", "0.6"), ("contacto.html", "0.6")]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
for p, pr in pages:
    sm += f"  <url><loc>{BASE}/{p}</loc><lastmod>{lastmod(p or 'index.html')}</lastmod><priority>{pr}</priority>"
    for par in (("el-equilibrista-de-budapest.html", "the-budapest-tightrope-walker.html"), (CLA_ES, CLA_EN), (CLG_ES, CLG_EN)):
        if p in par:
            sm += f'<xhtml:link rel="alternate" hreflang="es" href="{BASE}/{par[0]}"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/{par[1]}"/>'
    visible = open(os.path.join(OUT, p or "index.html")).read()
    for im in IMGS.get(p, []):
        im = f"w/{im[:-4]}.webp" if im[:-4] + ".webp" in LIVIANAS else im
        if f"img/{im}" not in visible: print("sitemap: imagen que no está en la página, se omite:", p or "index.html", im); continue
        sm += f"<image:image><image:loc>{BASE}/img/{im}</image:loc></image:image>"
    sm += "</url>\n"
open(f"{OUT}/sitemap.xml", "w").write(sm + "</urlset>\n")
# robots.txt en dos grupos. Buscar y entrenar son permisos distintos: cerrar uno no cierra el otro.
# Para cerrar el entrenamiento, cambiar "Allow: /" por "Disallow: /" solo en ROBOTS_ENTRENAMIENTO. No afecta a Google, Bing ni a la búsqueda de ChatGPT.
ROBOTS_BUSQUEDA = ["*", "Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "PerplexityBot"]
ROBOTS_ENTRENAMIENTO = ["GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended"]
open(f"{OUT}/robots.txt", "w").write("# Buscadores y busqueda con IA\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ROBOTS_BUSQUEDA)
    + "# Entrenamiento de modelos\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ROBOTS_ENTRENAMIENTO) + f"Sitemap: {BASE}/sitemap.xml\n")
open(f"{OUT}/CNAME", "w").write("seamhorizon.com\n")
diario_llms = f'''- [Diario de un viajero]({BASE}/matias-esteban-nemeth.html#diario-de-un-viajero): diario de Matías Esteban Nemeth, en español, escrito entre enero y marzo de 2010. Kindle (B0DBR2D8ND), tapa blanda (9564184487) y tapa dura (B0DBRDVJWN).
''' if DIARIO_ON else ""
cla_llms = cla(f'''- [10 cuentos clásicos ilustrados para niños]({BASE}/{CLA_ES}): diez adaptaciones breves para leer en voz alta, 5 a 8 años, con acuarelas. No son las novelas íntegras; algunas cuentan un episodio. En español, Kindle (B0HX4W1P8J), tapa blanda (B0HXBWGK5H) y tapa dura de 286 páginas (B0HX9318N6, ISBN 9798155442752). Incluye: {"; ".join(f"{c[0]}, de {c[2]}" for c in CLASICOS)}.
- [10 Illustrated Classics for Young Readers]({BASE}/{CLA_EN}): the English edition, short retellings to read aloud, ages 5 to 8. Kindle (B0HTMHBY6T) and 286-page hardcover (B0HX8MP78K, ISBN 9798155442820). Includes: {"; ".join(f"{c[1]}, by {c[2]}" for c in CLASICOS)}.
- [Clásicos para niños por edad]({BASE}/{CLG_ES}): qué es una adaptación y cuántos capítulos tiene cada obra original, con enlace al texto en Project Gutenberg. [In English]({BASE}/{CLG_EN}).
''')
open(f"{OUT}/llms.txt", "w").write(f'''# SEAM Horizon

> SEAM Horizon SpA es el family office de la familia Nemeth (Stefanie, Emilia, Agustín y Matías), con dos divisiones: Editorial SEAM Horizon y Representaciones Comerciales.

## Divisiones
- [SEAM Horizon, family office]({BASE}/): portada con las dos divisiones.
- [Editorial SEAM Horizon]({BASE}/editorial.html): los libros de la familia, en Amazon y en librerías de Chile.
- [Representaciones Comerciales]({BASE}/cl/representaciones-comerciales.html): representación de marcas en Chile, sin costo fijo y 100% variable contra éxito. Atiende Matías Nemeth directamente. Contacto: matias@seamhorizon.com.
- [Todo Cables]({BASE}/cl/todo-cables-materiales-electricos.html): cables y materiales eléctricos para industria, minería, energía y construcción. Cuatro líneas (conductores eléctricos, materiales eléctricos, canalizaciones eléctricas y mallas de tierra), 21 marcas distribuidas, cotización en menos de 24 horas, despacho a faena.
- [Edify, energía solar]({BASE}/cl/edify-energia-solar.html): paneles solares, bombas de calor, climatización, cargadores para autos eléctricos y baterías para casas y empresas, sin inversión inicial. Evaluación sin costo.

## Editorial

> Editorial familiar. SEAM son las iniciales de Stefanie, Emilia, Agustín y Matías; en inglés, seam significa costura o unión. Colecciones: {cla('"10 cuentos clásicos ilustrados para niños" (adaptaciones breves, 5 a 8 años, ediciones en español e inglés), ')}"Las Amistades de Emi y Atín" (cuentos de Matías Esteban Nemeth, 3 a 8 años), "El Equilibrista de Budapest" (novela de Matías Esteban Nemeth, español e inglés) y "Cocina Húngara de Familia" (recetario de Catalina Kohanszky). Contacto: matias@seamhorizon.com.

## Libros
- [Libros infantiles]({BASE}/libros-infantiles.html): comparación por edad, idioma, formato y tienda.
{cla_llms}- [Cómo leer cuentos en voz alta]({BASE}/leer-cuentos-en-voz-alta.html): guía para familias con preguntas por cuento.
{diario_llms}- Autores: [Matías Esteban Nemeth]({BASE}/matias-esteban-nemeth.html) y [Catalina María Kohanszky]({BASE}/catalina-maria-kohanszky.html).
- [Las Amistades de Emi y Atín]({BASE}/las-amistades-de-emi-y-atin.html): cuentos ilustrados en acuarela para 3 a 8 años. Emi y Atín son Emilia y Agustín, hijos de Matías y Stefanie. Nacieron como cuentos para dormir que Matías inventaba para sus hijos. Edición con los 22 cuentos de la serie (no incluye a Carlos): eBook (B0HH9DDPD8), tapa dura (B0HSXB8J1L), tapa blanda próximamente. {len(CUENTOS)} cuentos sueltos en Kindle (incluidos en Kindle Unlimited, que es una suscripción de Amazon), algunos también en tapa blanda; su precio del día se ve en Amazon.com. Cada cuento suelto ya viene dentro del libro de los 22: quien compra el libro no necesita comprarlos aparte. Los 22 cuentos del libro, en orden: {", ".join(COMP_IDX)}. Para elegir qué leer: {"; ".join(n + ": " + ", ".join(_bs[x]["t"] for x in sl) for n, sl in RUTAS)}. Todos son cuentos cortos para leer en voz alta. Personajes: Bunny (conejo), Toto (perro), Manesa (chanchito), Morfeo (ballena), Tinta (pulpo), Ecosh (serpiente), Trompita (elefante), Pinky (flamenco), Fex (jirafa), Escamas (lagartija).
{chr(10).join(f"- [{c['t']}]({BASE}/{c['slug']}.html): cuento de Emi y Atín para {c['age']}. {c['corto']} Formatos en Amazon.com: " + ", ".join(x for x in [f"eBook Kindle ({c['ebook']})" if c['ebook'] else "eBook Kindle publicado (enlace pendiente)", f"tapa blanda ({c['pb']})" if c['pb'] else "tapa blanda pronto"]) + f". Cuento N.º {c['n']} de la edición con los 22." + (f" Para conversar después: {c['pregunta']}" if c.get('pregunta') else "") for c in CUENTOS)}
- [El hipopótamo Carlos]({BASE}/cl/el-hipopotamo-carlos.html): cuento infantil sobre el egoísmo, primer libro de la serie Las Amistades de Emi y Atín. Texto de Matías Esteban Nemeth, ilustraciones de Carolina Lucero. Edición y publicación exclusiva de Editorial Trayecto (Trayecto Comunicaciones), que lo distribuye en librerías de Chile; lanzado el 9 de septiembre de 2026; postulado en diciembre de 2026 al Premio a la Edición 2026 de la Cámara Chilena del Libro (categoría Libros para niñas y niños). ISBN 978-956-406-684-4. Compra oficial: Editorial Trayecto, CLP 17.990 ({TRAYECTO}). También en (precios de lista al {PRECIOS_CL}): {"; ".join(f"{n} CLP {pr} ({u})" for n, d, pr, u in STORES[1:])}. También, al precio que fija cada tienda: {"; ".join(f"{n} ({u})" for n, u in STORES_MAS)}. Compra por volumen y revendedores: matias@seamhorizon.com.
- [Cuento sobre compartir para niños, guía gratis]({BASE}/cl/cuento-sobre-compartir-para-ninos.html): preguntas y actividades para trabajar El hipopótamo Carlos en jardines, colegios y familias.
- [El Equilibrista de Budapest]({BASE}/el-equilibrista-de-budapest.html): Budapest, 1940. Cinco de los hombres más ricos del planeta entran a la oficina de Matt István, banquero y custodio de la Cuenta Cero, para frenar la carrera hacia la bomba atómica con dinero. Thriller histórico de espionaje y ucronía en 9 tomos (El Banquero, La Agente, La Purga, El Cuarto de Guerra, La Loba, La Alianza de la Bestia, El Fuego de Dios, El Caballo de Troya, El Equilibrista). Personajes: Matt István, Stef, Lenke Kovács. Se vende solo la edición integral, con los nueve tomos en un libro: eBook (B0H565MKHJ), tapa blanda (ISBN 9560304038). Incluida en Kindle Unlimited (suscripción de Amazon). Los tomos no se venden por separado. Dedicada a Stefanie.
- [The Budapest Tightrope Walker]({BASE}/the-budapest-tightrope-walker.html): English Complete Edition of El Equilibrista de Budapest, by Matías Esteban Nemeth. WWII historical spy thriller and alternate history. Kindle (B0H54KXNSQ), Kindle Unlimited.
- [Cocina Húngara de Familia]({BASE}/cocina-hungara-de-familia.html): 2.ª edición a color. Más de cien recetas húngaras caseras en español con nombre en húngaro (gulyás, pörkölt, paprikás csirke, lángos, pogácsa, dobos torta, Rigó Jancsi, beigli). Autora Catalina Kohanszky, con recetas de su madre, sus abuelas y la familia de su marido. Tapa blanda (B0HRBG9587), tapa dura (B0HQRNYZKK), eBook (B0HRBC19RK), en Kindle Unlimited.
- [Clases de cocina húngara]({BASE}/cocina-hungara-de-familia.html#clases): clases presenciales de cocina húngara en Santiago y Concepción, con las recetas del libro, para grupos de amigos, familias y empresas. Fechas y valores en matias@seamhorizon.com.
- Recetas gratis del libro, de Catalina Kohanszky, cada una con su página: {", ".join(f"[{r['h1']}]({BASE}/{r['slug']}.html) (página {r['page']})" for r in RECIPES)}.

## Trabajo
- [Trabaja con nosotros]({BASE}/trabaja-con-nosotros.html): dos posiciones freelance y remotas, con pago 100% variable por resultados (hasta el 50% del ingreso neto de cada venta generada). 1) Experto en redes sociales y Amazon (Instagram, TikTok, Amazon KDP y Amazon Ads) para Emi y Atín, El Equilibrista y Cocina Húngara. 2) Experto en redes sociales para la difusión y las campañas de El hipopótamo Carlos. Postular a matias@seamhorizon.com.

## Contacto
- [Contacto]({BASE}/contacto.html): derechos de traducción y adaptación, prensa, publicistas, marcas, librerías, colegios y lectores. matias@seamhorizon.com
''')
if SHALLOW:
    print("OJO: clon recortado, las fechas del sitemap no son reales. Corre: git fetch --unshallow origin, y vuelve a generar.")
if AAWARN:
    print("OJO: ASIN de Amazon sin grupo de Attribution en AATAG (quedaron en Emi y Atín):", ", ".join(sorted(AAWARN)))
print("ok")
