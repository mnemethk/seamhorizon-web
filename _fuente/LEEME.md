# Fuente del sitio seamhorizon.com

Esta carpeta no se publica (GitHub Pages ignora las carpetas que parten con guion bajo).

- `build.py`: genera todas las páginas, el sitemap, robots.txt y llms.txt en la raíz del repositorio. Los textos, datos estructurados y etiquetas de Amazon Attribution (tabla `AATAG`) están aquí.
- `recetas.json`: índice de recetas de Cocina Húngara de Familia.
- `capturas.py`: capturas de pantalla para revisar. Uso: `python3 _fuente/capturas.py index,contacto 1366,390`. Las imágenes quedan en /tmp.

## Cómo se cambia el sitio
1. Editar `build.py` (o `styles.css` en la raíz).
2. `python3 _fuente/build.py`.
3. Revisar con `capturas.py` a 1366 y 390 de ancho.
4. `git commit` y `git push` a main. GitHub Pages publica en uno o dos minutos.

Nunca editar los .html de la raíz a mano: el generador los sobrescribe.

## Emi y Atín: un registro por cuento (desde el 6-12)
- La lista `CUENTOS` de `build.py` manda: cada cuento publicado por separado tiene ahí su slug, título, edad, sinopsis, quiénes aparecen, dónde pasa, `ebook` (ASIN del Kindle) y `pb` (ASIN de la tapa blanda). Con eso se arman el catálogo, la ficha de cada cuento (`<slug>.html` en la raíz), el sitemap, llms.txt y los datos estructurados.
- `ebook=None` o `pb=None` significa que esa edición no tiene botón. Solo se pone un ASIN visto en KDP o en un correo de KDP; nunca uno supuesto.
- Cuando sale un cuento nuevo: agregarlo a `CUENTOS` (sale solo de `SOON`) y poner su ASIN. Su número en el libro de los 22 lo calcula `COMP_IDX`, el índice real del compilado.
- Promos gratis: lista `PROMOS`, una entrada por tanda (slugs, inicio, fin, último día y texto). Cada aviso se escribe solo hasta su último día y un script lo borra fuera de fechas, así que una promo futura se puede cargar antes. Fechas en UTC: 08:00Z es medianoche del Pacífico.
- Cada botón de Amazon sale con `data-clic`, `data-libro`, `data-formato` y `data-tienda`. Un ASIN nuevo va también en `AATAG` y en `ASINFMT`; si falta, el build avisa. Desde el 12-12 las 4 páginas de libros (`PAG_ED`) usan una etiqueta por edición (`AATAG_ED`, 20 destinos del CSV de Matías); el resto del sitio sigue con la etiqueta del grupo. Un ASIN nuevo en esas páginas necesita su propia etiqueta en Attribution antes de entrar a `AATAG_ED`. Precio variable: `pv=True` en un cuento muestra "Ver precio en Amazon" en su botón Kindle del catálogo.
- El selector de idioma (EN/ES) va solo en las dos páginas de la novela (`langsw`). En el resto, un enlace descriptivo.
- Respaldo del sitio antes de este cambio: rama `respaldo-2026-12-06`.

## 13-12-2026 · Elegir cuento, regalo y fichas sin precio fijo
- Fichas de cuentos y catálogo: los botones dicen "Ver precio" (sin monto fijo, para no contradecir promos) y "Amazon.com, en español". Los datos estructurados de las fichas ya no llevan precio. Los enlaces y etiquetas de Amazon no cambiaron.
- Campos nuevos y opcionales en `CUENTOS`: `desc` (descripción propia), `pregunta` (para conversar después) y `sigue` (slug del siguiente cuento). Hoy los tienen Escuela y Ecosh (pilotos).
- `RUTAS`: bloque "¿Qué leemos esta noche?" en la página de la serie. Solo cuentos con ficha; temas tomados del título y la sinopsis publicada.
- Página de la serie: bloque "El libro de los 22, para regalar" con la lista de `COMP_IDX`. Editorial: lista `.intent` con tres entradas por intención.

## 14-12-2026 · Promos también para Countdown y las páginas de la novela
- `PROMOS`, `promo_html()` y `PROMOJS` ahora están arriba en `build.py` (antes de las páginas), para usarlos también en `el-equilibrista-de-budapest.html` y `the-budapest-tightrope-walker.html`. En esas dos páginas el slug es el nombre de la página sin `.html`.
- `PROMOS` sirve para días gratis y para Kindle Countdown: el texto dice cuál es. Cargados: Emi viaja al futuro gratis 18 al 20-12 y 26 al 27-12; Countdown del Equilibrista ES y EN a USD 0,99 del 2-1-2027 al 5-1-2027 (08:00 hora del Pacífico = 16:00Z). Todo según Kaki, REPORTES 14-12.
- El libro de los 22 en tapa dura (B0HSXB8J1L) tiene enlace directo en el bloque "para regalar" de la serie y en "Para regalar" de editorial.html.
