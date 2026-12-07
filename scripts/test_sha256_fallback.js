// Extrae sha256Fallback de plantilla.html y la compara con el SHA-256 de Node.
const fs = require('fs');
const crypto = require('crypto');
const tpl = fs.readFileSync('/home/z/my-project/scripts/plantilla.html', 'utf8');
const ini = tpl.indexOf('function sha256Fallback');
const fin = tpl.indexOf('async function sha256Hex');
if (ini < 0 || fin < 0 || fin <= ini){ console.error('no se encontró la función'); process.exit(1); }
eval(tpl.slice(ini, fin));
const enc = new TextEncoder();
function comprobar(t){
  const esperado = crypto.createHash('sha256').update(t, 'utf8').digest('hex');
  const obtenido = sha256Fallback(enc.encode(t));
  const ok = esperado === obtenido;
  console.log((ok ? 'OK    ' : 'FALLA ') + JSON.stringify(t.slice(0, 40)) + (ok ? '' : ' esperado=' + esperado + ' obtenido=' + obtenido));
  return ok;
}
const casos = ['abc', '', 'cmcr-admin-sal-v1:@admincodigo', 'clave123',
               'x'.repeat(55), 'y'.repeat(56), 'z'.repeat(64), 'áéíóú ñ 💚'];
let todo = true;
for (const c of casos) todo = comprobar(c) && todo;
console.log(todo ? 'TODOS LOS CASOS OK' : 'HAY FALLOS');
process.exit(todo ? 0 : 1);
