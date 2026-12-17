# Uso

[← Volver al README](../README.md)

## En la TV o en una computadora

Al abrir la página arranca en modo **rotación**: muestra cada sección unos 20 segundos y pasa a la siguiente. Si una sección no entra en la pantalla, espera 3 segundos arriba, baja despacio hasta el final, espera otros 3 y recién ahí cambia. La barra fina que se llena arriba muestra cuánto falta para el cambio.

Arriba están las pestañas de las secciones. Tocar una la deja **fija**: no rota más y, si es larga, baja, vuelve arriba y repite. El botón **Pausar / Rotar** alterna entre los dos modos.

La rotación también se pausa sola cuando alguien mueve la rueda del mouse sobre la sección, hace clic (por ejemplo, para abrir un PDF) o llega con el teclado. Así se puede leer algo con calma sin que la pantalla cambie.

El puntero del mouse se esconde a los 3 segundos de no moverlo, y la página le pide al sistema que no apague la pantalla mientras está a la vista.

### Botones de la esquina

| Botón | Tecla | Qué hace |
|---|---|---|
| A− y A+ | `−` y `+` | Achica o agranda la letra (de 0,8 a 1,6). Se recuerda en ese navegador. |
| Pantalla completa | `F` | Entra o sale de pantalla completa. |
| Actualizar | `R` | Relee los datos publicados. Antes avisa que no gasta tokens y dice de qué hora son los datos que se ven. |
| Pausar / Rotar | barra espaciadora | Deja fija la sección actual o vuelve a rotar. |

Las flechas **izquierda** y **derecha** pasan a la sección anterior o siguiente (y vuelven a rotar). Sirven con el control remoto de muchas TV.

Ctrl + y Ctrl − del navegador no sirven para la letra, porque todo se mide por el ancho de la pantalla: hay que usar A− y A+.

### Aviso de datos viejos

En el pie, a la izquierda, figura la hora de los últimos datos. Si tienen más de 3 horas se pone en ámbar ("sin actualizar"); con más de 8 horas o sin conexión, en rojo. A la derecha del pie van el dólar (oficial, blue, MEP y CCL), el riesgo país y el Merval cuando hay dato del último cierre. Si no entra todo, se ocultan primero los menos importantes.

## En el teléfono

Con menos de 900 píxeles de ancho la página cambia de forma:

- No rota. Cada pestaña muestra su sección completa y se baja con el dedo.
- Las pestañas quedan fijas arriba, debajo del encabezado.
- La columna lateral (resúmenes, números, ficha del diputado) va entre las pestañas y la sección. En el Mapa va después del hemiciclo.
- Las cotizaciones del pie pasan como una cinta que se desliza sola.

Para instalarla como app, ver [App (PWA)](pwa.md).

## Parámetros de la dirección

Se agregan después de la dirección, por ejemplo `https://emauricioag.github.io/panel-legislativo/?s=mapa&t=30`.

| Parámetro | Ejemplo | Qué hace |
|---|---|---|
| `s` | `?s=od` | Abre con esa sección fija. Valores: `proyectos`, `od`, `comisiones`, `boctes`, `noticias`, `mapa`, `electoral`. |
| `t` | `?t=30` | Segundos por sección en la rotación (mínimo 5; por defecto 20). |
| `f` | `?f=media` | Filtro de la sección Proyectos: `todos`, `aprob`, `media`, `comision`, `pref`, `Ley`, `Resolución`, `Declaración`. |
| `z` | `?z=1.3` | Tamaño de letra inicial (de 0,8 a 1,6). |
| `bancas` | `?s=mapa&bancas` | Muestra el número de cada banca en el Mapa (sirve para cargar dónde se sienta cada uno). |

La dirección se actualiza sola al elegir una sección o un filtro, así que se puede copiar y compartir tal cual.

## Actualización sola

- La página relee los datos cada 10 minutos.
- Si se publicó una versión nueva de la página (`index.html` cambió), se recarga sola. También se recarga cada 6 horas. Antes de recargar comprueba que haya conexión, para que la TV no quede en una página de error.
- Si no hay conexión al abrir, muestra "Sin conexión" y vuelve a intentar cada minuto (o abre la última copia guardada, si la app ya estaba instalada).
