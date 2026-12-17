# Panel legislativo

Panel del despacho del Dip. Ricardo Guillermo Leconte (HCD Corrientes, bloque La Libertad Avanza) para proyectar en una TV y para mirar en el teléfono como aplicación. Muestra los proyectos del diputado, el orden del día, las comisiones, el Boletín Oficial de Corrientes, noticias, el mapa de la Cámara y el mapa electoral 2027.

**Dirección:** https://emauricioag.github.io/panel-legislativo/

Es gratis de punta a punta: la página la sirve GitHub Pages y los datos los baja un robot de GitHub Actions. Ninguna parte usa Claude ni gasta tokens.

## En dos minutos

- **En la TV:** abrir la dirección, tocar la tecla **F** (pantalla completa) y dejarla. Pasa sola de una sección a otra cada 20 segundos y baja despacio por las que son largas.
- **En el teléfono:** abrir la dirección e instalarla como app ("Agregar a la pantalla de inicio"). No rota: cada pestaña muestra su sección completa.
- **Para dejar fija una sección:** tocar su pestaña. "Rotar" vuelve al modo automático.
- **Datos nuevos:** el robot los busca cada 25 minutos de día y cada 55 de noche; la página los relee cada 10 minutos. El botón de actualizar (tecla **R**) los relee en el momento.

## Documentación

| Documento | Qué tiene |
|---|---|
| [Uso](docs/uso.md) | Cómo se usa en la TV, en la computadora y en el teléfono; teclas, botones y parámetros de la dirección |
| [Secciones](docs/secciones.md) | Qué muestra cada sección, su columna lateral y las vistas del Mapa electoral |
| [App (PWA)](docs/pwa.md) | Cómo se instala, cómo funciona sin conexión y cómo se actualiza sola |
| [Robot de datos](docs/robot.md) | El workflow de GitHub Actions, los scripts, las fuentes y qué hacer si una falla |
| [Archivos de datos](docs/datos.md) | Cada archivo de `data/`, qué lo escribe y qué campos tiene |
| [Mantenimiento](docs/mantenimiento.md) | Tareas comunes a mano (sumar un proyecto, un diputado, una fecha electoral) y problemas frecuentes |

## Archivos del repositorio

```
index.html               toda la página: estilos, estructura y código (sin dependencias)
manifest.webmanifest     datos de la app instalable
sw.js                    service worker: copia para usar sin conexión
assets/                  escudo, íconos de la app, logo de LLA y fotos de los diputados
data/                    los datos que lee la página (ver docs/datos.md)
scripts/actualizar.py    robot: dólar, riesgo país, BO, orden del día, noticias, expedientes
scripts/diputados.py     robot: asistencias y proyectos de cada diputado (cada 12 horas)
scripts/resultados.py    se corre a mano una vez: resultados electorales de la DINE
.github/workflows/       el workflow "Actualizar datos del panel"
```
