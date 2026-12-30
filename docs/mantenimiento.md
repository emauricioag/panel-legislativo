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
| Datos y textos | Fechas, números, estados de los proyectos, el recorrido de cada uno (`ruta()`), los enlaces para ver y descargar su texto (`verYBajar()`), el renglón de cada proyecto (`renglonProyecto()`) y el armado de los demás renglones (`fila()`) |
| `SECCIONES` | Una entrada por sección: `d` (disposición: `b`, violeta arriba; `a`, violeta a la izquierda), `titulo` y `acciones` (arriba de la lista), `escena` (lo que va en grande), `hoja` (la lista), `peso` (qué renglón sube a la escena) y `punto` (cuándo avisa que hay algo nuevo) |
| Mapa electoral | Las vistas a mano están en `VISTAS` y las del botón Más, en `MAS`; cada una tiene su función `vista…()`, que devuelve el título, la escena y el detalle. Las que llevan mapa arman la escena con `conMapa(mapa, texto, referencias, botones, pais)`: `pais` va en `true` para el mapa de la Argentina, que en el teléfono lleva las referencias al costado. El orden del teléfono (título antes que el mapa) lo dan los estilos de hasta 640 píxeles, no el código |
| Pintar y rotar | `mostrar()` cambia de sección, `repintar()` la vuelve a armar sin perder el lugar, `repartir()` decide qué renglones van en cada tramo y `escena()` busca la letra más grande que entra |
| `ACCIONES` | Lo que hace cada botón, según su atributo `data-a`. `proyecto` elige un proyecto (`elegir()`): en la computadora lo sube a la escena y en el teléfono lo abre en la lista |

Los colores y las medidas están como variables al principio de los estilos (`:root`). Todo se mide en `rem`, que depende del tamaño de la pantalla; lo que va en la lista usa además `var(--p)`, que es la unidad que cambia con A− y A+. No usar píxeles para letras ni márgenes.

### Criterio del diseño

Quedó elegido el 29/12/2026 entre varias propuestas. Al sumar algo, mantenerlo:

- Un solo tema en grande por pantalla, sobre violeta; el resto, en una lista sobre blanco. El amarillo marca lo de hoy o lo de Leconte, y nada más.
- Nada repetido: lo que está en grande no va también en la lista.
- Nada cortado: ni puntos suspensivos ni renglones por la mitad. Un texto largo se corta donde termina una idea (`corto()`, más abajo).
- Colores planos: sin degradados, sombras, bordes redondeados, etiquetas con fondo ni tarjetas iguales en grilla.
- El violeta es el de La Libertad Avanza. Celeste o amarillo a pantalla completa pueden leerse como otros partidos.

**Cómo corta `corto(texto, largo)`.** La usan los títulos de las noticias y el detalle de las normas del Boletín.

- Si el texto pasa el largo pedido por menos del 12 %, queda entero: por unas pocas letras no vale la pena cortar.
- Si hay dos puntos, un punto o un punto y coma cerca del largo pedido, corta ahí. Si no, en la última coma que entre. Una coma puede caer en medio de una enumeración; por eso va segunda.
- No corta en una coma cuando el verbo de la frase viene después ("Determina que la designación del Dr. Farías, Eduardo Francisco, mediante Decreto 46, se realizó a propuesta de…"), ni en el punto de una abreviatura ("fs. 277", "Dr. Ortega"), ni dentro de una cita entre comillas.
- Si no encuentra dónde cortar, deja el texto entero: en la franja violeta la letra se achica hasta que entre y en la lista el renglón ocupa una línea más.

La tipografía es Montserrat, guardada en `assets/montserrat.woff2` para que la página no dependa de otro sitio. Sale del paquete `@fontsource-variable/montserrat` (alfabeto latino) y tiene licencia libre SIL OFL 1.1. El logo de la Cámara (`assets/camara.svg`) está sacado en vectores del Reglamento oficial, edición de marzo de 2026.

### Pruebas automáticas

Con cada cambio que no sea del robot, GitHub corre el workflow **Pruebas** (`.github/workflows/pruebas.yml`). Si falla, le manda un mail a quien hizo el cambio y queda una cruz roja en el commit. Revisa:

- que todos los JSON de `data/` estén bien formados y que `base.json` tenga lo que la página necesita;
- los lectores de fichas, del orden del día y del Boletín, con textos guardados en `tests/datos/`;
- la copia de los textos de los proyectos: que cada PDF se baje una sola vez y que lo que anuncia `live.json` esté guardado en `textos/`;
- la página en Chromium: cada sección en TV, notebook, tableta y teléfono, con la letra más chica y la más grande, sin errores de código, sin secciones vacías y sin nada que se salga por el costado. En Proyectos, además, toca un renglón y comprueba que muestre su resumen, que tenga ver y descargar y que `Esc` lo cierre. Al final prueba que `Tab` pase por ver y descargar antes de entrar a la lista, que `corto()` corte donde cierra una idea, que tocar con el dedo una pantalla ancha muestre los botones del pie, que en el teléfono los enlaces chicos tengan una zona de toque de 38 píxeles o más y que en el mapa electoral del teléfono el título vaya antes que el mapa, las referencias vayan al costado en el de la Argentina (debajo con la letra más grande) y el mapa siga a la vista después de tocar una provincia.

A mano: `python3 -m unittest discover -s tests` y, con el servidor local andando, `node tests/pagina.mjs` (necesita `npm install playwright`).

Si la Cámara cambia el formato de un PDF o de las fichas, sumar un ejemplo nuevo a `tests/datos/` junto con el arreglo.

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
| Una sección dice "No se pudieron leer los datos", o la página dice "Sin conexión" aunque haya internet | Probablemente un JSON a mano quedó roto (si es `base.json`, no carga nada). Revisar el último cambio de ese archivo; el workflow Pruebas lo marca con una cruz roja. Donde el panel ya se había abierto antes, sigue mostrando la última copia buena. |
| Llegó un mail o un issue "sin respuesta desde…" o "sin datos nuevos desde…" | Lo manda `avisos.py` cuando una fuente lleva más de un día sin datos. Se cierra solo cuando vuelve. Ver [Avisos](robot.md#avisos-cuando-algo-falla). |
| La ayuda marca un dato cargado a mano con "conviene revisarlo" | Ese archivo (calendario electoral, encuestas o intendencias) tiene más de 30 días. Revisarlo y subir su `actualizado`. |
| Una foto nueva no aparece en la app instalada | Falta subir `CACHE` en `sw.js`. |
| La flecha de un proyecto abre el PDF en otra pestaña en vez de descargarlo | El robot todavía no guardó la copia de ese proyecto en `textos/` (tarda hasta la corrida siguiente) o la Cámara todavía no publicó el PDF. Se ve en `live.json` → `textos`. |
| El texto descargado de un proyecto es viejo | La copia se baja una sola vez. Borrar `textos/N.pdf` y el robot lo baja de nuevo. |
| El orden del día dice que no trae asuntos numerados | Puede ser una asamblea, que no los tiene. Si no, cambió el formato del PDF de la Cámara: revisar `ordenes.py`. |
| Una noticia o una norma del Boletín quedó cortada y no se entiende | `corto()` en `index.html` eligió mal dónde cortar. Sumar el caso a la prueba de `tests/pagina.mjs` y ajustar sus reglas (ver "Cómo corta"). |
| Un nombre del Boletín sale con una preposición en mayúscula ("Ante la Comisión") | Falta esa palabra en `CHICAS`, en `scripts/boletin.py`. Lo ya leído no se corrige: cambia en las ediciones siguientes. |
| El Boletín dice "El detalle de… está en el PDF" | Esa edición vino escaneada o con otro formato: revisar `actos()` en `boletin.py`. |
| La letra se ve muy grande o muy chica | A− y A+ (se guarda en ese navegador) o `?z=` en la dirección. |
