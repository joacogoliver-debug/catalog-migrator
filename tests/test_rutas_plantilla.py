# -*- coding: utf-8 -*-
"""Las rutas de la planilla de la distribuidora nueva: subirla, elegir el
mapeo, quitarla, y que el paquete la traiga llena. Sin red.

Lo que se cuida: que subirla no elija nada, que un archivo que no sirve dé un
error para mostrar y no un 500, que el mapeo se valide antes de usarse, que el
nombre del archivo nunca sea una ruta, y que estas rutas pasen por las mismas
defensas que el resto.
"""

import base64
import csv
import http.client
import io
import json
import threading
import zipfile

import pytest

import server as backend
from conftest import _esperar, _producto, _track
from migrador import instantanea as INS
from migrador import paquete as PQ

UPC = "0885012345673"
MARCA = PQ.MARCA_COMPLETAR
ENCABEZADOS = ["Título del lanzamiento", "Código de barras", "Título del tema", "ISRC", "Título", "Notas"]


@pytest.fixture(autouse=True)
def catalogo(monkeypatch, tmp_path):
    e = backend.ESTADO
    antes = (e.productos, e.artista, e.diagnostico, e.catalogo_id)
    plantilla_antes = (e.plantilla_propuesta, e.plantilla, e.mapeo_guardado)
    e.plantilla_propuesta = e.plantilla = e.mapeo_guardado = None
    monkeypatch.setattr(backend, "dir_datos", lambda: str(tmp_path))
    a = _track(track="Uno", isrc="ARAAA2000001", dur=200)
    p = _producto(title="Disco", upc=UPC, tracks=[a, _track(track="Dos", dur=210)])
    q = _producto(title="Otro", upc="", tracks=[_track(track="Tres", dur=220)], kind="single")
    q["product_id"] = "p002"
    e.guardar_catalogo([p, q], "Fulano", {"canal": "Fulano - Topic", "via": "busqueda", "temas": 3})
    yield e
    e.productos, e.artista, e.diagnostico, e.catalogo_id = antes
    e.plantilla_propuesta, e.plantilla, e.mapeo_guardado = plantilla_antes


def _b64(datos: bytes) -> str:
    return base64.b64encode(datos).decode("ascii")


def _csv(*filas) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for fila in filas:
        w.writerow(fila)
    return _b64(buf.getvalue().encode("utf-8"))


PLANTILLA = _csv(["Planilla de carga"], ENCABEZADOS)


def _mapeo(propuesta, **cambios):
    """El mapeo como lo manda la interfaz: de la posición de la columna al
    dato, partiendo de lo propuesto."""
    mapeo = {str(c["indice"]): c["dato"] for c in propuesta["columnas"]}
    mapeo.update({str(k).lstrip("c"): v for k, v in cambios.items()})
    return mapeo


def _terminar(job):
    trabajo = backend.JOBS.get(job["id"])
    assert trabajo is not None
    _esperar(lambda: trabajo.estado not in ("pendiente", "corriendo"), 15)
    return trabajo


def _ruta_del_zip(trabajo) -> str:
    ruta = backend.ESTADO.zip_de(trabajo.id)
    assert ruta, "el trabajo terminó sin dejar un ZIP"
    return ruta


def _paquete(**opciones):
    cuerpo = {"ids": ["p001", "p002"], "planilla": True, "portadas": False, "audio": False, **opciones}
    trabajo = _terminar(backend.api_preparar(cuerpo)["job"])
    assert trabajo.estado == "listo", trabajo.error
    with zipfile.ZipFile(_ruta_del_zip(trabajo)) as z:
        return trabajo.resultado, {n.split("/", 1)[1]: z.read(n) for n in z.namelist() if "/" in n}


# ============================================================
# Subir y elegir
# ============================================================


def test_subir_la_plantilla_propone_y_no_elige_nada(catalogo):
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    assert (prop["nombre"], prop["formato"], prop["fila"]) == ("carga.csv", "csv", 2)
    assert [c["encabezado"] for c in prop["columnas"]] == ENCABEZADOS
    assert [c["dato"] for c in prop["columnas"]] == ["Release Title", "UPC", "Track Title", "ISRC", "", ""]
    assert prop["columnas"][4]["candidatos"] == ["Track Title", "Release Title"]
    assert prop["datos"] == PQ.COLUMNAS_INGESTA, "lo que se puede elegir son las columnas de la hoja"
    # La muestra es la fila del primer tema: se elige viendo un valor.
    assert (prop["tema"], prop["muestra"]["Track Title"], prop["muestra"]["UPC"]) == ("Uno", "Uno", UPC)
    assert prop["muestra"]["Genre"] == MARCA
    assert catalogo.plantilla is None, "subirla sólo propone"
    assert backend.plantilla_json() == {"elegida": None, "recordada": None}


def test_aplicar_deja_la_plantilla_elegida_y_el_catalogo_lo_dice(catalogo):
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    res = backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop, c4="Track Title")})
    elegida = res["plantilla"]["elegida"]
    assert (elegida["nombre"], elegida["columnas"], elegida["con_dato"]) == ("carga.csv", 6, 5)
    assert elegida["sin_dato"] == ["Notas"] and elegida["archivo"] == PQ.nombre_plantilla("csv")
    assert (res["temas"], res["fuera_de_lista"]) == (3, [])
    assert backend._catalogo_actual()["plantilla"] == res["plantilla"], "un F5 la encuentra elegida"
    assert catalogo.plantilla_propuesta is None


def test_el_mapeo_se_valida_antes_de_aceptarse(catalogo):
    prop = backend.api_plantilla({"contenido": PLANTILLA})
    for malo in ({"0": "Una columna inventada"}, {"0": 3}, ["UPC"], None):
        with pytest.raises(ValueError):
            backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": malo})
    assert catalogo.plantilla is None
    # Y la propuesta sigue ahí para corregirlo.
    assert backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})["plantilla"]["elegida"]


def test_una_plantilla_que_no_esta_cargada_no_se_aplica(catalogo):
    prop = backend.api_plantilla({"contenido": PLANTILLA})
    for pedido in ("abcdef012345", "", None, 7):
        with pytest.raises(ValueError):
            backend.api_plantilla_aplicar({"id": pedido, "mapeo": _mapeo(prop)})
    with pytest.raises(ValueError):
        backend.api_plantilla({"id": "abcdef012345", "fila": 2})
    assert catalogo.plantilla is None


def test_con_el_id_de_otro_catalogo_se_rechaza(catalogo):
    with pytest.raises(ValueError):
        backend.api_plantilla({"catalogo_id": "viejo", "contenido": PLANTILLA})
    prop = backend.api_plantilla({"contenido": PLANTILLA})
    with pytest.raises(ValueError):
        backend.api_plantilla_aplicar({"catalogo_id": "viejo", "id": prop["id"], "mapeo": _mapeo(prop)})
    assert catalogo.plantilla is None


def test_no_se_cambia_la_plantilla_mientras_se_arma_un_paquete(catalogo, monkeypatch):
    prop = backend.api_plantilla({"contenido": PLANTILLA})
    monkeypatch.setattr(backend.JOBS, "activos", lambda: [object()])
    with pytest.raises(ValueError):
        backend.api_plantilla({"contenido": PLANTILLA})
    with pytest.raises(ValueError):
        backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})


@pytest.mark.parametrize(
    "contenido",
    [None, "", "esto no es base64 !!!", _b64(b"una sola celda\n"), _b64(b"PK\x03\x04roto"), _b64(b"  \n")],
    ids=["nada", "vacio", "no-base64", "sin-tabla", "zip-roto", "en-blanco"],
)
def test_un_archivo_que_no_sirve_es_un_error_para_mostrar(catalogo, contenido):
    with pytest.raises(ValueError) as e:
        backend.api_plantilla({"nombre": "x.csv", "contenido": contenido})
    assert str(e.value)
    assert catalogo.plantilla_propuesta is None and catalogo.plantilla is None


def test_un_archivo_mas_grande_que_el_tope_se_rechaza_sin_decodificar(catalogo, monkeypatch):
    monkeypatch.setattr(
        backend.base64, "b64decode", lambda *a, **k: pytest.fail("no tenía que decodificarlo")
    )
    with pytest.raises(ValueError):
        backend.api_plantilla({"contenido": "A" * (backend.PL.MAX_BYTES * 2)})


def test_sin_catalogo_no_hay_con_que_llenarla(catalogo):
    catalogo.productos = []
    with pytest.raises(ValueError):
        backend.api_plantilla({"contenido": PLANTILLA})


def test_se_puede_corregir_la_fila_de_encabezados_sin_volver_a_subir_el_archivo(catalogo):
    # Arriba, una fila que nombra más cosas conocidas que el encabezado.
    contenido = _csv(["ISRC", "UPC", "Género"], ["Título del tema", "Código interno", "Notas"])
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": contenido})
    assert prop["fila"] == 1
    otra = backend.api_plantilla({"id": prop["id"], "fila": 2})
    assert (otra["fila"], otra["nombre"]) == (2, "carga.csv")
    assert [c["dato"] for c in otra["columnas"]] == ["Track Title", "", ""]
    assert otra["id"] != prop["id"], "es otra propuesta: la de antes ya no se puede aplicar"
    with pytest.raises(ValueError):
        backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": {}})
    # Una fila que no sirve no se acepta, ni un valor que no es un número de fila.
    with pytest.raises(ValueError):
        backend.api_plantilla({"id": otra["id"], "fila": 40})
    assert backend.api_plantilla({"id": otra["id"], "fila": "2; rm -rf"})["fila"] == 1


def test_cambiar_el_mapeo_de_la_elegida_vuelve_con_lo_que_se_habia_elegido(catalogo):
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop, c4="Release Title", c1="")})
    de_nuevo = backend.api_plantilla({"id": prop["id"]})
    assert [c["dato"] for c in de_nuevo["columnas"]] == [
        "Release Title",
        "",
        "Track Title",
        "ISRC",
        "Release Title",
        "",
    ]
    assert {c["origen"] for c in de_nuevo["columnas"]} == {"guardado"}
    assert catalogo.plantilla is not None, "mientras se corrige, la elegida sigue siendo la de antes"


def test_quitar_la_plantilla(catalogo):
    prop = backend.api_plantilla({"contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})
    assert backend.api_plantilla_quitar({}) == {"plantilla": {"elegida": None, "recordada": None}}
    assert (catalogo.plantilla, catalogo.mapeo_guardado) == (None, None)


def test_relevar_otro_catalogo_no_saca_la_plantilla(catalogo):
    """La plantilla es de la distribuidora, no del artista: quien migra tres
    catálogos a la misma distribuidora la sube una vez."""
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})
    catalogo.guardar_catalogo([_producto(title="Nuevo", tracks=[_track(track="Tres")])], "Otra", {})
    assert backend._catalogo_actual()["plantilla"]["elegida"]["nombre"] == "carga.csv"


# ============================================================
# En el paquete
# ============================================================


def test_el_paquete_trae_la_plantilla_llena_y_la_hoja_de_siempre(catalogo):
    _listo, sin = _paquete()
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop, c4="Track Title")})
    listo, con = _paquete()
    nombre = PQ.nombre_plantilla("csv")
    F = PQ.nombres_archivos()
    assert listo["plantilla"] == nombre and set(con) - set(sin) == {nombre}
    assert con[F["ingesta"]] == sin[F["ingesta"]], "la hoja de ingesta sale igual que sin plantilla"

    filas = list(csv.reader(io.StringIO(con[nombre].decode("utf-8-sig"))))
    assert filas[:2] == [["Planilla de carga"], ENCABEZADOS], "lo de arriba y el encabezado, como estaban"
    assert filas[2:] == [
        ["Disco", UPC, "Uno", "ARAAA2000001", "Uno", MARCA],
        ["Disco", UPC, "Dos", MARCA, "Dos", MARCA],
        ["Otro", MARCA, "Tres", MARCA, "Tres", MARCA],
    ]


def test_el_paquete_lleva_solo_lo_elegido_y_sin_planillas_no_va(catalogo):
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})
    _listo, uno = _paquete(ids=["p002"])
    filas = list(csv.reader(io.StringIO(uno[PQ.nombre_plantilla("csv")].decode("utf-8-sig"))))
    assert [f[2] for f in filas[2:]] == ["Tres"]
    listo, sin_planillas = _paquete(planilla=False, portadas=True)
    assert listo["plantilla"] == "" and PQ.nombre_plantilla("csv") not in sin_planillas


def test_el_nombre_del_archivo_subido_nunca_es_una_ruta(catalogo):
    """El nombre se muestra y se escribe en el LEEME, nada más. El archivo
    lleno se llama como dice la app, y queda en la raíz del paquete."""
    hostil = "..\\..\\..\\Windows\\win.ini\n../../etc/passwd"
    prop = backend.api_plantilla({"nombre": hostil, "contenido": PLANTILLA})
    assert "\n" not in prop["nombre"]
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})
    trabajo = _terminar(
        backend.api_preparar({"ids": ["p001"], "planilla": True, "portadas": False, "audio": False})["job"]
    )
    assert trabajo.estado == "listo", trabajo.error
    with zipfile.ZipFile(_ruta_del_zip(trabajo)) as z:
        nombres = z.namelist()
    assert all(".." not in n and "\\" not in n and not n.startswith("/") for n in nombres)
    assert sum(1 for n in nombres if n.endswith("/" + PQ.nombre_plantilla("csv"))) == 1


# ============================================================
# El mapeo, en el relevamiento guardado
# ============================================================


def test_reabrir_un_relevamiento_recuerda_el_mapeo_y_subir_la_plantilla_lo_devuelve(catalogo):
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop, c4="Release Title", c3="")})
    _listo, armado = _paquete()
    guardado = armado[PQ.nombres_archivos()["instantanea"]]

    # Otra sesión: nada de la plantilla en memoria.
    backend.api_plantilla_quitar({})
    res = backend.api_abrir({"contenido": _b64(guardado)})
    assert res["plantilla"] == {"elegida": None, "recordada": {"nombre": "carga.csv"}}
    prop = backend.api_plantilla({"nombre": "carga.csv", "contenido": PLANTILLA})
    assert [c["dato"] for c in prop["columnas"]] == [
        "Release Title",
        "UPC",
        "Track Title",
        "",
        "Release Title",
        "",
    ]
    assert {c["origen"] for c in prop["columnas"]} == {"guardado"}
    # Y si no se vuelve a subir, el mapeo sigue viaje en el paquete nuevo.
    _listo, otro = _paquete()
    assert (
        INS.abrir(otro[PQ.nombres_archivos()["instantanea"]])[2]["plantilla"]
        == INS.abrir(guardado)[2]["plantilla"]
    )
    assert PQ.nombre_plantilla("csv") not in otro


def test_abrir_un_relevamiento_no_pisa_la_plantilla_elegida_en_esta_sesion(catalogo):
    prop = backend.api_plantilla({"nombre": "mia.csv", "contenido": PLANTILLA})
    backend.api_plantilla_aplicar({"id": prop["id"], "mapeo": _mapeo(prop)})
    ajeno = json.loads(INS.volcar(catalogo.productos, "Fulano", {}))
    ajeno["plantilla"] = {"nombre": "otra.csv", "mapeo": [{"encabezado": "Notas", "dato": "<script>"}]}
    res = backend.api_abrir({"contenido": _b64(json.dumps(ajeno).encode("utf-8"))})
    assert res["plantilla"]["elegida"]["nombre"] == "mia.csv"
    assert catalogo.mapeo_guardado == {"nombre": "otra.csv", "mapeo": [{"encabezado": "Notas", "dato": ""}]}


# ============================================================
# Por HTTP: las mismas defensas que el resto
# ============================================================

RUTAS = ("/api/plantilla", "/api/plantilla/aplicar", "/api/plantilla/quitar")


@pytest.fixture
def puerto():
    servidor = backend.crear_servidor(0)
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    yield servidor.server_address[1]
    servidor.shutdown()
    servidor.server_close()


def _post(puerto, ruta, cuerpo, **cabeceras):
    c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=10)
    c.request("POST", ruta, json.dumps(cuerpo), {"Content-Type": "application/json", **cabeceras})
    r = c.getresponse()
    datos = json.loads(r.read() or b"{}")
    c.close()
    return r.status, datos


@pytest.mark.parametrize("ruta", RUTAS)
def test_las_rutas_de_la_plantilla_exigen_el_token(puerto, ruta, catalogo):
    cuerpo = {"nombre": "carga.csv", "contenido": PLANTILLA}
    assert _post(puerto, ruta, cuerpo)[0] == 403, "sin token"
    assert _post(puerto, ruta, cuerpo, **{"X-App-Token": "otro"})[0] == 403, "con un token que no es"
    assert catalogo.plantilla_propuesta is None, "un pedido rechazado no deja nada cargado"


@pytest.mark.parametrize("ruta", RUTAS)
def test_las_rutas_de_la_plantilla_controlan_el_host_y_el_origen(puerto, ruta, catalogo):
    cuerpo = {"nombre": "carga.csv", "contenido": PLANTILLA}
    con_token = {"X-App-Token": backend.TOKEN}
    assert _post(puerto, ruta, cuerpo, Host="atacante.example", **con_token)[0] == 403, "rebinding de DNS"
    assert _post(puerto, ruta, cuerpo, Origin="https://atacante.example", **con_token)[0] == 403
    assert catalogo.plantilla_propuesta is None


def test_por_http_el_recorrido_entero_y_los_errores_son_400(puerto, catalogo):
    con_token = {"X-App-Token": backend.TOKEN}
    estado, prop = _post(
        puerto, "/api/plantilla", {"nombre": "carga.csv", "contenido": PLANTILLA}, **con_token
    )
    assert estado == 200 and prop["fila"] == 2
    estado, error = _post(
        puerto, "/api/plantilla/aplicar", {"id": prop["id"], "mapeo": {"0": "x"}}, **con_token
    )
    assert estado == 400 and error["error"], "un mapeo inválido se dice, no es un 500"
    estado, res = _post(
        puerto, "/api/plantilla/aplicar", {"id": prop["id"], "mapeo": _mapeo(prop)}, **con_token
    )
    assert estado == 200 and res["plantilla"]["elegida"]["con_dato"] == 4
    estado, error = _post(puerto, "/api/plantilla", {"contenido": _b64(b"PK\x03\x04roto")}, **con_token)
    assert estado == 400 and error["error"]
    estado, res = _post(puerto, "/api/plantilla/quitar", {}, **con_token)
    assert estado == 200 and res == {"plantilla": {"elegida": None, "recordada": None}}
