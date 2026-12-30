# App (PWA)

[← Volver al README](../README.md)

El panel se puede instalar como aplicación en el teléfono, la tablet o la computadora. Es la misma página, pero abre en su propia ventana, sin barra del navegador, con el escudo de Corrientes como ícono, y funciona sin conexión con los últimos datos que leyó.

## Cómo instalarla

| Equipo | Pasos |
|---|---|
| Android (Chrome) | Abrir la dirección → menú ⋮ → **Instalar app** o **Agregar a la pantalla principal**. |
| iPhone o iPad (Safari) | Abrir la dirección → botón Compartir → **Agregar a inicio**. |
| Computadora (Chrome o Edge) | Abrir la dirección → ícono de instalar a la derecha de la barra de direcciones (o menú → **Instalar Panel legislativo**). |

En la pantalla de inicio aparece como **Panel**. En Android y en la computadora, dejar apretado el ícono (o clic derecho) muestra accesos directos al Orden del día, el Boletín Oficial, las Noticias y el Mapa electoral.

## Piezas

- **`manifest.webmanifest`**: nombre ("Panel legislativo, Dip. Leconte", corto "Panel"), los accesos directos (`shortcuts`), colores de fondo y de la barra (`#341660`, el violeta del panel), modo `standalone` y los íconos (`assets/icono-192.png`, `assets/icono-512.png` y `assets/icono-maskable-512.png`, este último con margen para los íconos redondos de Android). El ícono de iPhone es `assets/apple-touch-icon.png`. Todos salen de `assets/escudo-corrientes.svg`, que la página ya no usa.
- **`sw.js`** (service worker): guarda una copia de la página, los datos, la tipografía y las imágenes en el equipo.

## Cómo guarda la copia

El service worker usa dos reglas:

1. **La página y los datos** (`index.html`, `manifest.webmanifest` y todo `data/*.json`): **primero la red**. Pide la versión publicada y guarda una copia. Si no hay conexión usa la copia, y también si la red tarda más de 5 segundos; en ese caso lo nuevo queda guardado igual cuando termina de llegar. Un JSON mal formado (un archivo editado a mano con un error) no se guarda ni se entrega: sigue valiendo la copia buena.
2. **Fotos, íconos y tipografía**: **primero la copia**. Si ya los tiene, no los vuelve a bajar.

Los PDF de los proyectos (`textos/`) no pasan por el service worker: se piden siempre a la red y no se guardan en el equipo, así que ver o descargar un texto necesita conexión.

Al instalarse guarda de entrada lo básico: la página, el manifest, la tipografía, los dos logos, el ícono y los archivos de datos. Las fotos de los diputados se guardan la primera vez que se ven.

Si no hay conexión, el pie se pone en rojo junto a la hora de los datos que se están viendo (en pantallas grandes dice además "Sin conexión"). Cuando vuelve, la página se actualiza sola.

## Cómo se actualiza

- **Datos:** la página los relee cada 10 minutos, al volver a la app y al tocar la hora de los datos (tecla R).
- **Diseño:** si cambia `index.html`, la página lo detecta en la próxima vuelta y se recarga sola cuando nadie la está usando. No hace falta reinstalar la app.
- **Imágenes:** como salen de la copia, **si se cambia o se agrega una foto, un ícono o cualquier archivo de `assets/`, hay que subir el número de `CACHE` en `sw.js`** (por ejemplo, de `panel-v9` a `panel-v10`). Al ver un `sw.js` distinto, el navegador instala el nuevo y borra la copia vieja.
- **Archivos de datos nuevos:** si se suma un `.json` a `data/` que la página necesita, agregarlo a la lista `BASICO` de `sw.js` (y subir `CACHE`) para que también ande sin conexión.
