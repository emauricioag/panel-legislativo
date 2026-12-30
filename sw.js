// Service worker del panel: permite instalarlo como app y abrirlo sin conexión con los últimos datos.
// La página y los datos se piden siempre a la red primero (así revisarVersion() ve el HTML nuevo). Si no hay conexión, o si la
// red tarda más de 5 segundos, se usa la copia guardada. Fotos, íconos y tipografía salen directamente de la copia.
// Los PDF de textos/ no pasan por acá.
const CACHE = 'panel-v9';   // subirlo cuando cambie algo de assets/
const ESPERA = 5000;
const BASICO = ['./', 'index.html', 'manifest.webmanifest', 'assets/montserrat.woff2', 'assets/camara.svg', 'assets/lla.svg', 'assets/icono-192.png',
  'data/base.json', 'data/live.json', 'data/diputados.json', 'data/elecciones.json', 'data/mapa-argentina.json', 'data/resultados.json', 'data/encuestas.json', 'data/intendencias.json'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(BASICO)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {   // borra solo las copias viejas de este panel
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('panel-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const guardar = (clave, resp) => {
  if (resp.ok) { const copia = resp.clone(); caches.open(CACHE).then(c => c.put(clave, copia)); }
  return resp;
};

self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (/\.pdf$/i.test(u.pathname)) return;   // los textos de los proyectos (textos/) van directo a la red: no se guardan ni se reemplazan por la página
  const clave = u.origin + u.pathname;   // sin el ?v= que agrega la página
  if (r.mode === 'navigate' || /(\.(html|json|webmanifest)|\/)$/.test(u.pathname)) {
    const copia = () => caches.match(clave).then(m => m || (r.mode === 'navigate' ? caches.match('index.html') : undefined));
    // Un JSON mal formado (un archivo editado a mano con un error) no se guarda ni se entrega: sigue valiendo la copia buena.
    const sano = resp => !/\.json$/.test(u.pathname) || !resp.ok ? Promise.resolve(true) : resp.clone().json().then(() => true, () => false);
    const red = fetch(r).then(resp => sano(resp).then(ok => ok ? guardar(clave, resp) : copia().then(m => m || resp)));
    const tarde = new Promise(ok => setTimeout(ok, ESPERA)).then(copia).then(m => m || red);
    e.waitUntil(red.catch(() => {}));   // aunque llegue tarde, la copia queda al día
    e.respondWith(Promise.race([red, tarde]).catch(() => copia().then(m => m || Response.error())));
  } else {
    e.respondWith(caches.match(clave).then(m => m || fetch(r).then(resp => guardar(clave, resp))));
  }
});
