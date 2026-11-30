"""
La planilla de carga que pide la distribuidora nueva, llena con el catálogo.

Por qué existe. La hoja de ingesta trae las columnas que casi todas las
distribuidoras aceptan o mapean, y «casi todas» era la respuesta entera a «¿y
con la mía funciona?». Cada distribuidora pide su propia planilla: sus
columnas, en su orden, con sus nombres. Pasar la hoja de ingesta a esa planilla
era otra vez copiar y pegar columna por columna, que es el trabajo que la app
vino a sacar.

Qué hace. El usuario sube la plantilla vacía que le dio su distribuidora (xlsx
o CSV). La app encuentra la fila de encabezados, propone a qué dato del
catálogo corresponde cada columna (`leer`, `proponer`), y con el mapeo que el
usuario deja elegido arma el mismo archivo con una fila por tema (`llenar`):
las mismas columnas, en el mismo orden, y sin tocar lo que la plantilla traía
arriba.

Tres reglas, que son las del resto de la app:

  - **Los valores salen de la hoja de ingesta** (`paquete.filas_ingesta`), no
    de otro cálculo: la plantilla y la hoja no pueden decir cosas distintas.
    Un «dato» es, por eso, el nombre de una columna de esa hoja.
  - **Lo que no se reconoce con seguridad no se mapea solo.** «Title» puede ser
    el del tema o el del disco, y «Artist» el del release o el del tema: se
    ofrecen los dos y elige una persona. Una columna mal mapeada sale llena y
    nadie la mira; una sin mapear sale marcada.
  - **Lo que no tenemos va en <<COMPLETAR>>**, nunca vacío ni inventado. Una
    columna sin dato lleva la marca en todas sus filas.

Y una cuarta, que es de este módulo: **los valores no se traducen al
vocabulario de la plantilla.** Si la plantilla pide «Album» y la app tiene
«album», o pide las fechas en otro orden, va lo que la app tiene y se dice:
adivinar la palabra que espera cada distribuidora es inventar metadata. Cuando
la plantilla declara la lista de valores que admite una columna, se lee y se
avisa qué quedó afuera (`fuera_de_lista`).

No se afirma compatibilidad con ninguna distribuidora: se llena la planilla
que el usuario trae.

No importa nada que toque la red. La plantilla es un dato de afuera, igual que
la planilla de códigos: se lee con topes, y nada de lo que trae se ejecuta ni
se usa como ruta.
"""

import csv
import io
import re
import warnings
import zipfile
from copy import copy
from typing import Any

from . import importar as IMP
from . import paquete as PQ
from .contratos import (
    ArchivoDelPaquete,
    ColumnaPlantilla,
    MapeoGuardado,
    PlantillaElegida,
    PlantillaLeida,
    Producto,
)
from .i18n import T
from .texto import comparable

# Lo que se puede poner en una columna: las de la hoja de ingesta, con sus
# nombres. No se traducen, por lo mismo que en la hoja (son nombres de campo).
DATOS: tuple[str, ...] = tuple(PQ.COLUMNAS_INGESTA)

MAX_BYTES = IMP.MAX_BYTES
# Una plantilla es una fila de encabezados y, a lo sumo, unas hojas de
# instrucciones o de listas. A diferencia de la planilla de códigos, ésta se
# abre entera en memoria (para conservar su formato al escribirla), así que el
# tope de lo descomprimido es más bajo.
MAX_DESCOMPRIMIDO = 16 * 1024 * 1024
# Cuántos valores de una lista desplegable se muestran, y de qué largo.
MAX_VALORES = 60
LARGO_VALOR = 80
LARGO_ENCABEZADO = 200

# Los datos que en la hoja de ingesta pueden ir vacíos queriendo decir algo: no
# hay más artistas en la línea de YouTube. En cualquier otro, vacío es «no lo
# tenemos», y en la plantilla va marcado.
_VACIO_ES_UN_DATO = frozenset({"Additional Artists"})
# Los que se saben recién al armar el paquete (si va el audio, si se consiguió
# la portada): en la muestra que se le enseña al usuario no se adelantan.
DEL_PAQUETE: tuple[str, ...] = ("Audio File", "Cover File", "Source Quality")
# Los que llevan un valor con vocabulario o formato propio de la app, que la
# plantilla puede pedir de otra manera. No se traducen: se avisa.
CON_VOCABULARIO: tuple[str, ...] = (
    "Release Type",
    "Explicit",
    "Release Date",
    "Original Release Date",
    "Duration",
    "Genre",
    "Language",
    "Lyrics Language",
    "Territories",
)


class PlantillaInvalida(IMP.ArchivoInvalido):
    """La plantilla no se puede leer o no se puede llenar. Para mostrar."""


# ============================================================
# Reconocer las columnas
# ============================================================

# De los campos que `importar` ya sabe reconocer, a la columna de la hoja de
# ingesta que los lleva. «version» no está: la app no la tiene como dato
# aparte, va adentro del título.
_DE_IMPORTAR = {
    "isrc": "ISRC",
    "upc": "UPC",
    "track": "Track Title",
    "album": "Release Title",
    "duracion": "Duration",
    "numero": "Track Number",
}

# Cómo se llaman, en castellano y en inglés, las columnas que `importar` no
# necesitaba conocer. Ya normalizadas con `comparable`. Acá va sólo lo que no
# deja dudas; lo que puede ser dos cosas está en `_DUDOSOS`.
_NOMBRES: dict[str, tuple[str, ...]] = {
    "Release Title": ("titulo del disco", "nombre del lanzamiento", "nombre del release", "nombre del disco"),
    "Release Artist": (
        "album artist",
        "release artists",
        "album artists",
        "product artist",
        "artista del album",
        "artista del lanzamiento",
        "artista del release",
        "artista del disco",
    ),
    "Track Artist": (
        "track artists",
        "song artist",
        "artista del track",
        "artista del tema",
        "artista de la cancion",
        "artista de la pista",
    ),
    "Additional Artists": ("additional artist", "other artists", "artistas adicionales", "otros artistas"),
    "Release Type": (
        "product type",
        "album type",
        "release format",
        "tipo de lanzamiento",
        "tipo de release",
        "tipo de producto",
        "tipo de album",
        "formato del lanzamiento",
    ),
    "Release Date": ("fecha de lanzamiento", "fecha del lanzamiento"),
    "Original Release Date": (
        "original date",
        "orig release date",
        "fecha original",
        "fecha de lanzamiento original",
        "fecha original de lanzamiento",
        "fecha de publicacion original",
    ),
    "Label": (
        "label name",
        "record label",
        "imprint",
        "sello",
        "sello discografico",
        "nombre del sello",
        "discografica",
    ),
    "P Line": (
        "pline",
        "p copyright",
        "p copyright line",
        "phonographic copyright",
        "sound recording copyright",
        "linea p",
        "copyright p",
        "copyright fonografico",
    ),
    "C Line": ("cline", "c copyright", "c copyright line", "copyright line", "linea c", "copyright c"),
    "Genre": (
        "genero",
        "primary genre",
        "main genre",
        "genero principal",
        "genero musical",
    ),
    "Language": (
        "metadata language",
        "release language",
        "album language",
        "title language",
        "idioma del lanzamiento",
        "idioma del release",
        "idioma del album",
        "idioma de los metadatos",
        "idioma del titulo",
    ),
    "Lyrics Language": (
        "lyric language",
        "language of lyrics",
        "audio language",
        "track language",
        "idioma de la letra",
        "idioma de las letras",
        "idioma del audio",
        "idioma del tema",
    ),
    "Territories": (
        "territory",
        "territorios",
        "territorio",
        "countries",
        "paises",
        "delivery territories",
        "sales territories",
    ),
    "Disc Number": (
        "disc no",
        "disc num",
        "disc",
        "volume",
        "volume number",
        "volumen",
        "cd number",
        "numero de disco",
        "nro de disco",
        # «Nº de disco» y «N° de disco»: el signo se pierde al normalizar.
        "n de disco",
        "no de disco",
    ),
    "Track Number": (
        "track position",
        "track sequence",
        "numero de pista",
        "nro de pista",
        "numero de tema",
        "nro de tema",
        "n de pista",
        "no de pista",
        "n de track",
        "n de tema",
    ),
    "Track Title": ("titulo de la pista", "nombre del tema", "nombre de la pista"),
    "Explicit": (
        "explicito",
        "explicit content",
        "explicit lyrics",
        "parental advisory",
        "parental warning",
        "advisory",
        "contenido explicito",
        "letra explicita",
    ),
    "Composer": ("composers", "compositor", "compositores", "music by", "compositor de la musica"),
    "Lyricist": ("lyricists", "letrista", "letristas", "lyrics by", "autor de la letra"),
    "Producer": ("producers", "productor", "productores", "produced by"),
    "Publisher": ("publishers", "music publisher", "publishing", "editorial", "editoriales", "editora"),
    "Audio File": (
        "audio filename",
        "audio file name",
        "track file",
        "track filename",
        "archivo de audio",
        "nombre del archivo de audio",
    ),
    "Cover File": (
        "cover filename",
        "cover file name",
        "artwork file",
        "artwork filename",
        "cover art file",
        "archivo de portada",
        "archivo de tapa",
        "archivo de la portada",
    ),
    "YouTube URL": ("youtube link", "youtube", "link de youtube", "url de youtube", "enlace de youtube"),
}

# Los encabezados que pueden ser más de un dato, o que se parecen a uno sin
# serlo del todo. No se mapean solos: se ofrecen los candidatos y elige el
# usuario. Los que nombran un solo candidato son «probablemente eso»:
# «Featuring» puede ser «Additional Artists», pero la app no sabe si los demás
# artistas de un tema son invitados o coprincipales.
_TITULO = ("Track Title", "Release Title")
_ARTISTA = ("Release Artist", "Track Artist")
_NUMERO = ("Track Number", "Disc Number")
_IDIOMA = ("Language", "Lyrics Language")
_AUTOR = ("Composer", "Lyricist")
_ARCHIVO = ("Audio File", "Cover File")
_DUDOSOS: dict[str, tuple[str, ...]] = {
    **dict.fromkeys(("title", "titulo", "nombre", "name"), _TITULO),
    **dict.fromkeys(("pista",), ("Track Title", "Track Number")),
    **dict.fromkeys(("disco",), ("Release Title", "Disc Number")),
    **dict.fromkeys(
        (
            "artist",
            "artists",
            "artista",
            "artistas",
            "artist name",
            "nombre del artista",
            "primary artist",
            "primary artists",
            "main artist",
            "display artist",
            "artista principal",
        ),
        _ARTISTA,
    ),
    **dict.fromkeys(
        (
            "featuring",
            "featuring artist",
            "featuring artists",
            "featured artist",
            "featured artists",
            "feat",
            "ft",
            "artista invitado",
            "artistas invitados",
            "invitados",
        ),
        ("Additional Artists",),
    ),
    **dict.fromkeys(("number", "numero", "nro", "no", "num", "n"), _NUMERO),
    **dict.fromkeys(("language", "idioma", "lenguaje", "lengua"), _IDIOMA),
    **dict.fromkeys(("date", "fecha"), ("Release Date", "Original Release Date")),
    **dict.fromkeys(
        ("street date", "sale start date", "sales start date", "digital release date", "fecha de salida"),
        ("Release Date",),
    ),
    **dict.fromkeys(("type", "tipo", "format", "formato"), ("Release Type",)),
    **dict.fromkeys(("time", "tiempo"), ("Duration",)),
    **dict.fromkeys(("copyright", "derechos"), ("C Line", "P Line")),
    **dict.fromkeys(("writer", "writers", "songwriter", "songwriters", "author", "autor", "autores"), _AUTOR),
    **dict.fromkeys(
        ("file", "file name", "filename", "archivo", "nombre del archivo", "nombre de archivo"), _ARCHIVO
    ),
    **dict.fromkeys(("artwork", "cover", "cover art", "portada", "tapa"), ("Cover File",)),
    **dict.fromkeys(("audio",), ("Audio File",)),
}


def _tablas() -> tuple[dict[str, str], dict[str, tuple[str, ...]]]:
    """(lo seguro, lo dudoso): de un encabezado normalizado a su dato, o a sus
    candidatos. Un nombre que dos datos reclaman es dudoso sin que nadie lo
    anote: «track» es el título en una lista de `importar` y el número en otra."""
    de: dict[str, list[str]] = {}

    def sumar(nombre: str, dato: str) -> None:
        lista = de.setdefault(nombre, [])
        if dato not in lista:
            lista.append(dato)

    for dato in DATOS:
        sumar(comparable(dato), dato)
    for campo, dato in _DE_IMPORTAR.items():
        for nombre in IMP._SINONIMOS[campo]:
            sumar(nombre, dato)
    for dato, nombres in _NOMBRES.items():
        for nombre in nombres:
            sumar(nombre, dato)
    seguros = {n: datos[0] for n, datos in de.items() if len(datos) == 1 and n not in _DUDOSOS}
    dudosos = {n: tuple(datos) for n, datos in de.items() if len(datos) > 1}
    dudosos.update(_DUDOSOS)
    return seguros, dudosos


_SEGUROS, _DUDAS = _tablas()

# El asterisco de «obligatorio» y la aclaración entre paréntesis no son parte
# del nombre de la columna: «Release Title*» y «UPC (if available)».
_RE_ACLARACION = re.compile(r"[(\[][^)\]]*[)\]]")


def _limpio(encabezado: str) -> str:
    sin = comparable(_RE_ACLARACION.sub(" ", encabezado or ""))
    return sin or comparable(encabezado or "")


def que_es(encabezado: str) -> tuple[str, list[str]]:
    """A qué dato corresponde un encabezado: (el seguro, los candidatos).

    Uno de los dos viene vacío, o los dos: «UPC» da ("UPC", []), «Title» da
    ("", ["Track Title", "Release Title"]) y «Catalog Number» da ("", []).
    """
    nombre = _limpio(encabezado)
    if nombre in _SEGUROS:
        return _SEGUROS[nombre], []
    return "", list(_DUDAS.get(nombre, ()))


def _reconocer(fila: list[str]) -> dict[int, str]:
    """Las celdas de una fila que nombran algo conocido, seguro o dudoso. Es
    lo que `importar.fila_de_encabezado` cuenta para elegir el encabezado."""
    out: dict[int, str] = {}
    for i, celda in enumerate(fila):
        if celda:
            seguro, candidatos = que_es(celda)
            if seguro or candidatos:
                out[i] = seguro or candidatos[0]
    return out


def proponer(encabezados: list[str], guardado: MapeoGuardado | None = None) -> list[ColumnaPlantilla]:
    """Las columnas de la plantilla, cada una con el dato que se propone.

    `encabezados` es la fila tal como está, con sus celdas vacías: una celda
    vacía no es una columna y no se toca. Con `guardado`, lo que el usuario
    ya había elegido para un encabezado manda sobre lo que se reconozca, hasta
    cuando había elegido «no la tengo».
    """
    columnas: list[ColumnaPlantilla] = []
    for i, h in enumerate(encabezados):
        if not (h or "").strip():
            continue
        seguro, candidatos = que_es(h)
        columnas.append(
            {
                "indice": i,
                "encabezado": h.strip()[:LARGO_ENCABEZADO],
                "dato": seguro,
                "origen": "encabezado" if seguro else "",
                "candidatos": candidatos,
                "con_lista": False,
                "valores": [],
            }
        )
    # El mismo dato reconocido en dos columnas («UPC» y «EAN», o dos «Title»):
    # ya no es seguro cuál lo lleva, y no se le pone a ninguna.
    for dato in {c["dato"] for c in columnas if c["dato"]}:
        mismas = [c for c in columnas if c["dato"] == dato]
        if len(mismas) > 1:
            for c in mismas:
                c["dato"], c["origen"], c["candidatos"] = "", "", [dato]
    if guardado:
        # Por encabezado y en orden: si hay dos columnas que se llaman igual,
        # la primera guardada es la de la primera.
        elegidos: dict[str, list[str]] = {}
        for entrada in guardado["mapeo"]:
            dato = entrada["dato"] if entrada["dato"] in DATOS else ""
            elegidos.setdefault(comparable(entrada["encabezado"]), []).append(dato)
        for c in columnas:
            cola = elegidos.get(comparable(c["encabezado"]))
            if cola:
                c["dato"], c["origen"] = cola.pop(0), "guardado"
    return columnas


# ============================================================
# Leer la plantilla
# ============================================================


def _revisar_xlsx(datos: bytes) -> None:
    """Lo que hay que saber de un xlsx antes de abrirlo entero."""
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            if sum(i.file_size for i in z.infolist()) > MAX_DESCOMPRIMIDO:
                raise PlantillaInvalida(T("pla.muy_grande"))
            # Un libro con macros (.xlsm) se puede leer, pero al escribirlo las
            # macros se pierden, y una plantilla que las trae suele depender
            # de ellas. Mejor decirlo acá que entregar un archivo que no anda.
            if any(i.filename.lower().endswith("vbaproject.bin") for i in z.infolist()):
                raise PlantillaInvalida(T("pla.con_macros"))
    except zipfile.BadZipFile:
        raise PlantillaInvalida(T("imp.no_se_lee")) from None


def _abrir_libro(datos: bytes) -> tuple[Any, list[str]]:
    """El libro entero, con su formato, y lo que openpyxl avisó que no va a
    conservar. No se evalúa nada: las fórmulas de la plantilla quedan como
    fórmulas, tal como estaban."""
    from openpyxl import load_workbook

    try:
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter("always")
            libro = load_workbook(io.BytesIO(datos))
    except Exception:  # noqa: BLE001 (openpyxl levanta de todo ante un xlsx roto)
        raise PlantillaInvalida(T("imp.no_se_lee")) from None
    se_pierde: list[str] = []
    for aviso in avisos:
        texto = str(aviso.message)
        if "Data Validation" in texto:
            codigo = "listas"
        elif "not supported" in texto or "will be removed" in texto:
            codigo = "formato"
        else:
            continue
        if codigo not in se_pierde:
            se_pierde.append(codigo)
    return libro, se_pierde


_RE_RANGO = re.compile(r"^=?(?:'([^']+)'|([^'!]+))!\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?$")


def _valores_de_lista(libro: Any, formula: str) -> list[str]:
    """Los valores de una lista desplegable, cuando están a la vista: escritos
    en la propia regla («Single,EP,Album») o en un rango de otra hoja. Un
    nombre definido, o una fórmula, no se resuelven: no se evalúa nada."""
    formula = (formula or "").strip()
    valores: list[str] = []
    if len(formula) >= 2 and formula.startswith('"') and formula.endswith('"'):
        valores = [v.strip() for v in formula[1:-1].split(",")]
    else:
        m = _RE_RANGO.match(formula)
        if m:
            from openpyxl.utils import column_index_from_string

            nombre = m.group(1) or m.group(2)
            if nombre in libro.sheetnames:
                hoja = libro[nombre]
                c1, f1 = column_index_from_string(m.group(3)), int(m.group(4))
                c2 = column_index_from_string(m.group(5)) if m.group(5) else c1
                f2 = int(m.group(6)) if m.group(6) else f1
                for fila in hoja.iter_rows(
                    min_row=f1,
                    max_row=min(f2, f1 + MAX_VALORES * 4),
                    min_col=c1,
                    max_col=min(c2, c1 + 3),
                    values_only=True,
                ):
                    valores.extend("" if v is None else str(v).strip() for v in fila)
    return [v[:LARGO_VALOR] for v in valores if v][:MAX_VALORES]


def _listas_xlsx(datos: bytes, hoja: str, desde: int) -> tuple[dict[int, list[str]], list[str]]:
    """Qué columnas de la hoja están limitadas a una lista, y a cuál: ({índice:
    valores}, lo que se pierde). `desde` es la primera fila que se va a
    escribir: una regla que no la alcanza no es de las filas de datos."""
    libro, se_pierde = _abrir_libro(datos)
    listas: dict[int, list[str]] = {}
    try:
        ws = libro[hoja]
        reglas = getattr(getattr(ws, "data_validations", None), "dataValidation", None) or []
        for regla in reglas:
            if regla.type != "list":
                continue
            valores = _valores_de_lista(libro, regla.formula1)
            for rango in regla.sqref.ranges:
                if rango.max_row < desde:
                    continue
                for col in range(rango.min_col, min(rango.max_col, IMP.MAX_COLUMNAS) + 1):
                    listas.setdefault(col - 1, valores)
    finally:
        libro.close()
    return listas, se_pierde


def _encabezado_de(filas: list[list[str]], pedida: int) -> tuple[int, int, int] | None:
    """Dónde está el encabezado de una hoja: (índice de la fila, cuántas
    columnas conocidas nombra, cuántas celdas tiene), o None si no se ve.

    `pedida` es la fila que indicó el usuario (desde 1), cuando la app eligió
    mal: vale tal cual, con tal de que tenga algo escrito.
    """
    if pedida:
        if not 1 <= pedida <= len(filas) or not any(filas[pedida - 1]):
            return None
        fila = filas[pedida - 1]
        return pedida - 1, len(_reconocer(fila)), sum(1 for c in fila if c)
    numeradas = [(n, f) for n, f in enumerate(filas) if any(f)]
    if not numeradas:
        return None
    i, conocidas = IMP.fila_de_encabezado([f for _n, f in numeradas], _reconocer)
    if i < 0:
        # Ningún encabezado conocido (una plantilla en otro idioma, o con
        # nombres propios). Las instrucciones de arriba ocupan una celda; el
        # encabezado es la fila ancha. Con menos de dos celdas no hay tabla.
        primeras = numeradas[: IMP.FILAS_DE_ENCABEZADO]
        i = max(range(len(primeras)), key=lambda k: (sum(1 for c in primeras[k][1] if c), -k))
        if sum(1 for c in primeras[i][1] if c) < 2:
            return None
    return numeradas[i][0], len(conocidas), sum(1 for c in numeradas[i][1] if c)


def leer(
    datos: bytes, nombre="", fila: int = 0, hoja: str = "", guardado: MapeoGuardado | None = None
) -> PlantillaLeida:
    """Lee la plantilla y propone el mapeo de sus columnas.

    Acepta xlsx y CSV. Sin `fila` ni `hoja`, elige la hoja y la fila que más
    columnas conocidas nombran; con ellas, usa las que indicó el usuario.
    Levanta `PlantillaInvalida` (que es un `ArchivoInvalido`) si el archivo no
    se puede leer o no se le encuentra una fila de encabezados.
    """
    xlsx = IMP.es_xlsx(datos, nombre)
    if xlsx:
        _revisar_xlsx(datos)
        hojas = IMP._hojas_xlsx(datos)
    else:
        hojas = [("", IMP._celdas_csv(datos))]
    candidatas = [(n, f) for n, f in hojas if not hoja or n == hoja]
    if not candidatas:
        raise PlantillaInvalida(T("pla.hoja_no_existe"))
    # La hoja de los datos no es la que más celdas tiene (ésa suele ser la de
    # instrucciones): es la que tiene el mejor encabezado.
    elegida: tuple[tuple[int, int], str, list[list[str]], int] | None = None
    for nombre_hoja, filas in candidatas:
        encontrado = _encabezado_de(filas, fila)
        if encontrado is None:
            continue
        indice, conocidas, celdas = encontrado
        if elegida is None or (conocidas, celdas) > elegida[0]:
            elegida = ((conocidas, celdas), nombre_hoja, filas, indice)
    if elegida is None:
        raise PlantillaInvalida(T("pla.fila_vacia" if fila else "pla.sin_encabezado"))
    _puntaje, nombre_hoja, filas, indice = elegida

    encabezados = filas[indice]
    ancho = max(i for i, c in enumerate(encabezados) if c) + 1
    columnas = proponer(encabezados[:ancho], guardado)
    con_algo = [n for n, f in enumerate(filas) if n > indice and any(f)]
    ultima = (con_algo[-1] if con_algo else indice) + 1

    leida: PlantillaLeida = {
        "formato": "xlsx" if xlsx else "csv",
        "hoja": nombre_hoja,
        "hojas": [n for n, _f in hojas] if xlsx else [],
        "fila": indice + 1,
        "ultima": ultima,
        "filas_debajo": len(con_algo),
        "ancho": ancho,
        "columnas": columnas,
        "separador": "",
        "fin_de_linea": "",
        "se_pierde": [],
    }
    if xlsx:
        listas, leida["se_pierde"] = _listas_xlsx(datos, nombre_hoja, ultima + 1)
        for c in columnas:
            if c["indice"] in listas:
                c["con_lista"], c["valores"] = True, listas[c["indice"]]
    else:
        texto = IMP._texto_de_csv(datos)
        leida["separador"] = IMP._separador_csv(texto)
        leida["fin_de_linea"] = "\r\n" if "\r\n" in texto else "\n"
    return leida


# ============================================================
# El mapeo
# ============================================================


def normalizar_mapeo(leida: PlantillaLeida, crudo: Any) -> list[str]:
    """El mapeo que mandó la interfaz, como un dato por columna.

    `crudo` va de la posición de la columna (como texto, que es como viajan
    las claves en JSON) al dato elegido; "" o ausente es «no la tengo». Un
    dato que no es una columna de la hoja de ingesta no se acepta: de ahí
    saldría una columna llena de algo que nadie eligió.
    """
    if not isinstance(crudo, dict):
        raise PlantillaInvalida(T("pla.mapeo_invalido"))
    mapeo: list[str] = []
    for c in leida["columnas"]:
        dato = crudo.get(str(c["indice"]), "")
        if not isinstance(dato, str) or (dato and dato not in DATOS):
            raise PlantillaInvalida(T("pla.mapeo_invalido"))
        mapeo.append(dato)
    return mapeo


def para_guardar(plantilla: PlantillaElegida) -> MapeoGuardado:
    """El mapeo como viaja en el relevamiento guardado (ver `instantanea`)."""
    return {
        "nombre": plantilla["nombre"],
        "mapeo": [
            {"encabezado": c["encabezado"], "dato": dato}
            for c, dato in zip(plantilla["leida"]["columnas"], plantilla["mapeo"], strict=True)
        ],
    }


def mapeo_conocido(guardado: MapeoGuardado | None) -> MapeoGuardado | None:
    """El mapeo que trae un relevamiento guardado, con sólo lo que esta
    versión conoce. `instantanea.abrir` ya le dio forma (textos, con tope);
    acá se mira que cada dato sea una columna de la hoja de ingesta: el
    archivo puede venir de otra persona, o de una versión con otras columnas.
    Lo que no se conoce queda como «no la tengo»."""
    if not guardado or not guardado["mapeo"]:
        return None
    return {
        "nombre": guardado["nombre"],
        "mapeo": [
            {"encabezado": e["encabezado"], "dato": e["dato"] if e["dato"] in DATOS else ""}
            for e in guardado["mapeo"]
        ],
    }


def para_el_paquete(
    plantilla: PlantillaElegida, productos: list[Producto], artista, incluir_audio=True, incluir_portadas=True
) -> ArchivoDelPaquete:
    """Lo que `paquete.build_zip` necesita para sumar la plantilla llena: el
    nombre con que queda, su contenido y su sección del LEEME."""
    leida = plantilla["leida"]
    sin_dato = [
        c["encabezado"] for c, dato in zip(leida["columnas"], plantilla["mapeo"], strict=True) if not dato
    ]
    return {
        "nombre": PQ.nombre_plantilla(leida["formato"]),
        "contenido": llenar(plantilla, productos, artista, incluir_audio, incluir_portadas),
        "leeme": PQ.leeme_plantilla(leida["formato"], plantilla["nombre"], sin_dato),
    }


# ============================================================
# Las filas
# ============================================================

_POSICION = {nombre: i for i, nombre in enumerate(DATOS)}


def _valor(fila_ingesta: list[Any], dato: str) -> str:
    """Lo que va en una celda: lo que dice la hoja de ingesta para ese dato, o
    la marca si no hay dato o la hoja lo trae vacío."""
    if not dato:
        return PQ.MARCA_COMPLETAR
    v = fila_ingesta[_POSICION[dato]]
    texto = "" if v is None else str(v)
    # Un valor hecho sólo de espacios es tan vacío como uno vacío: en la celda
    # no se ve nada. Lo encontró un test de propiedades, con un título «\r».
    if not texto.strip():
        return "" if dato in _VACIO_ES_UN_DATO else PQ.MARCA_COMPLETAR
    return texto


def filas(
    mapeo: list[str], productos: list[Producto], artista, incluir_audio=True, incluir_portadas=True
) -> list[list[str]]:
    """Las filas de la plantilla, una por tema: un valor por columna, en el
    orden de las columnas. Salen de `paquete.filas_ingesta`, sin otro cálculo."""
    return [
        [_valor(fila, dato) for dato in mapeo]
        for fila in PQ.filas_ingesta(productos, artista, incluir_audio, incluir_portadas)
    ]


def muestra(productos: list[Producto], artista) -> dict[str, str]:
    """Lo que llevaría cada dato en la fila del primer tema, para mostrar al
    lado de cada columna mientras se elige. Los que se saben recién al armar el
    paquete no van: decir ahora «sin audio» sería adelantar algo que no es."""
    primeras = PQ.filas_ingesta(productos[:1], artista, incluir_audio=False, incluir_portadas=False)
    if not primeras:
        return {}
    return {dato: _valor(primeras[0], dato) for dato in DATOS if dato not in DEL_PAQUETE}


def fuera_de_lista(leida: PlantillaLeida, mapeo: list[str], lineas: list[list[str]]) -> list[dict[str, Any]]:
    """Las columnas en las que la app va a escribir algo que la lista de la
    plantilla no admite: [{encabezado, dato, valores, filas}].

    No se corrige nada: es para avisar. La comparación es letra por letra,
    mayúsculas incluidas: «album» contra una lista que dice «Album» se avisa,
    porque no se sabe qué tan tolerante es el cargador de la distribuidora, y
    cambiarle la mayúscula sería empezar a traducir.
    """
    avisos: list[dict[str, Any]] = []
    for n, (c, dato) in enumerate(zip(leida["columnas"], mapeo, strict=True)):
        if not dato or not c["valores"]:
            continue
        admitidos = set(c["valores"])
        ajenos: dict[str, int] = {}
        for linea in lineas:
            v = linea[n]
            if v and v != PQ.MARCA_COMPLETAR and v not in admitidos:
                ajenos[v] = ajenos.get(v, 0) + 1
        if ajenos:
            avisos.append(
                {
                    "encabezado": c["encabezado"],
                    "dato": dato,
                    "valores": [v[:LARGO_VALOR] for v in list(ajenos)[:5]],
                    "filas": sum(ajenos.values()),
                }
            )
    return avisos


# ============================================================
# Llenar
# ============================================================


def _llenar_xlsx(datos: bytes, leida: PlantillaLeida, lineas: list[list[str]]) -> bytes:
    libro, _se_pierde = _abrir_libro(datos)
    try:
        ws = libro[leida["hoja"]]
        primera = leida["ultima"] + 1
        indices = [c["indice"] for c in leida["columnas"]]
        # El formato de la primera fila libre es el modelo de las demás: las
        # plantillas suelen venir con unas pocas filas ya preparadas (bordes,
        # la columna de fechas como fecha) y el catálogo tiene más.
        modelo = {i: ws.cell(row=primera, column=i + 1) for i in indices}
        try:
            for n, linea in enumerate(lineas):
                for i, valor in zip(indices, linea, strict=True):
                    # `_celda` es la de las demás planillas: un título que
                    # empieza con «=» queda como texto, no como fórmula.
                    c = PQ._celda(ws, primera + n, i + 1, valor)
                    m = modelo[i]
                    if n and not c.has_style and m.has_style:
                        c.font, c.fill, c.border = copy(m.font), copy(m.fill), copy(m.border)
                        c.alignment, c.protection = copy(m.alignment), copy(m.protection)
                        c.number_format = m.number_format
                    # Donde la plantilla no decidió un formato, texto: es lo
                    # que evita que el UPC pierda el cero de adelante cuando
                    # alguien edite la celda. Donde sí decidió, se respeta.
                    if c.number_format == "General":
                        c.number_format = "@"
        except AttributeError:
            # Una celda combinada no se puede escribir: openpyxl la da como
            # de sólo lectura. Debajo del encabezado no debería haber ninguna.
            raise PlantillaInvalida(T("pla.no_se_puede_llenar")) from None
        libro.template = False  # un .xltx se guarda como libro, no como plantilla
        buf = io.BytesIO()
        libro.save(buf)
        return buf.getvalue()
    finally:
        libro.close()


def _llenar_csv(datos: bytes, leida: PlantillaLeida, lineas: list[list[str]]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=leida["separador"] or ",", lineterminator=leida["fin_de_linea"] or "\n")
    # Lo que la plantilla traía, hasta su última fila escrita, vuelve a salir
    # como estaba: las instrucciones de arriba, el encabezado y los ejemplos.
    for fila in IMP._celdas_csv(datos)[: leida["ultima"]]:
        w.writerow(fila if any(fila) else [])
    indices = [c["indice"] for c in leida["columnas"]]
    for linea in lineas:
        salida = [""] * leida["ancho"]
        for i, valor in zip(indices, linea, strict=True):
            # Sin tipos de celda, lo que parece una fórmula lleva el apóstrofo
            # que la deja como texto (ver `paquete._texto_csv`).
            salida[i] = PQ._texto_csv(valor)
        w.writerow(salida)
    # Con BOM, como la hoja de ingesta: es lo que hace que Excel lea los
    # acentos de un CSV sin preguntar la codificación.
    return buf.getvalue().encode("utf-8-sig")


def llenar(
    plantilla: PlantillaElegida, productos: list[Producto], artista, incluir_audio=True, incluir_portadas=True
) -> bytes:
    """La plantilla llena: el mismo archivo, con una fila por tema debajo de
    lo que traía. Devuelve los bytes del archivo, en el formato en que vino."""
    leida = plantilla["leida"]
    lineas = filas(plantilla["mapeo"], productos, artista, incluir_audio, incluir_portadas)
    if leida["formato"] == "xlsx":
        return _llenar_xlsx(plantilla["datos"], leida, lineas)
    return _llenar_csv(plantilla["datos"], leida, lineas)


def resumen(plantilla: PlantillaElegida) -> dict[str, Any]:
    """Lo que la interfaz dice de la plantilla elegida, en una línea."""
    columnas = plantilla["leida"]["columnas"]
    sin_dato = [c["encabezado"] for c, dato in zip(columnas, plantilla["mapeo"], strict=True) if not dato]
    return {
        "nombre": plantilla["nombre"],
        "formato": plantilla["leida"]["formato"],
        "columnas": len(columnas),
        "con_dato": len(columnas) - len(sin_dato),
        "sin_dato": sin_dato,
        "archivo": PQ.nombre_plantilla(plantilla["leida"]["formato"]),
    }
