---
name: Migrador de Catálogos
description: La certeza es luz. Un código confirmado está encendido, uno de una sola fuente está tenue y uno que falta está apagado.
colors:
  negro-0: "#08090A"
  negro-1: "#0E0F10"
  grafito: "#141414"
  negro-3: "#1B1C1C"
  negro-4: "#242525"
  blanco: "#F2F3F1"
  blanco-pleno: "#FFFFFF"
  teal-300: "#8CC2C0"
  teal-400: "#5DA09E"
  teal-500: "#387F7E"
  teal-600: "#206969"
  teal-700: "#155251"
  gris-300: "#B3B4B0"
  gris-400: "#8F908C"
  gris-600: "#5A5B57"
  gris-700: "#444542"
  borde-control-oscuro: "#6E6F6B"
  borde-control-claro: "#7A7B77"
  lienzo-claro: "#ECEDEA"
  panel-alto-claro: "#F4F5F2"
  vidrio-oscuro: "rgba(242, 243, 241, 0.045)"
  vidrio-claro: "rgba(255, 255, 255, 0.7)"
  negativo-oscuro: "#EB6F68"
  atencion-oscuro: "#E1A536"
  positivo-oscuro: "#60AC6D"
  negativo-claro: "#A82E2F"
  atencion-claro: "#7E5500"
  positivo-claro: "#2C6539"
  mal-fondo-oscuro: "#30201F"
  warn-fondo-oscuro: "#2F2718"
  ok-fondo-oscuro: "#1E2820"
  mal-fondo-claro: "#F6EAEA"
  warn-fondo-claro: "#F2EEE6"
  ok-fondo-claro: "#EAF0EB"
typography:
  display:
    fontFamily: "Funnel Display, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "56px"
    fontWeight: 300
    lineHeight: 1.02
    letterSpacing: "-0.03em"
  display-entrada:
    fontFamily: "Funnel Display, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "64px"
    fontWeight: 300
    lineHeight: 1.02
    letterSpacing: "-0.03em"
  display-corto:
    fontFamily: "Funnel Display, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "44px"
    fontWeight: 300
    lineHeight: 1.05
    letterSpacing: "-0.03em"
  numeral:
    fontFamily: "Doto, Martian Mono, ui-monospace, monospace"
    fontSize: "56px"
    fontWeight: 900
    lineHeight: 1
    letterSpacing: "0.01em"
    fontFeature: "tnum"
  numeral-chico:
    fontFamily: "Doto, Martian Mono, ui-monospace, monospace"
    fontSize: "32px"
    fontWeight: 900
    lineHeight: 1
    fontFeature: "tnum"
  headline:
    fontFamily: "Funnel Sans, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "18px"
    fontWeight: 500
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  title:
    fontFamily: "Funnel Sans, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "15px"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Funnel Sans, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.55
  ui:
    fontFamily: "Funnel Sans, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  label:
    fontFamily: "Martian Mono, ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "11px"
    fontWeight: 500
    letterSpacing: "0.04em"
  code:
    fontFamily: "Martian Mono, ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "12px"
    fontWeight: 400
    fontFeature: "tnum"
rounded:
  casilla: "6px"
  control: "12px"
  panel: "18px"
  escenario: "26px"
  marca: "999px"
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
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.negro-0}"
    typography: "{typography.ui}"
    rounded: "{rounded.marca}"
    padding: "0 24px"
    height: "40px"
  button-primary-hover:
    backgroundColor: "{colors.blanco-pleno}"
    textColor: "{colors.negro-0}"
  button-primary-claro:
    backgroundColor: "{colors.negro-0}"
    textColor: "{colors.blanco}"
  button-primary-claro-hover:
    backgroundColor: "{colors.negro-4}"
    textColor: "{colors.blanco}"
  button-secondary:
    backgroundColor: "{colors.vidrio-oscuro}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.marca}"
    padding: "0 24px"
    height: "40px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.gris-300}"
    rounded: "{rounded.marca}"
    padding: "0 16px"
    height: "40px"
  button-danger:
    backgroundColor: "{colors.mal-fondo-oscuro}"
    textColor: "{colors.negativo-oscuro}"
    rounded: "{rounded.marca}"
    padding: "0 24px"
    height: "40px"
  input:
    backgroundColor: "{colors.grafito}"
    textColor: "{colors.blanco}"
    typography: "{typography.ui}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "40px"
  capsula:
    backgroundColor: "{colors.vidrio-oscuro}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.marca}"
    padding: "7px 7px 7px 24px"
    height: "64px"
  escenario:
    backgroundColor: "{colors.negro-0}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.escenario}"
    padding: "52px 52px 44px"
  lectura:
    backgroundColor: "{colors.vidrio-oscuro}"
    textColor: "{colors.blanco}"
    typography: "{typography.numeral}"
    rounded: "{rounded.panel}"
    padding: "16px 24px 24px"
  seccion:
    backgroundColor: "{colors.grafito}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.panel}"
    padding: "24px"
  paso-activo:
    backgroundColor: "{colors.vidrio-oscuro}"
    textColor: "{colors.blanco}"
    typography: "{typography.label}"
    rounded: "{rounded.marca}"
    padding: "0 12px"
    height: "32px"
  badge-ok:
    backgroundColor: "{colors.ok-fondo-oscuro}"
    textColor: "{colors.positivo-oscuro}"
    rounded: "{rounded.marca}"
    padding: "0 10px 0 9px"
    height: "24px"
  badge-warn:
    backgroundColor: "{colors.warn-fondo-oscuro}"
    textColor: "{colors.atencion-oscuro}"
    rounded: "{rounded.marca}"
    padding: "0 10px 0 9px"
    height: "24px"
  badge-danger:
    backgroundColor: "{colors.mal-fondo-oscuro}"
    textColor: "{colors.negativo-oscuro}"
    rounded: "{rounded.marca}"
    padding: "0 10px 0 9px"
    height: "24px"
  punto-encendido:
    backgroundColor: "{colors.teal-300}"
    rounded: "{rounded.marca}"
    size: "8px"
  barra-accion:
    backgroundColor: "{colors.grafito}"
    rounded: "{rounded.marca}"
    padding: "8px 8px 8px 24px"
---

# Migrador de Catálogos — mundo visual

**Español** · [English](DESIGN.en.md)

Decisiones durables. Lo que el producto es y no cambia está en `PRODUCT.md`.
Los valores de arriba son la fuente normativa; salen de `app/web/tokens/` y de
`app/web/app.css` tal como quedaron construidos. Este texto explica dónde y por
qué se usan.

De la marca quedan los negros y la rampa teal. Todo lo demás se decide acá.

## Overview

**Creative North Star: "La certeza es luz"**

Un código confirmado está encendido, uno que salió de una sola fuente está
tenue y uno que falta está apagado. El catálogo entero se lee como puntos de
luz sobre negro: de un vistazo se ve dónde está lo firme y dónde están los
huecos. Esta dirección reemplaza a la anterior (la batea de cartulina, con
fichas, stickers y rayado), que se descartó por genérica, y tampoco vuelve al
tablero oscuro de líneas finas con un solo acento.

Cada vista abre con un **escenario**: un panel negro, negro también en el tema
claro, con una luz teal desenfocada que cambia de lugar según el paso, una
trama de semitono que la recoge y un grano fino. Encima flotan instrumentos de
**vidrio** con numerales en una tipografía de matriz de puntos. Abajo, la
**matriz del catálogo**: una columna por lanzamiento y un punto por tema. Debajo
del escenario la interfaz de trabajo es sobria: tabla, filtros, avisos, en
paneles grafito.

**Oscuro por defecto**, porque la app se abre de noche para migrar un catálogo
entero. El claro existe completo y se elige desde la cabecera; en él la página
es clara y el escenario sigue negro, como una pantalla encendida sobre un
escritorio.

**Key Characteristics:**
- Un escenario negro por vista, con luz teal difusa, semitono y grano.
- Tres estados de luz para cada código: encendido, tenue (punto dentro de un aro) y apagado.
- Instrumentos de vidrio con numerales en Doto; títulos en Funnel Display 300.
- Formas blandas (12, 18, 26) y píldora para todo lo que es botón, punto o estado.
- Movimiento con Motion al cambiar de vista; nada se mueve con `prefers-reduced-motion`.

## Colors

Negros fríos en escalones chicos, un blanco apenas cálido, la rampa teal como
única luz y tres semánticos que bajan de tono en el claro.

### Primary
- **Teal encendido** (`teal-300` sobre negro; `teal-600` en claro fuera del
  escenario): la luz. Es el punto de un código confirmado, el arco del anillo,
  la tira de marcas, la casilla marcada, el número del paso activo y el relleno
  de la barra de progreso. Lleva halo (`rgba(93, 160, 158, .55)` en oscuro).
- **Teal de base** (`teal-400`): el acento de los controles, el foco de los
  campos y la mitad migrada del logo. `teal-300` es además el texto de los links
  y el anillo de foco en oscuro; `teal-700`, en claro.
- **Teal tenue** (`teal-500`): el punto de lo que salió de una sola fuente.
  Mide 4,3 a 1 sobre el negro del escenario y 4,0 sobre el lienzo claro.

### Neutral
- **Negro de escenario** (`negro-0`): el fondo del escenario en los dos temas y
  el texto del botón principal en oscuro.
- **Lienzo, panel y panel alto** (`negro-1`, `grafito`, `negro-3`; en claro
  `lienzo-claro`, `blanco-pleno` y `panel-alto-claro`): el fondo de la página,
  las secciones y el hover o la fila de detalle.
- **Blanco** (`blanco`): el texto en oscuro y el botón principal. El principal
  no es de color: es lo más claro de una pantalla negra.
- **Grises fríos** (`gris-300` y `gris-400` para el texto secundario y
  terciario en oscuro; `gris-700` y `gris-600` en claro).
- **Borde de control** (`borde-control-oscuro`, `borde-control-claro`): el
  borde de un campo o una casilla, que dice «acá se escribe». Da 3 a 1 contra
  cualquier superficie.
- **Vidrio** (`vidrio-oscuro`, `vidrio-claro`): el relleno translúcido de las
  lecturas, la cápsula del link, los secundarios y el paso activo.

### Semánticos
- **Negativo, atención y positivo** (`-oscuro`; en claro bajan a sus versiones
  `-claro` para tener contraste sobre blanco). Cada estado se escribe con su
  color sobre su propio relleno, que es el mismo semántico mezclado al 13% con
  el panel (10% en claro).

### Named Rules
**La regla de la luz.** Sólo el teal emite luz, y el halo va sólo en lo
confirmado y en el botón principal al pasar el puntero. Lo que está mal o pide
atención se dice con color, rojo o ámbar, sin halo, para que la luz siga
significando «confirmado».

**La regla del escenario negro.** El escenario es negro en los dos temas.
`colors.css` vuelve a declarar adentro los roles del oscuro (texto, bordes,
primario, luz, estados) en un solo bloque, y cualquier componente que caiga en
el escenario se lee sin una regla aparte.

**La regla medida.** Todo lo que lleva texto se midió, y
`tests/test_contraste.py` lo vuelve a medir sobre `colors.css` en cada corrida.
El peor par de la interfaz es un estado sobre su propio relleno: 5,2 en oscuro
(el negativo) y 5,7 en claro (la atención), los dos por encima del 4,5 de AA.
Adentro del escenario, texto, estados y acento llegan a 4,5 sobre el negro y
sobre sus paneles también con la página en claro.

## Typography

**Display Font:** Funnel Display 300 (con system-ui)
**Body Font:** Funnel Sans 400 y 500 (con system-ui)
**Label/Mono Font:** Martian Mono, para rótulos en mayúscula y códigos
**Numeral Font:** Doto, para los numerales de las lecturas

**Character:** Funnel en dos cortes: liviana y apretada para los títulos, abierta
para leer en chico. Martian Mono es ancha y técnica, como la rotulación de un
instrumento. Doto es una matriz de puntos: los números se dibujan con la misma
luz que la matriz del catálogo y que el logo.

Las cuatro familias son SIL Open Font License 1.1 y viajan adentro del
ejecutable en woff2 (latin y latin-ext; Doto sólo latin). No hay CDN: la CSP de
la app no permite pedidos externos y tiene que verse igual sin internet. Las
licencias están en `build/terceros/FUNNEL-LICENCIA.txt`,
`MARTIANMONO-LICENCIA.txt` y `DOTO-LICENCIA.txt`.

### Hierarchy
- **Título de vista** (Funnel Display 300, 56 px, 1,02, −0,03em): el `h1` del
  escenario, a una medida de 15ch. En la primera pantalla sube a 64 px; en las
  vistas cortas, como `h2`, es de 44 px. Por debajo de 900 px baja a 40 (44 la
  entrada).
- **Numeral** (Doto 900, 56 px, interlineado 1, cifras tabulares): la lectura de
  un instrumento. En la lista de lecturas va a 32 px; en el centro del anillo, a
  46. El divisor («/27», «%») va aparte en Martian Mono de 16 a 18 px y en el
  texto terciario, porque el signo en Doto es una mancha.
- **Título de sección** (Funnel Sans 500, 18 px, 1,25, −0,015em).
- **Título de bloque** (Funnel Sans 500, 15 px, 1,2).
- **Cuerpo** (Funnel Sans 400, 15 px, 1,55): los párrafos, a 62ch (78ch en lo
  ancho).
- **Interfaz** (Funnel Sans 400, 14 px, 1,45): controles, celdas, avisos. Todo
  el body usa cifras tabulares.
- **Rótulo** (Martian Mono 500, 11 px, tracking 0,04em, mayúsculas): cabeceras
  de tabla, rótulos de campo y de lectura, los pasos de la cabecera.
- **Código** (Martian Mono 400, 12 px): ISRC, UPC, años, duraciones, el log. En
  medio de una frase baja a 0,84em, porque Martian tiene el ojo más alto que
  Funnel.

### Named Rules
**La regla de las cuatro voces.** Funnel para leer, Martian Mono para nombrar y
comparar, Doto para contar. Un valor no es un rótulo: el tipo de lanzamiento,
la evidencia de un código y «sin ISRC» van en sans con su mayúscula normal.

**La regla de la escala.** La jerarquía la da el tamaño, no el peso: un título
de 56 en 300 contra una interfaz de 14 en 400. Lo grande se aprieta; el rótulo
en mono se abre.

## Layout

Base de 4 (`e-1` a `e-10`). El aire grande va en el escenario, donde está la
luz (52 px de relleno, 32 entre texto y lecturas); la densidad queda en la
tabla, donde se trabaja: filas de 64 px y celdas con 12 de relleno.

La app ocupa la ventana: cabecera de 64 px y pie fijos, y el scroll pasa
adentro de `main`. El contenido va en un contenedor de 1320 px con 28 de margen
lateral; lo que se lee, en 720.

El escenario es una grilla: el texto a la izquierda y, si hay lecturas, una
columna de 360 a 520 px a la derecha. En el catálogo esa columna es el anillo
junto a dos instrumentos apilados (ISRC y UPC). Al pie del escenario, de lado a
lado, va lo que necesita el ancho entero: la matriz o el progreso. La luz se
mueve de lugar según la vista (`--luz-x`, `--luz-y`).

La matriz reparte el ancho del escenario entre los lanzamientos: el punto mide
`clamp(5px, 420px / columnas, 14px)` y una columna corta en 24 temas.

Es una app de escritorio; el ancho baja porque alguien achicó la ventana.
- **Por debajo de 1100 px** las lecturas pasan abajo del texto.
- **Por debajo de 900 px** la cabecera se parte en dos renglones, el escenario
  pasa a radio de 18, el dock deja de ser píldora y la tabla scrollea en
  horizontal (mínimo 860 px).
- **Por debajo de 600 px** el anillo y los instrumentos se apilan, la cápsula
  del link se parte en campo y botón, y los pasos inactivos muestran sólo su
  numeral.

## Elevation & Depth

Plano por defecto. La profundidad la dan tres escalones de negro (lienzo,
panel, panel alto) y el escenario, que es el negro más hondo de la pantalla. Lo
que está encima de la luz es vidrio: relleno translúcido, un desenfoque de
fondo de 20 px con saturación 1,4 y un filo de luz arriba (`inset 0 1px 0`).

### Shadow Vocabulary
- **El dock** (`inset 0 1px 0 var(--vidrio-brillo), 0 20px 50px -18px rgba(0,0,0,.8), 0 2px 8px rgba(0,0,0,.3)`;
  en claro `0 20px 40px -20px rgba(14,15,16,.35), 0 2px 8px rgba(14,15,16,.06)`):
  la barra de acción que flota pegada al pie del área que scrollea.
- **El halo** (`0 0 8px 1px` en el punto, `0 0 9px 1px` en la matriz,
  `drop-shadow(0 0 6px)` en el arco; el principal al pasar el puntero
  `0 0 0 4px` de teal al 22% y `0 10px 32px -8px` de halo): no es elevación, es
  la luz de lo confirmado.

### Named Rules
**La regla de lo que flota.** Sólo lleva sombra de caída lo que flota de
verdad, y hoy eso es el dock. El resto es vidrio o es luz.

## Shapes

Formas blandas y grandes, como una pantalla: **6 px** la casilla, **12 px** los
campos, **18 px** paneles, lecturas, avisos y el log, **26 px** el escenario.
Lo que es una luz es redondo del todo: botones, pasos, estados, la cápsula del
link, el segmentado, el dock y los puntos.

**El punto** es la unidad del mundo, en tres formas:
- **Encendido:** círculo lleno de teal con halo.
- **Tenue:** un punto chico dentro de un aro, los dos en `teal-500`. No es sólo
  otro tono: se distingue de lo encendido y de lo apagado también sin ver el
  color, y mide más de 3 a 1 contra lo que tiene detrás.
- **Apagado:** un aro vacío en el color del borde de control.

Hay dos más: del color del texto si el código lo cargaste vos, y ámbar al 55 o
60% si la coincidencia fue dudosa.

**La tira de marcas** es la misma luz a escala: tramos del ancho de lo que
cuentan, cortados en marcas de 3 px cada 6. La barra de progreso es una fila de
puntos de 12 px.

**El semitono** es un punto de 1 px cada 12 px, enmascarado alrededor de la
luz. **El grano** es ruido fractal al 12% en `soft-light`.

## Components

### Buttons
Píldoras; el principal es la luz más clara de la pantalla.
- **Shape:** píldora, 40 de alto; 52 el grande, 32 el denso. Funnel Sans 500.
- **Primary:** blanco con texto negro en oscuro y adentro del escenario; negro
  con texto blanco en la página clara. Al pasar el puntero se enciende: un aro
  de 4 px de teal al 22% y un halo debajo. Además se deja atraer por el puntero
  hasta 7 px dentro de un radio de 90 (el Attract Button de Kokonut UI), con un
  resorte; nunca con el dedo.
- **Secondary:** vidrio con borde de vidrio; hover con vidrio más denso.
- **Ghost:** sin borde, texto secundario; hover con vidrio.
- **Danger:** el relleno negativo con el texto negativo.
- **Focus:** anillo de 2 px en el color de foco, separado 2 px.

### Chips (estados)
- **Style:** píldora de 24 px, Funnel Sans 500 de 12 px, con un punto de 6 px
  adelante. Relleno del estado, texto en su color.
- **El punto habla el idioma de la luz:** lleno para lo que está bien, aro para
  lo que pide atención o falta, teal tenue para lo inferido.

### Cards / Containers
- **El escenario:** negro, radio de 26, relleno de 52/52/44, borde de 1 px.
  Lleva la luz, el semitono y el grano en capas detrás del contenido.
- **La lectura** (la Liquid Glass Card de Kokonut UI, portada a HTML y CSS):
  vidrio, radio de 18, relleno de 16/24/24, con el rótulo en mono, el numeral en
  Doto y la tira de marcas. Un numeral negativo o en atención toma su color, sin
  halo; un cero va en el texto terciario.
- **La sección:** panel grafito, radio de 18, borde suave, 24 de relleno.
- **El aviso:** radio de 18. Los de estado llevan relleno teñido, borde del
  mismo tono al 28 o 30% y el texto en el color del estado.

### Inputs / Fields
- **Style:** radio de 12, 40 de alto, fondo de panel, borde de control.
- **Focus:** el borde pasa al acento con un halo de 4 px al 20%.
- **Error / Disabled:** borde negativo; deshabilitado al 60%.
- **La cápsula del link:** campo y botón en una pieza de vidrio de 64 px, con la
  dirección en mono. Con el foco, su borde se vuelve una luz que gira (el borde
  cónico del AI Input de Kokonut UI, hecho con `conic-gradient` y una
  propiedad `@property` animada, 3,2 s por vuelta).
- **La casilla:** 18 px, radio de 6, se llena de teal encendido y el tilde se
  dibuja en 220 ms.

### Navigation
- **Los pasos:** cuatro marcas en Martian Mono, unidas por un trazo de 16 px,
  con el número en Doto de 18 px. El activo es una píldora de vidrio con el
  número en teal encendido; los hechos, con el número en teal de base.
- **El segmentado** (filtros, idioma, tema): una píldora de vidrio con un
  indicador del color del principal que se desliza al tramo elegido (las Swipe
  Tabs de Kokonut UI, movidas con un resorte de Motion). Sin Motion, salta.

### El anillo
La cobertura de códigos como dos anillos concéntricos, ISRC afuera y UPC
adentro (la forma del Ring de Bklit, dibujada en SVG sin React). Cada tramo es
un arco del largo de lo que cuenta, con 3 px de respiro entre tramos; lo que
falta queda en la pista. En el centro, el porcentaje de temas con el ISRC
confirmado, en Doto.

### La matriz del catálogo (firma)
Una columna por lanzamiento, del más viejo al más nuevo, y un punto por tema,
encendido, tenue o apagado. El año va abajo sólo cuando cambia. Tocar una
columna lleva a la fila de ese lanzamiento, que se ilumina un momento en la
tabla. Lo que sólo salió de Deezer va al 45%. En cada fila de la tabla, la
misma luz se repite como tira de puntos de 9 px, hasta 28 y «+N».

### El dock de acción
Píldora de vidrio fija al pie del área que scrollea, con la cuenta de lo
elegido a la izquierda y «Continuar» en principal a la derecha.

### Movimiento
Lo hace Motion (MIT), vendorizado como `app/web/vendor/motion.js` y cargado
desde un archivo local. Al cambiar de vista:
- el escenario entra (0,5 s, subiendo 14 px) y sus piezas lo siguen
  escalonadas cada 0,05 s, con un resorte (rigidez 260, amortiguación 30);
- los numerales cuentan desde cero hasta su valor, en hasta 1,4 s;
- los arcos del anillo se dibujan en 1,1 s, uno detrás del otro;
- las columnas de la matriz se encienden en cascada desde abajo.

En cualquier dibujo, el indicador del segmentado se desliza (resorte 380/32).
Lo que es estado (hover, foco, el tilde) es CSS: 120 ms para color y borde,
220 ms para sombras. Mientras corre un trabajo, tres puntos teal laten en
secuencia (1,1 s, desfasados 0,18 s) y la barra avanza en 700 ms por paso.

**`prefers-reduced-motion`** apaga todo el movimiento: Motion no corre (ni las
entradas, ni los numerales, ni el imán del botón), las animaciones CSS se
cortan, y quedan sólo los cambios de estado de 100 ms.

### Las superficies que no se dibujan
Se tematizan igual: selección de texto en acento, cursor de escritura, barras de
scroll finas, anillo de foco, `accent-color` de los controles nativos y el
subrayado de los links.

### Créditos
Nada viene de un CDN y no hay framework. Motion (MIT, licencia en
`build/terceros/MOTION-LICENCIA.txt`) es el único código de terceros. De Kokonut
UI se portaron a mano, a HTML, CSS y JavaScript sin React, la Liquid Glass Card,
el Attract Button, el borde cónico del AI Input y las Swipe Tabs; de Bklit, la
forma del anillo.

## Do's and Don'ts

### Do:
- **Do** abrí cada vista con su escenario negro, también en el tema claro, y
  poné ahí lo grande: el título en Funnel Display 300 y las lecturas en Doto.
- **Do** marcá cada código con su luz: encendido, tenue (punto dentro de un
  aro), del color del texto, ámbar dudoso o apagado, y nada más.
- **Do** dejá que lo que cae en el escenario tome los roles del oscuro desde
  `colors.css`, sin colores propios.
- **Do** pasá todo movimiento nuevo por `hayMovimiento()`, para que respete
  `prefers-reduced-motion` y funcione sin Motion.
- **Do** medí cualquier par de color nuevo con `tests/test_contraste.py`.

### Don't:
- **Don't** halo, brillo ni `text-shadow` en rojo, ámbar o verde: el negativo y
  la atención se dicen con color, y la luz es sólo teal.
- **Don't** distinguir lo tenue sólo por el tono: tiene que cambiar la forma.
- **Don't** pintar con teal fondos grandes: tiñe la fila elegida al 6% y la
  matriz, el anillo y la tira son luz, no superficie.
- **Don't** Martian Mono para cuentas que no son códigos (reproducciones,
  cantidades) ni para valores como el tipo de lanzamiento: van en Funnel Sans
  con cifras tabulares.
- **Don't** mayúsculas en mono para oraciones: el rótulo nombra, no dice.
- **Don't** sombra de caída en nada que no flote. Hoy flota sólo el dock.
- **Don't** cargar tipografías, scripts ni componentes desde un CDN, ni sumar
  un framework para un componente: se porta a mano.
- **Don't** caracteres de texto ni emojis como iconos: los iconos son SVG de
  trazo de 1,6 con `currentColor`.
- **Don't** volver a la batea de cartulina (fichas invertidas, stickers rayados)
  ni al tablero de líneas finas con un acento.
