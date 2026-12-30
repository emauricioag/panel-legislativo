# Panel legislativo

Panel del despacho del Dip. Ricardo Guillermo Leconte (HCD Corrientes, bloque La Libertad Avanza) para proyectar en una TV y para mirar en el teléfono como aplicación. Muestra los proyectos del diputado, el orden del día, las comisiones, el Boletín Oficial de Corrientes, noticias, la Cámara de Diputados y el mapa electoral 2027.

**Dirección:** https://emauricioag.github.io/panel-legislativo/

Es gratis de punta a punta: la página la sirve GitHub Pages y los datos los baja un robot de GitHub Actions. Ninguna parte usa Claude ni gasta tokens.

## En dos minutos

- **En la TV:** abrir la dirección, tocar la tecla **F** (pantalla completa) y dejarla. Pasa sola de una sección a otra. Si una no entra entera, la muestra por partes, sin cortar ningún renglón.
- **En el teléfono:** abrir la dirección e instalarla como app ("Agregar a la pantalla de inicio"). No rota: cada sección se ve completa.
- **Para dejar fija una sección:** tocar su nombre arriba. "Rotar" vuelve al modo automático.
- **Proyectos:** tocar uno muestra su estado y su recorrido. A su lado, el ojo abre el texto y la flecha lo descarga.
- **Datos nuevos:** el robot los busca cada 25 minutos de día y cada 55 de noche; la página los relee cada 10 minutos. Tocar "Datos: hh:mm" abajo a la derecha (tecla **R**) los relee en el momento.
- **Ayuda en pantalla:** tecla **?**. Muestra las teclas y si cada fuente está respondiendo.

## Documentación

| Documento | Qué tiene |
|---|---|
| [Uso](docs/uso.md) | Cómo se usa en la TV, en la computadora y en el teléfono; teclas, botones y parámetros de la dirección |
| [Secciones](docs/secciones.md) | Qué muestra cada sección, qué va en grande y las vistas del Mapa electoral |
| [App (PWA)](docs/pwa.md) | Cómo se instala, cómo funciona sin conexión y cómo se actualiza sola |
| [Robot de datos](docs/robot.md) | El workflow de GitHub Actions, los scripts, las fuentes y qué hacer si una falla |
| [Archivos de datos](docs/datos.md) | Cada archivo de `data/`, qué lo escribe y qué campos tiene |
| [Mantenimiento](docs/mantenimiento.md) | Tareas comunes a mano (sumar un proyecto, un diputado, una fecha electoral), pruebas automáticas y a mano, y problemas frecuentes |

## Archivos del repositorio

```
index.html               toda la página: estilos, estructura y código (sin dependencias)
manifest.webmanifest     datos de la app instalable
sw.js                    service worker: copia para usar sin conexión
assets/                  logos de la Cámara y de LLA, íconos de la app, tipografía y fotos de los diputados
data/                    los datos que lee la página (ver docs/datos.md)
textos/                  copia del PDF de cada proyecto de Leconte, para el botón de descargar (la guarda el robot)
scripts/actualizar.py    robot: dólar, riesgo país, Boletín Oficial, orden del día, noticias, expedientes y textos de los proyectos
scripts/boletin.py       robot: lee cada edición del Boletín Oficial y qué normas trae
scripts/ordenes.py       robot: lee el PDF del orden del día y separa sus asuntos
scripts/fichas.py        robot: lee la ficha de un expediente de la Cámara (la usan actualizar.py y diputados.py)
scripts/diputados.py     robot: asistencias y proyectos de cada diputado (cada 12 horas)
scripts/economia.py      robot: informe diario de datos económicos (informes/economia/); el panel no lo usa
scripts/avisos.py        robot: avisa por GitHub y por mail cuando algo lleva más de un día fallando
scripts/resultados.py    se corre a mano una vez: resultados electorales de la DINE
tests/                   pruebas automáticas del robot, de los datos y de la página
.github/workflows/       los workflows "Actualizar datos del panel" y "Pruebas"
```
