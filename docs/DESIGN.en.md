---
name: Catalog Migrator
description: A record-store crate being inventoried. Every release is a divider card and every code carries a sticker that says how sure it is.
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

# Catalog Migrator — visual world

[Español](DESIGN.md) · **English**

Durable decisions. What the product is, and does not change, lives in
`PRODUCT.en.md`. The values above are the normative source; they come from
`app/web/tokens/` and `app/web/app.css` as built. This text explains why.

What is kept from the brand is what matters: **graphite, bone and the teal
ramp**. Everything else is decided here. Token names stay in Spanish because
they are the names in the code.

## Overview

**Creative North Star: "The record-store crate"**

The catalog is a crate being inventoried. Every release is a divider card, and
every code carries a price sticker that says how sure it is. What this world
replaces is the dark developer-tool dashboard the app used to be: near-black
canvas, hairline cards, mono labels and a single accent. That looked like any
other tool.

Three gestures hold it up, and none of them is decorative.

**The ficha.** The head of every view is a card-stock divider: a solid field,
with soft corners, full width. In dark it is bone card stock on the graphite
counter; in light it flips to graphite, like a dark divider in a light crate.
The big things live there: the headline in tight 800 and the readout numerals.

**The sticker.** Every code carries a dot. Solid is confirmed, hatched at 45° is
that it came from a single source (amber if the match was doubtful), text-colored
is that you entered it yourself, and an empty ring is what is missing. One per
track goes under each row's title, and the same vocabulary repeats at catalog
scale in the ficha's readouts, in the status chips and in the evidence labels.
It is the app's signature.

**The crate.** The table and the sections are soft-cornered graphite cards on a
counter with a dot screen, which is the logo's halftone. They are set apart from
the counter by a step of fill.

**Dark by default**, because the app is opened at night to migrate a whole
catalog. Light exists in full and is chosen from the header.

**Key Characteristics:**
- A card-stock ficha at the head of every view, with the opposite theme's palette inside.
- One sticker per code: solid, hatched, text-colored or empty ring.
- Tight Public Sans 800 for headlines and numerals; DM Mono only for codes.
- Soft radii (10, 16, 22) and a pill for everything that is a button or a sticker.
- One single element with a shadow: the action dock floating at the bottom.

## Colors

Warm and few-toned: graphite, bone, a card stock just below bone, teal as the
sticker color, and three semantics that step down in light.

### Primary
- **Sticker teal** (`teal-400` in dark, `teal-600` in light and inside the dark
  theme's ficha, which is light): the accent. It is the confirmed sticker, the
  active tab's numeral, the checked box, the progress strip and the tint of what
  is selected. `teal-300` is focus and link text in dark; `teal-700`, in light.

### Neutral
- **Graphite** (`grafito`): the counter in dark, text in light, and the primary
  button fill in light.
- **Bone** (`hueso`): text in dark, the crate in light, and the primary button
  in dark. The primary is not a color: it is the screen's extreme, the lightest
  thing in dark and the darkest in light.
- **Card stock** (`cartulina`): the ficha in dark. Bone taken down a touch; at
  full strength, at night and full width, it glared.
- **Divider** (`divisoria`): the ficha in light.
- **Crate and its raised step** (`panel-oscuro` and `panel-alto-oscuro`; in light
  bone and `panel-alto-claro`): the cards, and a row's hover or band.
- **Light counter** (`lienzo-claro`): the lowered bone under everything in the
  light theme.
- **Warm neutrals**: secondary text is 300 in dark and 700 in light; tertiary,
  400 and 600. The 500 is kept for control borders and the missing sticker's
  ring.

### Semantics
- **Negative, warning and positive** (`negativo-oscuro`, `atencion-oscuro`,
  `positivo-oscuro`; in light they drop to their `-claro` versions to hold
  contrast on bone). Every state is written in its saturated color on its own
  fill, which is the same semantic mixed at 14% into the crate (11% in light).

### Named Rules
**The Flipped Ficha Rule.** Inside the ficha and the active tab, the opposite
theme's palette applies: text, borders, primary, accent and states are
re-declared in a single block of `colors.css`. A button, a notice or a number in
warning that lands on the ficha reads on its own, with no per-component rule.

**The Sticker Rule.** Teal is a sticker and tab color, not a surface color. It
does not paint large fields; at most it tints the selected row at 7% and the
selected option at 12%.

**The Measured Rule.** Everything that carries text was measured, and
`tests/test_contraste.py` measures it again on `colors.css` on every run. The
interface's worst pair is a state on its own fill: 4.6 in dark (negative) and
5.0 in light (warning), both above AA's 4.5. The 500 neutrals were left out of
the text roles because they gave 3.6 and 3.7. A control's border, which says
"type here", reaches 3 to 1 against any surface (WCAG 1.4.11).

## Typography

**Display Font:** Public Sans 800 (with system-ui)
**Body Font:** Public Sans 400 and 500 (with system-ui)
**Label/Mono Font:** DM Mono 400 and 500, for codes only

**Character:** A neutral grotesque that in tight 800 is the lettering of a crate
divider or a cassette label, what you see from across the room; in 400 it is the
interface. The mono is for what gets compared from one line to the next without
reading it whole.

Both families are SIL Open Font License 1.1 and ship inside the executable:
Public Sans variable (300 to 800) and DM Mono 400 and 500, as woff2 in the latin
subset. There is no CDN: the app's CSP forbids external requests, and it has to
look the same offline.

### Hierarchy
- **View title** (800, 56 px, line height 0.98, tracking −0.035em): the ficha's
  headline. On the first screen it grows to 64 px. Below a 900 px window it
  drops to 38.
- **Numeral** (800, 44 px, 0.92, −0.04em, tabular figures): the ficha's readout,
  like "391/424". The divisor goes at half size, in 500 and tertiary text. Drops
  to 34 in a narrow window.
- **Section title** (700, 17 px, 1.25, −0.01em).
- **Body** (400, 15 px, 1.55): paragraphs, at a 62ch measure (80ch for wide).
- **Interface** (400, 14 px, 1.45): controls, cells, notices. The whole body
  uses tabular figures.
- **Label** (600, 11 px, tracking 0.08em, uppercase): table headers, field and
  readout labels, step tabs, product type and evidence. A label is not data,
  and that is why it stopped being mono.
- **Code** (DM Mono 400, 13 px): ISRC, UPC, years, durations, the log and the
  language codes.

### Named Rules
**The Code Rule.** DM Mono is only for what is a code or is compared in a
column like one. A number that is counted (plays, quantities, the rest of a
strip) goes in Public Sans with tabular figures.

**The Weight Rule.** Hierarchy comes from weight and scale together: a 56
headline in 800 against a 14 interface in 400. Big things tighten; small
uppercase things open up.

**English is shorter than Spanish**, almost always. No measure was computed
against the length of the text: buttons and tabs grow with their content and
labels are not truncated.

## Layout

Base 4 (`e-1` to `e-10`). The large air goes between blocks, where it
communicates (32 between sections, 24 inside one); density stays inside the
table, where the work happens: 60 px rows, cells with 12 of padding.

The app fills the window and does not overflow it: a 68 px header and a footer
stay fixed, and scrolling happens inside `main`. Content sits in a 1280 px
container with 32 of side margin; what is read, in 720.

The catalog ficha is a two-column grid: what is said on the left (headline and
summary), the readouts on the right. Each readout is an instrument: the label, a
dotted leader, the numeral and the sticker bar.

It is a desktop app: width drops because someone shrank the window.
- **Below 1080 px** the ficha stacks and the readouts go two by two.
- **Below 900 px** the header splits into two lines, the ficha drops to a 16
  radius, the readouts go one by one, and the table stays a table that scrolls
  horizontally (860 px minimum).
- **Below 600 px** the dock hides its summary and its buttons shrink onto one
  line, and inactive tabs show only their numeral.

## Elevation & Depth

Flat by default. Depth comes from fill, in three steps: counter with screen,
crate, and the crate's raised step for hover and bands. The ficha is the
lightest field on screen (in dark) or the darkest (in light), and that is how it
comes forward without a shadow.

### Shadow Vocabulary
- **The dock** (`0 10px 30px -8px rgba(0,0,0,.5), 0 2px 6px rgba(0,0,0,.25)`; in
  light `0 10px 30px -10px rgba(20,20,20,.28), 0 2px 6px rgba(20,20,20,.08)`):
  the action bar that floats stuck to the bottom of the scrolling area. With five
  hundred rows, "Continue" at the end of the table sat too far down.

The fields' focus halo (3 px of accent at 22%) and the inner stroke of hatched
stickers are rings, not elevation.

### Named Rules
**The What Floats Rule.** Only what truly floats carries a shadow, and today that
is the dock. Nothing else lifts off the counter.

## Shapes

Soft radii, like the edge of a divider or a label: **10 px** on controls,
**16 px** on cards, notices, options and the log, **22 px** on each view's ficha.
Whatever is a button or a sticker is a full pill: buttons, step tabs, status
chips, the segmented control, the dock. Stickers are 9 px circles; in the
catalog bar, segments cut into 3 px ticks.

**The screen** is a 1 px dot every 22 px on the counter, the logo's same
halftone. It gives the empty space scale when a view has little content.

**The dotted leader** joins the label to the value in every readout, as on a
technical form.

## Components

### Buttons
Pills: the edge of a sticker.
- **Shape:** pill (999 px), 38 high; 46 for large, 30 for dense.
- **Primary:** bone with graphite text in dark, graphite with bone text in light
  and inside the dark theme's ficha, in 600. Hover to full white (dark) or to
  neutral 800 (light).
- **Secondary:** transparent, with the control border (neutral 500); hover with
  7% of the text color.
- **Ghost:** no border, secondary text; hover with the accent tint.
- **Danger:** the negative fill with negative text.
- **Hover / Focus:** 100 ms. A 2 px focus ring in the focus color, 2 px offset.
  Pressing drops it 1 px.

### Chips (status stickers)
- **Style:** 24 px pill, sans 600 at 12 px, with its 8 px dot in front. The fill
  is the state's tint; the text, its saturated color.
- **The dot speaks the sticker vocabulary:** solid for what is fine, empty ring
  for what is missing or needs attention, hatched for what came from another
  source (the neutral chip).

### Cards / Containers
- **The ficha:** 22 radius, 34/40/32 padding, the opposite theme's palette.
- **The section:** crate with a 16 radius, a barely visible soft edge, 24 of
  padding and a title band set off by a line.
- **The notice:** 16 radius. State notices are tinted fill with the tone's text,
  no border. What only informs is folded into "How it was surveyed", one line
  with the numbers in bold tabular figures.

### Inputs / Fields
- **Style:** 10 radius, 38 high, crate fill, neutral 500 border.
- **Focus:** the border turns accent with a 3 px halo at 22%.
- **Error / Disabled:** negative border; disabled at 60%.
- **The large field** (the channel link) is 54 px, 16 radius, and set in mono,
  because it is an address.
- **The checkbox:** 18 px, 5 radius, fills with accent and the tick draws in
  180 ms.

### Navigation
- **The step tabs:** four 36 px pills with the label in uppercase and a 26 px
  numeral in 800. The active one is a miniature ficha, with the same flipped
  palette and the numeral on teal. Done tabs carry the numeral in teal on
  transparent.
- **The segmented control** (language, filters): a split pill; the active
  segment flips to the text color.

### The sticker strip (signature)
One sticker per track, in album order, under each row's title: you see which one
is missing, not just how many. Up to 28; the rest is said as "+N". At catalog
scale, the readouts' bar is the same strip: segments as wide as what they count,
cut into ticks like a battery gauge, and single-source segments hatched like
their sticker. The evidence labels next to each code use the same dot in front
of an uppercase label, and only what needs a look carries color.

### The action dock
A pill fixed to the bottom of the scrolling area, with the selection count on
the left and "Continue" as primary on the right. It is the only element with a
shadow.

### Motion
- **The authored moment** is the long job: the progress bar is a strip of ticks
  filling in teal (600 ms per step), and the logo's three dots pulse in sequence
  beside it (1.1 s, staggered 0.18 s). When it ends the pulse goes out, a tick
  appears and the view changes. Only while a job is running.
- **Everything else is response**, 100 to 180 ms: hover, the checkbox tick, the
  detail that unfolds, the view's entrance on a step change (fade with a 6 px
  rise).
- **`prefers-reduced-motion`** turns animations off and keeps transitions at
  100 ms.

### The surfaces not drawn
Themed all the same: text selection in teal, the caret, thin scrollbars, the
focus ring, native controls' `accent-color` and link underlines.

## Do's and Don'ts

### Do:
- **Do** put each view's big things in its ficha: the headline in tight 800 and
  the readouts with their numeral.
- **Do** mark every code with its sticker: solid, hatched, text-colored or empty
  ring, and nothing else.
- **Do** set the crate apart from the counter by a step of fill, with a 16
  radius.
- **Do** let whatever lands on the ficha take the opposite theme's palette from
  `colors.css`, with no colors of its own.
- **Do** measure any new color pair with `tests/test_contraste.py`.

### What is forbidden in this world
Not out of dogma, but because it is what made the app look like any other, or
because it breaks the vocabulary that holds it up.

- **Don't** use mono for numbers that are not codes: plays, quantities, counts.
  They go in Public Sans with tabular figures.
- **Don't** use generic status dots that contradict the sticker: a solid dot is
  always confirmed, a ring is always missing, hatching is always single-source.
- **Don't** go back to a near-black canvas with cards set apart only by a
  hairline: the crate is set apart by fill.
- **Don't** use text characters as icons (arrows, ticks, crosses): icons are
  stroke SVGs in `currentColor`.
- **Don't** zero-pad row numbers.
- **Don't** shadow anything that does not float. Today only the dock floats.
- **Don't** use teal as a surface fill, nor color gradients or glows. The dot
  screen, the hatching and the ticks are pattern, not gradient.
- **Don't** use uppercase for sentences: if it has a verb, it goes in the
  reading type.
- **Don't** use emojis as icons.
