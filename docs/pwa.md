# App (PWA)

[← Volver al README](../README.md)

El panel se puede instalar como aplicación en el teléfono, la tablet o la computadora. Es la misma página, pero abre en su propia ventana, sin barra del navegador, con el escudo de Corrientes como ícono, y funciona sin conexión con los últimos datos que leyó.

## Cómo instalarla

| Equipo | Pasos |
|---|---|
| Android (Chrome) | Abrir la dirección → menú ⋮ → **Instalar app** o **Agregar a la pantalla principal**. |
| iPhone o iPad (Safari) | Abrir la dirección → botón Compartir → **Agregar a inicio**. |
| Computadora (Chrome o Edge) | Abrir la dirección → ícono de instalar a la derecha de la barra de direcciones (o menú → **Instalar Panel legislativo**). |

En la pantalla de inicio aparece como **Panel**. Para abrirla en una sección fija, se puede instalar desde una dirección con `?s=`, por ejemplo `?s=mapa`.

## Piezas

- **`manifest.webmanifest`**: nombre ("Panel legislativo · Dip. Leconte", corto "Panel"), colores de fondo y de la barra (`#0b1220`), modo `standalone` y los íconos (`assets/icono-192.png`, `assets/icono-512.png` y `assets/icono-maskable-512.png`, este último con margen para los íconos redondos de Android). El ícono de iPhone es `assets/apple-touch-icon.png`.
- **`sw.js`** (service worker): guarda una copia de la página, los datos y las imágenes en el equipo.

## Cómo guarda la copia

El service worker usa dos reglas:

1. **La página y los datos** (`index.html`, `manifest.webmanifest` y todo `data/*.json`): **primero la red**. Siempre pide la versión publicada y guarda una copia; solo si no hay conexión usa la copia. Así nunca muestra datos viejos si hay internet, y la página puede detectar que se publicó una versión nueva.
2. **Fotos, íconos y fuentes tipográficas**: **primero la copia**. Si ya los tiene, no los vuelve a bajar.

Al instalarse guarda de entrada lo básico: la página, el manifest, el escudo, el ícono y los archivos de datos. Las fotos de los diputados se guardan la primera vez que se ven.

Si no hay conexión, el pie dice "Sin conexión" en rojo junto a la hora de los datos que se están viendo.

## Cómo se actualiza

- **Datos:** la página los relee cada 10 minutos (o con el botón de actualizar, tecla R).
- **Diseño:** si cambia `index.html`, la página lo detecta en la próxima vuelta y se recarga sola. No hace falta reinstalar la app.
- **Imágenes:** como salen de la copia, **si se cambia o se agrega una foto, un ícono o cualquier archivo de `assets/`, hay que subir el número de `CACHE` en `sw.js`** (por ejemplo, de `panel-v6` a `panel-v7`). Al ver un `sw.js` distinto, el navegador instala el nuevo y borra la copia vieja.
- **Archivos de datos nuevos:** si se suma un `.json` a `data/` que la página necesita, agregarlo a la lista `BASICO` de `sw.js` (y subir `CACHE`) para que también ande sin conexión.
