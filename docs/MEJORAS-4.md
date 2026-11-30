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

Al cerrar: 1.246 tests de Python (cobertura 87,6 %) y 62 de la interfaz, ruff y
pyright en cero.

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

## Lo que queda

- **Plantillas de hoja de ingesta por distribuidora**: va en otra sesión, que
  parte de `main` y va a tener que sumar las columnas de evidencia.
- Lo que no se pudo verificar acá sigue igual: el selector de archivos con un
  clic humano en la ventana nativa, y la comparación contra una migración de
  verdad.
