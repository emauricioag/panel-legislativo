# Uso

[← Volver al README](../README.md)

## En la TV o en una computadora

Al abrir la página arranca en modo **rotación**: muestra cada sección unos 20 segundos y pasa a la siguiente. Las secciones están arriba, como estaciones de una línea: la amarilla es la que se ve, y el tramo de línea hasta la siguiente se va llenando para mostrar cuánto falta.

Si una sección no entra en la pantalla, avanza **por tramos** de unos 14 segundos. Cada tramo muestra solo los renglones que entran enteros y pone en grande el que más pesa de ese grupo, así nunca se ve un texto cortado. Rotando, cada sección muestra como mucho cuatro tramos; con la sección fija, los muestra todos y vuelve a empezar.

Tocar una sección la deja **fija**: no pasa a otra hasta que se toque **Rotar**. Un punto amarillo al lado del nombre avisa que hay algo nuevo: un proyecto que se movió, una sesión por venir o una edición del Boletín de hoy.

En el encabezado, además de la fecha y la hora, va lo próximo: la sesión que viene, la próxima comisión que integra Leconte o en qué período está la Cámara (extraordinarias o receso). En una ventana ancha y baja, como la de una notebook con el navegador abierto, los logos, las secciones y la hora van en una sola fila.

**Si alguien lo está usando, no se mueve nada** y la lista se ve entera, para bajar con la rueda. Con un clic, la rueda del mouse o el teclado, la pantalla queda quieta dos minutos y después sigue sola desde donde quedó. Con solo mover el mouse, espera unos segundos.

En **Proyectos**, tocar un renglón sube ese proyecto a la franja violeta, con su estado y su recorrido, y al lado de cada uno aparecen el ojo (ver el texto) y la flecha (descargarlo). `Esc` vuelve al de siempre. El detalle está en [Secciones](secciones.md#proyectos-sproyectos).

El puntero y los botones del pie se esconden a los 3 segundos de no usarlos. En una pantalla que se maneja con el dedo (una tableta apaisada, una TV táctil) aparecen al tocar cualquier parte y duran 8 segundos, para llegar a tocarlos. La página le pide al sistema que no apague la pantalla mientras está a la vista.

### Botones del pie

Aparecen al mover el mouse o tocar una tecla.

| Botón | Tecla | Qué hace |
|---|---|---|
| A− y A+ | `−` y `+` | Achica o agranda la letra (de 80 % a 160 %). En la pantalla grande cambia sobre todo la lista, porque lo de la franja violeta ya es grande. Se recuerda en ese equipo. |
| Pantalla completa | `F` | Entra o sale de pantalla completa. |
| ? | `?` | Ayuda: las teclas y el estado de cada fuente. |
| Pausar / Rotar | barra espaciadora | Frena la pantalla o vuelve a rotar. |
| Datos: hh:mm | `R` | Está siempre a la vista. Relee los datos publicados y dice de qué hora son. No gasta tokens. |

### Otras teclas

| Tecla | Qué hace |
|---|---|
| `←` y `→` | Sección anterior o siguiente. Sirven con el control remoto de muchas TV. |
| `↑` y `↓` (o Re Pág y Av Pág) | Tramo anterior o siguiente. |
| `Inicio` y `Fin` | Va al principio o al final de la sección. |
| `1` a `7` | Va directo a esa sección y la deja fija. |
| `Tab` y `Enter` | Recorre y abre todo lo que se puede tocar, también las bancas y las provincias. Recorrer con `Tab` cuenta como usar el panel: la pantalla queda quieta dos minutos y en Proyectos aparecen ver y descargar. |
| `Esc` | Cierra el menú o la ayuda que esté abierta. En Proyectos, suelta el proyecto elegido. |

Ctrl + y Ctrl − del navegador no sirven para la letra, porque todo se mide por el tamaño de la pantalla: hay que usar A− y A+.

### Pie

A la izquierda van el dólar (oficial, blue, MEP y CCL) y el riesgo país, con la variación del último día hábil. Si no entra todo, se ocultan primero los menos importantes.

A la derecha, la hora de los últimos datos. Se pone en ámbar si tienen más de 3 horas o si alguna fuente lleva más de un día sin responder ("1 fuente caída"), y en rojo con más de 8 horas o sin conexión. La sección afectada también lo avisa arriba, con la fecha.

## En el teléfono

Con menos de 900 píxeles de ancho la página cambia de forma:

- No rota. Cada sección se ve completa y se baja con el dedo.
- Las secciones quedan fijas arriba al bajar.
- Lo que va en grande está arriba y la lista, abajo. En la Cámara, la ficha del diputado va debajo del hemiciclo.
- En Proyectos, tocar un renglón lo abre ahí mismo con su recorrido; tocarlo otra vez lo cierra. El ojo y la flecha de cada proyecto están siempre a la vista.
- En el Mapa electoral, primero van el título y el dato, y después el mapa. El de la Argentina ocupa media pantalla y lleva las referencias al costado, así entra todo sin bajar. Al tocar una provincia cambia el título y el mapa sigue a la vista, para tocar otra; sus fechas o sus resultados están más abajo, en lo blanco.
- Los enlaces chicos ("Abrir el PDF", "Leer la nota", "Orden del día", el número de cada Boletín) se tocan en una zona de unos 40 píxeles de alto, más grande que su letra. No cambia lo que se ve.
- Las cotizaciones del pie pasan como una cinta que se desliza sola. Al tocarla se frena un rato.

Para instalarla como app, ver [App (PWA)](pwa.md).

## Parámetros de la dirección

Se agregan después de la dirección, por ejemplo `https://emauricioag.github.io/panel-legislativo/?s=mapa&t=30`.

| Parámetro | Ejemplo | Qué hace |
|---|---|---|
| `s` | `?s=od` | Abre con esa sección fija. Valores: `proyectos`, `od`, `comisiones`, `boctes`, `noticias`, `mapa` (Cámara), `electoral`. |
| `f` | `?s=proyectos&f=media` | Filtro. En Proyectos: `aprob`, `media`, `pref`, `comision`, `Ley`, `Resolución`, `Declaración` o una comisión (`com:Hacienda`). En Noticias: `corrientes`, `camara`, `nacionales`, `finanzas`, `derecha`. |
| `p` | `?s=proyectos&p=20619` | Abre Proyectos con ese proyecto elegido (el número de expediente, sin punto). En la computadora va en grande; en el teléfono se abre en la lista y la página baja hasta él. |
| `v` | `?s=electoral&v=comparar` | Vista del Mapa electoral: `comparar`, `bancas`, `lla`, `encuestas`, `padron`, `intendencias`, `simulador`. |
| `t` | `?t=30` | Segundos por sección en la rotación (mínimo 5; por defecto 20). |
| `z` | `?z=1.3` | Tamaño de letra al abrir (de 0.8 a 1.6). |
| `bancas` | `?s=mapa&bancas` | Muestra el número de cada banca (sirve para cargar dónde se sienta cada uno). |

La dirección se actualiza sola al elegir una sección, un filtro, una vista o un proyecto, así que se puede copiar y compartir tal cual.

## Actualización sola

- La página relee los datos cada 10 minutos, y también al volver a la app si pasaron más de 5.
- Si se publicó una versión nueva de la página (`index.html` cambió), se recarga sola. También se recarga cada 6 horas. Antes comprueba que haya conexión, para que la TV no quede en una página de error, y espera a que nadie la esté usando.
- Si no hay conexión al abrir, muestra la última copia guardada. Si es la primera vez que se abre en ese equipo, avisa y vuelve a intentar cada minuto.
