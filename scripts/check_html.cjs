const fs = require('fs');
const html = fs.readFileSync('/home/z/my-project/download/codigo-municipal-cr-copia-local.html', 'utf8');
// 1. sintaxis de cada bloque de código JS (no el JSON)
const js = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
console.log('bloques JS:', js.length);
for (let i = 0; i < js.length; i++){
  try { new Function(js[i][1]); console.log('  JS', i, 'sintaxis OK,', js[i][1].length, 'chars'); }
  catch (e) { console.log('  JS', i, 'ERROR:', e.message); process.exitCode = 1; }
}
// 2. bloque de datos con campos de relaciones
const dm = html.match(/<script id="datos" type="application\/json">([\s\S]*?)<\/script>/);
const data = JSON.parse(dm[1]);
const a14 = data.articulos.find(a => a.id === 'art-14');
const t2 = data.transitorios.find(t => t.id === 'trans-II');
console.log('art-14: citas', a14.citas.length, '| citadoPor', a14.citadoPor.length,
  '| citadoPorTrans', a14.citadoPorTrans.length, '| relacionados', a14.relacionados.length);
console.log('trans-II citas:', JSON.stringify(t2.citas));
console.log('campos viejos refiere/citadoEn:', data.articulos.some(a => 'refiere' in a || 'citadoEn' in a) ? 'PRESENTE (mal)' : 'eliminados OK');
const nc = data.articulos.reduce((s,a)=>s+a.citas.length,0);
console.log('total citas embebidas:', nc);
// 3. placeholders y responsive
const left = html.match(/__[A-Z_]+__/g);
console.log('placeholders:', left ? left : 'ninguno');
console.log('viewport:', html.includes('width=device-width, initial-scale=1'));
console.log('tema oscuro CSS:', html.includes('html[data-tema="oscuro"]'));
console.log('chars:', html.length);
