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

1. Abrir el Mapa con `?s=mapa&bancas` para ver los números.
2. Las bancas se numeran por fila, de adelante hacia atrás y de izquierda a derecha: 1 a 6, 7 a 16 y 17 a 29. La presidencia va aparte.
3. Agregar `"banca": N` al diputado en `base.json`. Los que no tienen banca ocupan las libres, agrupados por bloque en el orden de `partidos`.

## Cambiar días u horarios de comisiones

Editar `comisiones` en `base.json`.

## Cargar una fecha electoral

En `data/elecciones.json`, sumar el hito en la jurisdicción, con `tipo` (`oficial` o `medio`), `fuente`, `url` y `alta` con la fecha del día. Si cambia la situación de la provincia, actualizar `estado`. Subir `actualizado`.

## Cargar una encuesta o un resultado provincial

Ver `encuestas.json` y `prov2025` en [Archivos de datos](datos.md).

## Cambiar la página

Todo está en `index.html`: estilos al principio, estructura en el medio y código al final, sin librerías externas (solo la tipografía de Google Fonts). Las secciones están en la lista `SECCIONES`; cada una tiene su función `paginas()`, su esqueleto en `ESQUELETOS` y su columna lateral en `LATERALES`. Las vistas del Mapa electoral están en `VISTAS_ELEC` (a la vista) y `MENU_ELEC` (botón Más).

Para probar en la computadora antes de publicar: en la carpeta del repositorio, `python3 -m http.server 8000` y abrir `http://localhost:8000`. Con `?s=` se va directo a la sección que se está tocando.

## Problemas frecuentes

| Qué pasa | Qué revisar |
|---|---|
| El pie dice "sin actualizar" en ámbar o rojo | Pestaña **Actions**: si no hay corrida andando, la cadena se cortó. Lanzar una con **Run workflow**. |
| Una sección quedó con datos viejos y el resto anda | Esa fuente está fallando; el motivo figura en `live.json` → `errores`. El panel muestra el último dato bueno. |
| Una sección dice "Sin datos", o la página dice "Sin conexión" aunque haya internet | Probablemente un JSON a mano quedó roto (si es `base.json`, no carga nada). Revisar el último cambio de ese archivo. |
| Una foto nueva no aparece en la app instalada | Falta subir `CACHE` en `sw.js`. |
| El orden del día muestra 0 asuntos | Cambió el formato del PDF de la Cámara; revisar `hcd_ordenes()` en `actualizar.py`. |
| La letra se ve muy grande o muy chica | A− y A+ (se guarda en ese navegador) o `?z=` en la dirección. |
