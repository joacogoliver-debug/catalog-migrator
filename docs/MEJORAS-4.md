# Registro de mejoras, ciclo 4

Sigue a `MEJORAS-3.md`. Aquél dejó a la app capaz de recibir lo que el usuario
sabe (códigos, la planilla de su distribuidora, los campos que nadie trae).
Éste parte de lo que quedó anotado ahí como pendiente, y de una pregunta: **qué
pasa con ese trabajo hecho a mano**. Rama `automejora/ciclo-4`, sobre
`automejora/ciclo-3`; la versión no cambia y todo va en «Sin publicar».

## Lo que se hizo

| id | ítem | qué se verificó |
|---|---|---|
| D01 | **Corregir el título, la fecha y el sello** (`ediciones.poner_campo`) | La validación los marcaba y la app no dejaba arreglarlos. Lo que había queda en `previo`, se puede deshacer, y sobrevive a guardar y reabrir. En un single suelto el título del producto y el del tema son un dato solo y van juntos. La fecha acepta `2019-03-08`, `8/3/2019` o sólo el año, que deja la fecha a completar en vez de inventar un 1 de enero. |
| D02 | **Confirmar o cambiar el orden** (`ediciones.mover_tema`, `confirmar_orden`) | Mover no inventa números: los lugares (disco y número) son los que hay y los temas cambian de lugar entre sí. La hoja dice `confirmed (manual)`. Mover un tema descarta la propuesta de una planilla importada, que nombra los temas por su lugar. En los dos catálogos del banco hay 7 y 3 productos con orden estimado. |
| D03 | **La validación dice qué se corrigió a mano** (`validar.corregido_a_mano`) | Un aviso por producto, con lo que traía el relevamiento. |
| D04 | **Guardar el relevamiento** (`server.guardar_relevamiento`) | Lo cargado a mano vivía sólo en memoria hasta armar un paquete, y el paquete trae sólo lo elegido. Ahora un botón deja el catálogo entero en Descargas, del lado del servidor (la descarga por la ventana nativa ya había dado trabajo con el ZIP). Guardar de nuevo reemplaza su archivo; nunca pisa uno que la sesión no escribió. La interfaz dice cuándo hay cambios sin guardar, y la ventana pregunta antes de cerrarse si los hay (`launcher.al_cerrar`; en el navegador lo hace `beforeunload`). Un pedido que no cambia nada no cuenta como cambio. Probado en la app real con el catálogo grabado: el archivo se reabrió con título, sello, tema y orden corregidos. |
| D05 | **El detalle ya no parpadea con cada corrección** | La animación de despliegue corría en cada render; ahora sólo al abrir. |
| D06 | **La comparación reconoce un título corregido** (`instantanea._nombres`) | Compara contra el título de ahora y el que traía el relevamiento. |
| D07 | **El informe de la verificación** (`paquete.informe_verificacion_bytes`) | La comparación después de migrar vivía sólo en la pantalla, y lo que dice es para otros. Una planilla de tres hojas: todo el catálogo con su estado y qué hacer, los códigos que cambiaron (para la distribuidora nueva) y lo que sigue en las dos (para pedir la baja en la anterior). Cada informe es un archivo nuevo: es la foto de un día. |

Al cerrar: 1.286 tests de Python (cobertura 88,1 %) y 67 de la interfaz, ruff y
pyright en cero.

## La revisión independiente

Con el ciclo escrito y en verde se le pidió a otro agente, sin contexto, que
buscara defectos en el diff. No encontró nada en el «deshacer» del motor (3.000
secuencias al azar), ni en la escritura de archivos, ni en lo que llega a la
pantalla. Encontró diez cosas en otros lados, todas reproducidas, y cada una
quedó con su test:

- **Mover un tema con un editor abierto** guardaba lo escrito en otro tema: el
  editor recuerda el lugar, no el tema. Ahora mover cierra el editor.
- **Tidal pisaba un orden puesto a mano** al armar el paquete con audio, y la
  hoja decía «confirmed (manual)» sobre los números de Tidal.
- **Dos clics seguidos en una flecha** se anulaban. Un pedido de orden por vez.
- **La comparación emparejaba dos temas de antes con el mismo de hoy** si sus
  títulos se habían corregido cruzados. Cada tema de hoy se usa una vez, y se
  empareja de lo más seguro a lo menos (`instantanea._emparejar`).
- **La hoja «Códigos» del informe** listaba temas de releases sin migrar.
- **Dos guardados a la vez** podían dejar el archivo con lo viejo y la app sin
  avisar. De a uno.
- **Un relevamiento manipulado** podía traer un orden «a mano» y «sin
  confirmar» a la vez, un deshacer que dejaba el orden sin deshacer, o una
  fecha anterior que no era una fecha.
- **Un carácter de control en un título** tumbaba cualquier planilla que lo
  llevara (`paquete._celda` ahora lo quita).
- **Mover y restaurar dejaban la lista de temas a medias** un instante, para
  quien la leyera desde otro hilo.
- **Subir el primer tema** descartaba la propuesta de una planilla aunque no
  cambiara nada, y la interfaz dejaba el panel abierto.

Vale como método: los tests propios y los de propiedades cubrían lo que se
pensó al escribir; lo que encontró la revisión está en los cruces con lo que
ya existía (Tidal, la importación, un editor abierto).

## Lo que se midió y se descartó

**MusicBrainz como segunda fuente: no.** Era el primer pendiente del ciclo 3 y
pedía medir antes de sumar. Sobre el catálogo regional, MusicBrainz tiene 9
grabaciones del artista y ninguna con ISRC: de 268 temas no confirma ni
completa ninguno. Sobre el grande (con la mitad de su listado, porque el
servicio cortó con 503), tiene el ISRC de más o menos la mitad de los temas ya
confirmados, de 7 de los 14 inferidos y de ninguno de los 2 que faltan. Es un
paso lento (un pedido por segundo) que no aporta donde hace falta. El respaldo
opcional que ya existía queda como está.

**Limpiar en lote el texto de YouTube de los títulos: no.** En los dos
catálogos del banco la validación no marca ningún `titulo_con_ruido`: los Art
Tracks de un canal Topic no lo traen.

**Los ejecutables de macOS y Linux.** El workflow `build` se corrió a mano
sobre `automejora/ciclo-3`: los ocho (Windows, macOS Apple Silicon e Intel,
Linux; las dos variantes) compilan y arrancan. No publica nada sin un tag.

## Decisiones

**No hay guardado automático.** `instantanea` dice que la app no escribe nada
por su cuenta, y es a propósito. Se guarda cuando lo piden, y mientras tanto se
avisa.

**«Sin guardar» es un sí o un no, no una cuenta.** Aplicar una planilla son
cincuenta códigos y un cambio; un número ahí no dice nada cierto.

## Cómo quedó `main`

Los ciclos 3 y 4 entraron a `main` por avance rápido (PR 8 y 9). Las
plantillas de la distribuidora nueva (`plantilla.py`, C11 de `MEJORAS-3.md`)
se hicieron en una sesión aparte, sobre el ciclo 3, y entraron después (PR
10): chocaban con el ciclo 4 en catorce lugares, todos agregados en el mismo
sitio, y se conservaron los dos lados. Con todo junto: 1.397 tests de Python y
76 de la interfaz, ruff y pyright en cero.

Ya juntas, las plantillas se probaron en la app corriendo con el catálogo
grabado de 268 temas y una plantilla CSV armada a mano, con un título y un
renglón vacío arriba de los encabezados: encontró la fila, propuso las
columnas seguras, dejó sin elegir las que pueden ser dos cosas («Artist»,
«Title», «Language») y la que no conoce, y el paquete trajo la plantilla llena
con las mismas 101 filas que la hoja de ingesta y lo de arriba intacto.

## Lo que queda

- **Probar con la plantilla real de una distribuidora.** Todas las que se
  usaron están armadas a mano.
- **Lo que pide un clic humano en la ventana nativa**: el selector de
  archivos, «Mostrar en la carpeta» y la pregunta de «cambios sin guardar» al
  cerrar. Se probaron entregándole el archivo a la interfaz por código y con
  tests del manejador, no con la ventana.
- **La comparación contra una migración de verdad.** El «antes» se armó a
  mano sobre el catálogo grabado.
- **Publicar.** La versión sigue en 1.3.5 y todo está bajo «Sin publicar».
