# -*- coding: utf-8 -*-
"""El informe de la verificación: la comparación después de migrar, en una
planilla para mandarle a quien corresponda.

Lo que se cuida: que diga lo mismo que la pantalla, que cada hoja le sirva a
quien la recibe (la distribuidora nueva, la anterior) sin tener que filtrar
nada, y que lo que viene de un relevamiento ajeno no llegue como fórmula.
"""

import io
import os

import pytest
from openpyxl import load_workbook

import server as backend
from conftest import _producto, _track
from migrador import i18n
from migrador import instantanea as INS
from migrador import paquete as PQ

UPC_A = "0885012345673"
UPC_B = "0885012345680"
UPC_C = "036000291452"


def _disco(titulo, dist, upc, isrcs):
    ts = []
    for n, isrc in enumerate(isrcs, 1):
        t = _track(track=f"Tema {n}", album=titulo, isrc=isrc, upc=upc, dur=200 + n, dist=dist)
        t["track_number"] = n
        ts.append(t)
    p = _producto(title=titulo, upc=upc, tracks=ts)
    p["distributor"] = dist
    return p


def _migracion():
    """Cuatro releases y lo que pasó con cada uno: uno migró bien, uno cambió
    un ISRC y perdió otro, uno sigue en las dos, y uno no aparece."""
    antes = [
        _disco("Bien", "Vieja", UPC_C, ["ARAAA2000010"]),
        _disco("Cambiado", "Vieja", UPC_A, ["ARAAA2000001", "ARAAA2000002", "ARAAA2000003"]),
        _disco("En las dos", "Vieja", UPC_B, ["ARAAA2000004"]),
        _disco("Perdido", "Vieja", "", ["ARAAA2000005"]),
    ]
    ahora = [
        _disco("Bien", "Nueva", UPC_C, ["ARAAA2000010"]),
        _disco("Cambiado", "Nueva", UPC_A, ["ARAAA2000001", "ARZZZ2600009", ""]),
        _disco("En las dos", "Vieja", UPC_B, ["ARAAA2000004"]),
        _disco("En las dos", "Nueva", UPC_B, ["ARAAA2000004"]),
    ]
    return antes, ahora


def _hojas(datos) -> dict[str, list[list[str]]]:
    """Las filas con algo de cada hoja, con las celdas vacías afuera."""
    wb = load_workbook(io.BytesIO(datos))
    return {
        ws.title: [
            [str(c) for c in fila if c is not None] for fila in ws.iter_rows(values_only=True) if any(fila)
        ]
        for ws in wb
    }


def _informe(antes=None, ahora=None, fecha="2026-10-01"):
    if antes is None or ahora is None:
        antes, ahora = _migracion()
    return _hojas(PQ.informe_verificacion_bytes(INS.comparar(antes, ahora), "Fulano", fecha))


def test_la_primera_hoja_trae_todos_los_releases_lo_grave_primero_y_que_hacer():
    hoja = _informe()["Verificación"]
    assert hoja[0] == ["Fulano: verificación de la migración"]
    assert "2026-10-01" in hoja[1][0]
    encabezado = next(i for i, f in enumerate(hoja) if f[0] == "Estado")
    filas = hoja[encabezado + 1 :]
    assert [(f[0], f[1]) for f in filas] == [
        ("cambió de código", "Cambiado"),
        ("no aparece", "Perdido"),
        ("en las dos", "En las dos"),
        ("migrado", "Bien"),
    ]
    assert all(f[-1] for f in filas), "cada estado dice qué hacer"
    assert "Bajas" in filas[2][-1] and "Códigos" in filas[0][-1]


def test_el_resumen_cuenta_cada_estado():
    hoja = _informe()["Verificación"]
    cuenta = next(f[0] for f in hoja if "cambió de código: 1" in f[0])
    assert "no aparece: 1" in cuenta and "en las dos: 1" in cuenta and "migrado: 1" in cuenta


def test_la_hoja_de_codigos_trae_uno_por_fila_con_el_de_antes_y_el_de_hoy():
    """Es la hoja para la distribuidora nueva: lo que tiene que corregir."""
    filas = _informe()["Códigos"][2:]
    assert filas == [
        ["Cambiado", "Nueva", "Tema 2", "ISRC", "ARAAA2000002", "ARZZZ2600009"],
        ["Cambiado", "Nueva", "Tema 3", "ISRC", "ARAAA2000003", "hoy no figura"],
    ]


def test_un_upc_que_cambio_va_a_la_hoja_de_codigos_y_el_de_doce_y_trece_no():
    antes = [_disco("Uno", "Vieja", UPC_A, ["ARAAA2000001"]), _disco("Dos", "Vieja", UPC_C, ["ARAAA2000002"])]
    ahora = [
        _disco("Uno", "Nueva", UPC_B, ["ARAAA2000001"]),
        _disco("Dos", "Nueva", "0" + UPC_C, ["ARAAA2000002"]),
    ]
    filas = _informe(antes, ahora)["Códigos"][2:]
    assert filas == [["Uno", "Nueva", "UPC", UPC_A, UPC_B]]


def test_la_hoja_de_bajas_trae_solo_lo_que_sigue_en_las_dos():
    """Es la hoja para la distribuidora anterior: qué tiene que dar de baja."""
    filas = _informe()["Bajas"][2:]
    assert filas == [["Vieja", "En las dos", "2020", UPC_B, "Nueva"]]


def test_una_migracion_perfecta_deja_las_dos_hojas_de_accion_vacias():
    antes = [_disco("Bien", "Vieja", UPC_C, ["ARAAA2000010"])]
    ahora = [_disco("Bien", "Nueva", UPC_C, ["ARAAA2000010"])]
    hojas = _informe(antes, ahora)
    assert len(hojas["Códigos"]) == 2 and len(hojas["Bajas"]) == 2, "la bajada y el encabezado, nada más"


def test_un_titulo_que_parece_formula_no_llega_como_formula():
    """El «antes» sale de un archivo que puede haber mandado otra persona."""
    antes = [_disco('=HYPERLINK("http://x","clic")', "Vieja", UPC_A, ["ARAAA2000001"])]
    datos = PQ.informe_verificacion_bytes(INS.comparar(antes, []), "=cmd|' /C calc'!A0", "")
    wb = load_workbook(io.BytesIO(datos))
    for ws in wb:
        for fila in ws.iter_rows():
            for c in fila:
                assert c.data_type != "f", (ws.title, c.coordinate, c.value)


def test_los_codigos_van_como_texto_y_no_pierden_el_cero_de_adelante():
    wb = load_workbook(io.BytesIO(PQ.informe_verificacion_bytes(INS.comparar(*_migracion()), "Fulano", "")))
    ws = wb["Bajas"]
    celda = next(c for fila in ws.iter_rows() for c in fila if c.value == UPC_B)
    assert (celda.data_type, celda.number_format) == ("s", "@")


def test_el_informe_sale_en_ingles_si_la_app_esta_en_ingles():
    i18n.poner_idioma("en")
    try:
        hojas = _informe()
    finally:
        i18n.poner_idioma("es")
    assert set(hojas) == {"Check", "Codes", "Takedowns"}
    assert hojas["Codes"][3][-1] == "not listed today"
    assert not any(str(c).startswith(("ver.", "paq.")) for h in hojas.values() for f in h for c in f)


# ============================================================
# La ruta
# ============================================================


@pytest.fixture
def comparado(monkeypatch, tmp_path):
    e = backend.ESTADO
    guardado = (e.productos, e.artista, e.diagnostico, e.catalogo_id, e.comparacion, set(e.guardados))
    antes, ahora = _migracion()
    e.guardar_catalogo(ahora, "Fulano", {})
    carpeta = tmp_path / "Descargas"
    carpeta.mkdir()
    monkeypatch.setattr(backend, "carpeta_descargas", lambda: str(carpeta))
    archivo = backend.base64.b64encode(INS.volcar(antes, "Fulano")).decode("ascii")
    yield e, carpeta, archivo
    e.productos, e.artista, e.diagnostico, e.catalogo_id, e.comparacion, e.guardados = guardado


def test_guardar_el_informe_de_la_comparacion_que_esta_en_pantalla(comparado):
    _e, carpeta, archivo = comparado
    backend.api_comparar({"contenido": archivo})
    r = backend.api_comparar_guardar({})
    assert [a.name for a in carpeta.iterdir()] == [r["archivo"]]
    assert r["archivo"].startswith("Fulano") and r["archivo"].endswith(".xlsx")
    with open(r["ruta"], "rb") as f:
        hojas = _hojas(f.read())
    assert [f[1] for f in hojas["Códigos"][2:]] == ["Nueva", "Nueva"]


def test_cada_informe_es_un_archivo_nuevo(comparado):
    """La foto de la semana pasada no se reemplaza por la de hoy."""
    _e, carpeta, archivo = comparado
    backend.api_comparar({"contenido": archivo})
    uno = backend.api_comparar_guardar({})["ruta"]
    dos = backend.api_comparar_guardar({})["ruta"]
    assert uno != dos and len(list(carpeta.iterdir())) == 2


def test_sin_comparacion_o_con_la_de_otro_catalogo_no_hay_informe(comparado):
    e, carpeta, archivo = comparado
    with pytest.raises(ValueError):
        backend.api_comparar_guardar({})
    backend.api_comparar({"contenido": archivo})
    e.guardar_catalogo([_disco("Otro", "X", "", ["ARAAA2000099"])], "Mengano", {})
    with pytest.raises(ValueError):
        backend.api_comparar_guardar({})
    assert not list(carpeta.iterdir())


def test_si_no_se_puede_escribir_el_informe_es_un_error_para_mostrar(comparado, monkeypatch, tmp_path):
    _e, _carpeta, archivo = comparado
    backend.api_comparar({"contenido": archivo})
    monkeypatch.setattr(backend, "carpeta_descargas", lambda: str(tmp_path / "no-existe"))
    with pytest.raises(ValueError):
        backend.api_comparar_guardar({})


def test_el_informe_guardado_se_puede_mostrar_en_su_carpeta(comparado, monkeypatch):
    _e, _carpeta, archivo = comparado
    vistos = []
    monkeypatch.setattr(backend, "mostrar_en_carpeta", vistos.append)
    backend.api_comparar({"contenido": archivo})
    r = backend.api_comparar_guardar({})
    backend.api_mostrar({"ruta": r["ruta"]})
    assert vistos == [r["ruta"]] and os.path.dirname(r["ruta"]) == backend.carpeta_descargas()


# ============================================================
# Lo que encontró la revisión
# ============================================================


def test_dos_titulos_corregidos_cruzados_no_se_emparejan_con_el_mismo_tema():
    """Se corrigieron dos títulos, cada uno al nombre que traía el otro, y la
    distribuidora nueva entregó con otros ISRC. Cada tema de hoy va con uno
    solo de antes: el informe no le puede poner a uno el código del otro."""
    from migrador import ediciones as ED

    antes = _disco("Disco", "Vieja", "", ["ARAAA2000001", "ARAAA2000002"])
    ED.poner_campo([antes], "p001", "track", "Tema 2", indice=0)
    ED.poner_campo([antes], "p001", "track", "Tema 1", indice=1)
    ahora = _disco("Disco", "Nueva", "", ["ARZZZ2600001", "ARZZZ2600002"])
    r = INS.comparar([antes], [ahora])["releases"][0]
    cambios = sorted((x["antes"], x["ahora"]) for x in r["isrc_cambiados"])
    assert cambios == [("ARAAA2000001", "ARZZZ2600001"), ("ARAAA2000002", "ARZZZ2600002")]


def test_un_tema_de_hoy_no_se_usa_dos_veces():
    antes = _disco("Disco", "Vieja", "", ["ARAAA2000001", "ARAAA2000002"])
    antes["tracks"][1]["track"] = "Tema 1"  # dos temas que se llaman igual
    antes["tracks"][1]["duration_s"] = antes["tracks"][0]["duration_s"]
    ahora = _disco("Disco", "Nueva", "", ["ARZZZ2600001"])
    r = INS.comparar([antes], [ahora])["releases"][0]
    assert len(r["isrc_cambiados"]) == 1 and len(r["temas_que_faltan"]) == 1


def test_la_hoja_de_codigos_no_reclama_nada_de_lo_que_no_se_migro():
    """Un ISRC cargado a mano en un release que sigue en la distribuidora de
    antes: Deezer no lo muestra, pero no hay nada que pedirle a la nueva."""
    antes = [_disco("Sin migrar", "Vieja", UPC_A, ["ARAAA2000001"])]
    ahora = [_disco("Sin migrar", "Vieja", UPC_A, [""])]
    comparacion = INS.comparar(antes, ahora)
    assert comparacion["releases"][0]["estado"] == "igual"
    assert len(_hojas(PQ.informe_verificacion_bytes(comparacion, "Fulano", ""))["Códigos"]) == 2


def test_un_caracter_de_control_en_un_titulo_no_tumba_el_informe():
    antes = [_disco("Dis\x0bco\x1f", "Vieja", UPC_A, ["ARAAA2000001"])]
    hojas = _hojas(PQ.informe_verificacion_bytes(INS.comparar(antes, []), "Fu\x00lano", ""))
    assert hojas["Verificación"][0] == ["Fulano: verificación de la migración"]
    assert any("Disco" in fila for fila in hojas["Verificación"])
