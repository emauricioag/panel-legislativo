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
2. Baja el repositorio e instala `pdftotext` (poppler-utils) y `pypdf`, para leer los PDF.
3. Corre `scripts/actualizar.py`, `scripts/diputados.py` y `scripts/economia.py`, cada uno en su paso. Si uno falla, los demás siguen igual y la cadena no se corta.
4. Si algo cambió en `data/`, en `informes/` o en `textos/`, hace un commit con el mensaje "Datos dd/mm hh:mm" a nombre de `panel-bot` y lo sube a `main`.
5. Corre `scripts/avisos.py`: avisa si algo lleva más de un día fallando (ver [Avisos](#avisos-cuando-algo-falla)).
6. Espera y lanza la próxima corrida.

Cada corrida dura entre 25 y 60 minutos, casi todo de espera; el límite es 80. Los commits "Datos …" que se ven en el historial son del robot.

### Forzar una corrida

- Desde GitHub: pestaña **Actions** → "Actualizar datos del panel" → **Run workflow**.
- Con la línea de comandos: `gh api -X POST repos/emauricioag/panel-legislativo/actions/workflows/actualizar.yml/dispatches -f ref=main`

Una corrida a mano con una cadena andando no la duplica: hace su trabajo y no lanza otra.

## `scripts/actualizar.py`

Escribe `data/live.json` y guarda en `textos/` la copia del PDF de cada proyecto de Leconte. Usa la biblioteca estándar de Python, `pdftotext` y `pypdf`.

Cada fuente va por separado: **si una falla, se conserva el último dato bueno** y el resto sigue. En `live.json` → `errores` queda desde cuándo falla y por qué. Si pasa más de un día, la página lo avisa: el pie se pone en ámbar ("1 fuente caída"), la sección muestra la fecha del último dato y la ayuda (tecla `?`) dice cuál es. Si nada cambió, no reescribe el archivo y no hay commit.

| Clave en `live.json` | Fuente | Qué guarda |
|---|---|---|
| `dolar` | dolarapi.com | Compra y venta de oficial, blue, MEP, CCL y mayorista, con el valor del día hábil anterior (`antes`) |
| `riesgo_pais` | api.argentinadatos.com y mercados.ambito.com | Último valor y fecha, con el anterior. Se consultan las dos y vale la del dato más nuevo; si una no responde, alcanza con la otra |
| `bo_corrientes` | boletin.corrientes.gob.ar | Últimas 6 ediciones, con sus PDF y las normas que trae cada una |
| `hcd_od` | hcdcorrientes.gov.ar → Orden del día (PDF) | Último orden del día con todos sus asuntos y el informe; enlaces a las sesiones anteriores |
| `hcd_noticias` | Feed de hcdcorrientes.gov.ar | Novedades de la Cámara |
| `senado_corrientes` | senadoctes.gov.ar/ordenes.php | Últimos 3 órdenes del día del Senado |
| `noticias` | Google Noticias (búsquedas sobre Corrientes, último día o dos) | Titulares |
| `nacionales` | Google Noticias, sección Nacional | Titulares |
| `medios` | RSS de La Derecha Diario | Solo política y economía |
| `finanzas_argy` | t.me/s/FinanzasArgy (canal público, sin cuenta) | Últimos mensajes |
| `expedientes` | Ficha de cada expediente de Leconte en hcdcorrientes.gov.ar y el feed de expedientes a su nombre | Asunto, comisión, tipo y fecha de ingreso; marca los nuevos y los que cambiaron (con fecha y el asunto anterior) |
| `textos` | El PDF de cada proyecto de Leconte (`hcdcorrientes.gov.ar/boletin/Expte N.pdf`) | Los números de expediente cuyo PDF ya está copiado en `textos/` |
| `actualizado` | — | Fecha y hora de la última corrida con cambios |

Detalles:

- Algunos sitios oficiales no mandan el certificado intermedio. El script lo baja de la dirección que indica el propio certificado y reintenta; la verificación sigue siendo completa.
- Si un sitio responde que está saturado (429, 502, 503 o 504), espera 6 segundos y prueba una vez más.
- La variación diaria del dólar y del riesgo país sale de comparar con el valor guardado del día anterior: después de un corte largo, tarda un día hábil en volver a aparecer.
- **Dato viejo.** Si la fuente del dólar o del riesgo país responde pero su último dato tiene cuatro días hábiles o más, se anota en `errores` como si estuviera caída ("la fuente responde, pero su último dato es del dd/mm"). El dato se muestra igual. Aparte, el pie de la página pone la fecha ("al 25/12") al lado de cualquier cotización que no sea de hoy o de ayer.
- **Fichas de los proyectos de Leconte.** El feed de expedientes a su nombre se mira en cada corrida, así uno nuevo aparece enseguida. Las fichas ya conocidas se releen cada 3 horas (los miércoles, día de sesión, cada hora): `expedientes_visto` guarda la hora de la última lectura.
- **Textos de los proyectos.** Después de las fichas, el robot copia a `textos/N.pdf` el PDF de cada proyecto de Leconte (los de `base.json` y los nuevos que aparecen en el feed) y anota en `textos` cuáles tiene. Sirve para el botón de descargar de la página: un navegador solo deja forzar la descarga de un archivo que sale del mismo sitio que la página, y la Cámara no da permiso para bajarlo desde otro. Cada PDF **se baja una sola vez**; lo que ya está guardado no se vuelve a pedir. Si la Cámara todavía no publicó el PDF (responde 404), se prueba de nuevo en la corrida siguiente. Ante cualquier otra falla no se pide ninguno más hasta la próxima corrida, para no insistirle a un sitio que no responde. Solo se guarda lo que es un PDF de hasta 15 MB. No cuenta como fuente: si falla no hay aviso, y mientras tanto la flecha de la página abre el PDF de la Cámara.
- Ante un corte o una demora de la conexión, espera 4 segundos y prueba una vez más. Las dos búsquedas de Google Noticias van separadas por 3 segundos.
- Usa un "User-Agent" corto a propósito: uno de navegador completo dispara el desafío anti-bots del Senado.
- Un asunto que antes salía cortado y ahora sale completo no cuenta como cambio.

### El Boletín Oficial: `scripts/boletin.py`

Lee la lista de ediciones y baja el PDF de cada una (una sola vez: lo ya leído se conserva). De cada norma guarda el nombre, la fecha y **el comienzo de su artículo 1º**, tal como está: solo acomoda el verbo ("DESÍGNASE" pasa a "Designa"), las mayúsculas y las fechas, y saca documentos y claves de personas. Lo que viene todo en mayúsculas pasa a nombre propio ("HORACIO DAVID ORTEGA" a "Horacio David Ortega"), con las preposiciones y los meses en minúscula ("ANTE LA COMISIÓN" a "ante la Comisión", "1 DE ENERO" a "1 de enero"); un artículo que abre el nombre conserva su mayúscula ("La Cruz", "La Libertad Avanza"). No resume ni interpreta. Si un PDF viene escaneado, la edición sale igual, sin el detalle.

### Las fichas de los expedientes: `scripts/fichas.py`

Pasa el texto de la ficha de un expediente (`hcdcorrientes.gov.ar/expedientes/N/`) a sus campos: tipo, asunto, autores, partido, ingreso, comisión y, en los que vienen del Senado o del Ejecutivo, origen. Las fichas no traen siempre los mismos campos (las de varios autores no tienen "Bloque" y algunas no tienen autor): cada campo termina donde empieza el rótulo que sigue. La usan `actualizar.py` y `diputados.py`.

### El orden del día: `scripts/ordenes.py`

Recibe el texto del PDF y lo separa en asuntos: expediente o nota, tipo, tema, autores, sección, si se vota, despacho, comisión y dictamen. Está probado con los órdenes del día de 2026, ordinarias y extraordinarias.

## `scripts/diputados.py`

Escribe `data/diputados.json` (lo que muestra la ficha de cada diputado en la sección Cámara) y `data/cache-diputados.json` (lo ya leído; la página no lo usa).

- Corre en cada vuelta del robot pero **trabaja como mucho una vez cada 12 horas**.
- **Asistencias:** lee la portada de cada versión taquigráfica de la Cámara (presentes y ausentes) desde el 10/12/2025, inicio de la composición actual.
- **Proyectos:** recorre las fichas de los expedientes del período y los atribuye a cada autor (resuelve los apellidos repetidos por la inicial o el nombre). Lee hasta 200 fichas nuevas o por revisar por corrida; primero las nuevas, después las no aprobadas que hace más tiempo no mira.
- Las fichas guardadas llevan `"v": 2`. Las anteriores que habían quedado sin autor o sin asunto (el lector viejo se confundía con las fichas sin "Bloque") se releen una vez.
- Mandato y comisiones de cada diputado no salen de acá sino de `base.json`.

## `scripts/economia.py`

Arma el informe diario de datos económicos para redes (`data/economia.json` e `informes/economia/`). El panel no lo usa.

## Avisos cuando algo falla

`scripts/avisos.py` corre al final de cada vuelta y avisa **una sola vez por problema**:

- una fuente que lleva más de un día sin responder, o que responde con datos atrasados;
- un script del robot que terminó con error.

Abre un *issue* en el repositorio con la etiqueta `robot`, asignado al dueño: GitHub se lo manda por mail a la dirección de su cuenta. Cuando el problema se arregla, cierra el issue solo. Los cortes de menos de un día no se avisan: se arreglan solos.

**Para que además llegue por mail a otras direcciones** hay que cargar tres secretos en GitHub (Settings → Secrets and variables → Actions → New repository secret). No se escriben en el código porque el repositorio es público:

| Secreto | Qué va |
|---|---|
| `MAIL_USUARIO` | La cuenta de Gmail que manda el aviso |
| `MAIL_CLAVE` | Una "contraseña de aplicación" de esa cuenta (myaccount.google.com/apppasswords; pide tener la verificación en dos pasos). No es la clave común |
| `MAIL_PARA` | Las direcciones que reciben el aviso, separadas por coma |

Sin esos secretos, el aviso sale igual por el issue.

## `scripts/resultados.py`

**No lo corre el robot.** Se corre a mano una vez (`python3 scripts/resultados.py`) para armar `data/resultados.json` con los resultados de la Dirección Nacional Electoral (escrutinio provisorio): generales y balotaje 2023 y legislativas 2025, por provincia y por departamento de Corrientes. Esos resultados no cambian. Las provinciales 2025 se cargan a mano en el mismo archivo (ver [Archivos de datos](datos.md)).

## Fuentes con mañas

- **Boletín Oficial de Corrientes**: el sitio se mudó a `boletin.corrientes.gob.ar` en diciembre de 2026 y no manda el certificado intermedio. Si vuelve a mudarse, cambiar `SITIO` en `boletin.py`.
- **finanzasargy.com** le da 403 a GitHub; por eso se lee el canal de Telegram.
- **X (Twitter)** no tiene API gratis: no se usa.
- **hcdcorrientes.gov.ar** no se alcanza desde algunos entornos de prueba; para probar `ordenes.leer()` sin red, pasarle el texto de un PDF guardado (`pdftotext -layout archivo.pdf -`).
