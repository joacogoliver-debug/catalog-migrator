---
name: Catalog Migrator
description: Certainty is light. A confirmed code is lit, a single-source one is dim, and a missing one is off.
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

# Catalog Migrator — visual world

[Español](DESIGN.md) · **English**

Durable decisions. What the product is, and does not change, lives in
`PRODUCT.md`. The values above are normative; they come from `app/web/tokens/`
and `app/web/app.css` as built. This text explains where and why they are used.

From the brand, the blacks and the teal ramp remain. Everything else is decided
here.

## Overview

**Creative North Star: "Certainty is light"**

A confirmed code is lit, one that came from a single source is dim, and a
missing one is off. The whole catalog reads as points of light on black: at a
glance you see where it is solid and where the gaps are. This direction
replaces the previous one (the cardboard record-store crate, with divider
cards, stickers and hatching), which was dropped as generic, and it does not go
back to the dark hairline dashboard with a single accent either.

Every view opens with a **stage**: a black panel, black in the light theme too,
with a blurred teal light that moves depending on the step, a halftone screen
that picks it up, and fine grain. **Glass** instruments float on top, with
numerals in a dot-matrix typeface. Below them sits the **catalog matrix**: one
column per release and one dot per track. Under the stage the working
interface is plain: table, filters, notices, on graphite panels.

**Dark by default**, because the app is opened at night to migrate a whole
catalog. The light theme is complete and is chosen from the header; in it the
page is light and the stage stays black, like a lit screen on a desk.

**Key Characteristics:**
- One black stage per view, with diffuse teal light, halftone and grain.
- Three light states for every code: lit, dim (a dot inside a ring) and off.
- Glass instruments with Doto numerals; titles in Funnel Display 300.
- Soft shapes (12, 18, 26) and a full pill for anything that is a button, dot or status.
- Motion animates view changes; nothing moves under `prefers-reduced-motion`.

## Colors

Cool blacks in small steps, a barely warm white, the teal ramp as the only
light, and three semantic colors that drop in tone in the light theme.

### Primary
- **Lit teal** (`teal-300` on black; `teal-600` in the light theme outside the
  stage): the light. It is the dot of a confirmed code, the ring arc, the tick
  strip, the checked box, the active step number and the progress fill. It
  carries a halo (`rgba(93, 160, 158, .55)` in dark).
- **Base teal** (`teal-400`): the accent of controls, field focus and the
  migrated half of the logo. `teal-300` is also link text and the focus ring in
  dark; `teal-700` in light.
- **Dim teal** (`teal-500`): the dot of a single-source code. It measures 4.3:1
  on the stage black and 4.0:1 on the light canvas.

### Neutral
- **Stage black** (`negro-0`): the stage background in both themes and the
  primary button's text in dark.
- **Canvas, panel and raised panel** (`negro-1`, `grafito`, `negro-3`; in light
  `lienzo-claro`, `blanco-pleno` and `panel-alto-claro`): the page background,
  sections, and hover or the detail row.
- **White** (`blanco`): text in dark and the primary button. The primary is not
  a hue: it is the lightest thing on a black screen.
- **Cool greys** (`gris-300` and `gris-400` for secondary and tertiary text in
  dark; `gris-700` and `gris-600` in light).
- **Control border** (`borde-control-oscuro`, `borde-control-claro`): the
  border of a field or checkbox, which says "type here". It reaches 3:1 against
  any surface.
- **Glass** (`vidrio-oscuro`, `vidrio-claro`): the translucent fill of the
  readouts, the link capsule, secondary buttons and the active step.

### Semantic
- **Negative, attention and positive** (`-oscuro`; in light they drop to their
  `-claro` versions to keep contrast on white). Every status is written in its
  own color on its own fill, which is the same semantic color mixed at 13% into
  the panel (10% in light).

### Named Rules
**The Light Rule.** Only teal emits light, and the halo goes only on what is
confirmed and on the primary button under the pointer. What is wrong or needs
attention is said with color, red or amber, without a halo, so light keeps
meaning "confirmed".

**The Black Stage Rule.** The stage is black in both themes. `colors.css`
redeclares the dark roles inside it (text, borders, primary, light, statuses)
in a single block, so any component that lands on the stage reads correctly
without a rule of its own.

**The Measured Rule.** Everything that carries text was measured, and
`tests/test_contraste.py` measures it again on `colors.css` on every run. The
worst pair in the interface is a status on its own fill: 5.2 in dark (negative)
and 5.7 in light (attention), both above AA's 4.5. Inside the stage, text,
statuses and accent reach 4.5 on the black and on its panels with the page in
light as well.

## Typography

**Display Font:** Funnel Display 300 (with system-ui)
**Body Font:** Funnel Sans 400 and 500 (with system-ui)
**Label/Mono Font:** Martian Mono, for uppercase labels and codes
**Numeral Font:** Doto, for the readout numerals

**Character:** Funnel in two cuts: light and tight for titles, open for reading
at small sizes. Martian Mono is wide and technical, like the lettering on an
instrument. Doto is a dot matrix: the numbers are drawn with the same light as
the catalog matrix and the logo.

All four families are SIL Open Font License 1.1 and ship inside the executable
as woff2 (latin and latin-ext; Doto latin only). There is no CDN: the app's CSP
forbids external requests and it has to look the same offline. The licenses are
in `build/terceros/FUNNEL-LICENCIA.txt`, `MARTIANMONO-LICENCIA.txt` and
`DOTO-LICENCIA.txt`.

### Hierarchy
- **View title** (Funnel Display 300, 56 px, 1.02, −0.03em): the stage `h1`, at
  a 15ch measure. On the first screen it grows to 64 px; on short views, as an
  `h2`, it is 44 px. Below 900 px it drops to 40 (44 on the entry screen).
- **Numeral** (Doto 900, 56 px, line height 1, tabular figures): an
  instrument's reading. In the readout list it is 32 px; in the ring's center,
  46. The divider ("/27", "%") is set apart in Martian Mono at 16 to 18 px in
  tertiary text, because the sign in Doto is a smudge.
- **Section title** (Funnel Sans 500, 18 px, 1.25, −0.015em).
- **Block title** (Funnel Sans 500, 15 px, 1.2).
- **Body** (Funnel Sans 400, 15 px, 1.55): paragraphs, at 62ch (78ch when wide).
- **Interface** (Funnel Sans 400, 14 px, 1.45): controls, cells, notices. The
  whole body uses tabular figures.
- **Label** (Martian Mono 500, 11 px, 0.04em tracking, uppercase): table
  headers, field and readout labels, the header steps.
- **Code** (Martian Mono 400, 12 px): ISRC, UPC, years, durations, the log.
  Inside a sentence it drops to 0.84em, because Martian has a much taller
  x-height than Funnel.

### Named Rules
**The Four Voices Rule.** Funnel to read, Martian Mono to name and compare,
Doto to count. A value is not a label: the release type, a code's evidence and
"no ISRC" are set in sans with normal case.

**The Scale Rule.** Hierarchy comes from size, not weight: a 56 title at 300
against a 14 interface at 400. Large type tightens; the mono label opens up.

## Layout

A base of 4 (`e-1` to `e-10`). The big air goes on the stage, where the light
is (52 px padding, 32 between text and readouts); density stays in the table,
where the work happens: 64 px rows and 12 px cell padding.

The app fills the window: a fixed 64 px header and footer, and scrolling
happens inside `main`. Content sits in a 1320 px container with 28 px side
margins; reading text, in 720.

The stage is a grid: text on the left and, when there are readouts, a 360 to
520 px column on the right. In the catalog that column is the ring next to two
stacked instruments (ISRC and UPC). At the foot of the stage, edge to edge,
goes whatever needs the full width: the matrix or the progress. The light moves
per view (`--luz-x`, `--luz-y`).

The matrix splits the stage width across releases: the dot measures
`clamp(5px, 420px / columns, 14px)` and a column is cut at 24 tracks.

It is a desktop app; the width shrinks because someone narrowed the window.
- **Below 1100 px** the readouts move under the text.
- **Below 900 px** the header splits into two lines, the stage drops to an 18
  radius, the dock stops being a pill, and the table scrolls horizontally
  (860 px minimum).
- **Below 600 px** the ring and the instruments stack, the link capsule splits
  into field and button, and inactive steps show only their numeral.

## Elevation & Depth

Flat by default. Depth comes from three steps of black (canvas, panel, raised
panel) and from the stage, which is the deepest black on screen. What sits on
top of the light is glass: a translucent fill, a 20 px backdrop blur with 1.4
saturation, and a lit top edge (`inset 0 1px 0`).

### Shadow Vocabulary
- **The dock** (`inset 0 1px 0 var(--vidrio-brillo), 0 20px 50px -18px rgba(0,0,0,.8), 0 2px 8px rgba(0,0,0,.3)`;
  in light `0 20px 40px -20px rgba(14,15,16,.35), 0 2px 8px rgba(14,15,16,.06)`):
  the action bar that floats at the foot of the scrolling area.
- **The halo** (`0 0 8px 1px` on the dot, `0 0 9px 1px` in the matrix,
  `drop-shadow(0 0 6px)` on the arc; the primary under the pointer gets a
  `0 0 0 4px` teal ring at 22% and a `0 10px 32px -8px` halo): not elevation,
  it is the light of what is confirmed.

### Named Rules
**The What Floats Rule.** Only what actually floats gets a drop shadow, and
today that is the dock. Everything else is glass or light.

## Shapes

Soft, large shapes, like a screen: **6 px** the checkbox, **12 px** fields,
**18 px** panels, readouts, notices and the log, **26 px** the stage. Anything
that is a light is fully round: buttons, steps, statuses, the link capsule, the
segmented control, the dock and the dots.

**The dot** is the unit of this world, in three forms:
- **Lit:** a full teal circle with a halo.
- **Dim:** a small dot inside a ring, both in `teal-500`. It is not just
  another tone: it differs from lit and from off even without seeing color, and
  measures more than 3:1 against what is behind it.
- **Off:** an empty ring in the control border color.

There are two more: text color when you entered the code yourself, and amber
at 55 or 60% when the match was doubtful.

**The tick strip** is the same light at scale: segments as wide as what they
count, cut into 3 px ticks every 6. The progress bar is a row of 12 px dots.

**The halftone** is a 1 px dot every 12 px, masked around the light. **The
grain** is fractal noise at 12% in `soft-light`.

## Components

### Buttons
Pills; the primary is the brightest light on screen.
- **Shape:** pill, 40 high; 52 large, 32 dense. Funnel Sans 500.
- **Primary:** white with black text in dark and inside the stage; black with
  white text on the light page. Under the pointer it lights up: a 4 px teal
  ring at 22% and a halo beneath. It is also drawn toward the pointer by up to
  7 px within a 90 px radius (Kokonut UI's Attract Button), on a spring; never
  on touch.
- **Secondary:** glass with a glass border; hover with denser glass.
- **Ghost:** no border, secondary text; hover with glass.
- **Danger:** the negative fill with negative text.
- **Focus:** a 2 px ring in the focus color, offset 2 px.

### Chips (statuses)
- **Style:** a 24 px pill, Funnel Sans 500 at 12 px, with a 6 px dot in front.
  Status fill, text in its color.
- **The dot speaks the language of light:** filled for what is fine, a ring for
  what needs attention or is missing, dim teal for what was inferred.

### Cards / Containers
- **The stage:** black, 26 radius, 52/52/44 padding, 1 px border. It carries
  the light, the halftone and the grain in layers behind the content.
- **The readout** (Kokonut UI's Liquid Glass Card, ported to HTML and CSS):
  glass, 18 radius, 16/24/24 padding, with the label in mono, the numeral in
  Doto and the tick strip. A negative or attention numeral takes its color,
  without a halo; a zero goes in tertiary text.
- **The section:** graphite panel, 18 radius, soft border, 24 padding.
- **The notice:** 18 radius. Status notices carry a tinted fill, a border in
  the same tone at 28 or 30%, and text in the status color.

### Inputs / Fields
- **Style:** 12 radius, 40 high, panel background, control border.
- **Focus:** the border turns to the accent with a 4 px halo at 20%.
- **Error / Disabled:** negative border; disabled at 60%.
- **The link capsule:** field and button in one 64 px piece of glass, with the
  address in mono. On focus its border becomes a spinning light (the conic
  border of Kokonut UI's AI Input, built with `conic-gradient` and an animated
  `@property`, 3.2 s per turn).
- **The checkbox:** 18 px, 6 radius, fills with lit teal and the tick draws in
  220 ms.

### Navigation
- **The steps:** four marks in Martian Mono joined by a 16 px stroke, with the
  number in 18 px Doto. The active one is a glass pill with the number in lit
  teal; completed ones have the number in base teal.
- **The segmented control** (filters, language, theme): a glass pill with an
  indicator in the primary color that slides to the chosen segment (Kokonut
  UI's Swipe Tabs, moved by a Motion spring). Without Motion it jumps.

### The ring
Code coverage as two concentric rings, ISRC outside and UPC inside (the shape
of Bklit's Ring, drawn in SVG without React). Each segment is an arc as long as
what it counts, with 3 px of breathing room between segments; what is missing
stays on the track. In the center, the percentage of tracks with a confirmed
ISRC, in Doto.

### The catalog matrix (signature)
One column per release, oldest to newest, and one dot per track: lit, dim or
off. The year goes underneath only when it changes. Clicking a column jumps to
that release's row, which lights up briefly in the table. What came only from
Deezer sits at 45%. In every table row the same light repeats as a strip of
9 px dots, up to 28 and then "+N".

### The action dock
A glass pill fixed at the foot of the scrolling area, with the selection count
on the left and "Continue" as primary on the right.

### Motion
Handled by Motion (MIT), vendored as `app/web/vendor/motion.js` and loaded from
a local file. On a view change:
- the stage enters (0.5 s, rising 14 px) and its pieces follow, staggered by
  0.05 s, on a spring (stiffness 260, damping 30);
- numerals count up from zero to their value, in up to 1.4 s;
- the ring arcs draw in 1.1 s, one after another;
- matrix columns light up in a cascade from the bottom.

On every render the segmented indicator slides (spring 380/32). What is state
(hover, focus, the tick) is CSS: 120 ms for color and border, 220 ms for
shadows. While a job runs, three teal dots pulse in sequence (1.1 s, 0.18 s
apart) and the bar advances in 700 ms per step.

**`prefers-reduced-motion`** turns all movement off: Motion does not run (no
entrances, no counting numerals, no magnetic button), CSS animations are cut,
and only 100 ms state changes remain.

### Surfaces that are not drawn
Themed all the same: text selection in the accent, the text caret, thin
scrollbars, the focus ring, native controls' `accent-color` and link
underlines.

### Credits
Nothing comes from a CDN and there is no framework. Motion (MIT, license in
`build/terceros/MOTION-LICENCIA.txt`) is the only third-party code. From Kokonut
UI, the Liquid Glass Card, the Attract Button, the AI Input's conic border and
the Swipe Tabs were ported by hand to HTML, CSS and JavaScript without React;
from Bklit, the shape of the ring.

## Do's and Don'ts

### Do:
- **Do** open every view with its black stage, in the light theme too, and put
  the big things there: the title in Funnel Display 300 and readouts in Doto.
- **Do** mark every code with its light: lit, dim (a dot inside a ring), text
  color, doubtful amber or off, and nothing else.
- **Do** let whatever lands on the stage take the dark roles from `colors.css`,
  with no colors of its own.
- **Do** route any new motion through `hayMovimiento()`, so it respects
  `prefers-reduced-motion` and works without Motion.
- **Do** measure any new color pair with `tests/test_contraste.py`.

### Don't:
- **Don't** put a halo, glow or `text-shadow` on red, amber or green: negative
  and attention are said with color, and light is teal only.
- **Don't** tell dim apart by tone alone: the shape has to change.
- **Don't** paint large backgrounds teal: it tints the selected row at 6%, and
  the matrix, ring and strip are light, not surface.
- **Don't** use Martian Mono for counts that are not codes (plays, quantities)
  or for values such as the release type: they go in Funnel Sans with tabular
  figures.
- **Don't** set sentences in uppercase mono: a label names, it does not speak.
- **Don't** give a drop shadow to anything that does not float. Today only the
  dock floats.
- **Don't** load fonts, scripts or components from a CDN, or add a framework
  for a component: port it by hand.
- **Don't** use text characters or emoji as icons: icons are 1.6-stroke SVG
  with `currentColor`.
- **Don't** go back to the cardboard crate (inverted divider cards, hatched
  stickers) or to the hairline dashboard with one accent.
