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

## 16-12-2026 · Enlaces por edición en todo el editorial, Futuro arriba y opiniones
- `usa_ed()`: editorial.html, las 8 fichas de cuentos y las 14 recetas usan por ASIN la misma URL con etiqueta por edición (`AATAG_ED`) que ya publican las páginas de libros. Un ASIN sin etiqueta propia sigue con la del grupo.
- Campo opcional `gancho` en `CUENTOS`: pregunta corta que va bajo el título con portada chica y botón "Ver Kindle en Amazon" (primera pantalla en celular). Hoy solo Emi viaja al futuro, que además va como cuento destacado en la serie (`#destacado`). Futuro pasa a 4 a 8 años, como su edición Kindle en Amazon.com.
- `opinion(asin)`: invitación neutral "¿Ya lo leíste? Comparte tu opinión en Amazon" a `/dp/ASIN#customerReviews`, sin etiqueta de Attribution (`data-clic="opinion"`). Está en las 8 fichas, la serie (libro de los 22), el Equilibrista ES y EN y Cocina.
- Campo opcional `en=(kindle, tapa blanda)` en `CUENTOS`: bloque "English edition" en la ficha y en los datos estructurados. Escuela (B0HVWH6VC1, B0HVZYKJK9) y Saturno (B0HTKKH167, B0HVZX1292), ASIN dados por Matías. Desde el 24-12 cada una lleva su etiqueta propia (`AATAG_WEB`).
- Ruta "La ruta de Ecosh" en `RUTAS` (Atín se convierte en Ecosh, luego Saturno); Saturno ya no sugiere volver a Atín.
- Sitemap (Macadamia, 16-12): `write_page()` compara cada página contra la versión de git (HEAD) y no contra el archivo en disco. Antes, si el build corría dos veces antes del commit, `lastmod` quedaba con la fecha del commit anterior (pasó con este cambio: 13 y 14-12 en vez de 16-12).

## 21-12-2026 · Fechas del sitemap, Kindle Unlimited y largos de títulos (Pecana)
- **Antes de correr el build, trae el historial completo:** `git fetch --unshallow origin`. En un clon recortado las fechas del sitemap salen malas. El build avisa con "OJO: clon recortado".
- `_git_date()` busca el último commit que cambió el contenido de cada página; un commit que solo cambió la versión de `styles.css?v=` ya no mueve `lastmod`.
- Kindle Unlimited: la serie, editorial y las fichas con edición en inglés dicen "los eBooks en español". Los 2 cuentos en inglés están fuera de KDP Select (visto en KDP el 19-12). Si Matías los inscribe, se puede sumar el inglés.
- Títulos hasta 60 caracteres y descripciones hasta 155 en todas las páginas del sitemap. En las fichas, si el título pasa de 60, queda "cuento de Emi y Atín".
- "Para regalar" de editorial.html: Cocina también enlaza directo a su tapa dura (B0HQRNYZKK, etiqueta por edición).

## 22-12-2026 · Libros, clásicos, compra por formato y medición (rama `mejora-libros-seo`)
- Orden de trabajo: `imagenes.py` (solo si cambia una imagen; necesita Pillow), `build.py` y `revisar.py`. Este último revisa enlaces, anclas, canonical, hreflang, sitemap, datos estructurados e imágenes. Con la ruta de otra copia del sitio (`revisar.py /ruta/main`) avisa si desapareció una URL o cambió una etiqueta de Amazon.
- Imágenes: el JPG de `img/` queda para redes, datos estructurados y sitemap. La página muestra WebP de `img/w/`, según `imagenes.json`.
- Sin precios fijos de Amazon. SEAM no figura como vendedor. Los precios de Carlos en Chile llevan fecha en `PRECIOS_CL`: revisarlos y cambiarla.
- Clásicos: ES Kindle `B0HX4W1P8J` y tapa dura `B0HX9318N6`; EN Kindle `B0HTMHBY6T` y tapa dura `B0HX8MP78K`. Índice, episodios y formatos confirmados por Matías el 22-12. Los dos Kindle llevan etiqueta propia desde el 24-12 (`AATAG_WEB`, solo web y solo Amazon.com). Los impresos siguen en `SIN_ETIQUETA` (enlace limpio). Datos en `CLASICOS`, `CLA_ED` y `CLA_T`.
- Portadas de los clásicos: `img/clasicos-es.jpg` e `img/clasicos-en.jpg`, frente de las cubiertas finales que envió Matías el 22-12, sin la franja de sangrado del borde derecho. Si cambian, ajustar `CLA_WH` y correr `imagenes.py` y `build.py`. No usar las portadas de los EPUB de prueba.
- Tapa blanda de los clásicos: la edición en español (`B0HXBWGK5H`, `CLA_TB`) está publicada desde el 22-12-2026. Su ISBN y su número de páginas no están confirmados: no escribirlos. La edición en inglés sigue en borrador: no anunciarla.
- Las ilustraciones de los clásicos se hicieron con IA: no nombrar ilustrador ni decir que son pintadas a mano. No atribuir a Matías las obras originales.
- Guía `clasicos-para-ninos-por-edad.html` / `classics-for-kids-by-age.html`: capítulos contados en Project Gutenberg el 22-12.
- `compra()` arma la tabla por formato y `selector()` el selector de tienda por país (también en las fichas de cuentos). Un enlace a otra tienda sale de `VERIFICADAS`, que solo tiene fichas abiertas por una persona en esa tienda. Nunca cambiar el dominio de un ASIN a mano. `revisar.py` falla si aparece una ficha que no está ahí.
- robots.txt separa buscadores (Googlebot, Bingbot, OAI-SearchBot) de entrenamiento (GPTBot, ClaudeBot, Google-Extended). Hoy todos pueden leer; bloquear entrenamiento es decisión de Matías y no afecta a los buscadores.
- Clics de salida: `medicion/clics.gs` trae los pasos. Mientras `CLIC_EP` esté vacío no se envía nada.
- Las URL antiguas siguen iguales. GitHub Pages no hace 301: las 5 redirecciones que ya existían son páginas con meta refresh y canonical.
- **Interruptor `CLASICOS_ON`**: en True desde el 22-12. En False desaparecen fichas, guía, menú y menciones de los clásicos.
- **Portada (`index.html`)**: regla de Matías del 22-12-2026. Exactamente dos accesos de igual tamaño, Editorial y Representaciones Comerciales, visibles en la primera pantalla. No poner libros sueltos, colecciones ni destacados ahí: el catálogo y los clásicos van en `editorial.html`.
- **Editorial (`editorial.html`)**: regla de Matías del 22-12-2026. Cuadrícula de cuatro tarjetas (Emi y Atín, El Equilibrista, Clásicos, Cocina) y después un bloque de catálogo por colección, en ese orden. Un libro es una sola ficha: idiomas y formatos van agrupados dentro (`ediciones()`), nunca como títulos distintos. Carlos va una sola vez, en Emi y Atín. Se arma en build.py después de `CUENTOS` y `RECIPES`.
- El inicio se enlaza siempre como `/` (build.py lo cambia solo). El sitemap lista solo imágenes que la página muestra; si falta una, build.py avisa y la omite.

## 24-12-2026 · Tiendas por país, tapa blanda y Diario de un viajero (rama `seo-internacional-dic24`)

- `VERIFICADAS` (build.py): 63 fichas comprobadas por Matías el 24-12. Los 17 Kindle en México, España y Reino Unido; los dos Kindle de clásicos también en Canadá, Australia, Japón y Brasil; en papel, `B0HX9318N6` y `B0HXBWGK5H` en España, `B0HX8MP78K` y `B0HXBWGK5H` en Reino Unido. Alemania, Francia, Italia, Países Bajos e India: sin comprobar.
- Las otras tiendas van con enlace limpio: las etiquetas de Attribution son solo de Amazon.com. El botón dice "Ver ficha en Amazon [país]" y el texto no promete precio ni disponibilidad. Nada redirige solo y no hay páginas por país.
- `edicion()` agrega a cada edición su ASIN, el ISBN de 13 cifras si está confirmado y las fichas de otras tiendas (`sameAs`).
- Diario de un viajero (`DIARIO`): oculto con `DIARIO_ON = False` hasta que Matías mande portada y sinopsis (decisión del 24-12). Cuando se active, va solo en la página de autor de Matías. No es una quinta colección de la editorial.
