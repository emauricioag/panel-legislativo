# Robot de datos

[← Volver al README](../README.md)

Los datos que cambian solos los baja un robot que corre en **GitHub Actions**, gratis, sin servidor y sin Claude. Lee las páginas oficiales y de noticias, arma archivos JSON en `data/` y los guarda en el repositorio. GitHub Pages los publica y la página los lee.

## El workflow

Archivo: `.github/workflows/actualizar.yml`, nombre "Actualizar datos del panel".

**Cadena de corridas.** GitHub atrasa mucho las corridas programadas (cumplía el cron cada 4 a 8 horas). Por eso cada corrida, al terminar, **espera y lanza la siguiente**:

- De 7 a 23 (hora de Argentina): espera 25 minutos.
- De 23 a 7: espera 55 minutos.

El cron (`7,37 * * * *`) queda solo para **rearrancar la cadena** si se corta. Si cuando llega el cron ya hay otra corrida andando, no hace nada. Las corridas no se pisan entre sí (`concurrency: actualizar`).

**Pasos de cada corrida:**

1. Se fija si ya hay una cadena andando.
2. Baja el repositorio e instala `pdftotext` (poppler-utils) para leer los PDF.
3. Corre `scripts/actualizar.py` y después `scripts/diputados.py` (si este falla, la corrida sigue igual).
4. Si algo cambió, hace un commit con el mensaje "Datos dd/mm hh:mm" a nombre de `panel-bot` y lo sube a `main`.
5. Espera y lanza la próxima corrida.

Cada corrida dura entre 25 y 60 minutos, casi todo de espera; el límite es 80. Los commits "Datos …" que se ven en el historial son del robot.

### Forzar una corrida

- Desde GitHub: pestaña **Actions** → "Actualizar datos del panel" → **Run workflow**.
- Con la línea de comandos: `gh api -X POST repos/emauricioag/panel-legislativo/actions/workflows/actualizar.yml/dispatches -f ref=main`

Una corrida a mano con una cadena andando no la duplica: hace su trabajo y no lanza otra.

## `scripts/actualizar.py`

Escribe `data/live.json`. Solo usa la biblioteca estándar de Python y `pdftotext`.

Cada fuente va por separado: **si una falla, se conserva el último dato bueno** y el resto sigue. El motivo del error queda en `live.json` → `errores` (la página no lo muestra; sirve para revisar). Si nada cambió, no reescribe el archivo y no hay commit.

| Clave en `live.json` | Fuente | Qué guarda |
|---|---|---|
| `dolar` | dolarapi.com | Compra y venta de oficial, blue, MEP, CCL y mayorista |
| `riesgo_pais` | api.argentinadatos.com | Último valor y fecha |
| `mercado` | Resumen "Jornada financiera" del canal de Telegram de Finanzas Argy | Riesgo país y, cuando figura, el Merval con su variación |
| `bo_corrientes` | corrientes.gob.ar/boletinoficial (respaldo: Google Noticias) | Últimas 6 ediciones; de las dos últimas, la lista de PDF |
| `hcd_od` | hcdcorrientes.gov.ar → Orden del día (PDF) | Último orden del día con todos sus asuntos, marcando los de Leconte, y los anteriores |
| `hcd_noticias` | Feed de hcdcorrientes.gov.ar | Novedades de la Cámara |
| `senado_corrientes` | senadoctes.gov.ar/ordenes.php | Últimos 3 órdenes del día del Senado |
| `noticias` | Google Noticias (búsquedas sobre Corrientes, último día o dos) | Titulares |
| `nacionales` | Google Noticias, sección Nacional | Titulares |
| `medios` | RSS de La Derecha Diario | Solo política y economía |
| `finanzas_argy` | t.me/s/FinanzasArgy (canal público, sin cuenta) | Últimos mensajes |
| `expedientes` | Ficha de cada expediente de Leconte en hcdcorrientes.gov.ar y el feed de expedientes a su nombre | Asunto, comisión y tipo; marca los nuevos y los que cambiaron (con fecha y el asunto anterior) |
| `actualizado` | — | Fecha y hora de la última corrida con cambios |

Detalles:

- Algunos sitios oficiales no mandan el certificado intermedio. El script lo baja solo y reintenta.
- Usa un "User-Agent" corto a propósito: uno de navegador completo dispara el desafío anti-bots del Senado.
- Un asunto que antes salía cortado y ahora sale completo no cuenta como cambio.
- Hay funciones de secciones que se quitaron (BO nacional, agendas del Congreso) que ya no se llaman; el script además borra esas claves viejas de `live.json`.

## `scripts/diputados.py`

Escribe `data/diputados.json` (lo que muestra la ficha de cada diputado en el Mapa) y `data/cache-diputados.json` (lo ya leído; la página no lo usa).

- Corre en cada vuelta del robot pero **trabaja como mucho una vez cada 12 horas**.
- **Asistencias:** lee la portada de cada versión taquigráfica de la Cámara (presentes y ausentes) desde el 10/12/2025, inicio de la composición actual.
- **Proyectos:** recorre las fichas de los expedientes del período y los atribuye a cada autor (resuelve los apellidos repetidos por la inicial o el nombre). Lee hasta 200 fichas nuevas o por revisar por corrida; primero las nuevas, después las no aprobadas que hace más tiempo no mira.
- Mandato y comisiones de cada diputado no salen de acá sino de `base.json`.

## `scripts/resultados.py`

**No lo corre el robot.** Se corre a mano una vez (`python3 scripts/resultados.py`) para armar `data/resultados.json` con los resultados de la Dirección Nacional Electoral (escrutinio provisorio): generales y balotaje 2023 y legislativas 2025, por provincia y por departamento de Corrientes. Esos resultados no cambian. Las provinciales 2025 se cargan a mano en el mismo archivo (ver [Archivos de datos](datos.md)).

## Fuentes con mañas

- **BO de Corrientes** a veces falla por certificado o no responde: entra el respaldo de noticias y la sección lo avisa.
- **finanzasargy.com** le da 403 a GitHub; por eso se lee el canal de Telegram.
- **X (Twitter)** no tiene API gratis: no se usa.
- **hcdcorrientes.gov.ar** no se alcanza desde algunos entornos de prueba; para probar `hcd_ordenes()` sin red, usar un PDF de orden del día guardado.
