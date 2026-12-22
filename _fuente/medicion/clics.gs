/**
 * Clics de salida de seamhorizon.com, por tienda, libro y formato.
 * Guarda una fila por clic en la hoja "clics". No guarda IP, correo ni cookies.
 * Un clic NO es una venta: las ventas se ven en KDP, Attribution o la librería.
 *
 * Instalación (gratis, la hace el dueño de la cuenta Google):
 * 1. Crear una planilla nueva. Extensiones > Apps Script. Pegar este archivo.
 * 2. Implementar > Nueva implementación > Aplicación web.
 *    Ejecutar como: yo. Quién tiene acceso: cualquier persona.
 * 3. Copiar la dirección que termina en /exec y ponerla en CLIC_EP de _fuente/build.py.
 * 4. python3 _fuente/build.py y revisar un clic de prueba en la planilla antes de publicar.
 */
var CAMPOS = ['clic', 'libro', 'formato', 'tienda', 'pagina', 'idioma', 'asin'];

function doPost(e) {
  var d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return ContentService.createTextOutput('error'); }
  if (!d || typeof d !== 'object') return ContentService.createTextOutput('error');
  var fila = [new Date()].concat(CAMPOS.map(function (c) { return limpio(d[c]); }));
  var candado = LockService.getScriptLock();
  candado.waitLock(5000);
  try { hoja().appendRow(fila); } finally { candado.releaseLock(); }
  return ContentService.createTextOutput('ok');
}

// Corta el largo y evita que un texto que parte con = + - @ se ejecute como fórmula.
function limpio(v) {
  var t = String(v == null ? '' : v).slice(0, 120);
  return /^[=+\-@]/.test(t) ? "'" + t : t;
}

function hoja() {
  var libro = SpreadsheetApp.getActiveSpreadsheet();
  var h = libro.getSheetByName('clics');
  if (!h) { h = libro.insertSheet('clics'); h.appendRow(['fecha'].concat(CAMPOS)); }
  return h;
}

// Resumen de los últimos 28 días por tienda, libro, formato y ASIN (el ASIN distingue el idioma de la edición). Se corre a mano desde el editor.
function resumen28() {
  var desde = new Date(Date.now() - 28 * 864e5), cuenta = {};
  hoja().getDataRange().getValues().slice(1).forEach(function (f) {
    if (f[0] < desde) return;
    var k = [f[4], f[2], f[3], f[7], f[1]].join('|');
    cuenta[k] = (cuenta[k] || 0) + 1;
  });
  var filas = Object.keys(cuenta).map(function (k) { return k.split('|').concat(cuenta[k]); })
    .sort(function (a, b) { return b[5] - a[5]; });
  var libro = SpreadsheetApp.getActiveSpreadsheet();
  var h = libro.getSheetByName('resumen 28 dias') || libro.insertSheet('resumen 28 dias');
  h.clear();
  h.appendRow(['tienda', 'libro', 'formato', 'asin', 'tipo de clic', 'clics']);
  if (filas.length) h.getRange(2, 1, filas.length, 6).setValues(filas);
}
