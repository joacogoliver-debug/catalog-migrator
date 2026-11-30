# -*- coding: utf-8 -*-
"""Lo que la validación marca y la app ahora deja arreglar: el título, la
fecha, el sello y el orden de los temas.

Lo que se cuida es lo mismo que con los códigos: que nada entre sin revisar,
que lo que había no se pierda (se puede deshacer, también después de guardar
y reabrir), y que el paquete diga qué se corrigió a mano.
"""

import pytest

from migrador import ediciones as ED
from migrador import instantanea as INS
from migrador import paquete as PQ
from migrador import productos as P
from migrador import validar as V


def _disco(hacer_producto, hacer_track, orden_ok=True, n=3):
    ts = []
    for i in range(1, n + 1):
        t = hacer_track(track=f"Tema {i}", album="Disco", isrc=f"ARAAA20000{i:02d}", dur=200 + i)
        t["track_number"] = i
        if orden_ok:
            t["orden_fuente"] = "deezer"
        ts.append(t)
    return hacer_producto(title="Disco", upc="0885012345673", tracks=ts, orden_ok=orden_ok)


def _single(hacer_producto, hacer_track):
    t = hacer_track(track="Cancion (Video Oficial)", dur=200)
    t["track_number"] = 1
    p = hacer_producto(title="Cancion (Video Oficial)", tracks=[t], kind="single")
    return p


def _codigos(ps):
    return {h["codigo"] for h in V.validar(ps, "Artista Test")["hallazgos"]}


# ============================================================
# Título y sello
# ============================================================


def test_corregir_el_titulo_guarda_el_que_habia_y_cambia_la_carpeta(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    p = ED.poner_campo(ps, "p001", "title", "  Disco   Uno ")
    assert (p["title"], p.get("previo")) == ("Disco Uno", {"title": "Disco"})
    assert "Disco Uno" in p["folder"]


def test_deshacer_devuelve_el_titulo_y_no_deja_marca(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ED.poner_campo(ps, "p001", "title", "Otro")
    ED.poner_campo(ps, "p001", "title", "Otro más")  # dos cambios seguidos
    p = ED.poner_campo(ps, "p001", "title", "")
    assert (p["title"], "previo" in p) == ("Disco", False)


def test_volver_a_escribir_el_original_no_es_una_correccion(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ED.poner_campo(ps, "p001", "label", "Otro Sello")
    p = ED.poner_campo(ps, "p001", "label", "Sello")
    assert (p["label"], "previo" in p) == ("Sello", False)


def test_escribir_lo_que_ya_esta_no_marca_nada(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    p = ED.poner_campo(ps, "p001", "title", "Disco")
    assert "previo" not in p


def test_el_sello_que_faltaba_se_puede_cargar_y_la_validacion_deja_de_pedirlo(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ps[0]["label"] = ""
    assert "sello_falta" in _codigos(ps)
    ED.poner_campo(ps, "p001", "label", "Discos del Sur")
    codigos = _codigos(ps)
    assert "sello_falta" not in codigos and "corregido_a_mano" in codigos
    ED.poner_campo(ps, "p001", "label", "")
    assert (ps[0]["label"], "previo" in ps[0]) == ("", False), "deshacer vuelve a «sin sello»"


def test_el_titulo_de_un_tema(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ED.poner_campo(ps, "p001", "track", "Tema Dos", indice=1)
    t = ps[0]["tracks"][1]
    assert (t["track"], t.get("previo")) == ("Tema Dos", {"track": "Tema 2"})
    assert ps[0]["title"] == "Disco", "el título del disco no se toca"
    ED.poner_campo(ps, "p001", "track", "", indice=1)
    assert (t["track"], "previo" in t) == ("Tema 2", False)


def test_en_un_single_suelto_el_titulo_del_producto_y_el_del_tema_van_juntos(hacer_producto, hacer_track):
    """«Cancion (Video Oficial)» es el título del single y el de su único tema:
    es un dato solo, y corregirlo en un lado y no en el otro dejaba la hoja
    con dos títulos para lo mismo."""
    ps = [_single(hacer_producto, hacer_track)]
    assert "titulo_con_ruido" in _codigos(ps)
    ED.poner_campo(ps, "p001", "track", "Cancion", indice=0)
    assert (ps[0]["title"], ps[0]["tracks"][0]["track"]) == ("Cancion", "Cancion")
    assert "titulo_con_ruido" not in _codigos(ps)
    ED.poner_campo(ps, "p001", "title", "")
    assert (ps[0]["title"], ps[0]["tracks"][0]["track"]) == ("Cancion (Video Oficial)",) * 2
    assert "previo" not in ps[0] and "previo" not in ps[0]["tracks"][0]


def test_en_un_disco_de_un_tema_con_album_no_van_juntos(hacer_producto, hacer_track):
    t = hacer_track(track="Tema", album="El Single", dur=200)
    ps = [hacer_producto(title="El Single", tracks=[t], kind="single")]
    ED.poner_campo(ps, "p001", "track", "Tema (En Vivo)", indice=0)
    assert ps[0]["title"] == "El Single"


@pytest.mark.parametrize(
    "campo,indice", [("distributor", None), ("upc", None), ("kind", None), ("title", 0), ("track", None)]
)
def test_por_aca_no_se_cambia_cualquier_cosa(hacer_producto, hacer_track, campo, indice):
    """La distribuidora es un dato del relevamiento: de ella sale lo de «está
    en dos distribuidoras». Y el UPC tiene su propio camino, con validación."""
    ps = [_disco(hacer_producto, hacer_track)]
    with pytest.raises(ED.EdicionInvalida):
        ED.poner_campo(ps, "p001", campo, "x", indice=indice)
    with pytest.raises(ED.EdicionInvalida):
        ED.restaurar_campo(ps, "p001", campo, indice=indice)


def test_un_titulo_pegado_con_saltos_y_de_mas_de_200_queda_en_una_linea_corta(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    p = ED.poner_campo(ps, "p001", "title", "Uno\r\nDos\x00" + "x" * 500)
    assert "\n" not in p["title"] and "\x00" not in p["title"] and len(p["title"]) <= 200


def test_dos_titulos_corregidos_al_mismo_nombre_no_comparten_carpeta(hacer_producto, hacer_track):
    a, b = _disco(hacer_producto, hacer_track), _disco(hacer_producto, hacer_track)
    b["product_id"], b["title"], b["upc"], a["upc"] = "p002", "Otro", "", ""
    ED.poner_campo([a, b], "p002", "title", "Disco")
    assert a["folder"].casefold() != b["folder"].casefold()


# ============================================================
# Fecha
# ============================================================


@pytest.mark.parametrize(
    "escrito,fecha,anio",
    [
        ("2019-03-08", "2019-03-08", 2019),
        ("8/3/2019", "2019-03-08", 2019),
        ("08-03-2019", "2019-03-08", 2019),
        ("8.3.2019", "2019-03-08", 2019),
        (" 2019-3-8 ", "2019-03-08", 2019),
        ("2019", "", 2019),
    ],
)
def test_la_fecha_se_acepta_como_la_escribe_cada_uno(escrito, fecha, anio):
    assert ED.normalizar_fecha(escrito) == (fecha, anio)


@pytest.mark.parametrize(
    "malo", ["31/2/2019", "2019-13-01", "marzo de 2019", "3/8", "20190308", "0000", "12/2019"]
)
def test_una_fecha_que_no_existe_o_no_se_entiende_se_rechaza(hacer_producto, hacer_track, malo):
    ps = [_disco(hacer_producto, hacer_track)]
    with pytest.raises(ED.EdicionInvalida):
        ED.poner_campo(ps, "p001", "release_date", malo)
    assert (ps[0]["release_date"], "previo" in ps[0]) == ("2020-01-01", False)


def test_la_fecha_cambia_el_anio_la_carpeta_y_la_hoja(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    p = ED.poner_campo(ps, "p001", "release_date", "8/3/2019")
    assert (p["release_date"], p["release_year"]) == ("2019-03-08", 2019)
    assert p["folder"].startswith("2019 - ")
    fila = PQ.filas_ingesta(ps, "Artista Test")[0]
    assert fila[PQ.COLUMNAS_INGESTA.index("Release Date")] == "2019-03-08"


def test_solo_el_anio_deja_la_fecha_a_completar(hacer_producto, hacer_track):
    """Quien sabe el año y no el día no tiene que inventar un 1 de enero."""
    ps = [_disco(hacer_producto, hacer_track)]
    ps[0]["release_date"], ps[0]["release_year"] = "", ""
    assert "anio_falta" in _codigos(ps)
    p = ED.poner_campo(ps, "p001", "release_date", "2005")
    assert (p["release_date"], p["release_year"]) == ("", 2005)
    assert "anio_falta" not in _codigos(ps)
    fila = PQ.filas_ingesta(ps, "Artista Test")[0]
    assert fila[PQ.COLUMNAS_INGESTA.index("Release Date")] == PQ.MARCA_COMPLETAR


def test_una_fecha_que_era_de_deezer_deja_de_serlo_y_vuelve_al_deshacer(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ps[0]["fecha_fuente"] = "deezer"
    assert "fecha_de_deezer" in _codigos(ps)
    ED.poner_campo(ps, "p001", "release_date", "2020-02-02")
    assert "fecha_fuente" not in ps[0] and "fecha_de_deezer" not in _codigos(ps)
    p = ED.poner_campo(ps, "p001", "release_date", "")
    assert (p["release_date"], p["release_year"], p.get("fecha_fuente")) == ("2020-01-01", 2020, "deezer")
    assert "previo" not in p


def test_deshacer_la_fecha_no_deshace_el_titulo(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ED.poner_campo(ps, "p001", "title", "Otro")
    ED.poner_campo(ps, "p001", "release_date", "2001-05-05")
    p = ED.restaurar_campo(ps, "p001", "release_date")
    assert (p["title"], p["release_date"], p.get("previo")) == ("Otro", "2020-01-01", {"title": "Disco"})


# ============================================================
# Orden
# ============================================================


def _orden(p):
    return [(t["track"], t.get("track_number")) for t in p["tracks"]]


def test_bajar_un_tema_lo_cambia_de_lugar_y_los_numeros_siguen_de_corrido(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track, orden_ok=False)]
    p = ED.mover_tema(ps, "p001", 0, 1)
    assert _orden(p) == [("Tema 2", 1), ("Tema 1", 2), ("Tema 3", 3)]
    assert (p["order_unconfirmed"], p.get("orden_como")) == (False, "manual")
    assert "orden_sin_confirmar" not in _codigos(ps)


def test_mover_el_primero_hacia_arriba_o_el_ultimo_hacia_abajo_no_hace_nada(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track, orden_ok=False)]
    ED.mover_tema(ps, "p001", 0, -1)
    p = ED.mover_tema(ps, "p001", 2, 1)
    assert _orden(p) == [("Tema 1", 1), ("Tema 2", 2), ("Tema 3", 3)]
    assert p["order_unconfirmed"] is True and "orden_previo" not in p


@pytest.mark.parametrize("hacia", [0, 2, -2, "arriba", None])
def test_un_paso_que_no_es_uno_se_rechaza(hacer_producto, hacer_track, hacia):
    ps = [_disco(hacer_producto, hacer_track)]
    with pytest.raises(ED.EdicionInvalida):
        ED.mover_tema(ps, "p001", 1, hacia)


def test_en_un_disco_doble_los_temas_cambian_de_lugar_y_el_disco_sigue_doble(hacer_producto, hacer_track):
    """Mover no inventa números: los lugares son los que hay."""
    p = _disco(hacer_producto, hacer_track, n=4)
    for t, (disco, numero) in zip(p["tracks"], [(1, 1), (1, 2), (2, 1), (2, 2)], strict=True):
        t["disc_number"], t["track_number"] = disco, numero
    ED.mover_tema([p], "p001", 1, 1)  # el último del disco 1 pasa a abrir el 2
    assert [(t["track"], t.get("disc_number"), t.get("track_number")) for t in p["tracks"]] == [
        ("Tema 1", 1, 1),
        ("Tema 3", 1, 2),
        ("Tema 2", 2, 1),
        ("Tema 4", 2, 2),
    ]


def test_deshacer_el_orden_vuelve_al_del_relevamiento_estimado_o_no(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track, orden_ok=False)]
    ED.mover_tema(ps, "p001", 0, 1)
    ED.mover_tema(ps, "p001", 1, 1)
    ED.mover_tema(ps, "p001", 0, 1)
    p = ED.restaurar_orden(ps, "p001")
    assert _orden(p) == [("Tema 1", 1), ("Tema 2", 2), ("Tema 3", 3)]
    assert p["order_unconfirmed"] is True
    assert "orden_previo" not in p and "orden_como" not in p
    assert all("lugar_previo" not in t for t in p["tracks"])


def test_confirmar_el_orden_estimado_sin_moverlo(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track, orden_ok=False)]
    p = ED.confirmar_orden(ps, "p001")
    assert (p["order_unconfirmed"], p.get("orden_como")) == (False, "manual")
    fila = PQ.filas_ingesta(ps, "Artista Test")[0]
    assert fila[PQ.COLUMNAS_INGESTA.index("Track Order")] == "confirmed (manual)"
    p = ED.restaurar_orden(ps, "p001")
    assert p["order_unconfirmed"] is True


def test_confirmar_un_orden_que_ya_estaba_confirmado_no_marca_nada(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    p = ED.confirmar_orden(ps, "p001")
    assert "orden_previo" not in p and "orden_como" not in p


def test_un_orden_de_deezer_que_se_mueve_ya_no_dice_deezer(hacer_producto, hacer_track):
    """El tema sigue diciendo de dónde había salido su número, pero el número
    ya no es ése: la hoja no puede seguir diciendo «confirmed (Deezer)»."""
    ps = [_disco(hacer_producto, hacer_track)]
    col = PQ.COLUMNAS_INGESTA.index("Track Order")
    assert PQ.filas_ingesta(ps, "Artista Test")[0][col] == "confirmed (Deezer)"
    ED.mover_tema(ps, "p001", 0, 1)
    assert {f[col] for f in PQ.filas_ingesta(ps, "Artista Test")} == {"confirmed (manual)"}
    ED.restaurar_orden(ps, "p001")
    assert PQ.filas_ingesta(ps, "Artista Test")[0][col] == "confirmed (Deezer)"


def test_un_codigo_cambiado_a_mano_se_mueve_con_su_tema(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track)]
    ED.poner_isrc(ps, "p001", 0, "ARZZZ9900009")
    ED.mover_tema(ps, "p001", 0, 1)
    t = ED.restaurar_isrc(ps, "p001", 1)
    assert (t["track"], t["isrc"]) == ("Tema 1", "ARAAA2000001")


# ============================================================
# Que quede dicho, y que sobreviva al guardar
# ============================================================


def test_la_validacion_dice_que_se_corrigio_y_que_habia(hacer_producto, hacer_track):
    ps = [_disco(hacer_producto, hacer_track, orden_ok=False)]
    ED.poner_campo(ps, "p001", "title", "Disco Uno")
    ED.poner_campo(ps, "p001", "release_date", "2019-03-08")
    ED.poner_campo(ps, "p001", "track", "Tema Dos", indice=1)
    ED.confirmar_orden(ps, "p001")
    hallazgos = [h for h in V.validar(ps, "Artista Test")["hallazgos"] if h["codigo"] == "corregido_a_mano"]
    assert len(hallazgos) == 1, "uno por producto, no uno por dato"
    texto = hallazgos[0]["mensaje"]
    assert "«Disco»" in texto and "2020-01-01" in texto and "1 tema" in texto and "confirmó" in texto
    assert hallazgos[0]["nivel"] == "aviso"


def test_sin_correcciones_la_validacion_no_dice_nada(hacer_producto, hacer_track):
    assert "corregido_a_mano" not in _codigos([_disco(hacer_producto, hacer_track)])


def test_lo_corregido_sobrevive_a_guardar_y_reabrir_y_se_puede_seguir_deshaciendo(
    hacer_producto, hacer_track
):
    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    p["label"] = ""
    ED.poner_campo([p], "p001", "title", "Disco Uno")
    ED.poner_campo([p], "p001", "label", "Discos del Sur")
    ED.poner_campo([p], "p001", "release_date", "2019")
    ED.poner_campo([p], "p001", "track", "Tema Dos", indice=1)
    ED.mover_tema([p], "p001", 0, 1)
    productos, _a, _i = INS.abrir(INS.volcar([p], "Artista Test"))
    q = productos[0]
    assert (q["title"], q["label"], q["release_date"], q["release_year"]) == (
        "Disco Uno",
        "Discos del Sur",
        "",
        2019,
    )
    assert _orden(q) == [("Tema Dos", 1), ("Tema 1", 2), ("Tema 3", 3)]
    assert (q["order_unconfirmed"], q.get("orden_como")) == (False, "manual")
    assert "corregido_a_mano" in _codigos(productos)

    ED.restaurar_orden(productos, "p001")
    ED.restaurar_campo(productos, "p001", "title")
    ED.restaurar_campo(productos, "p001", "label")
    ED.restaurar_campo(productos, "p001", "release_date")
    ED.restaurar_campo(productos, "p001", "track", indice=1)
    assert (q["title"], q["label"], q["release_date"], q["release_year"]) == ("Disco", "", "2020-01-01", 2020)
    assert _orden(q) == [("Tema 1", 1), ("Tema 2", 2), ("Tema 3", 3)]
    assert q["order_unconfirmed"] is True
    assert "corregido_a_mano" not in _codigos(productos)


def test_un_archivo_con_lugares_que_no_cierran_no_ofrece_deshacer_el_orden(hacer_producto, hacer_track):
    """El archivo puede venir de otra persona, o editado a mano. Si los
    lugares anteriores no son una permutación de los temas, el deshacer se
    descarta: queda el orden del archivo y nada que pueda desordenarlo."""
    import json

    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    ED.mover_tema([p], "p001", 0, 1)
    crudo = json.loads(INS.volcar([p], "Artista Test"))
    crudo["productos"][0]["tracks"][0]["lugar_previo"] = 7
    productos, _a, _i = INS.abrir(json.dumps(crudo).encode())
    q = productos[0]
    assert "orden_previo" not in q and all("lugar_previo" not in t for t in q["tracks"])
    assert _orden(q) == [("Tema 2", 1), ("Tema 1", 2), ("Tema 3", 3)]
    assert _orden(ED.restaurar_orden(productos, "p001")) == _orden(q)


def test_un_titulo_corregido_no_rompe_la_comparacion_despues_de_migrar(hacer_producto, hacer_track):
    """Se corrigió el título en la app y se entregó así. El relevamiento nuevo
    puede traer cualquiera de los dos, según qué publique la tienda: en los
    dos casos es el mismo release y los mismos temas."""
    antes = _disco(hacer_producto, hacer_track)
    antes["upc"] = ""
    ED.poner_campo([antes], "p001", "title", "Antología")
    ED.poner_campo([antes], "p001", "track", "Otro Nombre", indice=0)
    for titulo, tema in (("Disco", "Tema 1"), ("Antología", "Otro Nombre")):
        ahora = _disco(hacer_producto, hacer_track)
        ahora["upc"], ahora["title"], ahora["distributor"] = "", titulo, "Mojo"
        ahora["tracks"][0]["track"] = tema
        for t in ahora["tracks"]:
            t["isrc"] = ""  # sin códigos: que lo reconozca por los nombres
        for t in antes["tracks"]:
            t["isrc"] = ""
        r = INS.comparar([antes], [ahora])["releases"][0]
        assert (r["estado"], r["temas_que_faltan"]) == ("migrado", []), titulo


def test_agrupar_no_conoce_nada_de_esto(tracks_ejemplo):
    """Las correcciones viven en los productos ya armados: un relevamiento
    nuevo no trae ninguna, y `group_products` no las necesita."""
    ps = P.group_products(tracks_ejemplo, artist="Artista Test")
    assert all("previo" not in p and "orden_previo" not in p for p in ps)


def test_deshacer_el_orden_de_temas_que_no_traian_numero_no_les_inventa_uno(hacer_producto, hacer_track):
    """Un relevamiento armado a mano puede no traer números. Al mover se
    numeran de corrido, porque un orden sin números no es un orden; al
    deshacer vuelven a no tenerlos, también después de guardar y reabrir."""
    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    for t in p["tracks"]:
        del t["track_number"]
    ED.mover_tema([p], "p001", 0, 1)
    assert _orden(p) == [("Tema 2", 1), ("Tema 1", 2), ("Tema 3", 3)]
    productos, _a, _i = INS.abrir(INS.volcar([p], "Artista Test"))
    q = ED.restaurar_orden(productos, "p001")
    assert _orden(q) == [("Tema 1", None), ("Tema 2", None), ("Tema 3", None)]


def test_unos_lugares_anteriores_con_otra_forma_no_se_usan(hacer_producto, hacer_track):
    import json

    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    ED.mover_tema([p], "p001", 0, 1)
    crudo = json.loads(INS.volcar([p], "Artista Test"))
    crudo["productos"][0]["orden_previo"]["lugares"] = [[1, 99999], ["x", 2], [None, 3]]
    productos, _a, _i = INS.abrir(json.dumps(crudo).encode())
    q = ED.restaurar_orden(productos, "p001")
    assert _orden(q) == [("Tema 1", 1), ("Tema 2", 2), ("Tema 3", 3)], (
        "vuelve el orden, con los números que hay"
    )


# ============================================================
# Un archivo manipulado (lo que encontró la revisión)
# ============================================================


def _reabrir_cambiado(p, cambiar):
    import json

    crudo = json.loads(INS.volcar([p], "Artista Test"))
    cambiar(crudo["productos"][0])
    return INS.abrir(json.dumps(crudo).encode())[0]


def test_un_orden_a_mano_y_sin_confirmar_a_la_vez_no_se_acepta(hacer_producto, hacer_track):
    """La hoja diría «confirmed (manual)» y la validación «sin confirmar»."""
    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    ED.confirmar_orden([p], "p001")
    ps = _reabrir_cambiado(p, lambda c: c.update(order_unconfirmed=True))
    assert ps[0]["order_unconfirmed"] is False and "orden_sin_confirmar" not in _codigos(ps)


def test_deshacer_el_orden_de_un_archivo_nunca_lo_deja_a_mano_y_sin_deshacer(hacer_producto, hacer_track):
    p = _disco(hacer_producto, hacer_track, orden_ok=False)
    ED.mover_tema([p], "p001", 0, 1)
    ps = _reabrir_cambiado(p, lambda c: c["orden_previo"].update(orden_como="manual"))
    q = ED.restaurar_orden(ps, "p001")
    assert "orden_como" not in q and q["order_unconfirmed"] is True


@pytest.mark.parametrize(
    "previo",
    [
        {"release_date": "cualquier cosa"},
        {"release_date": "2019-02-31", "release_year": "2019"},
        {"release_date": "2019-03-08", "release_year": "mil"},
        {"release_year": "2019"},
    ],
)
def test_una_fecha_anterior_que_no_es_una_fecha_no_vuelve_con_el_deshacer(
    hacer_producto, hacer_track, previo
):
    """«Deshacer» pone lo anterior tal cual en el producto: si el archivo trae
    cualquier texto ahí, no hay a qué volver, y la fecha queda como está."""
    p = _disco(hacer_producto, hacer_track)
    ED.poner_campo([p], "p001", "release_date", "2021-05-05")
    ps = _reabrir_cambiado(p, lambda c: c.update(previo=previo))
    q = ED.restaurar_campo(ps, "p001", "release_date")
    assert (q["release_date"], q["release_year"]) == ("2021-05-05", 2021)


def test_una_fecha_anterior_sin_su_anio_lo_toma_de_la_fecha(hacer_producto, hacer_track):
    p = _disco(hacer_producto, hacer_track)
    ED.poner_campo([p], "p001", "release_date", "2021-05-05")
    ps = _reabrir_cambiado(p, lambda c: c.update(previo={"release_date": "2019-03-08"}))
    q = ED.restaurar_campo(ps, "p001", "release_date")
    assert (q["release_date"], q["release_year"]) == ("2019-03-08", 2019)
