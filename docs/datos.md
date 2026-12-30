# Archivos de datos

[← Volver al README](../README.md)

Todo lo que muestra el panel sale de los archivos de `data/`. Algunos los escribe el robot y otros se editan a mano. Aparte está la carpeta [`textos/`](#textos), con la copia del PDF de cada proyecto.

| Archivo | Quién lo escribe | Para qué |
|---|---|---|
| `base.json` | A mano | Proyectos de Leconte, diputados, bloques, comisiones, senadores y períodos de sesiones |
| `live.json` | Robot (`actualizar.py`) | Todo lo que cambia solo: dólar, orden del día, Boletín Oficial, noticias, fichas de expedientes |
| `diputados.json` | Robot (`diputados.py`) | Asistencias y proyectos de cada diputado |
| `cache-diputados.json` | Robot (`diputados.py`) | Lo ya leído; la página no lo usa |
| `elecciones.json` | A mano | Calendario electoral 2027 y regla del simulador |
| `resultados.json` | `resultados.py` (una vez) + a mano | Resultados de elecciones pasadas |
| `encuestas.json` | A mano | Encuestas 2027 |
| `intendencias.json` | A mano | Intendentes de los 74 municipios de Corrientes |
| `economia.json` | Robot (`economia.py`) | Indicadores del informe económico diario; la página no lo usa |
| `mapa-argentina.json` | Una vez, del IGN | Contornos de provincias, departamentos y municipios; no hace falta tocarlo |

Los archivos a mano tienen que seguir siendo JSON válido (comillas dobles, comas entre elementos y sin coma después del último). Si un archivo queda roto, esa parte del panel no carga. Varios traen un campo `_ayuda` o `nota` con instrucciones.

## `base.json`

### `periodos`

Los períodos fuera del ordinario, para que el encabezado diga en qué está la Cámara:

```json
{"nombre": "Extraordinarias", "desde": "2026-12-01", "hasta": "2026-12-31", "fuente": "Decreto 2608/26"}
```

El ordinario (del 1/3 al 30/11, art. 99 de la Constitución de Corrientes) no se carga: el panel lo calcula solo. Fuera de ese período y de los que estén en esta lista, dice "Receso". Si se prorrogan las ordinarias o se convoca a extraordinarias, sumar una entrada con su decreto.

### `proyectos`

Uno por proyecto de Leconte, del más nuevo al más viejo.

```json
{"expte": "20619", "tipo": "Ley", "tema": "Silencio positivo en las autorizaciones administrativas", "comision": "Asuntos Constitucionales y Legislación General", "estado": "En comisión"}
```

- `expte`: número sin punto. Vacío (`""`) si todavía no tiene número; en ese caso agregar `"buscar"` con una palabra del asunto (expresión regular, sin distinguir mayúsculas). Cuando el robot trae la ficha nueva que coincide, el renglón se reemplaza solo.
- `tipo`: `Ley`, `Resolución` o `Declaración` (con tilde; así funcionan los filtros).
- `comision`: si son varias, separadas con punto y coma. De acá sale el cuadro "En qué comisión están" y su filtro.
- `estado`: texto libre. Lo que va después de un punto y coma se muestra abajo, en chico (por ejemplo, "Media sanción (18/11); pasa al Senado"). Los filtros lo leen por palabras: "aprob" o "sanci" (aprobado), "media sanci", "comisi" o "ingres" (en comisión), "prefer" (con preferencia, por ejemplo "Con preferencia para la próxima sesión"). Si la ficha de la Cámara muestra algo más nuevo, el panel lo usa en lugar de este texto.

### `diputados`

Los 30 diputados de la Cámara.

```json
{"apellido": "Tassano", "nombre": "Eduardo Adolfo", "partido": "UCR", "foto": "assets/diputados/tassano.jpg", "cargo": "Presidente de la Cámara", "mandato": "2025-2029", "comisiones": []}
```

- `partido`: tiene que coincidir con un `nombre` de `partidos`.
- `foto`: ruta a la foto cuadrada en `assets/diputados/`.
- `cargo`: si empieza con "Presid", va en la banca de la presidencia.
- `mandato`: `AAAA-AAAA`. Con él se calculan las **Bancas en juego 2027**.
- `banca` (opcional): número de banca (ver [Mantenimiento](mantenimiento.md#cambiar-dónde-se-sienta-un-diputado)).

### `partidos`

Lista de bloques con su color (`{"nombre": "PJ", "color": "#1f5fbf"}`). **El orden de la lista es el orden en el hemiciclo, de izquierda a derecha.** Los colores muy oscuros se aclaran solos para que se vean sobre el fondo.

### `comisiones`

```json
{"nombre": "Asuntos Constitucionales y Legislación General", "dia": "martes", "hora": "18:00", "preside": "Giotta", "leconte": false}
```

`dia` en minúscula y con tilde (`miércoles`, `sábado`); `hora` como `HH:MM`; `leconte: true` marca las que integra.

### `senadores`

Lista oficial del Senado de Corrientes (`lista` con nombre, apellido, mandato y partido), sus `colores` por partido y la `fuente`. Se usa en Bancas en juego.

## `live.json`

Lo escribe el robot en cada corrida; **no se edita a mano** (se pisaría en la próxima). Sus claves están en [Robot de datos](robot.md#scriptsactualizarpy). Las que tienen más estructura:

- `hcd_od`: `sesion`, `fecha`, `hora`, `rotulo`, `pdf`, `informe`, `asuntos` y `anteriores` (`rotulo`, `pdf`, `informe`). Cada asunto lleva `item`, `seccion`, `tipo`, `votar`, `expte` o `nota`, `texto`, `autores` y `leconte`; si tiene despacho, también `tema`, `despacho`, `comision` y `dictamen`.
- `bo_corrientes.items`: una entrada por edición, con `fecha`, `numero`, `link`, `archivos` (`nombre` y `link`) y `actos` (`norma`, `fecha` y `que`, el comienzo del artículo 1º). Una edición sin `actos` se vuelve a leer en la próxima corrida.
- `dolar` y `riesgo_pais`: además del valor, `fecha` y `antes` (el valor del día hábil anterior).
- `errores`: una entrada por fuente que falla, con `desde` (fecha y hora de la primera falla) y `detalle`. Vacío si anda todo. Si el detalle empieza con "la fuente responde", el sitio contesta pero con un dato atrasado, y `desde` es el día de ese dato.
- `expedientes`: un objeto por número de expediente de Leconte, con lo que dice su ficha en la Cámara: `asunto`, `comision` (ahí figuran también la aprobación, la media sanción y el expediente del Senado), `tipo`, `ingreso` (fecha de ingreso a la Cámara, `AAAA-MM-DD`; vacío si la ficha no la trae), `nuevo` (está en la Cámara pero no en `base.json`), `visto` (cuándo se lo vio por primera vez), `cambio` (fecha del último cambio de asunto o de comisión) y `antes` (el asunto anterior).
- `expedientes_visto`: fecha y hora de la última relectura de las fichas de los proyectos.
- `textos`: los números de expediente que ya tienen su PDF guardado en `textos/`. La página usa esta lista para saber si la flecha de descargar baja la copia o abre el PDF de la Cámara.

## `textos/`

Una copia del PDF de cada proyecto de Leconte, tal como lo publica la Cámara: `textos/20619.pdf` es `hcdcorrientes.gov.ar/boletin/Expte 20619.pdf`. La escribe el robot y **no se edita a mano**. Existe para el botón de descargar (ver [Secciones](secciones.md#proyectos-sproyectos)); para ver el texto, la página enlaza siempre el PDF del sitio de la Cámara.

Cada PDF se baja una sola vez. Si la Cámara reemplaza el de un proyecto, borrar ese archivo de `textos/` y el robot lo baja de nuevo en la corrida siguiente.

## `diputados.json`

`actualizado`, `desde` (inicio del período), `sesiones` (cantidad con versión taquigráfica), `ultima_sesion`, `expedientes` (total del período) y `diputados`: un objeto por `"Apellido|Nombre"` con presentes, ausencias (y las últimas), proyectos presentados, aprobados, en comisión, de autoría única, por tipo y los últimos.

## `elecciones.json`

- `etapas`: `alianzas`, `listas`, `primarias`, `generales`, `ballotage`.
- `jurisdicciones`: `nacional` y una por provincia con el código del IGN (`"18"` es Corrientes, `"02"` la Ciudad de Buenos Aires).

```json
"18": {
  "nombre": "Corrientes", "estado": "nacional",
  "cargos": "Gobernador, diputados y senadores provinciales…",
  "resumen": "Una o dos frases.",
  "hitos": [
    {"etapa": "generales", "fecha": "2027-10-24", "texto": "24 de octubre de 2027",
     "tipo": "oficial", "fuente": "Decreto …", "url": "https://…", "nota": "", "alta": "2026-12-17"}
  ]
}
```

- `estado` pinta el mapa: `oficial`, `anunciada`, `nacional` (vota con la nacional), `desdobla` (sin fecha), `sin` (sin definir) o `ninguna` (sin elección provincial).
- En cada hito, `tipo` es `oficial` (ley, decreto o cronograma de un tribunal) o `medio` (nota periodística). `fecha` va solo si hay día cierto; `texto` es lo que se muestra. Una etapa sin hitos se muestra como "Sin definir".
- `alta`: el día en que se cargó; durante 7 días se marca como **Nuevo** en "Lo que viene".
- `fuenteGeneral` (opcional): fuente de la jurisdicción entera.
- `reparto`: `piso` (porcentaje mínimo del simulador), `texto` y `fuente`.
- Subir `actualizado` al editar.

## `resultados.json`

- `elecciones`: lista de elecciones. Las nacionales (`gen2023`, `bal2023`, `gen2025`) las arma `resultados.py` con `pais`, `provincias` y `corrientes` (por departamento).
- `prov2025` (tipo `provincial`) se carga a mano: en `provincias`, por código del IGN, `fecha`, `cargo`, `participacion`, `partidos` (`[{"n": "Nombre", "p": 30.7, "c": ""}]`, con `c` para forzar un color), `fuente`, `oficial` (enlace al tribunal) y `url` (de dónde salen los números).
- `dine` y `departamentos`: tablas de códigos para armar los enlaces al escrutinio oficial.

## `encuestas.json`

Una entrada por encuesta, con consultora identificada:

```json
{"consultora": "…", "fecha": "2026-11-05", "alcance": "nacional", "tipo": "primera vuelta",
 "pregunta": "…", "resultados": [{"n": "Candidato", "p": 32}], "muestra": "online, 1.552 casos", "url": "https://…"}
```

`fecha` es el fin del campo (o la fecha de la nota); `alcance`: `nacional` o `corrientes`; `tipo`: `primera vuelta`, `balotaje` o `gestion`. Siempre se muestran con etiqueta Medio.

## `intendencias.json`

`municipios`: por nombre de municipio del IGN, `{"intendente": "…", "fuerza": "…", "partido": "…"}`. `fuerza` agrupa para colorear; `partido` va tal como lo da la fuente. Arriba, `mandato`, `fuente`, `url`, `tipo` y `resumen`.
