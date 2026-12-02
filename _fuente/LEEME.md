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
