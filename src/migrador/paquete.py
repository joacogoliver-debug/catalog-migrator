"""
Armado del entregable: un ZIP organizado por producto, listo para entregar a la
distribuidora nueva.

Estructura:

    Artista - Migracion 2026-08-13/
    ├── _LEEME.txt                     ← qué es esto y cómo está organizado
    ├── _Catalogo completo.xlsx        ← planilla maestra de todos los productos
    ├── _Reporte de migracion.txt      ← qué salió, qué faltó y por qué
    ├── 2019 - Nombre del Album [UPC]/
    │   ├── portada.jpg
    │   ├── datos.xlsx                 ← sólo este producto, con ISRCs
    │   ├── 01 - Primer Tema.flac
    │   └── 02 - Segundo Tema.flac
    └── 2021 - Nombre del Single [UPC]/
        └── ...

Por qué por producto y no por tipo de archivo: en una migración cada producto se
entrega como una unidad (un UPC, una portada, sus audios). Así cada carpeta ya
queda lista para subir, sin tener que cruzar tres carpetas distintas para armar
un release. El UPC en el nombre evita confundir un álbum con su reedición.

El ZIP se escribe a disco y no en memoria: un catálogo mediano en FLAC son
varios GB y no entra en RAM.
"""

import os
import re
import zipfile
from datetime import date

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# De contratos y no de audio: armar el entregable es el núcleo, y el módulo
# de audio es opcional. Atarlos significaba que un import mal puesto en
# audio.py rompiera la variante esencial, que ni siquiera lo usa.
from . import ediciones
from .contratos import FORMATOS_LOSSLESS, Producto
from .i18n import T
from .texto import mmss as _mmss
from .texto import nombre_seguro, parece_formula

NAVY = "1F3864"
GRIS = "F2F2F2"
AMBAR = "FFF2CC"


def _slug_archivo(s, maxlen=80):
    """Nombre de archivo seguro. Ochenta caracteres: va adentro de la carpeta
    del producto, que ya se comió parte del largo máximo de la ruta."""
    return nombre_seguro(s, maxlen, "sin-titulo")


def _fuente_corta(t):
    """Etiqueta corta de fuente/calidad para la planilla.

    LOSSLESS y LOSSY no se traducen: son la marca que mira quien revisa la
    entrega, y conviene que diga lo mismo en los dos idiomas.
    """
    if not t.get("audio_path"):
        return T("paq.sin_audio")
    fmt = (t.get("audio_format") or "").lstrip(".")
    return f"{'LOSSLESS' if t.get('audio_format') in FORMATOS_LOSSLESS else 'LOSSY'} ({fmt})"


# ============================================================
# Planillas
# ============================================================


# Las columnas de las planillas SÍ se traducen: las lee el usuario. Las de la
# hoja de ingesta no, y por eso están aparte (ver COLUMNAS_INGESTA).
#
# Es una función y no una constante porque el idioma se elige en caliente: una
# lista armada al importar el módulo quedaría en el idioma que hubiera al
# arrancar y no cambiaría más.
def columnas():
    return [
        (T("paq.col_producto"), 34),
        (T("paq.col_tipo"), 8),
        (T("paq.col_anio"), 6),
        ("UPC", 15),
        ("#", 4),
        (T("paq.col_track"), 34),
        ("ISRC", 14),
        (T("paq.col_duracion"), 9),
        (T("paq.col_sello"), 22),
        (T("paq.col_distribuidora"), 22),
        (T("paq.col_fuente"), 26),
        (T("paq.col_archivo"), 30),
        (T("paq.col_reproducciones"), 14),
        (T("paq.col_url"), 30),
        # Al final, para no correr de lugar las que ya había: qué tan comprobado
        # está cada código (ver `evidencia`).
        (T("paq.col_evidencia_isrc"), 22),
        (T("paq.col_evidencia_upc"), 22),
    ]


def nivel_legible(nivel):
    """El nivel de un código, en palabras del idioma elegido, o ""."""
    return T("paq.nivel_" + nivel) if nivel else ""


# ============================================================
# Texto que viene de afuera, que no se ejecuta
# ============================================================
#
# Los títulos, el artista y el sello los escribe quien subió el catálogo a
# YouTube. openpyxl guarda como FÓRMULA cualquier texto que empiece con `=`, así
# que un título `=HYPERLINK("https://…?x="&A2,"Ver")` llegaba vivo a la
# planilla y se ejecutaba al abrirla. En el xlsx alcanza con marcar la celda
# como texto: se ve igual y no se evalúa.
#
# En el CSV no hay tipos, y un programa de planillas evalúa lo que empieza con
# `=`, `+`, `-` o `@`. Ahí sí hay que tocar el dato, con el apóstrofo que esos
# programas entienden como «esto es texto». Pero sólo cuando parece una
# fórmula (lleva un paréntesis, una barra o un signo de exclamación, que es lo
# que necesita una llamada o un enlace DDE): hay discos que se llaman «+», «=»
# o «-Intro-», y el nombre de un release no se altera por las dudas.


def _texto_csv(v):
    return "'" + v if parece_formula(v) else v


def _celda(ws, fila, col, valor):
    """Escribe una celda. Un texto nunca queda como fórmula, y un carácter de
    control (que Excel no admite, y openpyxl rechaza con un error) se quita:
    un título con uno solo tumbaba la planilla entera."""
    if isinstance(valor, str):
        valor = ILLEGAL_CHARACTERS_RE.sub("", valor)
    c = ws.cell(row=fila, column=col, value=valor)
    if isinstance(valor, str) and c.data_type == "f":
        c.data_type = "s"
    return c


def _encabezado(ws, titulo, subtitulo=""):
    _celda(ws, 1, 1, titulo).font = Font(size=14, bold=True, color=NAVY)
    if subtitulo:
        _celda(ws, 2, 1, subtitulo).font = Font(size=9, color="666666")
    fila = 4
    for i, (nombre, ancho) in enumerate(columnas(), 1):
        c = ws.cell(row=fila, column=i, value=nombre)
        c.font = Font(size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = ancho
    ws.freeze_panes = f"A{fila + 1}"
    return fila + 1


def _filas_producto(ws, fila, p, archivo=None):
    """Las filas de un producto. `archivo(t)` da el nombre del audio de cada
    track tal como queda en el ZIP, o "" si no va."""
    for t in p["tracks"]:
        fuente = _fuente_corta(t)
        valores = [
            p["title"],
            p["kind"],
            p.get("release_year", ""),
            p.get("upc", ""),
            t.get("track_number", ""),
            t.get("track", ""),
            t.get("isrc", ""),
            _mmss(t.get("duration_s")),
            p.get("label", ""),
            p.get("distributor", ""),
            fuente,
            archivo(t) if archivo else "",
            t.get("views", 0),
            t.get("url", ""),
            nivel_legible(t.get("isrc_nivel")),
            nivel_legible(p.get("upc_nivel")),
        ]
        for i, v in enumerate(valores, 1):
            c = _celda(ws, fila, i, v)
            c.alignment = Alignment(vertical="center")
            # Resaltamos en ámbar lo que NO es apto para entrega, para que no se
            # cuele un lossy en una entrega por distracción.
            #
            # Se mira si hay archivo y no el texto de la etiqueta: comparar
            # contra "sin audio" dejaba de funcionar con la app en inglés.
            hay_audio = bool(t.get("audio_path"))
            if i == 11 and hay_audio and not fuente.startswith("LOSSLESS"):
                c.fill = PatternFill("solid", fgColor=AMBAR)
            if i == 11 and not hay_audio:
                c.font = Font(size=10, color="C00000")
        fila += 1
    return fila


def _hoja(wb):
    """La hoja activa de un libro recién creado.

    openpyxl declara `Workbook.active` como opcional, y el código de acá la
    usaba sin mirar. Un libro nuevo siempre la trae, así que esto no cambia
    nada en la práctica; lo que cambia es que el día que no la traiga se vea
    acá y no como un AttributeError a mitad de armar el ZIP.
    """
    ws = wb.active
    if ws is None:
        raise RuntimeError("el libro de Excel salió sin hoja activa")
    return ws


def planilla_maestra_bytes(productos: list[Producto], artista, incluir_audio=True):
    """Excel con todo el catálogo seleccionado."""
    from io import BytesIO

    wb = Workbook()
    ws = _hoja(wb)
    ws.title = T("paq.hoja_catalogo")
    fila = _encabezado(
        ws,
        T("paq.maestra_titulo", artista=artista),
        T(
            "paq.maestra_sub",
            fecha=date.today().isoformat(),
            productos=len(productos),
            tracks=sum(p["track_count"] for p in productos),
        ),
    )
    for p in productos:
        fila = _filas_producto(ws, fila, p, lambda t, p=p: archivo_audio(p, t, artista, incluir_audio))
    ws.auto_filter.ref = f"A4:{get_column_letter(len(columnas()))}{fila - 1}"

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ============================================================
# Hoja de ingesta, CSV para cargar en la distribuidora nueva
# ============================================================
#
# Las distribuidoras ingestan por planilla propia o por DDEX ERN. DDEX quedó
# afuera a propósito: emitir ERN válido requiere ser parte registrada de DDEX con
# un DPID propio, así que un XML "casi DDEX" sería peor que no darlo (se rechaza
# igual y da falsa sensación de que está listo). En su lugar damos un CSV con las
# columnas estándar que aceptan o mapean casi todas, y marcamos explícitamente lo
# que sólo puede completar el dueño del catálogo.

MARCA_COMPLETAR = "<<COMPLETAR>>"

COLUMNAS_INGESTA = [
    # --- nivel release ---
    "UPC",
    "Release Title",
    "Release Artist",
    "Release Type",
    # Las dos fechas llevan lo mismo, la fecha real del lanzamiento. En una
    # migración el release conserva su fecha, y cada distribuidora la pide en
    # una de las dos columnas (en DDEX, OriginalReleaseDate). Si la nueva quiere
    # otra fecha de salida, es una decisión, y va en «Release Date».
    "Release Date",
    "Original Release Date",
    "Label",
    "P Line",
    "C Line",
    "Genre",
    "Language",
    "Territories",
    # --- nivel track ---
    "Disc Number",
    "Track Number",
    "ISRC",
    "Track Title",
    "Track Artist",
    # Los demás artistas de la línea de YouTube. No se sabe si son invitados o
    # coprincipales: YouTube no lo dice, y el LEEME pide revisarlo.
    "Additional Artists",
    "Duration",
    "Explicit",
    # Los créditos que publica YouTube, cuando la distribuidora original los
    # mandó. Si no, a completar.
    "Composer",
    "Lyricist",
    "Producer",
    "Publisher",
    "Lyrics Language",
    # --- referencia interna ---
    "Audio File",
    "Cover File",
    "Source Quality",
    # Si el número de track es el real o un estimado por fecha de subida. El
    # estimado se deja en «Track Number» porque suele acertar y sacarlo obliga a
    # tipear todo el orden; esta columna es la que dice que hay que mirarlo.
    "Track Order",
    # Qué tan comprobado está cada código: confirmed, inferred, doubtful,
    # manual o imported (ver `evidencia`). Es para quien revisa la hoja, igual
    # que «Track Order»: dice cuáles conviene mirar antes de cargarla.
    "ISRC Evidence",
    "UPC Evidence",
    "YouTube URL",
]

# Los niveles en la hoja de ingesta, que no se traduce: son valores de una
# columna, como «confirmed (Deezer)» en «Track Order».
NIVELES_EN_HOJA = {
    "confirmado": "confirmed",
    "inferido": "inferred",
    "dudoso": "doubtful",
    "manual": "manual",
    "importado": "imported",
}


def _creditos_de(t, columna):
    nombres = (t.get("credits") or {}).get(columna) or []
    return "; ".join(nombres) if nombres else MARCA_COMPLETAR


def artistas_de(t, artista):
    """(artista del tema, los demás). Sin datos, el del canal y nadie más."""
    artistas = t.get("artists") or []
    if not artistas:
        return artista, ""
    return artistas[0], "; ".join(artistas[1:])


def orden_de(p, t):
    """De dónde sale el número de track, para la columna «Track Order»."""
    # Sólo si el número salió del mismo release en Tidal. Que el tema esté en
    # Tidal no alcanza: puede estar en el single y en el álbum, con otro número.
    # Lo que dijo el usuario va primero: si movió los temas, el número ya no
    # es el de Deezer ni el de Tidal, aunque el tema siga diciendo de dónde
    # había salido el suyo.
    if p.get("orden_como") == "manual" and len(p["tracks"]) > 1:
        return "confirmed (manual)"
    if t.get("orden_fuente") == "tidal":
        return "confirmed (Tidal)"
    if t.get("orden_fuente") == "deezer":
        return "confirmed (Deezer)"
    if len(p["tracks"]) == 1:
        return "confirmed"
    return "estimated" if p.get("order_unconfirmed") else "confirmed"


def disco_de(p, t):
    """El número de disco, o <<COMPLETAR>> si no se sabe.

    Antes era 1 para todo lo que no venía de Tidal, y un álbum doble salía con
    el segundo disco entero en el primero. Un release de un solo track tiene un
    solo disco, eso sí se sabe.
    """
    if t.get("disc_number"):
        return t["disc_number"]
    return 1 if len(p["tracks"]) == 1 else MARCA_COMPLETAR


def filas_ingesta(productos, artista, incluir_audio=True, incluir_portadas=True):
    """Las filas de la hoja de ingesta, una por track, sin ningún formato.

    Las comparten el CSV y el xlsx, para que las dos hojas no puedan decir
    cosas distintas. Lo que sabemos va completo; lo que no puede salir de las
    fuentes públicas queda marcado con <<COMPLETAR>> en vez de vacío o inventado,
    así se ve de una qué falta.
    """
    filas = []
    for p in productos:
        sello = p.get("label") or MARCA_COMPLETAR
        # La línea ℗ tal como la publicó la distribuidora. Antes se armaba con
        # el año y el sello, y el año era el del release: una edición de 2023 con
        # grabaciones de ℗ 2013 salía con un ℗ que no es.
        p_line = p.get("p_line") or MARCA_COMPLETAR
        for t in p["tracks"]:
            filas.append(
                [
                    p.get("upc") or MARCA_COMPLETAR,
                    p.get("title", ""),
                    # Un release que sólo está en Deezer puede figurar a nombre
                    # de otro artista (una colaboración): va a nombre de quien
                    # figura, no del canal.
                    (p.get("artist") or artista) if p.get("origen") == "deezer" else artista,
                    p.get("kind", ""),
                    # Nunca la fecha de subida a YouTube ni un 1 de enero
                    # armado con el año: las dos cosas entraban antes, y
                    # un disco de 2001 salía fechado en 2024.
                    p.get("release_date") or MARCA_COMPLETAR,
                    p.get("release_date") or MARCA_COMPLETAR,
                    sello,
                    p_line,
                    # Lo que sigue no sale de ninguna fuente pública: lleva lo
                    # que el usuario cargó en la app (ver `ediciones`), o la
                    # marca para completarlo.
                    ediciones.dato(p, "C Line") or MARCA_COMPLETAR,
                    ediciones.dato(p, "Genre") or MARCA_COMPLETAR,
                    ediciones.dato(p, "Language") or MARCA_COMPLETAR,
                    # Los territorios del release original no salen de ningún
                    # lado público. Poner «Worldwide» era inventar derechos: un
                    # catálogo licenciado sólo para una región se abría al mundo.
                    ediciones.dato(p, "Territories") or MARCA_COMPLETAR,
                    disco_de(p, t),
                    t.get("track_number") or "",
                    # En mayúsculas y sin guiones, que es como lo pide la ingesta.
                    re.sub(r"[\s\-]", "", t.get("isrc") or "").upper() or MARCA_COMPLETAR,
                    t.get("track", ""),
                    *artistas_de(t, artista),
                    _mmss(t.get("duration_s")),
                    ediciones.dato(p, "Explicit") or MARCA_COMPLETAR,
                    _creditos_de(t, "composers"),
                    _creditos_de(t, "lyricists"),
                    _creditos_de(t, "producers"),
                    _creditos_de(t, "publishers"),
                    ediciones.dato(p, "Lyrics Language") or MARCA_COMPLETAR,
                    # Los nombres con que los archivos quedan adentro del
                    # ZIP, relativos a su raíz. Antes era el nombre del
                    # temporal («tidal_998877.flac») y «portada.jpg» fijo,
                    # que en inglés es «cover.jpg»: en una carga masiva la
                    # distribuidora cruza audio y hoja por este nombre.
                    archivo_audio(p, t, artista, incluir_audio),
                    archivo_portada(p, incluir_portadas),
                    _fuente_corta(t),
                    orden_de(p, t),
                    NIVELES_EN_HOJA.get(t.get("isrc_nivel") or "", ""),
                    NIVELES_EN_HOJA.get(p.get("upc_nivel") or "", ""),
                    t.get("url", ""),
                ]
            )
    return filas


def hoja_ingesta_csv(productos, artista, incluir_audio=True, incluir_portadas=True):
    """La hoja de ingesta en CSV, que es lo que carga la mayoría."""
    import csv
    from io import StringIO

    buf = StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNAS_INGESTA)
    for fila in filas_ingesta(productos, artista, incluir_audio, incluir_portadas):
        # Cada campo pasa por `_texto_csv`: ver la nota sobre las fórmulas.
        w.writerow([_texto_csv(v) for v in fila])
    return buf.getvalue()


def hoja_ingesta_xlsx_bytes(productos, artista, incluir_audio=True, incluir_portadas=True):
    """La misma hoja de ingesta, en Excel y con todo como texto.

    Existe porque el LEEME pide completar los <<COMPLETAR>>, y lo natural es
    abrir el CSV en Excel, que lo rompe al abrirlo: el UPC pasa a notación
    científica y pierde el cero de adelante, con la configuración regional en
    castellano todo cae en una sola columna porque espera `;`, y una duración
    `3:20` se lee como una hora. Acá cada celda es texto y los <<COMPLETAR>> van
    resaltados, así se ve de una qué falta.
    """
    from io import BytesIO

    wb = Workbook()
    ws = _hoja(wb)
    ws.title = T("paq.hoja_ingesta")
    for col, nombre in enumerate(COLUMNAS_INGESTA, 1):
        c = _celda(ws, 1, col, nombre)
        c.font = Font(size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        ws.column_dimensions[get_column_letter(col)].width = max(12, min(40, len(nombre) + 6))
    for n, fila in enumerate(filas_ingesta(productos, artista, incluir_audio, incluir_portadas), 2):
        for col, valor in enumerate(fila, 1):
            c = _celda(ws, n, col, "" if valor is None else str(valor))
            c.number_format = "@"
            if valor == MARCA_COMPLETAR:
                c.fill = PatternFill("solid", fgColor=AMBAR)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNAS_INGESTA))}{max(1, ws.max_row)}"
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ============================================================
# Hoja de pedido, para la distribuidora actual
# ============================================================
#
# Lo que falta, y lo que no quedó confirmado, se le pide a la distribuidora que
# hoy tiene el catálogo. Esta hoja es ese pedido, ya armado: una fila por tema,
# con lo que la app tiene a un costado y las columnas «UPC» e «ISRC» vacías
# para que las complete quien tiene el dato. Cuando vuelve, se importa en la
# app (ver `importar`), que reconoce estas mismas columnas.
#
# Las columnas a completar van vacías a propósito, también donde la app ya
# tiene un código: si fueran precargadas, una hoja devuelta sin tocar
# «confirmaría» cada código con su propio eco.

_SIN_CONFIRMAR = ("inferido", "dudoso")


def que_pedir(p, t):
    """Qué se le pide a la distribuidora sobre un tema: "", "confirmar" o "falta"."""
    if not t.get("isrc") or not p.get("upc"):
        return "falta"
    if t.get("isrc_nivel") in _SIN_CONFIRMAR or p.get("upc_nivel") in _SIN_CONFIRMAR:
        return "confirmar"
    return ""


def columnas_pedido():
    return [
        (T("paq.ped_distribuidora"), 22),
        (T("paq.ped_release"), 34),
        (T("paq.ped_upc_tenemos"), 20),
        ("UPC", 16),
        ("#", 4),
        (T("paq.ped_tema"), 34),
        (T("paq.col_duracion"), 9),
        (T("paq.ped_isrc_tenemos"), 20),
        ("ISRC", 16),
        (T("paq.ped_pedido"), 26),
    ]


def hay_que_pedir(productos):
    return any(que_pedir(p, t) for p in productos for t in p["tracks"])


def hoja_pedido_bytes(productos, artista):
    """La hoja para mandarle a la distribuidora actual, en Excel."""
    from io import BytesIO

    wb = Workbook()
    ws = _hoja(wb)
    ws.title = T("paq.hoja_pedido")
    _celda(ws, 1, 1, T("paq.ped_titulo", artista=artista)).font = Font(size=14, bold=True, color=NAVY)
    instrucciones = T("paq.ped_instrucciones").split("\n")
    for n, linea in enumerate(instrucciones, 2):
        _celda(ws, n, 1, linea).font = Font(size=9, color="666666")
    fila = 2 + len(instrucciones) + 1
    cols = columnas_pedido()
    for i, (nombre, ancho) in enumerate(cols, 1):
        c = _celda(ws, fila, i, nombre)
        c.font = Font(size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = ancho
    ws.freeze_panes = f"A{fila + 1}"
    encabezado = fila
    # Los que piden algo, primero: es lo que quien recibe la hoja tiene que ver.
    orden = sorted(productos, key=lambda p: not any(que_pedir(p, t) for t in p["tracks"]))
    for p in orden:
        for t in p["tracks"]:
            fila += 1
            pedido = que_pedir(p, t)
            valores = [
                p.get("distributor", ""),
                p.get("title", ""),
                p.get("upc", ""),
                "",
                t.get("track_number") or "",
                t.get("track", ""),
                _mmss(t.get("duration_s")),
                re.sub(r"[\s\-]", "", t.get("isrc") or "").upper(),
                "",
                T("paq.ped_" + pedido) if pedido else "",
            ]
            for i, v in enumerate(valores, 1):
                c = _celda(ws, fila, i, "" if v is None else str(v))
                c.number_format = "@"
                # En ámbar, las dos celdas que tiene que llenar la distribuidora
                # cuando hay algo que pedir.
                falta_upc = i == 4 and (not p.get("upc") or p.get("upc_nivel") in _SIN_CONFIRMAR)
                falta_isrc = i == 9 and (not t.get("isrc") or t.get("isrc_nivel") in _SIN_CONFIRMAR)
                if falta_upc or falta_isrc:
                    c.fill = PatternFill("solid", fgColor=AMBAR)
    ws.auto_filter.ref = f"A{encabezado}:{get_column_letter(len(cols))}{max(encabezado, fila)}"
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ============================================================
# El informe de la verificación, después de migrar
# ============================================================

# De lo más grave a lo que está bien: es el orden en que hay que leerlo.
ESTADOS_VERIFICACION = ("codigos_cambiados", "falta", "sin_youtube", "en_las_dos", "igual", "migrado")


def _estado_verificacion(estado) -> tuple[str, str]:
    """El nombre de un estado y qué hacer con él, en el idioma elegido."""
    textos = {
        "codigos_cambiados": (T("ver.e_codigos_cambiados"), T("ver.q_codigos_cambiados")),
        "falta": (T("ver.e_falta"), T("ver.q_falta")),
        "sin_youtube": (T("ver.e_sin_youtube"), T("ver.q_sin_youtube")),
        "en_las_dos": (T("ver.e_en_las_dos"), T("ver.q_en_las_dos")),
        "igual": (T("ver.e_igual"), T("ver.q_igual")),
        "migrado": (T("ver.e_migrado"), T("ver.q_migrado")),
    }
    return textos.get(estado, (str(estado), ""))


def _tabla(ws, fila, columnas, filas):
    """Una tabla con encabezado azul y todo como texto. Devuelve la última fila."""
    for i, (nombre, ancho) in enumerate(columnas, 1):
        c = _celda(ws, fila, i, nombre)
        c.font = Font(size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = ancho
    ws.freeze_panes = f"A{fila + 1}"
    encabezado = fila
    for valores in filas:
        fila += 1
        for i, v in enumerate(valores, 1):
            _celda(ws, fila, i, "" if v is None else str(v)).number_format = "@"
    ws.auto_filter.ref = f"A{encabezado}:{get_column_letter(len(columnas))}{max(encabezado, fila)}"
    return fila


def informe_verificacion_bytes(comparacion, artista, fecha=""):
    """La comparación después de migrar, en una planilla para mandar.

    Por qué existe. La comparación vivía sólo en la pantalla, y lo que dice
    hay que hacérselo llegar a otros: a la distribuidora nueva, qué releases
    entregó con otro código; a la anterior, cuáles tiene que dar de baja. Son
    tres hojas: todo el catálogo con su estado y qué hacer, los códigos que
    cambiaron (uno por fila, con el de antes y el de hoy), y lo que sigue en
    las dos.

    Los códigos de hoy salen del relevamiento nuevo, que los toma de Deezer:
    el informe lo dice, porque una entrega reciente puede tardar en verse.
    """
    from io import BytesIO

    from .validar import gtin13

    releases = sorted(
        comparacion.get("releases") or [],
        key=lambda r: ESTADOS_VERIFICACION.index(r["estado"]) if r["estado"] in ESTADOS_VERIFICACION else 99,
    )
    wb = Workbook()
    ws = _hoja(wb)
    ws.title = T("ver.hoja_resumen")
    _celda(ws, 1, 1, T("ver.titulo", artista=artista)).font = Font(size=14, bold=True, color=NAVY)
    notas = [T("ver.contra", fecha=fecha) if fecha else "", *T("ver.notas").split("\n")]
    cuenta = comparacion.get("resumen") or {}
    notas.append(
        " · ".join(
            f"{_estado_verificacion(e)[0]}: {cuenta[e]}" for e in ESTADOS_VERIFICACION if cuenta.get(e)
        )
    )
    fila = 1
    for linea in notas:
        if linea:
            fila += 1
            _celda(ws, fila, 1, linea).font = Font(size=9, color="666666")
    cols = [
        (T("ver.c_estado"), 20),
        (T("ver.c_release"), 38),
        (T("ver.c_anio"), 8),
        (T("ver.c_distribuidora_antes"), 22),
        (T("ver.c_distribuidoras_hoy"), 26),
        (T("ver.c_upc_antes"), 16),
        (T("ver.c_upc_hoy"), 16),
        (T("ver.c_que_hacer"), 60),
    ]
    _tabla(
        ws,
        fila + 2,
        cols,
        [
            [
                _estado_verificacion(r["estado"])[0],
                r.get("titulo", ""),
                r.get("anio") or "",
                r.get("distribuidora_antes", ""),
                ", ".join(r.get("distribuidoras_ahora") or []),
                r.get("upc_antes", ""),
                r.get("upc_ahora", ""),
                _estado_verificacion(r["estado"])[1],
            ]
            for r in releases
        ],
    )

    # Un código por fila: es la hoja para la distribuidora nueva.
    cambios = []
    for r in releases:
        base = [r.get("titulo", ""), ", ".join(r.get("distribuidoras_ahora") or [])]
        antes, hoy = r.get("upc_antes") or "", r.get("upc_ahora") or ""
        if antes and hoy and r["estado"] == "codigos_cambiados" and gtin13(antes) != gtin13(hoy):
            cambios.append([*base, "", "UPC", antes, hoy])
        # Sólo lo que ya está en otra distribuidora: de un release que no se
        # migró no hay nada que reclamarle a la nueva.
        if r["estado"] not in ("codigos_cambiados", "migrado", "en_las_dos"):
            continue
        for x in r.get("isrc_cambiados") or []:
            cambios.append([*base, x.get("tema", ""), "ISRC", x.get("antes", ""), x.get("ahora", "")])
        for x in r.get("isrc_que_no_estan") or []:
            cambios.append([*base, x.get("tema", ""), "ISRC", x.get("antes", ""), T("ver.no_figura")])
    ws2 = wb.create_sheet(T("ver.hoja_codigos"))
    _celda(ws2, 1, 1, T("ver.codigos_bajada")).font = Font(size=9, color="666666")
    _tabla(
        ws2,
        3,
        [
            (T("ver.c_release"), 38),
            (T("ver.c_distribuidoras_hoy"), 26),
            (T("ver.c_tema"), 38),
            (T("ver.c_codigo"), 10),
            (T("ver.c_antes"), 18),
            (T("ver.c_hoy"), 18),
        ],
        cambios,
    )

    # Lo que sigue en las dos: es la hoja para la distribuidora anterior.
    ws3 = wb.create_sheet(T("ver.hoja_bajas"))
    _celda(ws3, 1, 1, T("ver.bajas_bajada")).font = Font(size=9, color="666666")
    _tabla(
        ws3,
        3,
        [
            (T("ver.c_distribuidora_antes"), 22),
            (T("ver.c_release"), 38),
            (T("ver.c_anio"), 8),
            (T("ver.c_upc_antes"), 16),
            (T("ver.c_distribuidoras_hoy"), 26),
        ],
        [
            [
                r.get("distribuidora_antes", ""),
                r.get("titulo", ""),
                r.get("anio") or "",
                r.get("upc_antes", ""),
                ", ".join(
                    d for d in r.get("distribuidoras_ahora") or [] if d != r.get("distribuidora_antes")
                ),
            ]
            for r in releases
            if r["estado"] == "en_las_dos"
        ],
    )
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def planilla_producto_bytes(p, artista, incluir_audio=True):
    """Excel de un solo producto, para que viaje dentro de su carpeta."""
    from io import BytesIO

    wb = Workbook()
    ws = _hoja(wb)
    ws.title = T("paq.hoja_producto")
    fila = _encabezado(
        ws,
        f"{artista}: {p['title']}",
        T(
            "paq.producto_sub",
            tipo=p["kind"].upper(),
            anio=p.get("release_year") or T("paq.sin_fecha"),
            upc=p.get("upc") or T("paq.sin_upc_par"),
            tracks=p["track_count"],
        ),
    )
    # Adentro de la carpeta del producto, el nombre va sin la carpeta.
    _filas_producto(ws, fila, p, lambda t: archivo_audio(p, t, artista, incluir_audio, con_carpeta=False))
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ============================================================
# Reporte y leeme
# ============================================================


def _bloque_listado(diag) -> list[str]:
    """Cómo se listó el catálogo y qué le falta, para el reporte.

    Va en el reporte y no sólo en la pantalla porque el paquete viaja: quien lo
    recibe no vio el aviso, y tiene que saber que el listado salió del buscador
    de YouTube, que no garantiza traer todo, y qué grabaciones tiene Deezer que
    no aparecieron.
    """
    if not diag or not diag.get("via"):
        return []
    L = [T("paq.rep_listado"), "-" * 68]
    clave = "paq.rep_por_buscador" if diag["via"] == "busqueda" else "paq.rep_por_subidas"
    L.extend(T(clave, n=diag.get("temas", 0), unidades=diag.get("unidades", 0)).split("\n"))
    if diag.get("cortado_por_cuota"):
        L.extend(T("paq.rep_cortado").split("\n"))
    comp = diag.get("completitud") or {}
    if not comp.get("revisada"):
        L.extend(T("paq.rep_sin_comparar").split("\n"))
    elif not comp.get("temas"):
        L.append(T("paq.rep_completo", artista=comp.get("artista_deezer", ""), n=comp.get("releases", 0)))
    else:
        L.append("")
        L.append(T("paq.rep_faltan", n=comp["temas"], artista=comp.get("artista_deezer", "")))
        L.extend(T("paq.rep_faltan_nota").split("\n"))
        for f in comp.get("faltan") or []:
            if f.get("sumado"):
                donde = T("paq.rep_sumado_al_disco" if f.get("relevado") else "paq.rep_sumado_aparte")
            else:
                donde = T("paq.rep_falta_relevado" if f.get("relevado") else "paq.rep_falta_no_relevado")
            datos = ", ".join(
                x for x in (f.get("tipo"), f.get("fecha"), f"UPC {f['upc']}" if f.get("upc") else "") if x
            )
            L.append(f"  {f.get('titulo', '')} ({datos}) [{donde}]")
            for x in f.get("temas") or []:
                isrc = f"  {x['isrc']}" if x.get("isrc") else ""
                L.append(f"      - {x.get('titulo', '')}{isrc}")
        if comp.get("sin_respuesta") or comp.get("recortada"):
            L.append("  " + T("paq.rep_faltan_parcial"))
    L.append("")
    return L


def reporte_texto(productos: list[Producto], artista, entorno=None, con_tidal=False, diag=None):
    """Reporte honesto de qué se pudo migrar y qué no. Es la pieza que evita
    sorpresas: dice producto por producto qué falta y por qué.

    `diag` es el diagnóstico del relevamiento. Con él, el reporte dice además
    cómo se listó el catálogo y qué tiene Deezer que no apareció en YouTube.
    """
    # Acá y no arriba, como en `build_zip`: `validar` no es de lo que depende el
    # resto de este módulo.
    from .validar import lista_corta

    L = []
    tracks = [t for p in productos for t in p["tracks"]]
    aptos = [t for t in tracks if (t.get("audio_format") or "") in FORMATOS_LOSSLESS]
    ref = [t for t in tracks if t.get("audio_path") and t not in aptos]
    sin_audio = [t for t in tracks if not t.get("audio_path")]

    # Los rótulos se alinean con ljust: escritos con espacios a mano quedaban
    # torcidos en cuanto el idioma cambiaba el largo de la palabra.
    a1, a2 = 24, 36
    L.append(T("paq.rep_titulo", artista=artista))
    L.append(T("paq.rep_generado", fecha=date.today().isoformat()))
    L.append("=" * 68)
    L.append("")
    L.append(T("paq.rep_productos").ljust(a1) + f": {len(productos)}")
    L.append(T("paq.rep_tracks").ljust(a1) + f": {len(tracks)}")
    L.append(("  " + T("paq.rep_con_isrc")).ljust(a1) + f": {sum(1 for t in tracks if t.get('isrc'))}")
    L.append(T("paq.rep_con_upc").ljust(a1) + f": {sum(1 for p in productos if p.get('upc'))}")
    L.append(
        T("paq.rep_portadas").ljust(a1)
        + f": {sum(1 for p in productos if p.get('cover_bytes'))}/{len(productos)}"
    )
    L.append("")
    L.append(T("paq.rep_audio"))
    L.append(("  " + T("paq.rep_aptos")).ljust(a2) + f": {len(aptos)}")
    L.append(("  " + T("paq.rep_referencia")).ljust(a2) + f": {len(ref)}")
    L.append(("  " + T("paq.rep_sin_audio")).ljust(a2) + f": {len(sin_audio)}")
    L.append("")

    if not con_tidal:
        L.extend(T("paq.rep_sin_tidal").split("\n"))
        L.append("")
    elif ref:
        L.extend(T("paq.rep_algunos_aac").split("\n"))
        L.append("")

    L.extend(_bloque_listado(diag))

    L.append(T("paq.rep_pendientes"))
    L.append("-" * 68)
    hay_pendientes = False
    for p in productos:
        faltas = []
        if not p.get("upc"):
            faltas.append(T("paq.falta_upc"))
        if not p.get("cover_bytes"):
            faltas.append(T("paq.falta_portada", motivo=p.get("cover_status") or T("paq.no_buscada")))
        sin = [t for t in p["tracks"] if not t.get("audio_path")]
        if sin:
            faltas.append(T("paq.falta_audio", n=len(sin), total=p["track_count"]))
            # El motivo concreto por track: sirve para saber si hay que buscar
            # otra fuente o si el video simplemente ya no está.
            for t in sin:
                error = t.get("audio_error")
                if error:
                    faltas.append(f"     {t.get('track', '')[:40]}: {error}")
        lossy = [
            t
            for t in p["tracks"]
            if t.get("audio_path") and (t.get("audio_format") or "") not in FORMATOS_LOSSLESS
        ]
        if lossy:
            faltas.append(T("paq.falta_lossy", n=len(lossy)))
        sin_isrc = [t for t in p["tracks"] if not t.get("isrc")]
        if sin_isrc:
            faltas.append(T("paq.falta_isrc", n=len(sin_isrc)))
        if p.get("order_unconfirmed"):
            faltas.append(T("paq.falta_orden"))
        faltan = p.get("faltan_temas") or []
        if faltan:
            faltas.append(T("paq.falta_temas", n=len(faltan), temas=lista_corta(faltan)))
        de_deezer = [t.get("track", "") for t in p["tracks"] if t.get("origen") == "deezer"]
        if p.get("origen") == "deezer":
            faltas.append(T("paq.solo_en_deezer"))
        elif de_deezer:
            faltas.append(T("paq.temas_de_deezer", n=len(de_deezer), temas=lista_corta(de_deezer)))
        if faltas:
            hay_pendientes = True
            L.append(f"  {p['folder']}")
            for f in faltas:
                L.append(f"      - {f}")
    if not hay_pendientes:
        L.append("  " + T("paq.rep_sin_pendientes"))

    if entorno:
        si, no = T("paq.si"), T("paq.no")
        L.append("")
        L.append(T("paq.rep_entorno"))
        L.append(
            f"  ffmpeg: {si if entorno.get('ffmpeg') else no}, "
            f"tiddl: {si if entorno.get('tiddl') else no}, "
            f"yt-dlp: {si if entorno.get('yt_dlp') else no}"
        )
    return "\n".join(L) + "\n"


def nombres_archivos():
    """Los nombres de los archivos de la raíz del ZIP, en el idioma elegido.

    Siguen al idioma, igual que el resto: quien baja el paquete en inglés espera
    abrirlo en inglés. El guion bajo del principio no es decorativo, los deja
    arriba de las carpetas al ordenar por nombre, y eso vale en los dos.

    Son una función y no constantes por lo mismo que `columnas()`: el idioma se
    elige en caliente.
    """
    return {
        "leeme": T("paq.f_leeme"),
        "reporte": T("paq.f_reporte"),
        "validacion": T("paq.f_validacion"),
        "catalogo": T("paq.f_catalogo"),
        "ingesta": T("paq.f_ingesta"),
        "ingesta_xlsx": T("paq.f_ingesta_xlsx"),
        "pedido": T("paq.f_pedido"),
        "instantanea": T("paq.f_instantanea"),
    }


def nombre_plantilla(formato):
    """El nombre con que la plantilla de la distribuidora nueva, ya llena,
    queda en la raíz del ZIP. La extensión es la del archivo que subió el
    usuario: se le devuelve el mismo formato."""
    return f"{T('paq.f_plantilla')}.{'xlsx' if formato == 'xlsx' else 'csv'}"


def leeme_plantilla(formato, original, sin_dato):
    """La sección del LEEME sobre la plantilla llena: qué es ese archivo y,
    sobre todo, qué columnas quedaron sin dato, que son las que hay que
    completar antes de cargarlo. `original` es el nombre del archivo que subió
    el usuario y `sin_dato`, los encabezados de las columnas sin mapear."""
    texto = T(
        "paq.leeme_plantilla",
        archivo=nombre_plantilla(formato),
        original=original or "-",
        ingesta_xlsx=nombres_archivos()["ingesta_xlsx"],
    )
    if sin_dato:
        texto += "\n" + T("paq.leeme_plantilla_sin_dato") + "\n\n"
        # En un renglón cada uno: un encabezado de Excel puede traer un salto
        # de línea adentro de la celda.
        texto += "".join(f"  - {' '.join(h.split())}\n" for h in sin_dato)
    return texto


def leeme(plantilla=None):
    """El _LEEME.txt del ZIP. El texto vive en `i18n.py`, en los dos idiomas.

    `plantilla` es lo que arma `plantilla.para_el_paquete` cuando el usuario
    eligió la planilla de su distribuidora nueva: trae su propia sección.
    """
    texto = T("paq.leeme", **{k: v for k, v in nombres_archivos().items()})
    return texto + "\n" + plantilla["leeme"] if plantilla else texto


# ============================================================
# ZIP
# ============================================================

# El largo máximo de una ruta adentro del ZIP. Windows no abre rutas de más de
# 260 caracteres, y «Extraer todo» del Explorador descomprime en
# `C:\Users\<usuario>\Downloads\<nombre del zip>\`, que ya se come unos
# sesenta. El peor caso medido antes de este tope pasaba los 290 adentro del
# ZIP, y fallaba recién al descomprimir, en la máquina de quien recibe la
# entrega. Lo que se recorta es el título del archivo de audio: la carpeta raíz
# y la del producto tienen su propio tope, y el número de track y la marca de
# lossy no se tocan nunca.
LARGO_MAX_RUTA = 200
LARGO_ARTISTA_RAIZ = 40


def carpeta_raiz(artista):
    """La carpeta que envuelve todo el paquete."""
    fecha = date.today().isoformat()
    return f"{_slug_archivo(artista, LARGO_ARTISTA_RAIZ)} - {T('paq.carpeta_raiz')} {fecha}"


def nombre_audio(t, lugar=110):
    """El nombre del archivo de audio de un track adentro de su carpeta.

    `lugar` es cuántos caracteres le quedan al nombre entero dentro del
    presupuesto de la ruta. Los lossy van marcados en el nombre: es la última
    barrera para que no se entreguen por error.
    """
    n = t.get("track_number") or 0
    ext = t.get("audio_format") or os.path.splitext(t.get("audio_path") or "")[1]
    marca = "" if t.get("audio_format") in FORMATOS_LOSSLESS else " " + T("paq.tag_lossy")
    prefijo = f"{n:02d} - "
    largo = max(12, min(80, lugar - len(prefijo) - len(marca) - len(ext)))
    return f"{prefijo}{_slug_archivo(t.get('track'), largo)}{marca}{ext}"


def entrada_zip(*partes):
    """El nombre de una entrada del ZIP, controlado.

    Cada parte ya sale de un nombre saneado; esto es la segunda puerta. Si
    alguna trae una barra o es `..`, el paquete no se arma: preferimos un error
    acá antes que un ZIP que escriba fuera de su carpeta al descomprimirse.
    """
    for parte in partes:
        if parte in ("", ".", "..") or "/" in parte or "\\" in parte:
            raise ValueError(f"nombre de entrada inseguro en el ZIP: {parte!r}")
    return "/".join(partes)


def archivo_audio(p, t, artista, incluido=True, con_carpeta=True):
    """El nombre con que el audio de `t` queda adentro del ZIP, o "" si no va.

    Es el MISMO cálculo que usa `build_zip` para escribirlo, y por eso la hoja,
    las planillas y el ZIP no pueden decir cosas distintas. Con `con_carpeta`,
    relativo a la raíz del paquete; sin, el nombre solo.
    """
    ruta = t.get("audio_path")
    if not incluido or not ruta or not os.path.exists(ruta):
        return ""
    lugar = LARGO_MAX_RUTA - len(carpeta_raiz(artista)) - len(p["folder"]) - 2
    nombre = nombre_audio(t, lugar)
    return f"{p['folder']}/{nombre}" if con_carpeta else nombre


def archivo_portada(p, incluida=True, con_carpeta=True):
    """El nombre con que la portada queda adentro del ZIP, o "" si no va."""
    if not incluida or not p.get("cover_bytes"):
        return ""
    nombre = T("paq.f_portada")
    return f"{p['folder']}/{nombre}" if con_carpeta else nombre


def build_zip(
    productos: list[Producto],
    artista,
    out_path,
    entorno=None,
    con_tidal=False,
    incluir_planilla=True,
    incluir_audio=True,
    incluir_portadas=True,
    log=print,
    avance=None,
    diag=None,
    plantilla=None,
    mapeo_guardado=None,
):
    """Arma el ZIP del entregable en `out_path`. Devuelve (ruta, bytes).

    `diag` es el diagnóstico del relevamiento, para el reporte (ver
    `_bloque_listado`). Sin él, el reporte sale como siempre.

    `plantilla` es la planilla de la distribuidora nueva, ya llena (lo que
    devuelve `plantilla.para_el_paquete`: nombre, contenido y su sección del
    LEEME): va en la raíz, al lado de la hoja de ingesta, que se genera igual.
    Este módulo no la arma, sólo la guarda: `plantilla.py` depende de éste, y
    no al revés. `mapeo_guardado` es el mapeo de sus columnas, que viaja en el
    relevamiento guardado para no rehacerlo al reabrirlo.

    `avance(hechos, total)` se llama después de cada producto, para la barra.

    Se escribe directo a disco porque un catálogo en FLAC son varios GB.
    """
    F = nombres_archivos()
    raiz = carpeta_raiz(artista)
    # ZIP_STORED para el audio: FLAC y Opus ya están comprimidos, deflate
    # gastaría CPU sin ganar espacio. Sí comprimimos planillas y texto.
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        # Los .txt van con BOM (utf-8-sig): los abre gente en Windows y sin BOM
        # algunos editores viejos muestran los acentos rotos.
        # La plantilla va con las planillas: sin ellas no hay a qué acompañar.
        con_plantilla = plantilla if incluir_planilla else None
        z.writestr(entrada_zip(raiz, F["leeme"]), leeme(con_plantilla).encode("utf-8-sig"))
        z.writestr(
            entrada_zip(raiz, F["reporte"]),
            reporte_texto(productos, artista, entorno, con_tidal, diag).encode("utf-8-sig"),
        )

        # El relevamiento tal como quedó, para reabrirlo en la app o
        # compararlo después de migrar (ver `instantanea`). Va siempre: pesa
        # poco y es lo único del paquete que la app puede volver a leer.
        from . import instantanea

        # El mapeo elegido viaja con el relevamiento. La plantilla misma no:
        # es un archivo de la distribuidora, y se vuelve a subir.
        z.writestr(
            entrada_zip(raiz, F["instantanea"]),
            instantanea.volcar(productos, artista, diag, plantilla=mapeo_guardado),
        )

        # La validación va siempre: es lo que evita que la entrega se rechace.
        from . import validar as V

        res_val = V.validar(productos, artista)
        z.writestr(
            entrada_zip(raiz, F["validacion"]), V.reporte_validacion(res_val, artista).encode("utf-8-sig")
        )

        if incluir_planilla:
            maestra = planilla_maestra_bytes(productos, artista, incluir_audio)
            z.writestr(entrada_zip(raiz, F["catalogo"]), maestra)
            # CSV de ingesta: es el archivo que se carga en la distribuidora.
            z.writestr(
                entrada_zip(raiz, F["ingesta"]),
                hoja_ingesta_csv(productos, artista, incluir_audio, incluir_portadas).encode("utf-8-sig"),
            )
            hoja = hoja_ingesta_xlsx_bytes(productos, artista, incluir_audio, incluir_portadas)
            z.writestr(entrada_zip(raiz, F["ingesta_xlsx"]), hoja)
            # La hoja de pedido va sólo si hay algo que pedir: un archivo de
            # más en la raíz, cuando no hace falta, es uno más que abrir.
            if hay_que_pedir(productos):
                z.writestr(entrada_zip(raiz, F["pedido"]), hoja_pedido_bytes(productos, artista))
            # La plantilla de la distribuidora nueva, llena. Además de la hoja
            # de ingesta, no en su lugar: la hoja es la referencia completa, y
            # la plantilla trae sólo las columnas que esa distribuidora pide.
            if con_plantilla:
                z.writestr(entrada_zip(raiz, con_plantilla["nombre"]), con_plantilla["contenido"])
                log(T("paq.log_plantilla", archivo=con_plantilla["nombre"]))

        for n, p in enumerate(productos, 1):
            if avance:
                avance(n, len(productos))
            carpeta = p["folder"]
            if incluir_planilla:
                datos = planilla_producto_bytes(p, artista, incluir_audio)
                z.writestr(entrada_zip(raiz, carpeta, T("paq.f_datos")), datos)
            portada = archivo_portada(p, incluir_portadas, con_carpeta=False)
            if portada:
                z.writestr(entrada_zip(raiz, carpeta, portada), p.get("cover_bytes") or b"")

            for t in p["tracks"]:
                nombre = archivo_audio(p, t, artista, incluir_audio, con_carpeta=False)
                if nombre:
                    z.write(
                        t.get("audio_path") or "",
                        entrada_zip(raiz, carpeta, nombre),
                        compress_type=zipfile.ZIP_STORED,
                    )
            log(T("paq.log_carpeta", carpeta=p["folder"]))

    tam = os.path.getsize(out_path)
    log(T("paq.log_zip_listo", mb=f"{tam / 1e6:.1f}"))
    return out_path, tam
