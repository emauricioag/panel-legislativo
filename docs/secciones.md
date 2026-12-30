# Secciones

[← Volver al README](../README.md)

El panel tiene siete secciones. Arriba van los logos de la Cámara y de La Libertad Avanza, la fecha, el período y la hora; debajo, las secciones como estaciones de una línea: la amarilla es la que se está viendo.

Cada sección tiene dos partes. En la franja violeta, **un solo tema en grande**: el que más pesa de lo que se está viendo. En el panel blanco, **la lista** con el resto; lo que está en grande no se repite ahí.

| Disposición | Secciones |
|---|---|
| Violeta arriba y tabla blanca abajo | Proyectos, Orden del día y Comisiones |
| Violeta a la izquierda y lista blanca a la derecha | Boletín Oficial, Noticias, Cámara y Mapa electoral |

En el teléfono y en la tableta, lo violeta va arriba y la lista abajo.

## Proyectos (`?s=proyectos`)

Los proyectos del Dip. Leconte. Cada uno lleva su tipo (L, R o D en un círculo), el número de expediente, el tema y su **recorrido**: Ingreso, Comisión, Diputados, Senado y Ley (las resoluciones y las declaraciones terminan en Diputados). La línea de color llega hasta donde está hoy; debajo de esa parada dice en qué comisión está, y si se aprobó, el número.

**Tocar un proyecto muestra su resumen**: el estado y el recorrido completo, con la fecha de ingreso, la comisión, la fecha de la aprobación o de la media sanción y el número en el Senado.

- **En la computadora y en la TV** el proyecto sube a la franja violeta y deja su lugar en la lista; el que estaba en grande vuelve a la lista. Tocar otro lo cambia. La tecla `Esc` vuelve a poner en grande el de siempre, y lo mismo pasa sola cuando el panel retoma la marcha (a los dos minutos sin que nadie lo use), al cambiar de filtro y al rotar.
- **En el teléfono y en la tableta** se abre ahí mismo, en la lista, como un bloque violeta con lo mismo que la franja de arriba. Tocarlo otra vez lo cierra. Al abrir otro, el anterior se cierra y el que se tocó no se mueve de su lugar.
- El proyecto elegido queda en la dirección (`&p=20619`): ese enlace abre el panel con ese proyecto a la vista.

**Ver y descargar el texto.** Junto a cada proyecto hay dos íconos:

| Ícono | Qué hace |
|---|---|
| Ojo | Abre el PDF del proyecto en el sitio de la Cámara, en otra pestaña |
| Flecha hacia abajo | Descarga el PDF al equipo, con un nombre que dice qué es ("Expte 20619 Silencio positivo en las autorizaciones administrativas regladas.pdf") |

En el proyecto que está en grande dicen "Ver el texto" y "Descargar". En la computadora y en la TV aparecen, sin demora, cuando alguien usa el panel (mueve el mouse, hace clic, toca la pantalla o recorre con `Tab`) y se van cuando vuelve a andar solo, para que la pantalla quede limpia. En el teléfono están siempre. Si un toque cae justo donde van los íconos cuando todavía no se ven, vale como un toque en el renglón: nunca se abre un PDF sin querer. Un proyecto que todavía no tiene número no tiene texto publicado y no lleva íconos.

La descarga sale de la copia que el robot guarda en `textos/` (ver [Robot de datos](robot.md#scriptsactualizarpy)), porque un navegador solo deja forzar la descarga de un archivo del mismo sitio que la página. Si de un proyecto todavía no hay copia, la flecha abre el PDF de la Cámara, igual que el ojo.

- **En grande**, si nadie eligió uno, va el que cambió en la última semana; si no hay, el que tiene media sanción, el que tiene preferencia o una ley. En el recorrido grande se ven además las fechas y el número en el Senado.
- **Filtros:** los números de arriba son también los botones: aprobados, con media sanción, con preferencia, en comisión, leyes, resoluciones y declaraciones. Tocar uno filtra la lista; tocarlo otra vez lo quita. "En comisión" abre un menú para ver los de una sola comisión.
- **Orden:** primero lo que cambió en los últimos 7 días, después lo que tiene media sanción y el resto como está cargado.
- **Proyectos nuevos solos**: si en la Cámara aparece un expediente nuevo de Leconte que no está en `base.json`, el panel lo suma con estado "Ingresado".
- **Proyectos sin número**: se cargan en `base.json` con `"expte": ""` y un `"buscar"`. Cuando el robot trae la ficha nueva cuyo asunto coincide, el renglón "Sin N.º" se reemplaza solo por el del expediente.
- **El estado** sale de `base.json`, salvo que la ficha de la Cámara muestre algo más nuevo: aprobación (con número de ley, resolución o declaración), media sanción o giro a comisión.
- **La fecha de ingreso** sale de la ficha de la Cámara. Si el robot todavía no la leyó, la parada Ingreso va sin fecha.

## Orden del día (`?s=od`)

El último orden del día de la Cámara de Diputados de Corrientes, leído del PDF oficial. En grande, qué sesión es, el día, la hora, si es la próxima o la última y cuántos asuntos trae de cada grupo (tocar un número lleva a ese grupo). Lee tanto las sesiones ordinarias como las extraordinarias.

Los asuntos van agrupados por importancia:

1. **A votación:** preferencias, expedientes para tratar y todo lo que el orden del día manda a votar.
2. **De Leconte:** el resto de sus asuntos, resaltados en amarillo.
3. **Con despacho de comisión:** con el número de despacho, la comisión y el dictamen (favorable sin cambios, favorable con cambios, rechazo).
4. Lo que viene del Ejecutivo o del Senado y los proyectos nuevos, por tipo. Las declaraciones y las comunicaciones quedan plegadas; se abren al tocar el título.

Cada asunto abre el PDF de su expediente o nota. Arriba de la lista están los enlaces al orden del día completo y al informe de la Cámara. Al final van las sesiones anteriores, con su orden del día y su informe, y los últimos órdenes del día del Senado de Corrientes; en la TV rellenan el lugar que sobra, pero no suman una pantalla más.

## Comisiones (`?s=comisiones`)

Las comisiones permanentes por día, con hora y presidente. Las que integra Leconte van en amarillo.

- **En el período ordinario** (del 1/3 al 30/11), en grande va la próxima de Leconte y, al costado, las siguientes. Las de hoy que ya pasaron se ven atenuadas.
- **Fuera del período ordinario** dice que son los horarios habituales, que conviene confirmarlos y cuántos días faltan para que empiece.

Los días y horarios se cargan a mano en `base.json`.

## Boletín Oficial (`?s=boctes`)

Las últimas seis ediciones del Boletín Oficial de Corrientes. Primero las leyes; después, por edición, los decretos y las resoluciones, con el comienzo de su artículo 1º tal como está en el Boletín, cortado donde termina una idea. En grande va una ley o, si no hay, la norma que más pesa (designaciones, vetos, convenios, reglamentaciones).

Las normas de trámite (partidas de presupuesto, aprobación de resoluciones y recursos administrativos) se juntan en un renglón, con sus números. Ahí mismo están los PDF de los anexos y los sucesorios; el número de la edición abre el PDF completo.

## Noticias (`?s=noticias`)

Una sola lista, de la más nueva a la más vieja, con el medio y hace cuánto salió. Junta Google Noticias (portada nacional y búsquedas sobre Corrientes), las novedades de la Cámara, el canal de Telegram de Finanzas Argy y La Derecha Diario (solo política y economía). Los titulares repetidos se muestran una sola vez y los que nombran a Leconte van en amarillo. Arriba se puede filtrar por origen.

**En grande** va, de cada pantalla, lo más cercano al trabajo de la Cámara: lo que nombra a Leconte, la Legislatura, la creciente y las emergencias, y después gobierno y economía. Las policiales nunca van en grande.

## Cámara (`?s=mapa`)

El hemiciclo de la Cámara de Diputados de Corrientes con la foto de cada diputado y un aro con el color de su bloque. Tres filas de 6, 10 y 13 bancas y la presidencia abajo al medio. En el teléfono son cuatro filas, con fotos más grandes y sin nombres. A la derecha, los bloques con su cantidad de bancas y el quórum; en el teléfono, también con sus integrantes.

**Tocar una banca** (o un nombre de la lista) muestra la ficha del diputado: bloque, mandato, comisiones, proyectos y asistencias en el período (desde el 10/12/2025) y sus últimos proyectos. Tocarla otra vez, o "Ver los bloques", vuelve a la lista. La ficha de Leconte toma sus números de `base.json`, igual que la sección Proyectos; la del resto, de `diputados.json`.

Cada diputado se sienta donde dice su campo `banca` en `base.json`; los que no lo tienen ocupan las bancas libres agrupados por bloque. `?bancas` muestra la numeración (ver [Mantenimiento](mantenimiento.md#cambiar-dónde-se-sienta-un-diputado)).

## Mapa electoral (`?s=electoral`)

Herramientas para las elecciones 2027. En el panel blanco hay tres vistas a mano y un botón **Más** con el resto. El mapa o los números en grande van en lo violeta; el detalle, en lo blanco.

| Vista | Qué muestra | Datos |
|---|---|---|
| **Calendario** | Mapa de la Argentina por provincia, pintado según cómo está su calendario (fecha oficial, según medios, con la nacional, desdobla sin fecha, sin definir, no elige). Al costado, **Lo que viene**: las próximas fechas con día cierto y cuántos días faltan. Tocar una provincia muestra sus fechas por etapa (alianzas, listas, primarias, generales, ballotage), qué se elige y la fuente, con la etiqueta **Oficial** o **Según medios**. Tocarla otra vez vuelve a la elección nacional. | `elecciones.json`, `mapa-argentina.json` |
| **Comparar** | Quién ganó en cada provincia en las generales y el balotaje 2023, las legislativas 2025 y las provinciales 2025. Con "Corrientes por departamento", lo mismo adentro de la provincia. Tocar un lugar muestra todos sus resultados, con enlace al escrutinio oficial, y cómo le fue en cada elección. | `resultados.json` |
| **Bancas en juego** | Las bancas de Diputados y del Senado de Corrientes que vencen en 2027: cuántas son, de qué bloque y de quién. | `base.json` (mandatos) |
| Más → **Evolución de LLA** | Cuánto cambió el voto de La Libertad Avanza en cada departamento de Corrientes entre las generales de 2023 y las legislativas de 2025, en mapa y en tabla. | `resultados.json` |
| Más → **Encuestas** | Encuestas 2027 con consultora identificada, tomadas de medios, y el promedio simple de las de primera vuelta y de balotaje. | `encuestas.json` |
| Más → **Participación** | Electores y participación por departamento de Corrientes (elecciones nacionales). | `resultados.json` |
| Más → **Intendencias** | Los 74 municipios de Corrientes coloreados por la fuerza del intendente elegido en 2025. | `intendencias.json` |
| Más → **Simulador** | Se cargan porcentajes a mano y reparte las bancas de la Legislatura por D'Hondt. El piso de 3 % es de referencia y se puede cambiar. | `elecciones.json` (`reparto`) |

Un mismo espacio lleva siempre el mismo color, en todas las elecciones.

### El mapa en el teléfono

En la TV y la computadora el mapa va a la izquierda y, a la derecha, el título con el dato arriba y las referencias abajo. En un teléfono (hasta 640 píxeles de ancho) el orden es otro, para que se sepa qué muestra el mapa sin bajar:

1. Los botones para elegir elección, si la vista los tiene (Comparar).
2. El título y el dato.
3. El mapa. El de la Argentina es alto y angosto: ocupa media pantalla y lleva las referencias al costado, con los números alineados a la derecha. El de Corrientes ocupa todo el ancho y lleva las referencias debajo.

Si la letra es muy grande o el teléfono muy angosto (cuando entran menos de 34 `rem` a lo ancho, que es cuando el cuerpo lleva la clase `grande`), el mapa de la Argentina también va a todo el ancho, con las referencias debajo.

Al tocar una provincia, un departamento o un municipio cambia el título y la página se acomoda para que quede arriba; el mapa sigue a la vista y se puede tocar otro lugar. El detalle (fechas por etapa, resultados) está más abajo, en lo blanco.

Entre 641 y 900 píxeles (una tableta de pie) el mapa va primero y el título debajo: entran los dos en la pantalla.
