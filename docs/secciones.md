# Secciones

[← Volver al README](../README.md)

El panel tiene siete secciones, en este orden. Casi todas tienen una **columna lateral** a la derecha con un resumen propio; Noticias y algunas vistas del Mapa electoral usan todo el ancho. En la TV, los renglones de la columna que no entran se ocultan enteros. En el teléfono, el resumen va arriba de la lista y el resto, abajo.

Mientras llegan los datos se ve un esqueleto gris con la forma de las tarjetas, para que la pantalla no salte.

## Proyectos (`?s=proyectos`)

Los proyectos del Dip. Leconte. Cada tarjeta lleva el número de expediente, el tipo, el tema, la comisión y el estado, y al tocarla abre el PDF del expediente en el sitio de la Cámara.

- **Filtros:** los botones de arriba son también los números: presentados, aprobados, con media sanción, con preferencia, en comisión, leyes, resoluciones y declaraciones. Tocar uno filtra la lista; tocarlo otra vez lo quita.
- **Primero van los que se movieron**: un proyecto cuya ficha cambió en los últimos 7 días lleva el chip "Cambió el dd/mm" y sube al principio, junto con los que todavía no tienen número.
- **Proyectos nuevos solos**: si en la Cámara aparece un expediente nuevo de Leconte que no está en `base.json`, el panel lo suma con estado "Ingresado".
- **Proyectos sin número**: se cargan en `base.json` con `"expte": ""` y un `"buscar"`. Cuando el robot trae la ficha nueva cuyo asunto coincide, la tarjeta sin número se reemplaza sola por la del expediente.
- **El estado** sale de `base.json`, salvo que la ficha de la Cámara muestre algo más nuevo: aprobación (con número de ley, resolución o declaración), media sanción o giro a comisión.

**Columna lateral:** los últimos movimientos (lo último que pasó con cada proyecto y cuándo, según las fichas de la Cámara) y en qué comisión está cada uno. Tocar una comisión muestra solo los suyos; arriba queda un botón con una cruz para volver a verlos todos.

## Orden del día (`?s=od`)

El último orden del día de la Cámara de Diputados de Corrientes, leído del PDF oficial. El título dice qué sesión es, el día, la hora y si es la próxima o la última. Lee tanto las sesiones ordinarias como las extraordinarias.

Los asuntos van agrupados por importancia:

1. **A votación:** preferencias, expedientes para tratar y todo lo que el orden del día manda a votar.
2. **Del Dip. Leconte:** el resto de sus asuntos, resaltados.
3. **Con despacho de comisión:** con el número de despacho, la comisión y el dictamen (favorable, favorable con cambios, rechazo).
4. Lo que viene del Ejecutivo o del Senado y los proyectos nuevos, por tipo. Las declaraciones y las comunicaciones quedan plegadas; se abren al tocar el título.

Cada asunto abre el PDF de su expediente o nota. Arriba están los enlaces al orden del día completo y al informe de la Cámara.

**Columna lateral:** qué trae el orden del día (tocar un renglón lleva a ese grupo), las sesiones anteriores con su orden del día y su informe, y los últimos órdenes del día del Senado de Corrientes.

## Comisiones (`?s=comisiones`)

Las comisiones permanentes por día de la semana, empezando por hoy. Las de hoy que ya pasaron se ven atenuadas y las que integra Leconte van resaltadas. Fuera del período ordinario (del 1/3 al 30/11) un aviso recuerda confirmar el horario.

**Columna lateral:** novedades de la Cámara. En el teléfono, además, las comisiones que integra Leconte.

Los días y horarios se cargan a mano en `base.json`.

## Boletín Oficial (`?s=boctes`)

Las últimas seis ediciones del Boletín Oficial de Corrientes. De cada una, las leyes, los decretos y las resoluciones que trae, con el comienzo de su artículo 1º tal como está en el Boletín. Los decretos de trámite (modificaciones presupuestarias y aprobación de resoluciones) se juntan en un renglón. Abajo, los PDF de la edición completa, los anexos y los sucesorios.

**Columna lateral:** las leyes publicadas en esas ediciones.

## Noticias (`?s=noticias`)

Una sola lista, de la más nueva a la más vieja, con el medio en la esquina de cada tarjeta. Junta Google Noticias (portada nacional y búsquedas sobre Corrientes), el canal de Telegram de Finanzas Argy y La Derecha Diario (solo política y economía). Los titulares repetidos se muestran una sola vez y los que nombran a Leconte van resaltados. Arriba se puede filtrar por origen. Sin columna lateral.

## Cámara (`?s=mapa`)

El hemiciclo de la Cámara de Diputados de Corrientes con la foto de cada diputado y un aro con el color de su bloque. Tres filas de 6, 10 y 13 bancas y la presidencia abajo al medio. En el teléfono son cuatro filas, con fotos más grandes y sin nombres.

**Tocar una banca** (o un nombre en la columna) muestra la ficha del diputado: partido, mandato, proyectos y asistencias en el período (desde el 10/12/2025), comisiones y últimos proyectos. Tocarla otra vez vuelve al resumen por bloques. La ficha de Leconte toma sus números de `base.json`, igual que la sección Proyectos; la del resto, de `diputados.json`.

Cada diputado se sienta donde dice su campo `banca` en `base.json`; los que no lo tienen ocupan las bancas libres agrupados por bloque. `?bancas` muestra la numeración (ver [Mantenimiento](mantenimiento.md#cambiar-dónde-se-sienta-un-diputado)).

**Columna lateral sin banca elegida:** los bloques con sus integrantes.

## Mapa electoral (`?s=electoral`)

Herramientas para las elecciones 2027. Arriba hay tres vistas a la vista y un botón **Más** con el resto.

| Vista | Qué muestra | Datos |
|---|---|---|
| **Calendario 2027** | Mapa de la Argentina por provincia, pintado según cómo está su calendario (fecha oficial, anunciada por medios, vota con la nacional, desdobla sin fecha, sin definir, sin elección provincial). Tocar una provincia muestra sus fechas por etapa (alianzas, listas, primarias, generales, ballotage), qué se elige y la fuente, con etiqueta **Oficial** o **Medio**. Tocarla otra vez vuelve a la elección nacional. Al costado, **Lo que viene**: las próximas fechas con día cierto y cuántos días faltan. Las cargadas en los últimos 7 días llevan "Nuevo". | `elecciones.json`, `mapa-argentina.json` |
| **Comparar elecciones** | Quién ganó en cada provincia en las generales y el balotaje 2023, las legislativas 2025 y las provinciales 2025. Con "Corrientes por departamento", lo mismo adentro de la provincia. Tocar un lugar muestra todos sus resultados, con enlace al escrutinio oficial. | `resultados.json` |
| **Bancas en juego** | Las bancas de Diputados y del Senado de Corrientes que vencen en 2027, por bloque y con nombre. | `base.json` (mandatos) |
| Más → **Evolución de LLA** | Cuánto cambió el voto de La Libertad Avanza en cada departamento de Corrientes entre las generales de 2023 y las legislativas de 2025, en mapa y en tabla. | `resultados.json` |
| Más → **Encuestas** | Encuestas 2027 con consultora identificada, siempre con etiqueta Medio, y el promedio simple de las de primera vuelta con la misma pregunta. | `encuestas.json` |
| Más → **Padrón y participación** | Electores y participación por departamento de Corrientes (elecciones nacionales). | `resultados.json` |
| Más → **Intendencias** | Los 74 municipios de Corrientes coloreados por la fuerza del intendente elegido en 2025. | `intendencias.json` |
| Más → **Simulador de bancas** | Se cargan porcentajes a mano y reparte las bancas de la Legislatura por D'Hondt. El piso de 3 % es de referencia y se puede cambiar. | `elecciones.json` (`reparto`) |

Un mismo espacio lleva siempre el mismo color, en todas las elecciones.
