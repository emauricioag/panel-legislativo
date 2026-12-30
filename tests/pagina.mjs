// Prueba de la página: la abre en Chromium en cada sección y en cuatro pantallas, y falla si hay un error
// de código, una sección vacía o algo que se sale por el costado. En Proyectos, además, toca un renglón.
// Al final prueba el recorrido con Tab, el corte de los textos largos, el uso con el dedo, las zonas de toque del teléfono
// y el mapa electoral en el teléfono.
// A mano:  python3 -m http.server 8000 &   y después   node tests/pagina.mjs
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const BASE = process.env.PANEL || 'http://localhost:8000/';
const PANTALLAS = { tv: [1920, 1080], notebook: [1366, 600], tableta: [820, 1180], telefono: [360, 740] };
const fallas = [];
const navegador = await chromium.launch();

for (const [nombre, [width, height]] of Object.entries(PANTALLAS)) {
  const contexto = await navegador.newContext({ viewport: { width, height }, serviceWorkers: 'block' });
  const pagina = await contexto.newPage();
  const errores = [];
  pagina.on('pageerror', e => errores.push(String(e)));
  pagina.on('console', m => { if (m.type() === 'error') errores.push(m.text()); });
  await pagina.goto(BASE + '?s=x');
  await pagina.waitForSelector('#tabs a');
  const secciones = await pagina.$$eval('#tabs a', as => as.map(a => a.dataset.v));
  if (secciones.length < 5) fallas.push(`${nombre}: solo ${secciones.length} pestañas`);
  for (const s of secciones) {
    for (const z of ['0.8', '1.6']) {
      await pagina.goto(`${BASE}?s=${s}&z=${z}`);
      await pagina.waitForFunction(() => !document.querySelector('[aria-busy]') && (p => p && (p.innerText.trim().length > 20 || p.querySelector('img, svg')))(document.querySelector('.pagina.ver')), null, { timeout: 15000 })
        .catch(() => fallas.push(`${nombre} ${s} z=${z}: la sección quedó vacía`));
      await pagina.waitForTimeout(300);
      const sobra = await pagina.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      if (sobra > 2) fallas.push(`${nombre} ${s} z=${z}: se sale ${sobra} px por el costado`);
      if (await pagina.evaluate(() => /No se pudieron leer|Sin conexión/.test(document.body.innerText))) fallas.push(`${nombre} ${s}: no pudo leer los datos`);
    }
  }
  // Proyectos: cada renglón tiene ver y descargar, y al tocarlo muestra su resumen (arriba en la computadora, ahí mismo en el teléfono)
  await pagina.goto(`${BASE}?s=proyectos`);
  await pagina.waitForSelector('.pagina.ver .pr:not(.fuera)');
  await pagina.mouse.move(width / 2, height / 2);
  await pagina.mouse.move(width / 2 + 9, height / 2 + 9);   // alguien lo está usando: aparecen los íconos
  const fila = pagina.locator('.pagina.ver .pr:not(.fuera)').filter({ has: pagina.locator('.ops .op') }).first();
  const expte = await fila.getAttribute('data-id');
  const iconos = fila.locator('.ops .op:visible');
  await iconos.nth(1).waitFor({ timeout: 5000 }).catch(() => {});   // aparecen con una transición: hay que darles un instante
  if (await iconos.count() !== 2) fallas.push(`${nombre}: el proyecto ${expte} no muestra ver y descargar`);
  await fila.locator('.t').click();
  await pagina.waitForFunction(k => new URLSearchParams(location.search).get('p') === k && (MOVIL.matches
    ? document.querySelector('.pr.abierto')?.dataset.id === k && document.querySelector('.pr.abierto .resumen .ruta')
    : document.querySelector('.cuadro .ant')?.textContent.includes(numExpte(k)) && document.querySelector('.cuadro .ruta')), expte, { timeout: 5000 })
    .catch(() => fallas.push(`${nombre}: tocar el proyecto ${expte} no muestra su resumen`));
  const ancho = await pagina.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (ancho > 2) fallas.push(`${nombre}: con un proyecto abierto se sale ${ancho} px por el costado`);
  await pagina.keyboard.press('Escape');
  await pagina.waitForFunction(() => !new URLSearchParams(location.search).get('p'), null, { timeout: 5000 })
    .catch(() => fallas.push(`${nombre}: Escape no cierra el proyecto`));
  await pagina.goto(`${BASE}?s=${secciones[0]}`);
  await pagina.waitForSelector('.pagina.ver');
  await pagina.keyboard.press('?');
  await pagina.waitForSelector('dialog[open]', { timeout: 5000 }).catch(() => fallas.push(`${nombre}: la ayuda no abre`));
  for (const e of errores) fallas.push(`${nombre}: ${e}`);
  await contexto.close();
}

// Con el teclado: al recorrer con Tab, ver y descargar del proyecto de la escena entran en el recorrido antes que la lista.
{
  const contexto = await navegador.newContext({ viewport: { width: 1366, height: 600 }, serviceWorkers: 'block' });
  const pagina = await contexto.newPage();
  await pagina.goto(`${BASE}?s=proyectos`);
  await pagina.waitForSelector('.pagina.ver .pr:not(.fuera)');
  let orden = '';
  for (let i = 0; i < 14 && !/[LE]$/.test(orden); i++) {
    await pagina.keyboard.press('Tab');
    orden += await pagina.evaluate(() => { const a = document.activeElement; return a.closest('#escena') && a.matches('.op') ? 'E' : a.closest('#hoja') ? 'L' : '.'; });
  }
  if (await pagina.locator('#escena .op').count() && !orden.endsWith('E')) fallas.push(`teclado: Tab llega a la lista sin pasar por ver y descargar de la escena (${orden})`);
  // un texto largo se corta donde cierra una idea, o no se corta
  const cortes = await pagina.evaluate(() => [
    corto('Determina que la designación del Dr. Farías, Eduardo Francisco, mediante Decreto N° 46 del 17/12/2025, se realizó a propuesta de la Fundación Cardiológica Correntina (FUN.CA.CORR.)', 120),
    corto('El riesgo país cayó 155 puntos en dos días, impulsado por el respaldo del FMI, del Tesoro de EEUU, la suspensión de las PASO y datos favorables de inflación: pasó de los 971 del martes a cerrar en 816 este jueves.', 150),
    corto('Rechaza el recurso interpuesto por la firma contra la Resolución Interna N° 1.513 del 19/8/2024, dictada a fs. 277 y vta. del expediente N° 123-06-05-08118/2019 agregado por cuerda separada, por la Dirección General de Rentas', 110),
    corto('Un título corto queda igual', 150)]);
  if (!/Correntina \(FUN\.CA\.CORR\.\)$/.test(cortes[0])) fallas.push(`corto: deja la frase sin su verbo: "${cortes[0]}"`);
  if (!cortes[1].endsWith('datos favorables de inflación')) fallas.push(`corto: no cierra en los dos puntos: "${cortes[1]}"`);
  if (/ fs$/.test(cortes[2])) fallas.push(`corto: corta en una abreviatura: "${cortes[2]}"`);
  if (cortes[3] !== 'Un título corto queda igual') fallas.push(`corto: cambia un texto corto: "${cortes[3]}"`);
  await contexto.close();
}
// Con el dedo en una pantalla ancha (tableta apaisada): tocar muestra los controles del pie.
{
  const contexto = await navegador.newContext({ viewport: { width: 1180, height: 820 }, hasTouch: true, serviceWorkers: 'block' });
  const pagina = await contexto.newPage();
  await pagina.goto(`${BASE}?s=proyectos`);
  await pagina.waitForSelector('.pagina.ver .pr:not(.fuera)');
  await pagina.waitForFunction(() => getComputedStyle(document.querySelector('.ctl')).display === 'none', null, { timeout: 8000 }).catch(() => fallas.push('dedo: los controles del pie no se esconden solos'));
  await pagina.touchscreen.tap(500, 120);
  await pagina.waitForFunction(() => getComputedStyle(document.querySelector('.ctl')).display !== 'none', null, { timeout: 3000 }).catch(() => fallas.push('dedo: tocar la pantalla no muestra los controles del pie'));
  await contexto.close();
}
// En el teléfono, los enlaces chicos se tocan en una zona de 38 px de alto o más.
{
  const contexto = await navegador.newContext({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true, serviceWorkers: 'block' });
  const pagina = await contexto.newPage();
  for (const s of ['proyectos', 'od', 'boctes', 'noticias']) {
    await pagina.goto(`${BASE}?s=${s}`);
    await pagina.waitForFunction(() => !document.querySelector('[aria-busy]') && document.querySelector('.pagina.ver'));
    const chicos = await pagina.evaluate(() => [...document.querySelectorAll('main :is(.ant a, .co small a, .g small a)')].map(a => {
      const r = a.getBoundingClientRect(), d = getComputedStyle(a, '::after'), mas = d.content === 'none' ? 0 : -(parseFloat(d.top) || 0) - (parseFloat(d.bottom) || 0);
      return r.height && r.height + mas < 38 ? `${a.textContent.trim()} (${Math.round(r.height + mas)} px)` : '';
    }).filter(Boolean));
    if (chicos.length) fallas.push(`telefono ${s}: enlaces difíciles de tocar: ${[...new Set(chicos)].slice(0, 4).join(', ')}`);
  }
  await contexto.close();
}
// En el teléfono, el mapa electoral muestra primero el título y después el mapa. El de la Argentina lleva las referencias
// al costado (debajo, si la letra es muy grande) y al tocar una provincia sigue a la vista, para tocar otra.
{
  const contexto = await navegador.newContext({ viewport: { width: 390, height: 760 }, hasTouch: true, isMobile: true, reducedMotion: 'reduce', serviceWorkers: 'block' });
  const pagina = await contexto.newPage();
  const medir = () => pagina.evaluate(() => {
    const r = s => document.querySelector('#escena ' + s).getBoundingClientRect(), d = r('.dato'), m = r('.mapa svg'), l = r('.leyenda');
    return { titulo: d.bottom <= m.top + 1, alCostado: l.left >= m.right && l.top < m.bottom, debajo: l.top >= m.bottom - 1, aLaVista: m.top >= 0 && m.bottom <= innerHeight, sobra: document.documentElement.scrollWidth - innerWidth };
  });
  for (const [v, z, donde] of [['calendario', '1', 'alCostado'], ['calendario', '1.6', 'debajo'], ['intendencias', '1', 'debajo']]) {
    await pagina.goto(`${BASE}?s=electoral&v=${v}&z=${z}`);
    await pagina.waitForSelector('#escena .mapa svg');
    const m = await medir();
    if (!m.titulo) fallas.push(`telefono mapa ${v} z=${z}: el mapa va antes que su título`);
    if (!m[donde]) fallas.push(`telefono mapa ${v} z=${z}: las referencias no van ${donde === 'debajo' ? 'debajo' : 'al costado'} del mapa`);
    if (m.sobra > 2) fallas.push(`telefono mapa ${v} z=${z}: se sale ${m.sobra} px por el costado`);
  }
  await pagina.goto(`${BASE}?s=electoral&v=calendario`);
  await pagina.waitForSelector('#escena .prov[data-v="18"]');
  const [x, y] = await pagina.evaluate(() => { const r = document.querySelector('#escena .prov[data-v="18"]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
  await pagina.touchscreen.tap(x, y);
  await pagina.waitForFunction(() => document.querySelector('#escena .tema')?.textContent === 'Corrientes', null, { timeout: 5000 })
    .catch(() => fallas.push('telefono mapa: tocar Corrientes no muestra su calendario'));
  await pagina.waitForTimeout(300);
  if (!(await medir()).aLaVista) fallas.push('telefono mapa: después de tocar una provincia el mapa no queda a la vista');
  await contexto.close();
}
await navegador.close();
if (fallas.length) { console.error(fallas.join('\n')); process.exit(1); }
console.log('Página: sin errores en ' + Object.keys(PANTALLAS).join(', ') + '.');
