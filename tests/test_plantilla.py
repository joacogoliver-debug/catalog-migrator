# -*- coding: utf-8 -*-
"""La planilla de carga de la distribuidora nueva, llena con el catálogo.

Cuatro cosas que no pueden pasar: que la plantilla llena tenga otras columnas
u otro orden que la que se subió, que diga algo distinto de la hoja de
ingesta, que una columna dudosa se mapee sola, y que algo que no tenemos salga
vacío en vez de marcado.
"""

import csv
import io
import zipfile

import pytest
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

from migrador import contratos as C
from migrador import importar as IM
from migrador import instantanea as INS
from migrador import migrar_core as M
from migrador import paquete as PQ
from migrador import plantilla as PL

UPC = "0885012345673"
MARCA = PQ.MARCA_COMPLETAR

# La misma plantilla, con los encabezados como los escribiría una distribuidora
# en cada idioma. Las dos últimas columnas son a propósito: una que la app no
# tiene (el número de catálogo) y una que puede ser dos cosas.
ENCABEZADOS = {
    "es": [
        "Título del lanzamiento",
        "Artista del lanzamiento",
        "Código de barras",
        "Fecha de lanzamiento",
        "Sello",
        "Género",
        "Nº de pista",
        "Título del tema",
        "ISRC",
        "Duración",
        "Explícito",
        "Número de catálogo",
        "Título",
    ],
    "en": [
        "Release Title*",
        "Album Artist",
        "UPC/EAN",
        "Release Date",
        "Label",
        "Genre",
        "Track Number",
        "Track Title (required)",
        "ISRC",
        "Duration",
        "Explicit",
        "Catalog Number",
        "Title",
    ],
}
# Lo que se tiene que proponer para cada una, en los dos idiomas.
ESPERADO = [
    "Release Title",
    "Release Artist",
    "UPC",
    "Release Date",
    "Label",
    "Genre",
    "Track Number",
    "Track Title",
    "ISRC",
    "Duration",
    "Explicit",
    "",
    "",
]
INSTRUCCIONES = ["Planilla de carga de lanzamientos", "Completar una fila por pista. No borrar esta fila."]


def _csv(*filas, sep=",", fin="\n"):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=sep, lineterminator=fin)
    for fila in filas:
        w.writerow(fila)
    return buf.getvalue().encode("utf-8-sig")


def _plantilla_csv(idioma, sep=";"):
    return _csv([INSTRUCCIONES[0]], [INSTRUCCIONES[1]], [], ENCABEZADOS[idioma], sep=sep, fin="\r\n")


def _plantilla_xlsx(idioma):
    """Un libro como los que mandan las distribuidoras: una hoja de
    instrucciones con más texto que la de datos, y en la de datos dos renglones
    arriba, el encabezado con formato y una fila de ejemplo."""
    wb = Workbook()
    ayuda = wb.active
    assert ayuda is not None
    ayuda.title = "Instrucciones"
    for n in range(30):
        ayuda.append([f"Renglón de ayuda {n}", "más texto", "y más"])
    ws = wb.create_sheet("Lanzamientos")
    ws.append([INSTRUCCIONES[0]])
    ws.append([INSTRUCCIONES[1]])
    ws.append([])
    ws.append(ENCABEZADOS[idioma])
    for celda in ws[4]:
        celda.font = Font(bold=True, color="FF0000")
    ws.column_dimensions["A"].width = 41
    ws.append(["Ejemplo: Mi disco", "Ejemplo: Yo", "000000000000"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _catalogo(hacer_producto, hacer_track):
    """Un disco de dos temas (uno sin ISRC, uno con dos artistas) y un single
    sin UPC ni fecha: lo que hay y lo que falta, mezclado."""
    a = hacer_track(track="Corazón Roto", isrc="ARAAA2000001", dur=200)
    a["track_number"], a["artists"] = 1, ["Fulano", "Mengana"]
    b = hacer_track(track="La Vuelta", dur=215)
    b["track_number"] = 2
    disco = hacer_producto(title="Disco", upc=UPC, tracks=[a, b])
    disco["datos"] = {"genre": "Cuarteto"}
    s = hacer_track(track="Suelto", isrc="ARAAA2000003", dur=180)
    s["track_number"] = 1
    single = hacer_producto(title="Suelto", upc="", tracks=[s], kind="single", label="")
    single["product_id"], single["release_date"] = "p002", ""
    return [disco, single]


def _elegida(datos, nombre="plantilla", **kw) -> C.PlantillaElegida:
    leida = PL.leer(datos, nombre, **kw)
    return {"nombre": nombre, "datos": datos, "leida": leida, "mapeo": [c["dato"] for c in leida["columnas"]]}


def _filas_csv(datos, sep=";"):
    return list(csv.reader(io.StringIO(datos.decode("utf-8-sig"), newline=""), delimiter=sep))


def _filas_xlsx(datos, hoja="Lanzamientos"):
    ws = load_workbook(io.BytesIO(datos))[hoja]
    return [["" if c is None else str(c) for c in fila] for fila in ws.iter_rows(values_only=True)]


# ============================================================
# Reconocer las columnas
# ============================================================


@pytest.mark.parametrize(
    ("encabezado", "dato"),
    [
        ("UPC", "UPC"),
        ("Código de barras", "UPC"),
        ("EAN", "UPC"),
        ("isrc", "ISRC"),
        ("Release Title*", "Release Title"),
        ("UPC (if available)", "UPC"),
        ("Título del tema", "Track Title"),
        ("Sello discográfico", "Label"),
        ("Fecha de lanzamiento", "Release Date"),
        ("Original Release Date", "Original Release Date"),
        ("Género", "Genre"),
        ("Territorios", "Territories"),
        ("Compositor(es)", "Composer"),
        ("P Line", "P Line"),
        ("Idioma de la letra", "Lyrics Language"),
        ("Nº de disco", "Disc Number"),
    ],
)
def test_un_encabezado_claro_se_reconoce_en_los_dos_idiomas(encabezado, dato):
    assert PL.que_es(encabezado) == (dato, [])


@pytest.mark.parametrize(
    ("encabezado", "candidatos"),
    [
        ("Title", ["Track Title", "Release Title"]),
        ("Título", ["Track Title", "Release Title"]),
        ("Artist", ["Release Artist", "Track Artist"]),
        ("Artista principal", ["Release Artist", "Track Artist"]),
        ("Track", ["Track Title", "Track Number"]),
        ("Language", ["Language", "Lyrics Language"]),
        ("Idioma", ["Language", "Lyrics Language"]),
        ("Featuring", ["Additional Artists"]),
        ("Tipo", ["Release Type"]),
        ("Copyright", ["C Line", "P Line"]),
        ("Autor", ["Composer", "Lyricist"]),
    ],
)
def test_un_encabezado_que_puede_ser_dos_cosas_no_se_mapea_solo(encabezado, candidatos):
    """«Title» puede ser el del tema o el del disco. Se ofrecen los dos y elige
    una persona: una columna mal mapeada sale llena y nadie la mira."""
    assert PL.que_es(encabezado) == ("", candidatos)


@pytest.mark.parametrize(
    "encabezado", ["Catalog Number", "Número de catálogo", "Notas", "Subgénero", "#", ""]
)
def test_un_encabezado_que_no_se_conoce_queda_sin_dato_y_sin_candidatos(encabezado):
    assert PL.que_es(encabezado) == ("", [])


def test_cada_dato_que_se_ofrece_es_una_columna_de_la_hoja_de_ingesta():
    """Un «dato» es una columna de la hoja: de ahí salen los valores. Si una
    tabla de nombres apuntara a algo que la hoja no tiene, la columna saldría
    marcada entera sin que nadie sepa por qué."""
    assert PL.DATOS == tuple(PQ.COLUMNAS_INGESTA)
    apuntados = set(PL._SEGUROS.values()) | {d for ds in PL._DUDAS.values() for d in ds}
    assert apuntados <= set(PL.DATOS)
    for nombre in (*PL._SEGUROS, *PL._DUDAS):
        assert nombre == IM.comparable(nombre), f"«{nombre}» no está normalizado y no va a coincidir nunca"
    for dato in (*PL.CON_VOCABULARIO, *PL.DEL_PAQUETE):
        assert dato in PL.DATOS


def test_el_mismo_dato_en_dos_columnas_no_se_le_pone_a_ninguna():
    """«UPC» y «EAN» en la misma plantilla: la app tiene un solo código, y no
    sabe cuál de las dos lo espera."""
    columnas = PL.proponer(["UPC", "EAN", "ISRC"])
    assert [c["dato"] for c in columnas] == ["", "", "ISRC"]
    assert columnas[0]["candidatos"] == columnas[1]["candidatos"] == ["UPC"]


def test_una_celda_vacia_en_el_encabezado_no_es_una_columna():
    columnas = PL.proponer(["UPC", "", "ISRC"])
    assert [(c["indice"], c["encabezado"]) for c in columnas] == [(0, "UPC"), (2, "ISRC")]


# ============================================================
# Leer la plantilla
# ============================================================


@pytest.mark.parametrize("idioma", ["es", "en"])
@pytest.mark.parametrize("formato", ["csv", "xlsx"])
def test_la_plantilla_se_lee_y_propone_lo_mismo_en_los_dos_idiomas(idioma, formato):
    datos = _plantilla_csv(idioma) if formato == "csv" else _plantilla_xlsx(idioma)
    leida = PL.leer(datos, f"plantilla.{formato}")
    assert leida["formato"] == formato
    assert leida["fila"] == 4, "el encabezado está debajo de las instrucciones"
    assert [c["encabezado"] for c in leida["columnas"]] == ENCABEZADOS[idioma]
    assert [c["dato"] for c in leida["columnas"]] == ESPERADO
    # La última es un «Title» a secas: no se mapea, pero se dice qué puede ser.
    assert leida["columnas"][-1]["candidatos"] == ["Track Title", "Release Title"]
    assert leida["columnas"][-2]["candidatos"] == []


def test_la_hoja_de_los_datos_es_la_del_encabezado_y_no_la_que_mas_texto_tiene():
    leida = PL.leer(_plantilla_xlsx("es"), "p.xlsx")
    assert leida["hoja"] == "Lanzamientos" and leida["hojas"] == ["Instrucciones", "Lanzamientos"]
    assert leida["filas_debajo"] == 1 and leida["ultima"] == 5, "la fila de ejemplo se cuenta, no se pisa"


def test_un_csv_recuerda_su_separador_y_su_fin_de_linea():
    leida = PL.leer(_plantilla_csv("es", sep=";"), "p.csv")
    assert (leida["separador"], leida["fin_de_linea"], leida["hojas"]) == (";", "\r\n", [])
    assert PL.leer(_csv(["UPC", "ISRC"], sep="\t"), "p.tsv")["separador"] == "\t"


def test_sin_ningun_encabezado_conocido_se_toma_la_fila_ancha():
    """Una plantilla con nombres propios: las instrucciones ocupan una celda,
    el encabezado es la fila ancha. No se reconoce nada, y no se inventa."""
    datos = _csv(["Cargar con cuidado"], ["Campo A", "Campo B", "Campo C"], ["ej", "ej", "ej"])
    leida = PL.leer(datos, "p.csv")
    assert leida["fila"] == 2
    assert [(c["encabezado"], c["dato"]) for c in leida["columnas"]] == [
        ("Campo A", ""),
        ("Campo B", ""),
        ("Campo C", ""),
    ]


def test_el_usuario_puede_decir_cual_es_la_fila_y_la_hoja():
    # Arriba, una fila de grupos que nombra más cosas conocidas que el
    # encabezado de verdad: la app elige mal, y se puede corregir.
    datos = _csv(["ISRC", "UPC", "Género"], ["Título del tema", "Código interno", "Notas"])
    assert PL.leer(datos, "p.csv")["fila"] == 1
    leida = PL.leer(datos, "p.csv", fila=2)
    assert leida["fila"] == 2
    assert [c["dato"] for c in leida["columnas"]] == ["Track Title", "", ""]
    en_otra = PL.leer(_plantilla_xlsx("es"), "p.xlsx", hoja="Instrucciones", fila=1)
    assert en_otra["hoja"] == "Instrucciones" and len(en_otra["columnas"]) == 3


@pytest.mark.parametrize(
    ("datos", "kw"),
    [
        (b"una sola celda\n", {}),
        (b"\n\n", {}),
        (b"", {}),
        (_csv(["UPC", "ISRC"]), {"fila": 9}),
        (_csv(["UPC", "ISRC"], [], ["x"]), {"fila": 2}),
        (b"PK\x03\x04roto", {}),
    ],
    ids=["sin-tabla", "en-blanco", "vacio", "fila-que-no-existe", "fila-vacia", "zip-roto"],
)
def test_lo_que_no_es_una_plantilla_se_rechaza_con_un_mensaje(datos, kw):
    with pytest.raises(IM.ArchivoInvalido) as e:
        PL.leer(datos, "p.csv", **kw)
    assert str(e.value) and "pla." not in str(e.value) and "imp." not in str(e.value)


def test_una_hoja_que_no_existe_se_rechaza():
    with pytest.raises(PL.PlantillaInvalida):
        PL.leer(_plantilla_xlsx("es"), "p.xlsx", hoja="Otra")


def test_un_libro_con_macros_se_rechaza_en_vez_de_perderlas():
    """openpyxl lo lee, pero al escribirlo las macros se van: se dice al subirlo
    y no después, con el archivo ya entregado."""
    con_macros = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(_plantilla_xlsx("es"))) as origen, zipfile.ZipFile(con_macros, "w") as z:
        for item in origen.infolist():
            z.writestr(item, origen.read(item.filename))
        z.writestr("xl/vbaProject.bin", b"macros")
    with pytest.raises(PL.PlantillaInvalida) as e:
        PL.leer(con_macros.getvalue(), "p.xlsm")
    assert "macros" in str(e.value)


def test_un_xlsx_que_se_infla_demasiado_no_se_abre(monkeypatch):
    monkeypatch.setattr(PL, "MAX_DESCOMPRIMIDO", 1000)
    monkeypatch.setattr(PL, "_abrir_libro", lambda *a: pytest.fail("no tenía que abrirlo entero"))
    with pytest.raises(PL.PlantillaInvalida):
        PL.leer(_plantilla_xlsx("es"), "p.xlsx")


def test_los_formatos_que_no_se_leen_se_dicen():
    with pytest.raises(IM.ArchivoInvalido):
        PL.leer(b"\xd0\xcf\x11\xe0 un xls viejo", "plantilla.xls")


# ============================================================
# Ida y vuelta: la misma plantilla, llena
# ============================================================


@pytest.mark.parametrize("idioma", ["es", "en"])
def test_ida_y_vuelta_csv_mismas_columnas_mismo_orden(idioma, hacer_producto, hacer_track):
    productos = _catalogo(hacer_producto, hacer_track)
    original = _plantilla_csv(idioma)
    lleno = PL.llenar(_elegida(original, "p.csv"), productos, "Fulano")
    antes, despues = _filas_csv(original), _filas_csv(lleno)

    assert despues[:4] == antes[:4], "las instrucciones y el encabezado no se tocan"
    assert despues[3] == ENCABEZADOS[idioma]
    cuerpo = despues[4:]
    assert len(cuerpo) == 3, "una fila por tema"
    assert all(len(fila) == len(ENCABEZADOS[idioma]) for fila in cuerpo)
    assert cuerpo[0] == [
        "Disco",
        "Fulano",
        UPC,
        "2020-01-01",
        "Sello",
        "Cuarteto",
        "1",
        "Corazón Roto",
        "ARAAA2000001",
        "3:20",
        MARCA,
        MARCA,
        MARCA,
    ]
    # El single: sin UPC, sin fecha, sin sello y sin género. Marcado, no vacío.
    assert cuerpo[2][:6] == ["Suelto", "Fulano", MARCA, MARCA, MARCA, MARCA]
    assert not [c for fila in cuerpo for c in fila if c == ""], "ninguna celda queda vacía"
    assert lleno.decode("utf-8-sig").count("\r\n") == len(despues), "el fin de línea es el de la plantilla"


@pytest.mark.parametrize("idioma", ["es", "en"])
def test_ida_y_vuelta_xlsx_mismas_columnas_mismo_orden(idioma, hacer_producto, hacer_track):
    productos = _catalogo(hacer_producto, hacer_track)
    original = _plantilla_xlsx(idioma)
    lleno = PL.llenar(_elegida(original, "p.xlsx"), productos, "Fulano")
    antes, despues = _filas_xlsx(original), _filas_xlsx(lleno)

    assert despues[:5] == antes[:5], "instrucciones, encabezado y la fila de ejemplo, como estaban"
    assert despues[3] == ENCABEZADOS[idioma]
    cuerpo = despues[5:]
    assert len(cuerpo) == 3
    assert cuerpo[1][6:10] == ["2", "La Vuelta", MARCA, "3:35"], "el tema sin ISRC va marcado"
    assert not [c for fila in cuerpo for c in fila if c == ""]

    libro = load_workbook(io.BytesIO(lleno))
    assert libro.sheetnames == ["Instrucciones", "Lanzamientos"], "las otras hojas siguen ahí"
    ws = libro["Lanzamientos"]
    assert ws["A4"].font.bold and ws["A4"].font.color.rgb == "00FF0000", (
        "el formato del encabezado se conserva"
    )
    assert ws.column_dimensions["A"].width == 41
    assert _filas_xlsx(lleno, "Instrucciones") == _filas_xlsx(original, "Instrucciones")
    # El UPC es texto: es lo que evita que pierda el cero de adelante.
    assert (ws["C6"].value, ws["C6"].data_type, ws["C6"].number_format) == (UPC, "s", "@")


@pytest.mark.parametrize("formato", ["csv", "xlsx"])
def test_la_plantilla_dice_lo_mismo_que_la_hoja_de_ingesta(formato, hacer_producto, hacer_track):
    """Los valores salen de `paquete.filas_ingesta` y de ningún otro lado: para
    cada columna con dato, la plantilla y la hoja traen lo mismo, fila a fila."""
    productos = _catalogo(hacer_producto, hacer_track)
    original = _plantilla_csv("en") if formato == "csv" else _plantilla_xlsx("en")
    elegida = _elegida(original, f"p.{formato}")
    lleno = PL.llenar(elegida, productos, "Fulano")
    cuerpo = _filas_csv(lleno)[4:] if formato == "csv" else _filas_xlsx(lleno)[5:]

    hoja = list(csv.reader(io.StringIO(PQ.hoja_ingesta_csv(productos, "Fulano"))))
    titulos, filas_hoja = hoja[0], hoja[1:]
    for n, dato in enumerate(elegida["mapeo"]):
        if not dato:
            assert {fila[n] for fila in cuerpo} == {MARCA}, "una columna sin dato va entera marcada"
            continue
        en_la_hoja = [fila[titulos.index(dato)] for fila in filas_hoja]
        assert [fila[n] for fila in cuerpo] == en_la_hoja, dato


def test_vacio_en_la_hoja_es_marca_en_la_plantilla_salvo_los_demas_artistas(hacer_producto, hacer_track):
    """«Additional Artists» vacío dice algo (no hay más artistas en la línea de
    YouTube). Cualquier otro vacío es «no lo tenemos», y va marcado."""
    productos = _catalogo(hacer_producto, hacer_track)
    productos[0]["tracks"][1]["track_number"] = 0
    lineas = PL.filas(["Additional Artists", "Track Number", "YouTube URL", ""], productos, "Fulano")
    assert [fila[0] for fila in lineas] == ["Mengana", "", ""]
    assert [fila[1] for fila in lineas] == ["1", MARCA, "1"]
    assert {fila[3] for fila in lineas} == {MARCA}
    assert all(isinstance(c, str) for fila in lineas for c in fila)


def test_un_titulo_que_parece_formula_no_llega_vivo_a_la_plantilla(hacer_producto, hacer_track):
    """Los títulos los escribe quien subió el catálogo a YouTube. En la
    plantilla valen las mismas defensas que en la hoja de ingesta."""
    hostil = '=HYPERLINK("http://x/?"&A1,"ver")'
    productos = [hacer_producto(title="Disco", tracks=[hacer_track(track=hostil)])]
    en_csv = PL.llenar(_elegida(_csv(["Track Title", "ISRC"]), "p.csv"), productos, "F")
    assert _filas_csv(en_csv, sep=",")[1][0] == "'" + hostil
    libro = Workbook()
    hoja = libro.active
    assert hoja is not None
    hoja.append(["Track Title", "ISRC"])
    buf = io.BytesIO()
    libro.save(buf)
    lleno = load_workbook(io.BytesIO(PL.llenar(_elegida(buf.getvalue(), "p.xlsx"), productos, "F")))
    celda = lleno.active["A2"]  # type: ignore[index]
    assert (celda.value, celda.data_type) == (hostil, "s"), "es texto, no una fórmula"


def test_el_formato_de_la_primera_fila_libre_es_el_modelo_de_las_demas(hacer_producto, hacer_track):
    """Las plantillas vienen con unas pocas filas preparadas, y el catálogo
    tiene más. Y donde la plantilla decidió un formato de celda, se respeta."""
    libro = Workbook()
    ws = libro.active
    assert ws is not None
    ws.append(["Release Date", "Track Title"])
    ws["A2"].number_format = "yyyy-mm-dd"
    ws["B2"].font = Font(italic=True)
    buf = io.BytesIO()
    libro.save(buf)
    productos = _catalogo(hacer_producto, hacer_track)
    lleno = load_workbook(io.BytesIO(PL.llenar(_elegida(buf.getvalue(), "p.xlsx"), productos, "F"))).active
    assert lleno is not None
    assert [lleno[f"A{n}"].number_format for n in (2, 3, 4)] == ["yyyy-mm-dd"] * 3
    assert [lleno[f"B{n}"].font.italic for n in (2, 3, 4)] == [True] * 3
    assert lleno["B3"].number_format == "@"
    assert lleno["A3"].value == "2020-01-01", "la fecha va como la tiene la app, sin convertirla"


def test_celdas_combinadas_donde_van_los_temas_se_dice_y_no_se_rompe(hacer_producto, hacer_track):
    libro = Workbook()
    ws = libro.active
    assert ws is not None
    ws.append(["Track Title", "ISRC"])
    ws.merge_cells("A2:B3")
    buf = io.BytesIO()
    libro.save(buf)
    with pytest.raises(PL.PlantillaInvalida) as e:
        PL.llenar(_elegida(buf.getvalue(), "p.xlsx"), _catalogo(hacer_producto, hacer_track), "F")
    assert "combinadas" in str(e.value)


# ============================================================
# Los valores no se traducen: se avisa
# ============================================================


def _con_lista(formula, en_otra_hoja=()):
    libro = Workbook()
    ws = libro.active
    assert ws is not None
    ws.title = "Datos"
    ws.append(["Release Type", "Track Title", "Explicit"])
    if en_otra_hoja:
        listas = libro.create_sheet("Listas")
        for valor in en_otra_hoja:
            listas.append([valor])
    regla = DataValidation(type="list", formula1=formula, allow_blank=True)
    regla.add("A2:A500")
    ws.add_data_validation(regla)
    buf = io.BytesIO()
    libro.save(buf)
    return buf.getvalue()


@pytest.mark.parametrize(
    ("formula", "en_otra_hoja"),
    [('"Single,EP,Album"', ()), ("=Listas!$A$1:$A$3", ("Single", "EP", "Album"))],
    ids=["escrita-en-la-regla", "en-otra-hoja"],
)
def test_la_lista_de_valores_de_una_columna_se_lee_y_se_avisa_lo_que_queda_afuera(
    formula, en_otra_hoja, hacer_producto, hacer_track
):
    """La plantilla admite «Single, EP, Album» y la app tiene «album». No se
    traduce: va «album», y se dice que la lista no lo admite."""
    elegida = _elegida(_con_lista(formula, en_otra_hoja), "p.xlsx")
    tipo, titulo, explicito = elegida["leida"]["columnas"]
    assert (tipo["con_lista"], tipo["valores"]) == (True, ["Single", "EP", "Album"])
    assert (titulo["con_lista"], explicito["con_lista"]) == (False, False)

    productos = _catalogo(hacer_producto, hacer_track)
    lineas = PL.filas(elegida["mapeo"], productos, "Fulano")
    assert [fila[0] for fila in lineas] == ["album", "album", "single"], "como los tiene la app"
    avisos = PL.fuera_de_lista(elegida["leida"], elegida["mapeo"], lineas)
    assert avisos == [
        {"encabezado": "Release Type", "dato": "Release Type", "valores": ["album", "single"], "filas": 3}
    ]
    # Y la lista sigue en el archivo lleno, para elegir el valor que corresponde.
    lleno = load_workbook(io.BytesIO(PL.llenar(elegida, productos, "Fulano")))["Datos"]
    assert [r.type for r in lleno.data_validations.dataValidation] == ["list"]


def test_una_lista_que_no_se_puede_leer_se_dice_que_esta(hacer_producto, hacer_track):
    """Un nombre definido no se resuelve (no se evalúa nada): se sabe que hay
    lista, no cuál es, y no se avisa de valores que no se pudieron comparar."""
    elegida = _elegida(_con_lista("=TiposDeRelease"), "p.xlsx")
    tipo = elegida["leida"]["columnas"][0]
    assert (tipo["con_lista"], tipo["valores"]) == (True, [])
    lineas = PL.filas(elegida["mapeo"], _catalogo(hacer_producto, hacer_track), "F")
    assert PL.fuera_de_lista(elegida["leida"], elegida["mapeo"], lineas) == []


def test_lo_que_coincide_con_la_lista_y_lo_marcado_no_se_avisa(hacer_producto, hacer_track):
    elegida = _elegida(_con_lista('"single,ep,album"'), "p.xlsx")
    elegida["mapeo"] = ["Release Type", "Track Title", "Explicit"]
    lineas = PL.filas(elegida["mapeo"], _catalogo(hacer_producto, hacer_track), "F")
    assert PL.fuera_de_lista(elegida["leida"], elegida["mapeo"], lineas) == []


# ============================================================
# El mapeo: lo que manda la interfaz y lo que se guarda
# ============================================================


def test_el_mapeo_de_la_interfaz_se_valida_antes_de_usarse():
    leida = PL.leer(_csv(["UPC", "Notas", "Title"]), "p.csv")
    assert PL.normalizar_mapeo(leida, {"0": "UPC", "2": "Track Title"}) == ["UPC", "", "Track Title"]
    assert PL.normalizar_mapeo(leida, {}) == ["", "", ""], "sin elegir nada, todo es «no la tengo»"
    for malo in ({"0": "Una columna inventada"}, {"0": 7}, {"1": ["UPC"]}, ["UPC"], None, "UPC"):
        with pytest.raises(PL.PlantillaInvalida):
            PL.normalizar_mapeo(leida, malo)


def test_lo_elegido_manda_sobre_lo_reconocido_al_volver_a_subir_la_plantilla():
    guardado: C.MapeoGuardado = {
        "nombre": "p.csv",
        "mapeo": [
            {"encabezado": "Título", "dato": "Track Title"},
            {"encabezado": "UPC", "dato": ""},  # el usuario dijo «no la tengo»
            {"encabezado": "Título", "dato": "Release Title"},
            {"encabezado": "Otra", "dato": "Algo que esta versión no conoce"},
        ],
    }
    columnas = PL.proponer(["Título", "UPC", "TITULO", "Otra", "ISRC"], guardado)
    assert [(c["dato"], c["origen"]) for c in columnas] == [
        ("Track Title", "guardado"),
        ("", "guardado"),
        ("Release Title", "guardado"),
        ("", "guardado"),
        ("ISRC", "encabezado"),
    ]


def test_el_mapeo_viaja_en_el_relevamiento_guardado_y_vuelve(hacer_producto, hacer_track):
    productos = _catalogo(hacer_producto, hacer_track)
    elegida = _elegida(_plantilla_csv("es"), "carga.csv")
    elegida["mapeo"][-1] = "Track Title"  # el «Título» a secas, elegido a mano
    guardado = INS.volcar(productos, "Fulano", {}, plantilla=PL.para_guardar(elegida))
    _prods, _artista, info = INS.abrir(guardado)
    vuelto = PL.mapeo_conocido(info["plantilla"])
    assert vuelto is not None and vuelto["nombre"] == "carga.csv"
    de_nuevo = PL.leer(_plantilla_csv("es"), "carga.csv", guardado=vuelto)
    assert [c["dato"] for c in de_nuevo["columnas"]] == elegida["mapeo"]
    assert {c["origen"] for c in de_nuevo["columnas"]} == {"guardado"}
    # Sin plantilla elegida, el relevamiento no trae nada de esto.
    assert INS.abrir(INS.volcar(productos, "Fulano", {}))[2]["plantilla"] is None


def test_el_mapeo_de_un_relevamiento_ajeno_no_pasa_tal_cual(hacer_producto, hacer_track):
    import json

    crudo = json.loads(INS.volcar(_catalogo(hacer_producto, hacer_track), "Fulano", {}))
    crudo["plantilla"] = {
        "nombre": "x" * 5000,
        "mapeo": [
            {"encabezado": "UPC", "dato": "UPC"},
            {"encabezado": "Raro", "dato": "../../etc/passwd"},
            {"encabezado": "", "dato": "ISRC"},
            {"encabezado": 7, "dato": "ISRC"},
            {"encabezado": "Largo" * 200, "dato": ["ISRC"]},
            "no soy un objeto",
            *[{"encabezado": f"col {n}", "dato": "ISRC"} for n in range(500)],
        ],
    }
    info = INS.abrir(json.dumps(crudo).encode("utf-8"))[2]
    vuelto = PL.mapeo_conocido(info["plantilla"])
    assert vuelto is not None
    assert len(vuelto["nombre"]) == 200 and len(vuelto["mapeo"]) <= INS.MAX_COLUMNAS_PLANTILLA
    assert vuelto["mapeo"][:3] == [
        {"encabezado": "UPC", "dato": "UPC"},
        {"encabezado": "Raro", "dato": ""},
        {"encabezado": ("Largo" * 200)[:200], "dato": ""},
    ]
    assert {e["dato"] for e in vuelto["mapeo"]} <= {"", *PL.DATOS}
    for roto in (None, "x", [], {"mapeo": "x"}, {"mapeo": [{"encabezado": ""}]}):
        crudo["plantilla"] = roto
        assert INS.abrir(json.dumps(crudo).encode("utf-8"))[2]["plantilla"] is None


# ============================================================
# En el paquete
# ============================================================


def _zip(ruta):
    with zipfile.ZipFile(ruta) as z:
        return {n.split("/", 1)[1]: z.read(n) for n in z.namelist() if "/" in n}


@pytest.mark.parametrize("idioma", ["es", "en"])
def test_el_paquete_trae_la_plantilla_llena_ademas_de_la_hoja_de_ingesta(
    idioma, hacer_producto, hacer_track, tmp_path
):
    from migrador import i18n

    i18n.poner_idioma(idioma)
    productos = _catalogo(hacer_producto, hacer_track)
    sin = _zip(M.empaquetar(productos, "Fulano", out_path=str(tmp_path / "sin.zip"), log=lambda *_: None)[0])
    elegida = _elegida(_plantilla_xlsx("es"), "Carga 2026.xlsx")
    con = _zip(
        M.empaquetar(
            productos, "Fulano", out_path=str(tmp_path / "con.zip"), log=lambda *_: None, plantilla=elegida
        )[0]
    )
    F = PQ.nombres_archivos()
    nombre = PQ.nombre_plantilla("xlsx")
    assert nombre.endswith(".xlsx") and nombre.startswith("_"), "arriba de las carpetas, como el resto"
    assert set(con) - set(sin) == {nombre}, "un archivo más, y nada de menos"
    # La hoja de ingesta de siempre, igual que sin plantilla.
    assert con[F["ingesta"]] == sin[F["ingesta"]]
    hoja = load_workbook(io.BytesIO(con[F["ingesta_xlsx"]])).sheetnames[0]
    assert _filas_xlsx(con[F["ingesta_xlsx"]], hoja) == _filas_xlsx(sin[F["ingesta_xlsx"]], hoja)
    assert len(_filas_xlsx(con[nombre])) == 5 + 3

    leeme = con[F["leeme"]].decode("utf-8-sig")
    assert nombre in leeme and "Carga 2026.xlsx" in leeme
    assert "Número de catálogo" in leeme and "- Título\n" in leeme, "dice qué columnas quedaron sin dato"
    assert "{" not in leeme, "no quedó ningún parámetro sin reemplazar"
    assert nombre not in sin[F["leeme"]].decode("utf-8-sig")
    # Y el mapeo quedó en el relevamiento del paquete.
    guardado = INS.abrir(con[F["instantanea"]])[2]["plantilla"]
    assert guardado == PL.para_guardar(elegida)
    assert INS.abrir(sin[F["instantanea"]])[2]["plantilla"] is None


def test_sin_planillas_no_va_la_plantilla_pero_el_mapeo_si_viaja(hacer_producto, hacer_track, tmp_path):
    productos = _catalogo(hacer_producto, hacer_track)
    elegida = _elegida(_plantilla_csv("en"), "carga.csv")
    armado = _zip(
        M.empaquetar(
            productos,
            "Fulano",
            out_path=str(tmp_path / "p.zip"),
            log=lambda *_: None,
            plantilla=elegida,
            incluir_planilla=False,
        )[0]
    )
    assert PQ.nombre_plantilla("csv") not in armado
    assert INS.abrir(armado[PQ.nombres_archivos()["instantanea"]])[2]["plantilla"] == PL.para_guardar(elegida)


def test_un_mapeo_reabierto_sigue_viaje_aunque_no_se_vuelva_a_subir_la_plantilla(
    hacer_producto, hacer_track, tmp_path
):
    productos = _catalogo(hacer_producto, hacer_track)
    guardado: C.MapeoGuardado = {
        "nombre": "carga.csv",
        "mapeo": [{"encabezado": "Título", "dato": "Track Title"}],
    }
    armado = _zip(
        M.empaquetar(
            productos,
            "Fulano",
            out_path=str(tmp_path / "p.zip"),
            log=lambda *_: None,
            mapeo_guardado=guardado,
        )[0]
    )
    assert not [n for n in armado if n.startswith(PQ.nombre_plantilla("csv")[:-4])], "no hay con qué llenarla"
    assert INS.abrir(armado[PQ.nombres_archivos()["instantanea"]])[2]["plantilla"] == guardado


def test_la_plantilla_nombra_los_mismos_archivos_que_el_zip(hacer_producto, hacer_track, tmp_path):
    """La columna del archivo de audio se llena al empaquetar, con el mismo
    cálculo que escribe el ZIP: la distribuidora cruza audio y planilla por
    ese nombre."""
    audio = tmp_path / "tidal_1.flac"
    audio.write_bytes(b"fLaC")
    t = hacer_track(track="Uno", isrc="ARAAA2000001")
    t["track_number"], t["audio_path"], t["audio_format"] = 1, str(audio), ".flac"
    productos = [hacer_producto(title="Disco", upc=UPC, tracks=[t])]
    elegida = _elegida(_csv(["Track Title", "Audio File", "Cover File"]), "p.csv")
    ruta = M.empaquetar(
        productos, "Fulano", out_path=str(tmp_path / "p.zip"), log=lambda *_: None, plantilla=elegida
    )[0]
    armado = _zip(ruta)
    fila = _filas_csv(armado[PQ.nombre_plantilla("csv")], sep=",")[1]
    assert fila[1] in armado, f"«{fila[1]}» no está en el ZIP"
    assert fila[2] == MARCA, "sin portada, la columna de la portada va marcada"


def test_la_muestra_no_adelanta_lo_que_se_sabe_recien_al_armar(hacer_producto, hacer_track):
    productos = _catalogo(hacer_producto, hacer_track)
    muestra = PL.muestra(productos, "Fulano")
    assert muestra["Track Title"] == "Corazón Roto" and muestra["Explicit"] == MARCA
    assert muestra["Additional Artists"] == "Mengana"
    assert not set(PL.DEL_PAQUETE) & set(muestra)
    assert PL.muestra([], "Fulano") == {}


def test_el_resumen_dice_cuantas_columnas_llevan_dato():
    elegida = _elegida(_plantilla_csv("es"), "carga.csv")
    assert PL.resumen(elegida) == {
        "nombre": "carga.csv",
        "formato": "csv",
        "columnas": 13,
        "con_dato": 11,
        "sin_dato": ["Número de catálogo", "Título"],
        "archivo": PQ.nombre_plantilla("csv"),
    }
