# Panel legislativo

Panel para proyectar en una TV del despacho del Dip. Leconte (HCD Corrientes). Pasa solo de una sección a otra cada 20 segundos.

## Cómo se usa

Abrir la página en el navegador de la TV y ponerla en pantalla completa. Las tarjetas de arriba dejan fija una sección; "Rotar" vuelve al modo automático. En el teléfono la página no rota: cada tarjeta muestra la sección completa.

- `?t=30` cambia los segundos por pantalla.
- `?s=mapa` deja fija una sección (`proyectos`, `od`, `comisiones`, `congreso`, `bo`, `boctes`, `presidente`, `noticias`, `mapa`, `electoral`).
- Con teclado o control remoto, las flechas izquierda y derecha pasan de pantalla.

## Cómo se actualiza

GitHub Actions corre `scripts/actualizar.py` cada 30 minutos y guarda el resultado en `data/live.json`. La página relee los datos cada 10 minutos. No hace falta ningún servidor ni pagar nada.

Para forzar una actualización: pestaña **Actions** → "Actualizar datos del panel" → **Run workflow**.

## Qué se edita a mano

`data/base.json` tiene los datos que no salen de una página web:

- `proyectos`: los expedientes de Leconte con su tema y estado. El robot avisa en la TV cuando cambia la ficha de alguno en el sitio de la Cámara, y suma solo los expedientes nuevos que aparezcan a su nombre.
- `diputados` y `partidos`: el mapa de la Cámara (orden de izquierda a derecha y color de cada partido).
- `comisiones`: días y horarios de las comisiones permanentes.

`data/elecciones.json` tiene el calendario electoral 2027 de la sección **Mapa electoral**: por jurisdicción, las fechas de cierre de alianzas, cierre de listas, primarias, generales y ballotage, cada una con su fuente y la etiqueta `oficial` (ley, decreto o cronograma de un tribunal) o `medio` (nota periodística). Lo que no está cargado se muestra como "Sin definir". `estado` pinta la provincia en el mapa. Los contornos (`data/mapa-argentina.json`, provincias y departamentos de Corrientes) salen del Instituto Geográfico Nacional y no hace falta tocarlos.

`data/resultados.json` alimenta **Comparar elecciones** (generales y balotaje 2023, legislativas 2025 por provincia y por departamento de Corrientes) y la **Evolución de LLA**. Los resultados nacionales los baja `python3 scripts/resultados.py` desde la Dirección Nacional Electoral (escrutinio provisorio); las provinciales 2025 se cargan a mano en la elección `prov2025`, con `oficial` (link al tribunal) y `url` (de dónde salen los números). **Bancas en juego 2027** se calcula con el mandato de cada diputado en `base.json`.

## Fuentes

| Sección | Fuente |
|---|---|
| Proyectos de Leconte | Fichas de expedientes de hcdcorrientes.gov.ar |
| Orden del día | PDF del último orden del día de la HCD |
| Comisiones y sesiones | Tabla fija + órdenes del día de la HCD y del Senado de Corrientes |
| Congreso | Agenda del Senado de la Nación y agenda de comisiones de Diputados |
| Boletines oficiales | boletinoficial.gob.ar y boletinoficial.corrientes.gob.ar; si no responden, noticias sobre normas publicadas |
| Presidente | Noticias sobre sus publicaciones en X y discursos de Casa Rosada |
| Noticias | Google News (Corrientes), La Derecha Diario (política y economía) y canal de YouTube de Carajo |
| Mapa electoral | Carga manual con fuentes oficiales y de medios; contornos del IGN |
| Dólar y riesgo país | dolarapi.com y argentinadatos.com |
