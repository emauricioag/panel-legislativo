# Uso

[← Volver al README](../README.md)

## En la TV o en una computadora

Al abrir la página arranca en modo **rotación**: muestra cada sección unos 20 segundos y pasa a la siguiente. La pestaña de la sección que se ve se va llenando para mostrar cuánto falta.

Si una sección no entra en la pantalla, avanza **por tramos** de unos 14 segundos. Cada tramo empieza al borde de una tarjeta y lo que no entra entero queda para el siguiente, así nunca se ve una tarjeta cortada. Rotando, cada sección muestra como mucho cuatro tramos; con la sección fija, los muestra todos y vuelve a empezar.

Arriba están las pestañas de las secciones. Tocar una la deja **fija**: no pasa a otra hasta que se toque **Rotar**. Un punto ámbar en la pestaña avisa que hay algo nuevo: un proyecto que se movió, una sesión por venir o una edición del Boletín de hoy.

En el encabezado, además de la hora, figuran la próxima sesión, la próxima comisión que integra Leconte y en qué período está la Cámara (ordinario, extraordinario o receso).

**Si alguien lo está usando, no se mueve nada.** Con un clic, la rueda del mouse o el teclado, la pantalla queda quieta dos minutos y después sigue sola desde donde quedó. Con solo mover el mouse, espera unos segundos.

El puntero y los botones del pie se esconden a los 3 segundos de no usarlos. La página le pide al sistema que no apague la pantalla mientras está a la vista.

### Botones del pie

Aparecen al mover el mouse o tocar una tecla.

| Botón | Tecla | Qué hace |
|---|---|---|
| A− y A+ | `−` y `+` | Achica o agranda la letra (de 80 % a 160 %). Se recuerda en ese equipo. |
| Pantalla completa | `F` | Entra o sale de pantalla completa. |
| ? | `?` | Ayuda: las teclas y el estado de cada fuente. |
| Pausar / Rotar | barra espaciadora | Frena la pantalla o vuelve a rotar. |
| Datos: hh:mm | `R` | Está siempre a la vista. Relee los datos publicados y dice de qué hora son. No gasta tokens. |

### Otras teclas

| Tecla | Qué hace |
|---|---|
| `←` y `→` | Sección anterior o siguiente. Sirven con el control remoto de muchas TV. |
| `↑` y `↓` (o Re Pág y Av Pág) | Sube o baja un tramo. |
| `Inicio` y `Fin` | Va al principio o al final de la sección. |
| `1` a `7` | Va directo a esa sección y la deja fija. |
| `Tab` y `Enter` | Recorre y abre todo lo que se puede tocar, también las bancas y las provincias. |

Ctrl + y Ctrl − del navegador no sirven para la letra, porque todo se mide por el tamaño de la pantalla: hay que usar A− y A+.

### Pie

A la izquierda van el dólar (oficial, blue, MEP y CCL) y el riesgo país, con la variación del último día hábil. Si no entra todo, se ocultan primero los menos importantes.

A la derecha, la hora de los últimos datos. Se pone en ámbar si tienen más de 3 horas o si alguna fuente lleva más de un día sin responder ("1 fuente caída"), y en rojo con más de 8 horas o sin conexión. La sección afectada también lo avisa arriba, con la fecha.

## En el teléfono

Con menos de 900 píxeles de ancho la página cambia de forma:

- No rota. Cada pestaña muestra su sección completa y se baja con el dedo.
- Las pestañas quedan fijas arriba, debajo del encabezado.
- El resumen de cada sección va arriba de la lista y el resto de la columna lateral, abajo. En la Cámara, la ficha del diputado va debajo del hemiciclo.
- Las cotizaciones del pie pasan como una cinta que se desliza sola. Al tocarla se frena un rato.

Para instalarla como app, ver [App (PWA)](pwa.md).

## Parámetros de la dirección

Se agregan después de la dirección, por ejemplo `https://emauricioag.github.io/panel-legislativo/?s=mapa&t=30`.

| Parámetro | Ejemplo | Qué hace |
|---|---|---|
| `s` | `?s=od` | Abre con esa sección fija. Valores: `proyectos`, `od`, `comisiones`, `boctes`, `noticias`, `mapa` (Cámara), `electoral`. |
| `f` | `?s=proyectos&f=media` | Filtro. En Proyectos: `aprob`, `media`, `pref`, `comision`, `Ley`, `Resolución`, `Declaración` o una comisión (`com:Hacienda`). En Noticias: `corrientes`, `nacionales`, `finanzas`, `derecha`. |
| `v` | `?s=electoral&v=comparar` | Vista del Mapa electoral: `comparar`, `bancas`, `lla`, `encuestas`, `padron`, `intendencias`, `simulador`. |
| `t` | `?t=30` | Segundos por sección en la rotación (mínimo 5; por defecto 20). |
| `z` | `?z=1.3` | Tamaño de letra al abrir (de 0.8 a 1.6). |
| `bancas` | `?s=mapa&bancas` | Muestra el número de cada banca (sirve para cargar dónde se sienta cada uno). |

La dirección se actualiza sola al elegir una sección, un filtro o una vista, así que se puede copiar y compartir tal cual.

## Actualización sola

- La página relee los datos cada 10 minutos, y también al volver a la app si pasaron más de 5.
- Si se publicó una versión nueva de la página (`index.html` cambió), se recarga sola. También se recarga cada 6 horas. Antes comprueba que haya conexión, para que la TV no quede en una página de error, y espera a que nadie la esté usando.
- Si no hay conexión al abrir, muestra la última copia guardada. Si es la primera vez que se abre en ese equipo, avisa y vuelve a intentar cada minuto.
