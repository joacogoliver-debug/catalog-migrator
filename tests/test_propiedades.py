# -*- coding: utf-8 -*-
"""Lo que tiene que ser cierto para cualquier entrada, no sólo para los casos
que a alguien se le ocurrió escribir.

Los demás tests fijan casos: un título con una barra, un UPC con el dígito
mal. Éstos fijan reglas, y dejan que Hypothesis busque la entrada que las
rompe: un título en cualquier escritura, una planilla con cualquier contenido,
un archivo guardado con cualquier forma. Se usan donde entra algo de afuera y
donde un error termina en un archivo que alguien entrega: los nombres adentro
del ZIP, los códigos, la planilla importada y el relevamiento guardado.

Cada propiedad corre un número acotado de ejemplos, para que la suite siga
tardando segundos. Para salir a buscar de verdad, antes de un release o después
de tocar algo de esto, se le pide más:

    MIGRADOR_EJEMPLOS=3000 pytest tests/test_propiedades.py

Lo que encontraron al escribirlos: un corchete suelto pegado en el campo del
link terminaba en «Invalid IPv6 URL», y un retorno de carro suelto o un byte
nulo en una planilla tumbaban el lector de CSV.

Las de «corregir y deshacer» son de otra clase: no entra nada de afuera, entra
una cadena de correcciones en cualquier orden. La regla es que deshacer todo
vuelve exactamente a lo que trajo el relevamiento, también si en el medio se
guardó y se reabrió.
"""

import json
import os
import re

import pytest

# Hypothesis es una herramienta de desarrollo. Si no está (quien compila con
# `build.py` sin las dependencias de desarrollo), estos tests se saltean, igual
# que el de contrato con tiddl: el resto de la suite no depende de ella.
pytest.importorskip("hypothesis")

from hypothesis import given, settings
from hypothesis import strategies as st

from conftest import _producto, _track

from migrador import ediciones as ED
from migrador import importar as IM
from migrador import instantanea as INS
from migrador import paquete as PQ
from migrador import plantilla as PL
from migrador import productos as P
from migrador import relevar_core as R
from migrador import texto as TX
from migrador import validar as V

_PEDIDOS = int(os.environ.get("MIGRADOR_EJEMPLOS") or 0)
RAPIDO = settings(max_examples=_PEDIDOS or 120, deadline=None)
LENTO = settings(max_examples=_PEDIDOS or 40, deadline=None)

textos = st.text(max_size=120)
digitos = st.text(alphabet="0123456789", min_size=11, max_size=11)
letras = st.sampled_from("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
alfanum = st.sampled_from("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")


@st.composite
def isrcs(draw):
    """Un ISRC bien formado: país, registrante, año y designación."""
    pais = "".join(draw(st.lists(letras, min_size=2, max_size=2)))
    registrante = "".join(draw(st.lists(alfanum, min_size=3, max_size=3)))
    resto = draw(st.text(alphabet="0123456789", min_size=7, max_size=7))
    return pais + registrante + resto


@st.composite
def upcs(draw):
    """Un UPC-A válido que no es todo ceros."""
    base = draw(digitos.filter(lambda d: d.strip("0")))
    return base + str(V._gtin_check_digit(base))


# ============================================================
# Texto y nombres de archivo
# ============================================================


@RAPIDO
@given(textos, st.integers(min_value=1, max_value=120))
def test_un_nombre_seguro_sirve_en_cualquier_sistema(s, largo):
    """Pase lo que pase: ASCII, sin los caracteres que Windows prohíbe, sin
    punto ni espacio al final, nunca vacío, y dentro del largo pedido."""
    nombre = TX.nombre_seguro(s, largo, "x")
    assert nombre and len(nombre) <= max(largo, 1)
    assert nombre.isascii()
    assert not re.search(r'[<>:"/\\|?*\x00-\x1f]', nombre)
    assert nombre == nombre.strip(" .")
    assert nombre not in (".", "..")


@RAPIDO
@given(textos)
def test_comparar_dos_veces_da_lo_mismo(s):
    """`comparable` es la forma en que se decide si dos títulos son el mismo:
    aplicada de nuevo no puede cambiar, o dos pasadas darían grupos distintos."""
    assert TX.comparable(TX.comparable(s)) == TX.comparable(s)
    assert TX.plegado(TX.plegado(s)) == TX.plegado(s)


@RAPIDO
@given(textos, textos)
def test_ser_la_misma_version_no_depende_del_orden(a, b):
    assert TX.misma_version(a, b) == TX.misma_version(b, a)
    assert TX.misma_version(a, a)


@RAPIDO
@given(textos, st.text(max_size=30), st.one_of(st.integers(min_value=0, max_value=3000), st.just("")))
def test_la_carpeta_de_un_producto_nunca_sale_de_la_raiz(titulo, upc, anio):
    """El título viene de YouTube y el UPC de Deezer o de una planilla: con lo
    que traigan, la carpeta es un nombre y no una ruta."""
    carpeta = P.folder_name({"title": titulo, "upc": upc, "release_year": anio})
    assert "/" not in carpeta and "\\" not in carpeta and carpeta not in (".", "..")
    assert PQ.entrada_zip("raiz", carpeta, "datos.xlsx").count("/") == 2


@RAPIDO
@given(st.lists(st.tuples(textos, st.text(alphabet="0123456789", max_size=13)), min_size=1, max_size=12))
def test_dos_productos_nunca_comparten_carpeta(pares):
    productos = [{"title": t, "upc": u, "release_year": 2020} for t, u in pares]
    P.asignar_carpetas(productos)
    carpetas = [str(p["folder"]).casefold() for p in productos]
    assert len(set(carpetas)) == len(carpetas)


@RAPIDO
@given(textos, st.integers(min_value=0, max_value=99), st.integers(min_value=0, max_value=200))
def test_el_nombre_de_un_audio_respeta_el_largo_que_le_queda(titulo, numero, lugar):
    nombre = PQ.nombre_audio({"track": titulo, "track_number": numero, "audio_format": ".flac"}, lugar)
    assert nombre.endswith(".flac") and nombre.startswith(f"{numero:02d} - ")
    assert "/" not in nombre and "\\" not in nombre
    # El título se recorta hasta doce caracteres y no menos: por debajo de eso
    # el archivo deja de reconocerse.
    assert len(nombre) <= max(lugar, len(f"{numero:02d} - ") + 12 + len(".flac"))


# ============================================================
# Códigos
# ============================================================


@RAPIDO
@given(upcs())
def test_un_upc_bien_armado_valida_y_uno_con_otro_digito_no(upc):
    assert V.upc_valido(upc) == (True, "")
    for otro in "0123456789":
        if otro != upc[-1]:
            assert not V.upc_valido(upc[:-1] + otro)[0]


@RAPIDO
@given(upcs())
def test_doce_digitos_y_trece_con_un_cero_son_el_mismo_codigo(upc):
    assert V.upc_valido("0" + upc)[0], "el EAN-13 con cero adelante es el mismo código"
    assert V.gtin13(upc) == V.gtin13("0" + upc)
    assert V.gtin13(V.gtin13(upc)) == V.gtin13(upc)


@RAPIDO
@given(upcs())
def test_el_upc_que_excel_guardo_como_numero_se_recupera(upc):
    """Excel guarda el UPC como número: llega sin los ceros de adelante, con
    «.0» o en notación científica. Leído, tiene que ser el mismo código."""
    for como_lo_guarda in (str(int(upc)), f"{int(upc)}.0", f"{float(int(upc)):.11E}"):
        leido = IM._como_upc(como_lo_guarda)
        if len(str(int(upc))) >= 9:
            assert V.gtin13(leido) == V.gtin13(upc), como_lo_guarda


@RAPIDO
@given(isrcs(), st.sampled_from(["", "-", " "]), st.booleans())
def test_un_isrc_vale_con_guiones_con_espacios_y_en_minusculas(isrc, separador, minusculas):
    escrito = separador.join((isrc[:2], isrc[2:5], isrc[5:7], isrc[7:]))
    escrito = escrito.lower() if minusculas else escrito
    assert V.isrc_valido(escrito)
    assert ED.normalizar_isrc(escrito) == isrc


@RAPIDO
@given(st.text(max_size=20))
def test_lo_que_no_es_un_isrc_no_entra_al_catalogo(valor):
    """Cualquier texto que se quiera cargar como ISRC o se rechaza o queda
    normalizado y válido: no hay una tercera salida."""
    t = {"track": "Uno", "isrc": "", "duration_s": 200}
    p = {"product_id": "p001", "title": "Disco", "upc": "", "tracks": [t]}
    try:
        ED.poner_isrc([p], "p001", 0, valor)  # type: ignore[list-item]
    except ED.EdicionInvalida:
        assert t["isrc"] == ""
    else:
        assert t["isrc"] == "" or V.RE_ISRC.fullmatch(str(t["isrc"]))


@RAPIDO
@given(st.text(max_size=400))
def test_un_dato_cargado_a_mano_cabe_en_una_celda(valor):
    limpio = ED.limpiar_dato(valor)
    assert len(limpio) <= ED.LARGO_MAX_DATO
    assert not re.search(r"[\x00-\x1f\x7f]", limpio)
    assert limpio == limpio.strip()
    assert ED.limpiar_dato(limpio) == limpio


# ============================================================
# Lo que viene de YouTube
# ============================================================


@RAPIDO
@given(st.text(max_size=600))
def test_cualquier_descripcion_se_puede_leer(descripcion):
    """La descripción la escribe otro. Con lo que traiga, se lee sin caerse y
    lo que sale tiene la forma del contrato."""
    res = R.parse_description(descripcion)
    assert set(res) == {
        "distributor",
        "album",
        "release_year",
        "release_date",
        "label",
        "p_line",
        "artists",
        "credits",
    }
    assert res["release_year"] is None or R._anio_plausible(res["release_year"])
    assert res["release_date"] is None or re.fullmatch(r"\d{4}-\d{2}-\d{2}", res["release_date"])


@RAPIDO
@given(st.text(max_size=200))
def test_cualquier_cosa_pegada_en_el_campo_del_link_da_un_pedido_o_un_error(pegado):
    try:
        params, _muestra = R.pedido_de_canal(pegado)
    except R.RelevarError as e:
        assert e.codigo == "url"
    else:
        assert params is None or set(params) & {"id", "forHandle", "forUsername"}


# ============================================================
# La planilla importada
# ============================================================

celdas = st.one_of(
    st.text(max_size=30),
    isrcs(),
    upcs(),
    st.sampled_from(["ISRC", "UPC", "Track", "Album", "Título", "Duración", "3:20", "", "=1+1"]),
)


@LENTO
@given(st.binary(max_size=3000))
def test_cualquier_archivo_o_se_lee_o_se_rechaza_con_un_mensaje(datos):
    """Bytes cualesquiera: una planilla válida, o `ArchivoInvalido`. Ninguna
    otra excepción, que sería un 500 en la pantalla de quien importa."""
    try:
        filas, columnas = IM.leer(datos, "x.csv")
    except IM.ArchivoInvalido:
        return
    assert filas and ("isrc" in columnas or "upc" in columnas)


@LENTO
@given(
    st.lists(st.lists(celdas, min_size=1, max_size=7), min_size=1, max_size=25),
    st.sampled_from([",", ";", "\t"]),
)
def test_de_cualquier_planilla_salen_solo_codigos_validos(filas, separador):
    texto = "\n".join(separador.join(c.replace(separador, " ").replace("\n", " ") for c in f) for f in filas)
    try:
        leidas, _ = IM.leer(texto.encode("utf-8"), "x.csv")
    except IM.ArchivoInvalido:
        return
    for f in leidas:
        assert f["isrc"] or f["upc"], "una fila sin ningún código no tiene nada que aportar"
        assert not f["isrc"] or V.RE_ISRC.fullmatch(f["isrc"])
        assert not f["upc"] or V.upc_valido(f["upc"])[0]
        assert f["duracion_s"] >= 0 and f["numero"] >= 0


@LENTO
@given(st.binary(max_size=3000))
def test_cualquier_archivo_o_es_una_plantilla_o_se_rechaza_con_un_mensaje(datos):
    """Lo mismo para la planilla de la distribuidora nueva: bytes cualesquiera
    dan una plantilla con su fila de encabezados, o `ArchivoInvalido`."""
    try:
        leida = PL.leer(datos, "x.csv")
    except IM.ArchivoInvalido:
        return
    assert leida["columnas"] and 1 <= leida["fila"] <= leida["ultima"]
    assert all(c["encabezado"].strip() and c["dato"] in ("", *PL.DATOS) for c in leida["columnas"])


@LENTO
@given(
    st.lists(st.lists(celdas, min_size=1, max_size=7), min_size=1, max_size=12),
    st.sampled_from([",", ";", "\t"]),
    st.lists(st.sampled_from(["", *PL.DATOS]), min_size=7, max_size=7),
    textos,
)
def test_una_plantilla_llena_conserva_lo_que_traia_y_no_deja_celdas_vacias(filas, separador, datos, titulo):
    """Para cualquier plantilla y cualquier mapeo: lo que el archivo traía
    vuelve a salir igual, debajo va una fila por tema con una celda por
    columna, y ninguna queda vacía salvo «Additional Artists»."""
    texto = "\n".join(separador.join(c.replace(separador, " ").replace("\n", " ") for c in f) for f in filas)
    original = texto.encode("utf-8")
    try:
        leida = PL.leer(original, "x.csv")
    except IM.ArchivoInvalido:
        return
    mapeo = datos[: len(leida["columnas"])]
    tema = _track(track=titulo, isrc="ARAAA2000001")
    productos = [_producto(title=titulo or "Disco", tracks=[tema, _track(track="Otro")])]
    lleno = PL.llenar(
        {"nombre": "x.csv", "datos": original, "leida": leida, "mapeo": mapeo}, productos, "Fulano"
    )

    antes, despues = IM._celdas_csv(original), IM._celdas_csv(lleno)
    arriba = leida["ultima"]
    assert [f if any(f) else [] for f in despues[:arriba]] == [f if any(f) else [] for f in antes[:arriba]]
    cuerpo = despues[arriba:]
    assert len(cuerpo) == 2, "una fila por tema"
    indices = [c["indice"] for c in leida["columnas"]]
    for fila in cuerpo:
        assert len(fila) == leida["ancho"]
        for indice, dato in zip(indices, mapeo, strict=True):
            assert fila[indice] or dato == "Additional Artists", f"«{dato}» salió vacío"
            assert dato or fila[indice] == PQ.MARCA_COMPLETAR
        assert not [c for n, c in enumerate(fila) if n not in indices and c], (
            "no se escribe fuera de las columnas"
        )


@st.composite
def catalogos(draw):
    """Un catálogo chico con títulos que se repiten, que es donde la
    conciliación puede confundirse."""
    titulos = draw(
        st.lists(
            st.sampled_from(["Uno", "Dos", "Tres", "Uno (En Vivo)", "Dos - Remix"]), min_size=1, max_size=6
        )
    )
    tracks = []
    for n, titulo in enumerate(titulos):
        tracks.append(
            {
                "track": titulo,
                "isrc": draw(st.one_of(st.just(""), isrcs())),
                "duration_s": draw(st.integers(min_value=0, max_value=400)),
                "track_number": n + 1,
            }
        )
    return [
        {
            "product_id": "p001",
            "title": draw(st.sampled_from(["Disco", "Uno"])),
            "upc": draw(st.one_of(st.just(""), upcs())),
            "tracks": tracks,
            "order_unconfirmed": False,
        }
    ]


filas_importadas = st.lists(
    st.fixed_dictionaries(
        {
            "isrc": st.one_of(st.just(""), isrcs()),
            "upc": st.one_of(st.just(""), upcs()),
            "track": st.sampled_from(["Uno", "Dos", "Tres", "Uno (En Vivo)", "Dos - Remix", "Otro", ""]),
            "album": st.sampled_from(["", "Disco", "Uno", "Otro Disco"]),
            "duracion_s": st.integers(min_value=0, max_value=400),
            "numero": st.integers(min_value=0, max_value=9),
        }
    ),
    max_size=12,
)


@LENTO
@given(catalogos(), filas_importadas)
def test_conciliar_nunca_cambia_nada_ni_aplica_solo_lo_dudoso(productos, filas):
    """Las dos promesas de la importación, para cualquier catálogo y cualquier
    planilla: proponer no toca el catálogo, y lo que no es seguro (un
    conflicto, un ambiguo) nunca queda elegido por defecto."""
    filas = [{**f, "fila": n} for n, f in enumerate(filas, 2) if f["isrc"] or f["upc"]]
    antes = json.dumps(productos, sort_keys=True)
    propuesta = IM.conciliar(productos, filas)  # type: ignore[arg-type]
    assert json.dumps(productos, sort_keys=True) == antes
    por_id = {it["id"]: it for it in propuesta["items"]}
    assert len(por_id) == len(propuesta["items"]), "cada ítem tiene su id"
    for elegido in IM.elegidos_por_defecto(propuesta):
        assert por_id[elegido]["tipo"] in ("confirma", "completa")
    for it in propuesta["items"]:
        if it["tipo"] == "completa" and it["codigo"] == "isrc":
            assert not productos[0]["tracks"][it["indice"]]["isrc"], (
                "completar no pisa un código que ya estaba"
            )
        if it["tipo"] == "confirma":
            assert it["actual"] == it["nuevo"]


@LENTO
@given(catalogos(), filas_importadas)
def test_aplicar_lo_que_viene_por_defecto_nunca_pisa_un_codigo(productos, filas):
    filas = [{**f, "fila": n} for n, f in enumerate(filas, 2) if f["isrc"] or f["upc"]]
    antes = [(t["isrc"]) for t in productos[0]["tracks"]]
    upc_antes = productos[0]["upc"]
    propuesta = IM.conciliar(productos, filas)  # type: ignore[arg-type]
    IM.aplicar(productos, propuesta, IM.elegidos_por_defecto(propuesta))
    for viejo, t in zip(antes, productos[0]["tracks"], strict=True):
        assert not viejo or t["isrc"] == viejo, "un código que estaba no cambia sin que alguien lo elija"
        assert not t["isrc"] or V.RE_ISRC.fullmatch(t["isrc"])
    assert not upc_antes or V.gtin13(productos[0]["upc"]) == V.gtin13(upc_antes)


# ============================================================
# El relevamiento guardado
# ============================================================

json_cualquiera = st.recursive(
    st.one_of(st.none(), st.booleans(), st.integers(), st.floats(allow_nan=False), st.text(max_size=20)),
    lambda hijos: st.one_of(
        st.lists(hijos, max_size=4), st.dictionaries(st.text(max_size=12), hijos, max_size=4)
    ),
    max_leaves=25,
)


@LENTO
@given(json_cualquiera)
def test_cualquier_json_o_es_un_relevamiento_o_se_rechaza(dato):
    try:
        INS.abrir(json.dumps(dato).encode("utf-8"))
    except INS.InstantaneaInvalida:
        pass


@LENTO
@given(json_cualquiera, json_cualquiera)
def test_un_relevamiento_con_cualquier_cosa_adentro_no_rompe_lo_que_sigue(producto, track):
    """Con el encabezado correcto y cualquier cosa adentro: si se acepta, lo
    que sale es un catálogo con el que se puede validar y armar la hoja."""
    crudo = {
        "formato": INS.FORMATO,
        "version": INS.VERSION_FORMATO,
        "artista": "A",
        "productos": [producto, {"title": "Disco", "tracks": [track, {"track": "Uno"}]}],
    }
    try:
        productos, artista, _ = INS.abrir(json.dumps(crudo).encode("utf-8"))
    except INS.InstantaneaInvalida:
        return
    assert artista == "A" and productos
    for p in productos:
        assert "/" not in p["folder"] and "\\" not in p["folder"] and p["tracks"]
        assert p["track_count"] == len(p["tracks"])
    V.validar(productos, artista)
    PQ.hoja_ingesta_csv(productos, artista, False, False)
    PQ.hoja_pedido_bytes(productos, artista)


@LENTO
@given(
    st.lists(
        st.tuples(st.text(min_size=1, max_size=40), st.one_of(st.just(""), isrcs())), min_size=1, max_size=8
    ),
    textos,
)
def test_guardar_y_reabrir_conserva_titulos_y_codigos(temas, titulo_disco):
    tracks = [
        {"track": titulo, "isrc": isrc, "duration_s": 200, "album": "Disco", "distributor": "X"}
        for titulo, isrc in temas
        if titulo.strip()
    ]
    if not tracks or not titulo_disco.strip():
        return
    p = {"product_id": "p001", "title": titulo_disco, "kind": "album", "upc": "", "tracks": tracks}
    productos, _, _ = INS.abrir(INS.volcar([p], "Artista"))  # type: ignore[list-item]
    assert productos[0]["title"] == titulo_disco
    assert [(t["track"], t["isrc"]) for t in productos[0]["tracks"]] == [
        (t["track"], t["isrc"]) for t in tracks
    ]


# ============================================================
# Corregir y deshacer
# ============================================================
# La regla de todo lo que se cambia a mano: se puede volver atrás, y volver
# atrás es volver EXACTAMENTE a lo que trajo el relevamiento. Para cualquier
# cadena de correcciones, en cualquier orden, también si en el medio se guardó
# el relevamiento y se reabrió.


@st.composite
def discos(draw):
    """Un producto de uno a seis temas: con orden real o estimado, de uno o
    dos discos, con o sin sello y fecha, o un single suelto."""
    n = draw(st.integers(min_value=1, max_value=6))
    suelto = n == 1 and draw(st.booleans())
    dos_discos = n >= 2 and draw(st.booleans())
    sin_numeros = draw(st.sampled_from([False, False, False, True]))
    tracks = []
    for i in range(n):
        t = _track(
            track=f"Tema {i + 1}",
            album="" if suelto else "Disco",
            isrc=draw(st.one_of(st.just(""), isrcs())),
            dur=200 + i,
            vid=f"v{i}",
        )
        if not sin_numeros:
            if dos_discos:
                corte = (n + 1) // 2
                t["disc_number"], t["track_number"] = (1, i + 1) if i < corte else (2, i + 1 - corte)
            else:
                t["track_number"] = i + 1
        tracks.append(t)
    p = _producto(
        title="Tema 1" if suelto else "Disco",
        tracks=tracks,
        label=draw(st.sampled_from(["Sello", ""])),
        orden_ok=draw(st.booleans()),
    )
    if draw(st.booleans()):
        p["release_date"], p["release_year"] = "", draw(st.sampled_from(["", 2020]))
    elif draw(st.booleans()):
        p["fecha_fuente"] = "deezer"
    return p


textos_cortos = st.one_of(st.sampled_from(["", "Disco", "Tema 1", "Sello", "Otro"]), st.text(max_size=30))
fechas_escritas = st.one_of(
    st.sampled_from(["2019", "2019-03-08", "8/3/2019", "31/2/2019", "", "2020-01-01", "2020"]),
    st.text(max_size=12),
)
indices = st.integers(min_value=0, max_value=6)
operaciones = st.lists(
    st.one_of(
        st.tuples(st.just("title"), textos_cortos),
        st.tuples(st.just("label"), textos_cortos),
        st.tuples(st.just("release_date"), fechas_escritas),
        st.tuples(st.just("track"), indices, textos_cortos),
        st.tuples(st.just("mover"), indices, st.sampled_from([-1, 1])),
        st.tuples(st.just("isrc"), indices, st.one_of(st.just(""), isrcs())),
        st.tuples(st.just("confirmar")),
        st.tuples(st.just("restaurar_orden")),
        st.tuples(st.just("guardar_y_reabrir")),
    ),
    max_size=14,
)


def _foto(p):
    """Lo que se corrige a mano, como lo ve quien entrega: títulos, fecha,
    sello, códigos, y cada tema en su lugar."""
    return (
        p["title"],
        p["label"],
        p["release_date"],
        p["release_year"],
        p.get("fecha_fuente") or "",
        bool(p["order_unconfirmed"]),
        p.get("orden_como") or "",
        [
            (t["video_id"], t["track"], t["isrc"], t.get("disc_number"), t.get("track_number"))
            for t in p["tracks"]
        ],
    )


def _aplicar(ps, operacion):
    """Una operación, como la haría la interfaz. Lo que la app rechaza no
    cambia nada, y es parte de lo que se prueba. Devuelve los productos, que
    después de guardar y reabrir son otros."""
    que = operacion[0]
    try:
        if que in ("title", "label", "release_date"):
            ED.poner_campo(ps, "p001", que, operacion[1])
        elif que == "track":
            ED.poner_campo(ps, "p001", "track", operacion[2], indice=operacion[1])
        elif que == "mover":
            ED.mover_tema(ps, "p001", operacion[1], operacion[2])
        elif que == "isrc":
            ED.poner_isrc(ps, "p001", operacion[1], operacion[2])
        elif que == "confirmar":
            ED.confirmar_orden(ps, "p001")
        elif que == "restaurar_orden":
            ED.restaurar_orden(ps, "p001")
        elif que == "guardar_y_reabrir":
            ps, _artista, _info = INS.abrir(INS.volcar(ps, "Artista"))
    except ED.EdicionInvalida:
        pass
    return ps


def _deshacer_todo(ps):
    p = ps[0]
    ED.restaurar_orden(ps, "p001")
    for campo in ED.CAMPOS_DE_PRODUCTO:
        ED.restaurar_campo(ps, "p001", campo)
    for i in range(len(p["tracks"])):
        ED.restaurar_campo(ps, "p001", "track", indice=i)
        ED.restaurar_isrc(ps, "p001", i)


@LENTO
@given(discos(), operaciones)
def test_deshacer_todo_vuelve_exactamente_a_lo_que_trajo_el_relevamiento(p, ops):
    # La foto de referencia se saca después de una vuelta por el archivo, para
    # comparar lo que la app guarda y no lo que el test armó a mano.
    ps, _a, _i = INS.abrir(INS.volcar([p], "Artista"))
    original = _foto(ps[0])
    for operacion in ops:
        ps = _aplicar(ps, operacion)
    _deshacer_todo(ps)
    q = ps[0]
    assert _foto(q) == original
    assert "previo" not in q and "orden_previo" not in q and "upc_previo" not in q
    assert all(
        "previo" not in t and "lugar_previo" not in t and "isrc_previo" not in t for t in q["tracks"]
    ), "no queda nada marcado como corregido"
    assert "corregido_a_mano" not in {h["codigo"] for h in V.validar(ps, "Artista")["hallazgos"]}


@RAPIDO
@given(discos(), operaciones)
def test_corregir_nunca_pierde_un_tema_ni_repite_un_lugar(p, ops):
    ps = [p]
    temas = sorted(t["video_id"] for t in p["tracks"])
    lugares = sorted((t.get("disc_number") or 0, t.get("track_number") or 0) for t in p["tracks"])
    numerado = all(t.get("track_number") for t in p["tracks"])
    for operacion in ops:
        if operacion[0] in ("guardar_y_reabrir", "restaurar_orden"):
            continue
        ps = _aplicar(ps, operacion)
        q = ps[0]
        assert sorted(t["video_id"] for t in q["tracks"]) == temas, "los mismos temas"
        ahora = sorted((t.get("disc_number") or 0, t.get("track_number") or 0) for t in q["tracks"])
        if numerado:
            assert ahora == lugares, "los mismos lugares, sin inventar ni repetir números"
        elif all(t.get("track_number") for t in q["tracks"]):
            # No traía números (un archivo armado a mano) y al moverlos se
            # numeraron: de corrido, sin repetir.
            assert len(set(ahora)) == len(ahora)
        assert q["title"].strip(), "un producto nunca queda sin título"
        assert all(t["track"].strip() for t in q["tracks"]), "ni un tema"
        assert q["folder"] and "/" not in q["folder"] and "\\" not in q["folder"]
        filas = PQ.filas_ingesta(ps, "Artista")
        assert len(filas) == len(temas), "una fila por tema en la hoja"


@RAPIDO
@given(st.text(max_size=20))
def test_una_fecha_escrita_o_es_una_fecha_de_verdad_o_se_rechaza(texto):
    from datetime import date

    try:
        fecha, anio = ED.normalizar_fecha(texto)
    except ED.EdicionInvalida:
        return
    assert isinstance(anio, int) and 1 <= anio <= 9999
    if fecha:
        assert date.fromisoformat(fecha).year == anio
        assert ED.normalizar_fecha(fecha) == (fecha, anio), "leerla de nuevo da lo mismo"
    else:
        assert texto.strip() == str(anio) or texto.strip().lstrip("0") == str(anio)
