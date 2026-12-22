# Mantenimiento

[← Volver al README](../README.md)

Cambios de rutina. Todos se hacen editando archivos del repositorio, desde la web de GitHub (lápiz ✎ → **Commit changes**) o con git. GitHub Pages publica en uno o dos minutos y la TV se entera en la próxima vuelta (10 minutos como mucho).

## Sumar un proyecto de Leconte

Agregar una entrada al principio de `proyectos` en `data/base.json` (ver [Archivos de datos](datos.md#proyectos)). Si todavía no tiene número, `"expte": ""` y `"buscar"` con una palabra del asunto. Si ya tiene número y está a nombre de Leconte, el robot lo suma solo aunque no se cargue.

## Cambiar el estado de un proyecto

Editar su `estado` en `base.json`. La aprobación, la media sanción y el giro a comisión el panel los toma solo de la ficha de la Cámara; lo que hay que cargar a mano es, sobre todo, la **preferencia** ("Con preferencia…").

## Cambiar un diputado

Editar su entrada en `diputados` de `base.json` (partido, mandato, comisiones, cargo). Para una foto nueva: subir el JPG cuadrado a `assets/diputados/`, poner la ruta en `foto` y **subir `CACHE` en `sw.js`** (ver [App](pwa.md#cómo-se-actualiza)).

## Cambiar dónde se sienta un diputado

1. Abrir la sección Cámara con `?s=mapa&bancas` para ver los números.
2. Las bancas se numeran por fila, de adelante hacia atrás y de izquierda a derecha: 1 a 6, 7 a 16 y 17 a 29. La presidencia va aparte.
3. Agregar `"banca": N` al diputado en `base.json`. Los que no tienen banca ocupan las libres, agrupados por bloque en el orden de `partidos`.

## Cambiar días u horarios de comisiones

Editar `comisiones` en `base.json`.

## Cargar una prórroga o un período extraordinario

Sumar una entrada a `periodos` en `base.json` (ver [Archivos de datos](datos.md#periodos)). El encabezado lo muestra desde el día que empieza hasta el que termina.

## Cargar una fecha electoral

En `data/elecciones.json`, sumar el hito en la jurisdicción, con `tipo` (`oficial` o `medio`), `fuente`, `url` y `alta` con la fecha del día. Si cambia la situación de la provincia, actualizar `estado`. Subir `actualizado`.

## Cargar una encuesta o un resultado provincial

Ver `encuestas.json` y `prov2025` en [Archivos de datos](datos.md).

## Cambiar la página

Todo está en `index.html`: estilos al principio, estructura en el medio y código al final, sin librerías externas. El código sigue este orden:

| Parte | Qué hay |
|---|---|
| Datos y textos | Fechas, números, estados de los proyectos, armado de cada tarjeta |
| `SECCIONES` | Una entrada por pestaña: `titulo`, `acciones` (botones de arriba), `hoja` (el contenido), `lateral` (la columna) y `punto` (cuándo avisa que hay algo nuevo) |
| Mapa electoral | Las vistas a la vista están en `VISTAS` y las del botón Más, en `MAS`; cada una tiene su función `vista…()` |
| Pintar y rotar | `mostrar()` cambia de sección, `repintar()` la vuelve a armar sin perder el lugar y `tramosDe()` decide dónde se corta |
| `ACCIONES` | Lo que hace cada botón, según su atributo `data-a` |

Los colores y las medidas están como variables al principio de los estilos (`:root`). Todo se mide en `rem`, que depende del tamaño de la pantalla y de A− / A+; no usar píxeles para letras ni márgenes.

La tipografía es Inter, guardada en `assets/inter.woff2` para que la página no dependa de otro sitio. Sale del paquete `@fontsource-variable/inter` (alfabeto latino) y tiene licencia libre SIL OFL 1.1.

### Probar antes de publicar

En la carpeta del repositorio, `python3 -m http.server 8000` y abrir `http://localhost:8000`. Con `?s=` se va directo a la sección que se está tocando. Conviene mirar, como mínimo:

1. TV (1920×1080), notebook (1366×600, que es lo que queda libre con las barras de Chrome) y teléfono (360 de ancho). En Chrome: F12 y el ícono del teléfono.
2. Una vuelta completa de rotación. Con `?t=5` va rápido.
3. La letra más chica y la más grande (`?z=0.8` y `?z=1.6`).
4. Que no haya errores en la consola (F12).

## Problemas frecuentes

| Qué pasa | Qué revisar |
|---|---|
| La hora de los datos está en ámbar o en rojo | Si son datos de hace más de 3 horas: pestaña **Actions**; si no hay corrida andando, la cadena se cortó y hay que lanzar una con **Run workflow**. Si dice "fuente caída", es una sola: ver la fila que sigue. |
| Dice "1 fuente caída" o una sección avisa que un sitio no responde | La ayuda (tecla `?`) dice cuál y desde cuándo; el motivo figura en `live.json` → `errores`. El panel muestra el último dato bueno. Si dura varios días, el sitio cambió y hay que tocar el robot (ver [Fuentes con mañas](robot.md#fuentes-con-mañas)). |
| Una sección dice "No se pudieron leer los datos", o la página dice "Sin conexión" aunque haya internet | Probablemente un JSON a mano quedó roto (si es `base.json`, no carga nada). Revisar el último cambio de ese archivo. |
| Una foto nueva no aparece en la app instalada | Falta subir `CACHE` en `sw.js`. |
| El orden del día dice que no trae asuntos numerados | Puede ser una asamblea, que no los tiene. Si no, cambió el formato del PDF de la Cámara: revisar `ordenes.py`. |
| El Boletín muestra "El detalle de las normas está en el PDF" | Esa edición vino escaneada o con otro formato: revisar `actos()` en `boletin.py`. |
| La letra se ve muy grande o muy chica | A− y A+ (se guarda en ese navegador) o `?z=` en la dirección. |
