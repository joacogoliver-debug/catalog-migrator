---
name: Migrador de Catálogos
description: Una batea de disquería que se está inventariando. Cada release es una ficha y cada código lleva un sticker que dice qué tan seguro está.
colors:
  grafito: "#141414"
  hueso: "#F5F2ED"
  cartulina: "#EAE6DE"
  divisoria: "#1C1B1A"
  teal-300: "#8CC2C0"
  teal-400: "#5DA09E"
  teal-500: "#387F7E"
  teal-600: "#206969"
  teal-700: "#155251"
  panel-oscuro: "#1E1D1B"
  panel-alto-oscuro: "#292826"
  lienzo-claro: "#E2DDD3"
  panel-alto-claro: "#ECE8E0"
  neutral-300: "#B4B1AB"
  neutral-400: "#94928D"
  neutral-500: "#767471"
  neutral-600: "#5C5B58"
  neutral-700: "#434240"
  negativo-oscuro: "#EB6F68"
  atencion-oscuro: "#E1A536"
  positivo-oscuro: "#60AC6D"
  negativo-claro: "#A82E2F"
  atencion-claro: "#7E5500"
  positivo-claro: "#2C6539"
  mal-fondo-oscuro: "#3B2826"
  warn-fondo-oscuro: "#39301F"
  ok-fondo-oscuro: "#273126"
  mal-fondo-claro: "#EDDCD8"
  warn-fondo-claro: "#E8E1D3"
  ok-fondo-claro: "#DFE2D9"
typography:
  display:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "56px"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.035em"
  display-entrada:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "64px"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.035em"
  numeral:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "44px"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.04em"
    fontFeature: "tnum"
  headline:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.55
  ui:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  label:
    fontFamily: "Public Sans, system-ui, -apple-system, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    letterSpacing: "0.08em"
  code:
    fontFamily: "DM Mono, ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    fontFeature: "tnum"
rounded:
  casilla: "5px"
  control: "10px"
  panel: "16px"
  ficha: "22px"
  pill: "999px"
spacing:
  e-1: "4px"
  e-2: "8px"
  e-3: "12px"
  e-4: "16px"
  e-5: "24px"
  e-6: "32px"
  e-8: "48px"
  e-10: "64px"
components:
  button-primary:
    backgroundColor: "{colors.hueso}"
    textColor: "{colors.grafito}"
    typography: "{typography.ui}"
    rounded: "{rounded.pill}"
    padding: "0 24px"
    height: "38px"
  button-primary-hover:
    backgroundColor: "#FFFFFF"
    textColor: "{colors.grafito}"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.hueso}"
    rounded: "{rounded.pill}"
    padding: "0 24px"
    height: "38px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.neutral-300}"
    rounded: "{rounded.pill}"
    padding: "0 16px"
    height: "38px"
  input:
    backgroundColor: "{colors.panel-oscuro}"
    textColor: "{colors.hueso}"
    typography: "{typography.ui}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "38px"
  ficha:
    backgroundColor: "{colors.cartulina}"
    textColor: "{colors.grafito}"
    rounded: "{rounded.ficha}"
    padding: "34px 40px 32px"
  seccion:
    backgroundColor: "{colors.panel-oscuro}"
    textColor: "{colors.hueso}"
    rounded: "{rounded.panel}"
    padding: "24px"
  step-activo:
    backgroundColor: "{colors.cartulina}"
    textColor: "{colors.grafito}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "36px"
  badge-warn:
    backgroundColor: "{colors.warn-fondo-oscuro}"
    textColor: "{colors.atencion-oscuro}"
    rounded: "{rounded.pill}"
    padding: "0 10px 0 8px"
    height: "24px"
  badge-danger:
    backgroundColor: "{colors.mal-fondo-oscuro}"
    textColor: "{colors.negativo-oscuro}"
    rounded: "{rounded.pill}"
    padding: "0 10px 0 8px"
    height: "24px"
  badge-ok:
    backgroundColor: "{colors.ok-fondo-oscuro}"
    textColor: "{colors.positivo-oscuro}"
    rounded: "{rounded.pill}"
    padding: "0 10px 0 8px"
    height: "24px"
  barra-accion:
    backgroundColor: "{colors.panel-oscuro}"
    rounded: "{rounded.pill}"
    padding: "12px 12px 12px 24px"
---

# Migrador de Catálogos — mundo visual

**Español** · [English](DESIGN.en.md)

Decisiones durables. Lo que el producto es y no cambia está en `PRODUCT.md`.
Los valores de arriba son la fuente normativa; salen de `app/web/tokens/` y de
`app/web/app.css` tal como quedaron construidos. Este texto explica por qué.

De la marca queda lo que importa: **grafito, hueso y la rampa teal**. Todo lo
demás se decide acá.

## Overview

**Creative North Star: "La batea de disquería"**

El catálogo es una batea que se está inventariando. Cada release es una ficha,
y cada código lleva un sticker de precio que dice qué tan seguro está. Lo que
reemplaza este mundo es el tablero oscuro de herramienta para desarrolladores
que la app era antes: lienzo casi negro, tarjetas de hairline, rótulos en mono y
un solo acento. Eso se veía igual que cualquier otra herramienta.

Tres gestos lo sostienen, y ninguno es decorativo.

**La ficha.** El encabezado de cada vista es una ficha de cartulina, la
divisoria de la batea: un campo pleno, de canto blando, a todo el ancho. En
oscuro es cartulina hueso sobre el mostrador grafito; en claro se invierte a
grafito, como una divisoria oscura en una batea clara. Lo grande vive ahí: el
titular en 800 apretado y los numerales de las lecturas.

**El sticker.** Cada código lleva un punto. Lleno es confirmado, rayado a 45° es
que salió de una sola fuente (en ámbar si la coincidencia fue dudosa), del color
del texto es que lo cargaste vos, y un aro vacío es lo que falta. Va uno por
tema bajo el título de cada fila, y el mismo vocabulario se repite a escala de
catálogo en las lecturas de la ficha, en los chips de estado y en las etiquetas
de evidencia. Es la firma de la app.

**La batea.** La tabla y las secciones son tarjetas grafito de canto blando
sobre un mostrador con una trama de puntos, que es el semitono del logo. Se
separan del mostrador por un escalón de relleno.

**Oscuro por defecto**, porque la app se abre de noche para migrar un catálogo
entero. El claro existe completo y se elige desde la cabecera.

**Key Characteristics:**
- Ficha de cartulina en cada cabecera de vista, con la paleta del tema opuesto adentro.
- Un sticker por código: lleno, rayado, del color del texto o aro vacío.
- Public Sans 800 apretada para titulares y numerales; DM Mono sólo para códigos.
- Radios blandos (10, 16, 22) y píldora para todo lo que es botón o sticker.
- Un único elemento con sombra: el dock de acción que flota al pie.

## Colors

Cálido y de pocos tonos: grafito, hueso, una cartulina apenas bajada, el teal
como color de sticker y tres semánticos que bajan de tono en el claro.

### Primary
- **Teal de sticker** (`teal-400` en oscuro, `teal-600` en claro y adentro de la
  ficha del tema oscuro, que es clara): el acento. Es el sticker confirmado, el numeral de
  la pestaña activa, la casilla marcada, la tira de progreso y el tinte de lo
  que está elegido. `teal-300` es el foco y el texto de los links en oscuro;
  `teal-700`, en claro.

### Neutral
- **Grafito** (`grafito`): el mostrador en oscuro, el texto en claro, y el
  relleno del botón principal en claro.
- **Hueso** (`hueso`): el texto en oscuro, la batea en claro, y el botón
  principal en oscuro. El primario no es de color: es el extremo de la
  pantalla, lo más claro en oscuro y lo más oscuro en claro.
- **Cartulina** (`cartulina`): la ficha en oscuro. Es el hueso apenas bajado; a
  pleno, de noche y a todo el ancho, encandilaba.
- **Divisoria** (`divisoria`): la ficha en claro.
- **Batea y su alto** (`panel-oscuro` y `panel-alto-oscuro`; en claro hueso y
  `panel-alto-claro`): las tarjetas, y el hover o la banda de una fila.
- **Mostrador claro** (`lienzo-claro`): el hueso bajado que va debajo de todo en
  el tema claro.
- **Neutrales cálidos**: el texto secundario es el 300 en oscuro y el 700 en
  claro; el terciario, el 400 y el 600. El 500 queda para el borde de los
  controles y el aro del sticker que falta.

### Semánticos
- **Negativo, atención y positivo** (`negativo-oscuro`, `atencion-oscuro`,
  `positivo-oscuro`; en claro bajan a sus versiones `-claro` para tener
  contraste sobre hueso). Cada estado se escribe con su color saturado sobre su
  propio relleno, que es el mismo semántico mezclado al 14% en la batea (11% en
  claro).

### Named Rules
**La regla de la ficha invertida.** Adentro de la ficha y de la pestaña activa
rige la paleta del tema opuesto: texto, bordes, primario, acento y estados se
vuelven a declarar en un solo bloque de `colors.css`. Un botón, un aviso o un
número en atención que caiga en la ficha se lee solo, sin una regla por
componente.

**La regla del sticker.** El teal es color de sticker y de pestaña, no de
superficie. No pinta fondos grandes; tiñe, como mucho, al 7% la fila elegida y
al 12% la opción elegida.

**La regla medida.** Todo lo que lleva texto se midió, y
`tests/test_contraste.py` lo vuelve a medir sobre `colors.css` en cada corrida.
El peor par de la interfaz es un estado sobre su propio relleno: 4,6 en oscuro
(el negativo) y 5,0 en claro (la atención), los dos por encima del 4,5 de AA.
Los neutrales 500 quedaron afuera de los roles de texto porque daban 3,6 y 3,7.
El borde de un control, que dice «acá se escribe», llega a 3 a 1 contra
cualquier superficie (WCAG 1.4.11).

## Typography

**Display Font:** Public Sans 800 (con system-ui)
**Body Font:** Public Sans 400 y 500 (con system-ui)
**Label/Mono Font:** DM Mono 400 y 500, sólo para códigos

**Character:** Una grotesca neutra que en 800 y apretada es la letra de una
ficha divisoria o de una etiqueta de casete, lo que se ve de lejos; en 400 es la
interfaz. La mono es para lo que se compara de un renglón al otro sin leerlo
entero.

Las dos familias son SIL Open Font License 1.1 y viajan adentro del ejecutable:
Public Sans variable (300 a 800) y DM Mono 400 y 500, en woff2 y en el
subconjunto latin. No hay CDN: la CSP de la app no permite pedidos externos, y
tiene que verse igual sin internet.

### Hierarchy
- **Título de vista** (800, 56 px, interlineado 0,98, tracking −0,035em): el
  titular de la ficha. En la primera pantalla sube a 64 px. Con la ventana por
  debajo de 900 px baja a 38.
- **Numeral** (800, 44 px, 0,92, −0,04em, cifras tabulares): la lectura de la
  ficha, como «391/424». El divisor va a la mitad del tamaño, en 500 y en el
  texto terciario. Baja a 34 en ventana angosta.
- **Título de sección** (700, 17 px, 1,25, −0,01em).
- **Cuerpo** (400, 15 px, 1,55): los párrafos, a una medida de 62ch (80ch en lo
  ancho).
- **Interfaz** (400, 14 px, 1,45): controles, celdas, avisos. Todo el body usa
  cifras tabulares.
- **Rótulo** (600, 11 px, tracking 0,08em, versalitas): cabeceras de tabla,
  rótulos de campo y de lectura, pestañas de paso, el tipo de producto y la
  evidencia. Un rótulo no es un dato, y por eso dejó de ir en mono.
- **Código** (DM Mono 400, 13 px): ISRC, UPC, años, duraciones, el log y los
  códigos de idioma.

### Named Rules
**La regla del código.** DM Mono es sólo para lo que es un código o se compara
en columna como un código. Un número que se cuenta (reproducciones, cantidades,
el resto de una tira) va en Public Sans con cifras tabulares.

**La regla del peso.** La jerarquía sale del peso y la escala juntos: un titular
de 56 en 800 contra una interfaz de 14 en 400. Lo grande se aprieta; lo chico en
versalitas se abre.

**El inglés es más corto que el castellano**, casi siempre. Ninguna medida se
calculó contra el largo del texto: los botones y las pestañas crecen con su
contenido y los rótulos no se truncan.

## Layout

Base de 4 (`e-1` a `e-10`). El aire grande va entre bloques, donde comunica
(32 entre secciones, 24 adentro de una sección); la densidad queda adentro de la
tabla, donde se trabaja: filas de 60 px, celdas con 12 de relleno.

La app ocupa la ventana y no la desborda: cabecera de 68 px y pie fijos, y el
scroll pasa adentro de `main`. El contenido va en un contenedor de 1280 px con
32 de margen lateral; lo que se lee, en 720.

La ficha del catálogo es una grilla de dos columnas: lo que se dice a la
izquierda (el titular y el resumen), las lecturas a la derecha. Cada lectura es
un instrumento: el rótulo, un punteado de guía, el numeral y la barra de
stickers.

Es una app de escritorio: el ancho baja porque alguien achicó la ventana.
- **Por debajo de 1080 px** la ficha se apila y las lecturas van de a dos.
- **Por debajo de 900 px** la cabecera se parte en dos renglones, la ficha pasa
  a radio de 16, las lecturas van de a una y la tabla sigue siendo una tabla que
  scrollea en horizontal (mínimo 860 px).
- **Por debajo de 600 px** el dock esconde el resumen y sus botones se achican
  a un renglón, y las pestañas inactivas muestran sólo su numeral.

## Elevation & Depth

Plano por defecto. La profundidad la da el relleno, en tres escalones:
mostrador con trama, batea, y el alto de la batea para el hover y las bandas.
La ficha es el campo más claro (en oscuro) o el más oscuro (en claro) de la
pantalla, y por eso se adelanta sin sombra.

### Shadow Vocabulary
- **El dock** (`0 10px 30px -8px rgba(0,0,0,.5), 0 2px 6px rgba(0,0,0,.25)`; en
  claro `0 10px 30px -10px rgba(20,20,20,.28), 0 2px 6px rgba(20,20,20,.08)`):
  la barra de acción que flota pegada al pie del área que scrollea. Con
  quinientas filas, «Continuar» al final de la tabla quedaba muy abajo.

El halo de foco de los campos (3 px de acento al 22%) y el trazo interior de los
stickers rayados son anillos, no elevación.

### Named Rules
**La regla de lo que flota.** Sólo lleva sombra lo que flota de verdad, y hoy
eso es el dock. Nada más se despega del mostrador.

## Shapes

Radios blandos, como el canto de una ficha o de una etiqueta: **10 px** en
controles, **16 px** en tarjetas, avisos, opciones y el log, **22 px** en la
ficha de cada vista. Lo que es botón o sticker es píldora del todo: botones,
pestañas de paso, chips de estado, el segmentado, el dock. Los stickers son
círculos de 9 px; en la barra de catálogo, tramos cortados en marcas de 3 px.

**La trama** es un punto de 1 px cada 22 px sobre el mostrador, el mismo
semitono del logo. Le da escala al vacío cuando una vista tiene poco contenido.

**El punteado de guía** une el rótulo con el valor en cada lectura, como en un
formulario técnico.

## Components

### Buttons
Píldoras: el canto de un sticker.
- **Shape:** píldora (999 px), 38 de alto; 46 el grande, 30 el denso.
- **Primary:** hueso con texto grafito en oscuro, grafito con texto hueso en
  claro y adentro de la ficha del tema oscuro, en 600. Hover a blanco pleno
  (oscuro) o a neutral 800 (claro).
- **Secondary:** transparente, con el borde de control (neutral 500); hover con
  un 7% del color del texto.
- **Ghost:** sin borde, texto secundario; hover con el tinte del acento.
- **Danger:** el relleno negativo con el texto negativo.
- **Hover / Focus:** 100 ms. Anillo de foco de 2 px en el color de foco,
  separado 2 px. Al presionar baja 1 px.

### Chips (stickers de estado)
- **Style:** píldora de 24 px, sans 600 de 12 px, con su punto de 8 px
  adelante. El relleno es el semitono del estado; el texto, su color saturado.
- **El punto habla el vocabulario del sticker:** lleno para lo que está bien,
  aro vacío para lo que falta o pide atención, rayado para lo que vino de otra
  fuente (el chip neutro).

### Cards / Containers
- **La ficha:** radio de 22, relleno de 34/40/32, paleta del tema opuesto.
- **La sección:** batea con radio de 16, un borde suave apenas visible, 24 de
  relleno y una banda de título separada por una línea.
- **El aviso:** radio de 16. Los de estado son relleno teñido con el texto del
  tono, sin borde. Lo que sólo informa va plegado en «Cómo se relevó», un
  renglón con los números en negrita tabular.

### Inputs / Fields
- **Style:** radio de 10, 38 de alto, fondo de batea, borde neutral 500.
- **Focus:** el borde pasa al acento con un halo de 3 px al 22%.
- **Error / Disabled:** borde negativo; deshabilitado al 60%.
- **El campo grande** (el link del canal) es de 54 px, radio de 16 y va en mono,
  porque es una dirección.
- **La casilla:** 18 px, radio de 5, se llena de acento y el tilde se dibuja en
  180 ms.

### Navigation
- **Las pestañas de paso:** cuatro píldoras de 36 px con el rótulo en
  versalitas y un numeral de 26 px en 800. La activa es una ficha en miniatura,
  con la misma paleta invertida y el numeral sobre teal. Las hechas llevan el
  numeral en teal sobre transparente.
- **El segmentado** (idioma, filtros): una píldora partida; el tramo activo se
  invierte al color del texto.

### La tira de stickers (firma)
Un sticker por tema, en el orden del disco, debajo del título de cada fila: se
ve cuál falta, no sólo cuántos. Hasta 28; lo que sobra se dice como «+N». A
escala de catálogo, la barra de las lecturas es la misma tira: tramos del ancho
de lo que cuentan, cortados en marcas como el indicador de una batería, y lo de
una sola fuente rayado igual que su sticker. Las etiquetas de evidencia junto a
cada código usan el mismo punto delante de un rótulo en versalitas, y sólo lo
que hay que mirar lleva color.

### El dock de acción
Píldora fija al pie del área que scrollea, con la cuenta de lo elegido a la
izquierda y «Continuar» en primario a la derecha. Es el único elemento con
sombra.

### Movimiento
- **El momento con autoría** es el trabajo largo: la tira de progreso es una
  tira de marcas que se llena en teal (600 ms por avance), y los tres puntos del
  logo laten en secuencia al lado (1,1 s, desfasados 0,18 s). Al terminar el
  latido se apaga, aparece un tilde y la vista cambia. Sólo mientras corre un
  trabajo.
- **Lo demás es respuesta**, de 100 a 180 ms: hover, el tilde de la casilla, el
  detalle que se despliega, la entrada de la vista al cambiar de paso (fundido
  con 6 px de subida).
- **`prefers-reduced-motion`** apaga las animaciones y deja las transiciones en
  100 ms.

### Las superficies que no se dibujan
Se tematizan igual: selección de texto en teal, cursor de escritura, barras de
scroll finas, anillo de foco, `accent-color` de los controles nativos y el
subrayado de los links.

## Do's and Don'ts

### Do:
- **Do** poné lo grande de cada vista en su ficha: el titular en 800 apretado y
  las lecturas con su numeral.
- **Do** marcá cada código con su sticker: lleno, rayado, del color del texto o
  aro vacío, y nada más.
- **Do** separá la batea del mostrador por escalón de relleno, con radio de 16.
- **Do** dejá que lo que cae en la ficha tome la paleta del tema opuesto desde
  `colors.css`, sin colores propios.
- **Do** medí cualquier par de color nuevo con `tests/test_contraste.py`.

### Qué está prohibido en este mundo
No por dogma, sino porque es lo que hacía que la app se viera igual a cualquier
otra, o porque rompe el vocabulario que la sostiene.

- **Don't** mono para números que no son códigos: reproducciones, cantidades,
  cuentas. Van en Public Sans con cifras tabulares.
- **Don't** puntos genéricos de estado que contradigan el sticker: un punto
  lleno siempre es confirmado, un aro siempre es lo que falta, el rayado siempre
  es de una sola fuente.
- **Don't** volver al lienzo casi negro con tarjetas separadas sólo por un
  hairline: la batea se separa por relleno.
- **Don't** caracteres de texto como iconos (flechas, tildes, cruces): los
  iconos son SVG de trazo, con `currentColor`.
- **Don't** números de fila rellenos con ceros.
- **Don't** sombra en nada que no flote. Hoy flota sólo el dock.
- **Don't** el teal como fondo de superficie, ni degradados de color o brillos.
  La trama de puntos, el rayado y las marcas son patrón, no degradado.
- **Don't** versalitas para oraciones: si tiene verbo, va en la letra de leer.
- **Don't** emojis como iconos.
