// Prueba de la página: la abre en Chromium en cada sección y en cuatro pantallas, y falla si hay un error
// de código, una sección vacía o algo que se sale por el costado. En Proyectos, además, toca un renglón.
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
await navegador.close();
if (fallas.length) { console.error(fallas.join('\n')); process.exit(1); }
console.log('Página: sin errores en ' + Object.keys(PANTALLAS).join(', ') + '.');
