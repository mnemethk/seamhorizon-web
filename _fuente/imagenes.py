"""Genera las copias WebP livianas de img/*.jpg en img/w/ y anota sus anchos en _fuente/imagenes.json.

Uso: python3 _fuente/imagenes.py   (necesita Pillow). Correr cada vez que se agrega o cambia una ilustración, antes de build.py.
"""
import json, os
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
IMG = os.path.join(RAIZ, "img")
CALIDAD, ANCHOS = 80, (360, 640)
# Portadas que además salen en miniatura en editorial.html
MINIATURAS = {"el-unicornio-blanco", "la-escuela-de-los-animales-amigos", "el-dia-que-conocimos-a-bunny", "emi-la-reina-de-los-mares", "emi-viaja-al-futuro", "emi-de-crucero", "ecosh-viaja-a-saturno", "el-dia-que-atin-se-convirtio-en-ecosh", "las-amistades-de-emi-y-atin", "eq-portada", "clasicos-es", "ck-portada", "carlos-portada"}
out = {}
antes = despues = 0
for sub in ("", "prev", "rep"):
    d = os.path.join(IMG, sub)
    for f in sorted(os.listdir(d)):
        if not f.endswith(".jpg") or f.startswith("og-"): continue
        src, nombre = os.path.join(d, f), os.path.join(sub, f[:-4])
        im = Image.open(src).convert("RGB")
        dst = os.path.join(IMG, "w", nombre + ".webp")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst, quality=CALIDAD, method=6)
        if os.path.getsize(dst) >= os.path.getsize(src):   # no conviene: se queda el JPG
            os.remove(dst); continue
        anchos = [im.width]
        for a in ((240,) if nombre in MINIATURAS else ()) + ANCHOS:
            if a < im.width * .85:
                im.resize((a, round(im.height * a / im.width)), Image.LANCZOS).save(dst[:-5] + f"-{a}.webp", quality=CALIDAD, method=6)
                anchos.append(a)
        out[nombre + ".webp"] = sorted(anchos)
        antes += os.path.getsize(src); despues += os.path.getsize(dst)
json.dump(out, open(os.path.join(RAIZ, "_fuente", "imagenes.json"), "w"), indent=0, sort_keys=True)
print(f"{len(out)} imágenes: {antes // 1024} KB en JPG, {despues // 1024} KB en WebP")
