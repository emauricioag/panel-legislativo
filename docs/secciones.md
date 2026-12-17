# Secciones

[← Volver al README](../README.md)

El panel tiene siete secciones, en este orden. Cada una tiene una **columna lateral** a la derecha (en el teléfono va arriba de la sección) con un resumen propio; Noticias no lleva y usa todo el ancho.

Mientras llegan los datos, cada sección muestra un esqueleto gris con su forma, para que la pantalla no salte.

## Proyectos (`?s=proyectos`)

Los proyectos del Dip. Leconte, en tarjetas de diez por pantalla. Cada tarjeta lleva el número de expediente, el tema, el tipo, la comisión y un chip con el estado. Tocarla abre el PDF del expediente en el sitio de la Cámara.

- **Primero van los que se movieron**: un proyecto cuya ficha cambió en los últimos 7 días (asunto o comisión) lleva el chip "Cambió el dd/mm" y sube al principio.
- **Proyectos nuevos solos**: si en la Cámara aparece un expediente nuevo de Leconte que no está en `base.json`, el panel lo suma con estado "Ingresado".
- **Proyectos sin número**: se cargan en `base.json` con `"expte": ""` y un `"buscar"`. Cuando el robot trae la ficha nueva cuyo asunto coincide, la tarjeta sin número se reemplaza sola por la del expediente.
- **El estado** sale de `base.json`, salvo que la ficha de la Cámara muestre algo más nuevo: aprobación (con número de ley, resolución o declaración), media sanción o giro a comisión.

**Columna lateral:** números de presentados, aprobados, con media sanción, en comisión y con preferencia, y por tipo (ley, resolución, declaración). **Cada número es un botón que filtra la sección** (y queda en la dirección con `?f=`). Debajo, los que tienen preferencia y los movimientos de la semana (o los últimos presentados).

## Orden del día (`?s=od`)

El último orden del día de la Cámara de Diputados de Corrientes, leído del PDF oficial: título, cantidad de asuntos y enlaces al PDF completo y al informe. Primero, destacados, los asuntos del Dip. Leconte; después el resto en grilla. Cada asunto abre el PDF de su expediente o nota. Lee tanto las sesiones ordinarias como las extraordinarias.

**Columna lateral:** fecha de la sesión (hoy, próxima o última), los asuntos de Leconte, qué trae el orden del día por tipo de asunto y los últimos órdenes del día del Senado de Corrientes.

## Comisiones (`?s=comisiones`)

Las comisiones permanentes por día de la semana, empezando por hoy. Las de hoy que ya pasaron se ven atenuadas; las que integra Leconte van marcadas. Debajo, las últimas sesiones con orden del día (Diputados y Senado) y las novedades de la Cámara.

**Columna lateral:** próximas reuniones, las comisiones que integra Leconte y números (cuántas hay, cuántas se reúnen hoy).

Los días y horarios se cargan a mano en `base.json`.

## BO Ctes. (`?s=boctes`)

Las últimas ediciones del Boletín Oficial de Corrientes, con sus anexos y enlace al PDF. Si el sitio del Boletín no responde, se muestran noticias sobre normas publicadas y la sección lo avisa.

**Columna lateral:** última edición, novedades de la Cámara y órdenes del día del Senado.

## Noticias (`?s=noticias`)

Una sola lista, de la más nueva a la más vieja, con el medio en la esquina de cada tarjeta. Junta Google Noticias (portada nacional y búsquedas sobre Corrientes), el canal de Telegram de Finanzas Argy y La Derecha Diario (solo política y economía). Los titulares repetidos se muestran una sola vez. Sin columna lateral.

## Mapa (`?s=mapa`)

El hemiciclo de la Cámara de Diputados de Corrientes con la foto de cada diputado, coloreado por bloque. Tres filas de 6, 10 y 13 bancas y la presidencia abajo al medio. Leconte va con un borde blanco.

**Tocar una banca** muestra la ficha del diputado en la columna lateral: partido, mandato, asistencias y proyectos en el período (desde el 10/12/2025), comisiones y últimos proyectos. Tocarla otra vez vuelve al resumen por bloques. La ficha de Leconte toma sus números de `base.json`, igual que la sección Proyectos; la del resto, de `diputados.json`.

Cada diputado se sienta donde dice su campo `banca` en `base.json`; los que no lo tienen ocupan las bancas libres agrupados por bloque. `?bancas` muestra la numeración (ver [Mantenimiento](mantenimiento.md#cambiar-dónde-se-sienta-un-diputado)).

**Columna lateral sin banca elegida:** los bloques con su cantidad de bancas.

## Mapa electoral (`?s=electoral`)

Herramientas para las elecciones 2027. Arriba hay tres vistas a la vista y un botón **Más** con el resto.

| Vista | Qué muestra | Datos |
|---|---|---|
| **Calendario 2027** | Mapa de la Argentina por provincia, pintado según cómo está su calendario (fecha oficial, anunciada por medios, vota con la nacional, desdobla sin fecha, sin definir, sin elección provincial). Tocar una provincia muestra sus fechas por etapa (alianzas, listas, primarias, generales, ballotage), qué se elige y la fuente, con etiqueta **Oficial** o **Medio**. "Nación" vuelve a la elección nacional. | `elecciones.json`, `mapa-argentina.json` |
| **Comparar elecciones** | Ganador por provincia en cada elección cargada (generales y balotaje 2023, legislativas 2025, provinciales 2025). Con el zoom a Corrientes, por departamento. Tocar un lugar muestra todos sus resultados, con enlace al escrutinio oficial. | `resultados.json` |
| **Bancas en juego** | Las bancas de Diputados y del Senado de Corrientes que vencen en 2027, por bloque, y un escenario ilustrativo de reparto por D'Hondt con el voto de 2025. | `base.json` (mandatos) |
| Más → **Cuenta regresiva** | Próximas fechas con día cierto. Las cargadas en los últimos 7 días llevan "Nuevo". | `elecciones.json` |
| Más → **Evolución de LLA** | El voto de La Libertad Avanza por departamento de Corrientes en cada elección. | `resultados.json` |
| Más → **Encuestas** | Encuestas 2027 con consultora identificada, siempre con etiqueta Medio, y el promedio simple de las de primera vuelta con la misma pregunta. | `encuestas.json` |
| Más → **Padrón y participación** | Electores y participación por departamento de Corrientes (elecciones nacionales). | `resultados.json` |
| Más → **Intendencias** | Los 74 municipios de Corrientes coloreados por la fuerza del intendente elegido en 2025. | `intendencias.json` |
| Más → **Simulador de bancas** | Se cargan porcentajes a mano y reparte las bancas de la Legislatura por D'Hondt. El piso de 3% es de referencia y se puede cambiar. | `elecciones.json` (`reparto`) |

**Columna lateral:** próximas fechas con día cierto y el conteo de las 24 jurisdicciones por estado.
