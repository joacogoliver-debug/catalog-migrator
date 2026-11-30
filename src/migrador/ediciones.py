"""
Lo que el usuario sabe y ninguna fuente pública trae.

Hasta acá la app era de sólo lectura: mostraba lo que encontró y, para todo lo
demás, mandaba a completar una planilla. Pero quien migra un catálogo casi
siempre tiene más datos que YouTube y Deezer juntos: el ISRC que le pasó su
distribuidora, el UPC que figura en un contrato, el género de su propio disco.
Sin dónde ponerlos, cada uno de esos datos se tipeaba en un Excel de
trescientas filas, después de armado el paquete, y la validación ya no los
miraba.

Este módulo es ese lugar. Cinco cosas se pueden cambiar, y todas quedan
dichas como lo que son:

  - **Un ISRC o un UPC.** Se valida el formato antes de aceptarlo (un código
    mal tipeado se rechaza acá, no en la ingesta), queda marcado como `manual`
    y se guarda el que había, para poder volver atrás.
  - **Los campos a completar** de la hoja de ingesta: género, idioma, explicit,
    línea ©, territorios, idioma de la letra. Se cargan una vez para todo el
    catálogo o para los productos elegidos.
  - **La elección entre candidatos**, cuando el relevamiento encontró dos
    grabaciones posibles y no eligió (ver `completitud.completar_isrc`).
  - **Lo que la validación marca y la app no dejaba arreglar**: el título de
    un release o de un tema, la fecha de lanzamiento y el sello. La validación
    decía «falta el sello» o «el título trae ruido» y la única salida era
    arreglarlo en la planilla, después de armado el paquete, donde ya nadie
    volvía a validar. Se guarda lo que había, para deshacer.
  - **El orden de los temas.** Cuando el orden es estimado, quien conoce el
    disco lo confirma como está o mueve los temas a su lugar.

Nada de esto es «inventar metadata»: lo escribe quien conoce el catálogo, y la
hoja y la validación dicen que salió de ahí.

Los productos se modifican en el lugar, igual que hacen `portadas` y `audio`.
No se importa nada que toque la red.
"""

import re
from collections.abc import Mapping
from datetime import date

from . import evidencia
from .contratos import CAMPOS_A_COMPLETAR, Producto, Track
from .i18n import T
from .productos import SIN_ALBUM, asignar_carpetas
from .texto import sin_acentos
from .validar import isrc_valido, upc_valido

# Un dato de éstos es una palabra o una línea, no un texto: el tope evita que
# un pegado accidental termine en trescientas celdas.
LARGO_MAX_DATO = 200
_RE_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


class EdicionInvalida(ValueError):
    """Lo que se quiso cargar no se puede aceptar. El mensaje es para mostrar."""


def _producto(productos: list[Producto], product_id) -> Producto:
    for p in productos:
        if p["product_id"] == product_id:
            return p
    raise EdicionInvalida(T("edi.producto_no_existe"))


def _track(p: Producto, indice) -> Track:
    try:
        i = int(indice)
    except (TypeError, ValueError):
        raise EdicionInvalida(T("edi.track_no_existe")) from None
    if not 0 <= i < len(p["tracks"]):
        raise EdicionInvalida(T("edi.track_no_existe"))
    return p["tracks"][i]


def normalizar_isrc(isrc) -> str:
    """El ISRC como lo pide la ingesta: en mayúsculas, sin guiones ni espacios."""
    return re.sub(r"[\s\-]", "", str(isrc or "")).upper()


def normalizar_upc(upc) -> str:
    return re.sub(r"[\s\-]", "", str(upc or ""))


def poner_isrc(productos: list[Producto], product_id, indice, isrc, nivel=evidencia.MANUAL) -> Track:
    """Le pone a un tema el ISRC que escribió el usuario.

    Con el código vacío se deshace el cambio: vuelve el que había antes, con el
    nivel que le corresponda. Levanta `EdicionInvalida` si el formato no es el
    de un ISRC, que es el motivo de rechazo más común de una hoja de ingesta.
    """
    p = _producto(productos, product_id)
    t = _track(p, indice)
    limpio = normalizar_isrc(isrc)
    if not limpio:
        return restaurar_isrc(productos, product_id, indice)
    if not isrc_valido(limpio):
        raise EdicionInvalida(T("edi.isrc_invalido", isrc=str(isrc).strip()[:40]))
    if "isrc_previo" not in t:
        # Todo lo que hace falta para dejarlo como estaba, nivel incluido: un
        # código confirmado que se cambia y se restaura vuelve confirmado.
        t["isrc_previo"] = {
            "isrc": t.get("isrc") or "",
            "isrc_como": t.get("isrc_como") or "",
            "isrc_nivel": t.get("isrc_nivel") or "",
            "match": t.get("match") or "",
            "isrc_respaldo": t.get("isrc_respaldo") or "",
        }
    # El respaldo era del código anterior, no de éste.
    t.pop("isrc_respaldo", None)
    t["isrc"], t["isrc_nivel"], t["isrc_como"] = limpio, nivel, nivel
    evidencia.contar_sin_confirmar(p)
    return t


def restaurar_isrc(productos: list[Producto], product_id, indice) -> Track:
    """Vuelve al ISRC que encontró el relevamiento, si se lo había cambiado."""
    p = _producto(productos, product_id)
    t = _track(p, indice)
    previo = t.pop("isrc_previo", None)
    if previo is not None:
        t["isrc"], t["match"] = previo["isrc"], previo["match"]
        for clave in ("isrc_como", "isrc_nivel", "isrc_respaldo"):
            if previo.get(clave):
                t[clave] = previo[clave]
            else:
                t.pop(clave, None)
    evidencia.contar_sin_confirmar(p)
    return t


def poner_upc(productos: list[Producto], product_id, upc, nivel=evidencia.MANUAL) -> Producto:
    """Le pone a un producto el UPC que escribió el usuario.

    Se valida el largo y el dígito verificador. La carpeta del producto lleva
    el UPC en el nombre, así que se vuelven a asignar las carpetas.
    """
    p = _producto(productos, product_id)
    limpio = normalizar_upc(upc)
    if not limpio:
        return restaurar_upc(productos, product_id)
    ok, motivo = upc_valido(limpio)
    if not ok:
        raise EdicionInvalida(T("edi.upc_invalido", upc=str(upc).strip()[:40], motivo=motivo))
    if "upc_previo" not in p:
        p["upc_previo"] = {
            "upc": p.get("upc") or "",
            "upc_nivel": p.get("upc_nivel") or "",
            "upc_respaldo": p.get("upc_respaldo") or "",
        }
    p.pop("upc_respaldo", None)
    p["upc"], p["upc_nivel"] = limpio, nivel
    asignar_carpetas(productos)
    return p


def restaurar_upc(productos: list[Producto], product_id) -> Producto:
    """Vuelve al UPC que encontró el relevamiento, si se lo había cambiado."""
    p = _producto(productos, product_id)
    previo = p.pop("upc_previo", None)
    if previo is not None:
        p["upc"] = previo["upc"]
        for clave in ("upc_nivel", "upc_respaldo"):
            if previo.get(clave):
                p[clave] = previo[clave]
            else:
                p.pop(clave, None)
        asignar_carpetas(productos)
    return p


def limpiar_dato(valor) -> str:
    """Un dato cargado a mano, listo para una celda: sin saltos de línea ni
    caracteres de control, sin espacios de más y con el largo acotado."""
    texto = _RE_CONTROL.sub(" ", str(valor or ""))
    return re.sub(r"\s+", " ", texto).strip()[:LARGO_MAX_DATO].strip()


def poner_datos(productos: list[Producto], ids, datos: Mapping[str, object]) -> int:
    """Carga los campos a completar en los productos de `ids`.

    `datos` trae sólo los campos que se quieren cambiar: clave -> valor. Un
    valor vacío borra el campo, que vuelve a <<COMPLETAR>>. Las claves que no
    son de `CAMPOS_A_COMPLETAR` se rechazan: por acá no se cambia un título ni
    un sello. Devuelve cuántos productos se tocaron.
    """
    ajenas = sorted(set(datos) - set(CAMPOS_A_COMPLETAR))
    if ajenas:
        raise EdicionInvalida(T("edi.campo_desconocido", campo=", ".join(ajenas)[:80]))
    elegidos = set(ids or [])
    tocados = 0
    for p in productos:
        if p["product_id"] not in elegidos:
            continue
        propios = dict(p.get("datos") or {})
        for clave, valor in datos.items():
            limpio = limpiar_dato(valor)
            if limpio:
                propios[clave] = limpio
            else:
                propios.pop(clave, None)
        if propios:
            p["datos"] = propios
        else:
            p.pop("datos", None)
        tocados += 1
    return tocados


def dato(p: Producto, columna) -> str:
    """Lo que el usuario cargó para esa columna de la hoja, o ""."""
    datos = p.get("datos") or {}
    for clave, col in CAMPOS_A_COMPLETAR.items():
        if col == columna:
            return datos.get(clave, "")
    return ""


def sugerir_linea_c(p: Producto) -> str:
    """Una línea © armada con el año y el titular de la línea ℗, como sugerencia.

    No se carga sola: en un independiente el titular de la obra y el de la
    grabación suelen ser el mismo, pero no siempre, y decidirlo es de quien
    firma. La interfaz la ofrece para aceptarla con un clic.
    """
    anio, titular = p.get("release_year") or "", (p.get("label") or "").strip()
    if not anio or not titular:
        return ""
    return f"© {anio} {titular}"


# ============================================================
# Título, fecha y sello
# ============================================================

# Lo que se puede corregir además de los códigos. Es una lista cerrada: por
# acá no se cambia la distribuidora (es un dato del relevamiento, y de él sale
# todo lo de «está en dos distribuidoras») ni el tipo de producto.
CAMPOS_DE_PRODUCTO = ("title", "release_date", "label")
CAMPOS_DE_TEMA = ("track",)

_RE_FECHA_ISO = re.compile(r"(\d{4})-(\d{1,2})-(\d{1,2})")
_RE_FECHA_DMA = re.compile(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})")
_RE_ANIO = re.compile(r"\d{4}")


def normalizar_fecha(valor) -> tuple[str, int]:
    """La fecha que escribió el usuario, como (AAAA-MM-DD, año).

    Se acepta como la escribe cada uno: `2019-03-08`, `8/3/2019` (día primero,
    que es como se escribe acá) o sólo el año, `2019`, cuando el día no se
    sabe: en ese caso la fecha queda vacía, y la hoja la sigue pidiendo. Una
    fecha que no existe en el calendario se rechaza; una que existe pero es
    absurda la marca la validación, que para eso ya tiene sus reglas.
    """
    texto = str(valor or "").strip()
    if _RE_ANIO.fullmatch(texto):
        anio = int(texto)
        if not 1000 <= anio <= 9999:
            raise EdicionInvalida(T("edi.fecha_invalida", fecha=texto[:40]))
        return "", anio
    m = _RE_FECHA_ISO.fullmatch(texto)
    if m:
        a, mes, d = (int(x) for x in m.groups())
    else:
        m = _RE_FECHA_DMA.fullmatch(texto)
        if not m:
            raise EdicionInvalida(T("edi.fecha_invalida", fecha=texto[:40]))
        d, mes, a = (int(x) for x in m.groups())
    try:
        fecha = date(a, mes, d)
    except ValueError:
        raise EdicionInvalida(T("edi.fecha_invalida", fecha=texto[:40])) from None
    return fecha.isoformat(), fecha.year


def _es_single_suelto(p: Producto) -> bool:
    """Un tema solo, sin álbum: el título del producto ES el del tema."""
    ts = p["tracks"]
    return len(ts) == 1 and (ts[0].get("album") or SIN_ALBUM) == SIN_ALBUM


def _guardar_previo(donde, campo, valor):
    previo = dict(donde.get("previo") or {})
    if campo not in previo:
        previo[campo] = "" if valor is None else str(valor)
        donde["previo"] = previo


def _olvidar_previo(donde, campo):
    previo = dict(donde.get("previo") or {})
    previo.pop(campo, None)
    if previo:
        donde["previo"] = previo
    else:
        donde.pop("previo", None)


def _poner_texto(donde, campo, valor: str):
    """Pone un texto y recuerda el que había. Si se vuelve a escribir el
    original, no queda nada marcado: no es una corrección."""
    original = (donde.get("previo") or {}).get(campo)
    if original is not None and valor == original:
        donde[campo] = original
        _olvidar_previo(donde, campo)
        return
    if valor == (donde.get(campo) or ""):
        return
    _guardar_previo(donde, campo, donde.get(campo) or "")
    donde[campo] = valor


def _restaurar_texto(donde, campo):
    previo = donde.get("previo") or {}
    if campo in previo:
        donde[campo] = previo[campo]
        _olvidar_previo(donde, campo)


def _restaurar_fecha(p: Producto):
    previo = p.get("previo") or {}
    if "release_date" not in previo:
        return
    p["release_date"] = previo["release_date"]
    anio = previo.get("release_year", "")
    p["release_year"] = int(anio) if anio.isdigit() else ""
    if previo.get("fecha_fuente"):
        p["fecha_fuente"] = previo["fecha_fuente"]
    for clave in ("release_date", "release_year", "fecha_fuente"):
        _olvidar_previo(p, clave)


def _poner_fecha(p: Producto, valor):
    fecha, anio = normalizar_fecha(valor)
    previo = p.get("previo") or {}
    if (
        "release_date" in previo
        and fecha == previo["release_date"]
        and str(anio) == previo.get("release_year")
    ):
        _restaurar_fecha(p)
        return
    if fecha == (p.get("release_date") or "") and anio == p.get("release_year"):
        return
    # La fecha, el año y de dónde había salido van juntos: deshacer devuelve
    # los tres, y una fecha que era «de Deezer» deja de serlo al escribirla.
    _guardar_previo(p, "release_date", p.get("release_date") or "")
    _guardar_previo(p, "release_year", p.get("release_year") or "")
    _guardar_previo(p, "fecha_fuente", p.get("fecha_fuente") or "")
    p["release_date"], p["release_year"] = fecha, anio
    p.pop("fecha_fuente", None)


def poner_campo(productos: list[Producto], product_id, campo, valor, indice=None) -> Producto:
    """Corrige el título, la fecha o el sello de un producto, o el título de
    un tema (con `indice`). Con el valor vacío se deshace la corrección.

    Lo que había queda guardado en `previo`, en el producto o en el tema. En
    un single suelto el título del producto y el del tema son el mismo dato:
    corregir uno corrige el otro, y deshacer uno deshace el otro.
    """
    p = _producto(productos, product_id)
    if indice is None:
        if campo not in CAMPOS_DE_PRODUCTO:
            raise EdicionInvalida(T("edi.campo_desconocido", campo=str(campo)[:80]))
        t = None
    else:
        if campo not in CAMPOS_DE_TEMA:
            raise EdicionInvalida(T("edi.campo_desconocido", campo=str(campo)[:80]))
        t = _track(p, indice)
    limpio = limpiar_dato(valor)
    if not limpio:
        return restaurar_campo(productos, product_id, campo, indice)

    if campo == "release_date":
        _poner_fecha(p, limpio)
    elif campo == "label":
        _poner_texto(p, "label", limpio)
    else:
        # Un título. Si es un single suelto, van los dos a la vez.
        juntos = _es_single_suelto(p) and p.get("title") == p["tracks"][0].get("track")
        if t is None:
            _poner_texto(p, "title", limpio)
            if juntos:
                _poner_texto(p["tracks"][0], "track", limpio)
        else:
            _poner_texto(t, "track", limpio)
            if juntos:
                _poner_texto(p, "title", limpio)
    # La carpeta lleva el año y el título.
    asignar_carpetas(productos)
    return p


def restaurar_campo(productos: list[Producto], product_id, campo, indice=None) -> Producto:
    """Vuelve al título, la fecha o el sello que trajo el relevamiento."""
    p = _producto(productos, product_id)
    if indice is None and campo not in CAMPOS_DE_PRODUCTO:
        raise EdicionInvalida(T("edi.campo_desconocido", campo=str(campo)[:80]))
    if indice is not None and campo not in CAMPOS_DE_TEMA:
        raise EdicionInvalida(T("edi.campo_desconocido", campo=str(campo)[:80]))
    if campo == "release_date":
        _restaurar_fecha(p)
    elif campo == "label":
        _restaurar_texto(p, "label")
    else:
        juntos = _es_single_suelto(p) and p.get("title") == p["tracks"][0].get("track")
        if indice is None:
            _restaurar_texto(p, "title")
            if juntos:
                _restaurar_texto(p["tracks"][0], "track")
        else:
            _restaurar_texto(_track(p, indice), "track")
            if juntos:
                _restaurar_texto(p, "title")
    asignar_carpetas(productos)
    return p


# ============================================================
# El orden de los temas
# ============================================================


def _lugares(p: Producto) -> list[tuple[int | None, int | None]]:
    """Los lugares del producto, en orden: (disco, número) de cada posición.

    Mover un tema no inventa números: los lugares son los que hay, y los temas
    cambian de lugar entre sí. Así un disco doble sigue siendo doble, y un
    orden estimado (1, 2, 3…) sigue numerado de corrido.
    """
    lugares: list[tuple[int | None, int | None]] = [
        (t.get("disc_number"), t.get("track_number")) for t in p["tracks"]
    ]
    if any(n is None for _d, n in lugares):
        return [(None, i) for i in range(1, len(lugares) + 1)]
    return lugares


def _ocupar(p: Producto, lugares):
    for t, (disco, numero) in zip(p["tracks"], lugares, strict=True):
        if numero is None:
            t.pop("track_number", None)
        else:
            t["track_number"] = numero
        if disco:
            t["disc_number"] = disco
        else:
            t.pop("disc_number", None)


def _recordar_orden(p: Producto):
    if "orden_previo" in p:
        return
    p["orden_previo"] = {
        "sin_confirmar": bool(p.get("order_unconfirmed")),
        "orden_como": p.get("orden_como") or "",
        # Los lugares tal como estaban, también si a alguno le faltaba el
        # número (un archivo armado a mano): deshacer vuelve a eso, no a una
        # numeración de corrido que el relevamiento nunca dijo.
        "lugares": [[t.get("disc_number"), t.get("track_number")] for t in p["tracks"]],
    }
    for i, t in enumerate(p["tracks"]):
        t["lugar_previo"] = i


def mover_tema(productos: list[Producto], product_id, indice, hacia) -> Producto:
    """Sube (`hacia` -1) o baja (+1) un tema un lugar.

    El orden pasa a ser el que dijo el usuario: deja de ser estimado, y queda
    dicho que se confirmó a mano. Mover el primero hacia arriba o el último
    hacia abajo no hace nada.
    """
    p = _producto(productos, product_id)
    _track(p, indice)
    i = int(indice)
    try:
        paso = int(hacia)
    except (TypeError, ValueError):
        raise EdicionInvalida(T("edi.track_no_existe")) from None
    if paso not in (-1, 1):
        raise EdicionInvalida(T("edi.track_no_existe"))
    j = i + paso
    if not 0 <= j < len(p["tracks"]):
        return p
    lugares = _lugares(p)
    _recordar_orden(p)
    # Una lista nueva, puesta de una vez: quien esté leyendo el catálogo en
    # otro hilo ve el orden de antes o el de después, nunca un tema repetido.
    ts = list(p["tracks"])
    ts[i], ts[j] = ts[j], ts[i]
    p["tracks"] = ts
    _ocupar(p, lugares)
    p["order_unconfirmed"], p["orden_como"] = False, evidencia.MANUAL
    return p


def confirmar_orden(productos: list[Producto], product_id) -> Producto:
    """El orden estimado está bien: lo dice quien conoce el disco."""
    p = _producto(productos, product_id)
    if not p.get("order_unconfirmed"):
        return p
    _recordar_orden(p)
    p["order_unconfirmed"], p["orden_como"] = False, evidencia.MANUAL
    return p


def restaurar_orden(productos: list[Producto], product_id) -> Producto:
    """Vuelve al orden que trajo el relevamiento, estimado o no."""
    p = _producto(productos, product_id)
    previo = p.pop("orden_previo", None)
    if previo is None:
        return p
    lugares = _lugares(p)
    originales = previo.get("lugares")
    if isinstance(originales, list) and len(originales) == len(lugares):
        lugares = [(disco, numero) for disco, numero in originales]
    # Un tema sin lugar anterior no debería existir; si aparece, va al final y
    # no rompe nada.
    # `sorted` y no `.sort()`: ordenar en el lugar deja la lista vacía
    # mientras ordena, y otro hilo podía ver el producto sin temas.
    p["tracks"] = sorted(p["tracks"], key=lambda t: t.get("lugar_previo", len(lugares)))
    for t in p["tracks"]:
        t.pop("lugar_previo", None)
    _ocupar(p, lugares)
    p["order_unconfirmed"] = bool(previo.get("sin_confirmar"))
    if previo.get("orden_como"):
        p["orden_como"] = str(previo["orden_como"])
    else:
        p.pop("orden_como", None)
    return p


def clave_de_columna(columna) -> str:
    """La clave interna de una columna de la hoja, sin acentos ni mayúsculas."""
    return re.sub(r"[^a-z0-9]+", "_", sin_acentos(columna).lower()).strip("_")
