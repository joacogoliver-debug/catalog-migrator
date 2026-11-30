"""
Las formas de los datos que viajan entre los módulos.

Hasta acá el contrato entre `relevar_core`, `productos`, `validar`, `portadas`,
`paquete` y `audio` vivía en los docstrings y en la cabeza de quien lo escribió.
Cada consumidor adivinaba qué claves existían, y `tests/test_migrar_core.py`
llegó a fijar ese contrato con un conjunto de cadenas escrito a mano, que es la
versión pobre de este archivo.

Por qué TypedDict y no dataclasses
----------------------------------
Los datos son diccionarios y se arman por partes. `relevar_core` crea el track,
`enrich_with_codes` le agrega el ISRC, `portadas` le pega los bytes de la tapa al
producto y `audio` la ruta del archivo a cada track. Después todo eso se
serializa a JSON para el frontend tal cual.

Pasarlo a dataclasses obligaría a reescribir unos doscientos accesos `p["title"]`
y a inventar una serialización, a cambio de nada que el usuario note. TypedDict
describe exactamente la misma estructura, la verifica pyright, y en tiempo de
ejecución no existe: son diccionarios comunes y el programa corre igual.

Las claves que se agregan más tarde van como `NotRequired`, que es justamente lo
que dice la verdad: un producto recién agrupado todavía no tiene portada.

Este módulo no importa nada del proyecto, a propósito, para que cualquiera pueda
importarlo sin arrastrar dependencias ni armar un ciclo.
"""

from typing import Any, Literal, NotRequired, TypedDict

# Los formatos aptos para entrega, o sea lossless de verdad. Vive acá y no en
# `audio.py` porque es parte del contrato de lo que significa
# `Track.audio_format`, y quien arma el entregable lo necesita sin importar
# el módulo de audio, que es opcional y puede no estar instalado.
FORMATOS_LOSSLESS = {".flac"}

# Los campos que la hoja de ingesta deja en <<COMPLETAR>> porque no salen de
# ninguna fuente pública, y que el usuario puede cargar en la app (ver
# `ediciones`): clave interna -> columna de la hoja. El orden es el de la hoja,
# y es el orden en que la interfaz los pide. Vive acá porque lo usan `ediciones`,
# `validar` y `paquete`, y entre ellos no se pueden importar en redondo.
CAMPOS_A_COMPLETAR = {
    "c_line": "C Line",
    "genre": "Genre",
    "language": "Language",
    "territories": "Territories",
    "explicit": "Explicit",
    "lyrics_language": "Lyrics Language",
}

# El formato del release. Sale de la cantidad de tracks (1-3 / 4-6 / 7+), que es
# la convención de las distribuidoras y sigue siendo una heurística, no un dato
# declarado por YouTube. Ver `productos.MAX_TRACKS_SINGLE`.
TipoProducto = Literal["single", "ep", "album"]

# Un hallazgo de la validación es error, que la distribuidora rechaza, o aviso,
# que pasa la ingesta pero conviene mirar.
NivelHallazgo = Literal["error", "aviso"]

# El año llega como entero cuando se pudo parsear y como cadena vacía cuando no.
# Se escribe así y no `int | None` porque es lo que el código hace hoy, y esto
# describe el contrato real, no el que nos gustaría.
Anio = int | str


class Creditos(TypedDict):
    """Los créditos que publica YouTube en la descripción de un Art Track.

    Vienen de la distribuidora original y no todas los mandan. Cada lista trae
    los nombres tal como figuran, sin inventar ni completar nada.
    """

    composers: list[str]
    lyricists: list[str]
    producers: list[str]
    publishers: list[str]


class DescripcionParseada(TypedDict):
    """Lo que `relevar_core.parse_description` saca de la descripción de YouTube.

    Todo es opcional porque una descripción puede no traer nada. `None` significa
    «no estaba», nunca «no lo buscamos».
    """

    distributor: str | None
    album: str | None
    release_year: int | None
    # La fecha completa de «Released on:», AAAA-MM-DD, cuando la trae. Es la
    # fecha del lanzamiento, no la de subida del video.
    release_date: str | None
    # El titular de la línea ℗, sin la licencia («under exclusive license to…»).
    label: str | None
    # La línea ℗ entera, como la publicó la distribuidora.
    p_line: str | None
    # Los artistas de la línea «Título · Artista · Otro», en ese orden.
    artists: list[str]
    credits: Creditos


class CruceTidal(TypedDict):
    """Lo que el índice de Tidal aporta sobre un track, cuando hay cuenta.

    Es la única fuente del número de track real: YouTube no lo expone y el
    orden que arma `productos` es una estimación por fecha de subida. Cuando
    Tidal lo confirma para todos los tracks de un producto, se apaga
    `order_unconfirmed`.
    """

    track_id: int
    track_number: NotRequired[int | None]
    volume_number: NotRequired[int | None]
    upc: NotRequired[str]


class Track(TypedDict):
    """Un video de YouTube ya interpretado como grabación.

    Lo arma `relevar_core.build_tracks`. Las claves de abajo se completan
    después, cada una por su módulo, y por eso no son obligatorias.
    """

    video_id: str
    track: str
    # OJO: `album` y `distributor` pueden traer los centinelas `SIN_ALBUM` y
    # `SIN_DATOS` de `productos`. No son texto para mostrar y no se traducen.
    album: str
    distributor: str
    label: str
    release_year: Anio
    isrc: str
    upc: str
    match: str  # confianza del cruce con Deezer: "alta", "media" o ""
    duration_s: int
    views: int
    likes: int
    comments: int
    upload_date: str  # AAAA-MM-DD, cuándo se subió el video a YouTube
    # AAAA-MM-DD, de «Released on:» en la descripción, o "" si no la trae. No
    # confundir con `upload_date`: un disco de 2001 puede estar subido en 2024.
    release_date: str
    # La línea ℗ entera, o "" si la descripción no la trae.
    p_line: str
    # Los artistas del tema según YouTube, el principal primero. Vacío si la
    # descripción no los trae.
    artists: list[str]
    credits: Creditos
    desc3: str
    url: str

    # Lo pone `relevar_core.enrich_with_codes` cuando Deezer asoció el track a
    # un álbum que no es este release: guarda el título de ese álbum, y el UPC
    # queda en blanco en vez de ser el de otro producto.
    upc_descartado: NotRequired[str]
    # Lo pone `completitud.verificar_por_tracklist` cuando el UPC salió de un
    # álbum con exactamente los mismos temas pero otra fecha de lanzamiento:
    # guarda el título y la fecha de ese álbum, para que la validación lo diga.
    upc_por_tracklist: NotRequired[str]
    # La fecha de lanzamiento del álbum de Deezer contra el que se verificó el
    # release, para los temas de los que YouTube no publica la suya.
    fecha_deezer: NotRequired[str]

    # Por qué camino llegó el ISRC: "busqueda" (el buscador de Deezer, por
    # texto), "tracklist" (su lugar en el álbum verificado), "discografia"
    # (título y duración en la discografía), "deezer" (el tema es de Deezer),
    # "tidal", "musicbrainz", "manual" o "importado". Ver `evidencia`.
    isrc_como: NotRequired[str]
    # Qué tan comprobado está: "confirmado", "inferido", "dudoso", "manual" o
    # "importado". Lo pone `evidencia.clasificar`, y `ediciones` los dos últimos.
    isrc_nivel: NotRequired[str]
    # "archivo" cuando la planilla de la distribuidora trae ese mismo código
    # para este tema (ver `importar`): con eso queda confirmado.
    isrc_respaldo: NotRequired[str]
    # El ISRC que había encontrado la búsqueda, cuando era el de otra entrega
    # de la misma grabación y se lo reemplazó por el de su release (ver
    # `completitud.alinear_con_el_release`).
    isrc_otra_entrega: NotRequired[str]
    # Las grabaciones entre las que no se pudo elegir: el mismo título y la
    # misma duración con ISRC distintos. El tema queda sin código, y esto es lo
    # que deja a una persona elegir mirando los candidatos.
    isrc_candidatos: NotRequired[list["CandidatoISRC"]]
    # Lo que tenía antes de que el usuario lo cambiara, para deshacer: el
    # ISRC, cómo se había obtenido, su nivel y la confianza del cruce.
    isrc_previo: NotRequired[dict[str, str]]
    # El título que trajo el relevamiento, cuando el usuario lo corrigió
    # (`{"track": …}`), y el lugar que ocupaba el tema antes de que moviera el
    # orden. Para deshacer. Ver `ediciones.poner_campo` y `mover_tema`.
    previo: NotRequired[dict[str, str]]
    lugar_previo: NotRequired[int]
    # Cómo se comprobó que el álbum del que salió el UPC es este release:
    # "fecha" (título y fecha), "titulo" (sólo el título), una de las formas de
    # `completitud.verificar_por_tracklist` ("exacto", "sin_fecha", "isrc",
    # "casi"), "deezer" o "tidal".
    upc_como: NotRequired[str]

    # El número de track. Lo pone `relevar_core.enrich_with_codes` con el real,
    # del tracklist de Deezer, cuando el álbum se verificó como este release; si
    # no, `productos.group_products` lo estima por fecha de subida y el
    # producto queda marcado con `order_unconfirmed`.
    track_number: NotRequired[int | None]
    # El disco, junto con el número real. Sin él, el disco no se sabe.
    disc_number: NotRequired[int]
    # De dónde salió el número real: "deezer" o "tidal", siempre del mismo
    # release que el producto. Ausente, es un estimado.
    orden_fuente: NotRequired[str]
    # El álbum de Deezer en cuyo tracklist se ubicó. Sirve para juntar temas
    # sin fecha que son del mismo release (ver `productos._agrupar_por_release`).
    album_deezer_id: NotRequired[int]
    # "deezer" cuando el tema no apareció en YouTube y se sumó con los datos de
    # Deezer (ver `completitud.sumar_de_deezer`). No tiene video, ni vistas, ni
    # la línea ℗ de YouTube; su `url` es la de Deezer. Ausente en los demás.
    origen: NotRequired[str]

    # Lo pone `audio.matchear_por_isrc`, cruzando el ISRC contra el índice de
    # la discografía en Tidal. `None` significa que se buscó y no apareció.
    tidal: NotRequired[CruceTidal | None]

    # Los pone `audio.fetch_audio`, sólo si se pidieron los audios.
    audio_path: NotRequired[str | None]
    audio_format: NotRequired[str | None]
    audio_label: NotRequired[str | None]
    # El motivo por el que no se pudo bajar, que el reporte transcribe para
    # que se pueda decidir si buscarlo por otro lado.
    audio_error: NotRequired[str]


class CandidatoISRC(TypedDict):
    """Una grabación de Deezer que puede ser un tema, cuando hay más de una."""

    isrc: str
    titulo: str
    duracion_s: int


class ResumenEvidencia(TypedDict):
    """Cuántos códigos hay de cada nivel (ver `evidencia`): nivel -> cantidad."""

    isrc: dict[str, int]
    upc: dict[str, int]


class Producto(TypedDict):
    """Un release, que es la unidad con la que se entrega una migración.

    Lo arma `productos.group_products` agrupando tracks. Las claves de portada
    las agrega `portadas.fetch_portadas` más tarde, sobre una copia.
    """

    product_id: str
    title: str
    kind: TipoProducto
    artist: str
    release_year: Anio
    # La fecha de lanzamiento real, de «Released on:», o "" si ningún track la
    # trae. Antes era la primera fecha de subida a YouTube, que para catálogo
    # viejo puede ser décadas posterior, y entraba así a la hoja de ingesta.
    release_date: str
    # Cuándo se subió a YouTube el primero de sus videos. Ordena y filtra, y
    # nunca va a la hoja como fecha del release.
    upload_date: str
    label: str
    # La línea ℗ del release, la más repetida entre sus tracks, o "".
    p_line: str
    distributor: str
    upc: str
    tracks: list[Track]
    track_count: int
    total_views: int
    # True cuando el orden de los tracks salió sólo de la fecha de subida.
    order_unconfirmed: bool
    # Lo pone `group_products` al final, siempre. Es el nombre de la carpeta
    # del producto dentro del ZIP.
    folder: str

    # Los agrega `portadas.fetch_portadas`. `cover_px` es la resolución que Apple
    # devolvió DE VERDAD, no la que se pidió, que es la distinción de la que
    # depende que la planilla no mienta sobre el mínimo de ingesta.
    cover_bytes: NotRequired[bytes | None]
    cover_px: NotRequired[int]
    cover_status: NotRequired[str]
    cover_match: NotRequired[str]

    # Lo pone `audio.matchear_por_isrc`, como "3/5".
    tidal_cobertura: NotRequired[str]

    # Lo pone `group_products` cuando el mismo release está también en otra
    # distribuidora: sus nombres. La validación lo convierte en aviso.
    tambien_en: NotRequired[list[str]]

    # Lo pone `completitud.marcar`: los títulos de los temas que este release
    # tiene en Deezer y que no aparecieron en YouTube. Ausente si no falta nada
    # o si no se pudo comparar.
    faltan_temas: NotRequired[list[str]]
    # Los pone `completitud.marcar`. `de_deezer` es cuántos de sus tracks no
    # aparecieron en YouTube y se sumaron con los datos de Deezer. `origen` vale
    # "deezer" cuando son todos: el release entero no apareció en YouTube, y de
    # él no se sabe qué distribuidora lo tiene hoy.
    de_deezer: NotRequired[int]
    # "deezer" cuando la fecha no la publicó YouTube y es la del álbum de
    # Deezer contra el que se verificó el release.
    fecha_fuente: NotRequired[str]
    origen: NotRequired[str]

    # Los pone `evidencia.marcar_productos`. `upc_nivel` es qué tan comprobado
    # está el UPC ("confirmado", "inferido", "manual" o "importado");
    # `isrc_sin_confirmar`, cuántos de sus ISRC son inferidos o dudosos.
    upc_nivel: NotRequired[str]
    isrc_sin_confirmar: NotRequired[int]
    # "archivo" cuando la planilla de la distribuidora trae ese mismo UPC.
    upc_respaldo: NotRequired[str]
    # El UPC y su nivel de antes de que el usuario lo cambiara, para deshacer.
    upc_previo: NotRequired[dict[str, str]]
    # El título, la fecha (con su año y su fuente) y el sello de antes de que
    # el usuario los corrigiera, sólo los que tocó. Para deshacer.
    previo: NotRequired[dict[str, str]]
    # "manual" cuando el orden lo confirmó o lo cambió el usuario, y cómo
    # estaba antes: `{"sin_confirmar": bool, "orden_como": str}`.
    orden_como: NotRequired[str]
    orden_previo: NotRequired[dict[str, Any]]
    # Lo que el usuario completó de lo que ninguna fuente pública trae (género,
    # idioma, explicit, línea ©, territorios…), por columna de la hoja de
    # ingesta. Ver `ediciones.CAMPOS_A_COMPLETAR`.
    datos: NotRequired[dict[str, str]]


class FilaImportada(TypedDict):
    """Una fila de la planilla de la distribuidora, ya leída (ver `importar`).

    Lo que el archivo no trae queda vacío o en cero. Los códigos que no tienen
    formato válido se descartan al leer: `isrc` y `upc` son válidos o "".
    """

    fila: int  # el número de fila en el archivo, para poder ir a mirarla
    isrc: str
    upc: str
    track: str
    album: str
    duracion_s: int
    numero: int


class ItemImportacion(TypedDict):
    """Lo que el archivo propone para un código del catálogo.

    `tipo` es "confirma", "completa", "conflicto" o "ambiguo"; `codigo`, "isrc"
    o "upc". Para un UPC, `indice` es -1 y `track` va vacío.
    """

    id: str
    tipo: str
    codigo: str
    producto_id: str
    producto: str
    indice: int
    track: str
    actual: str  # el código que tiene hoy el catálogo, o ""
    nuevo: str  # el que trae el archivo, o "" si es ambiguo
    fila: int
    candidatos: list[dict[str, Any]]
    nivel: str  # el nivel del código actual, para decidir un conflicto


class PropuestaImportacion(TypedDict):
    """Lo que devuelve `importar.conciliar`: nada se aplicó todavía."""

    items: list[ItemImportacion]
    filas: int
    # Filas del archivo con códigos que no corresponden a nada del catálogo:
    # las primeras, y cuántas son en total.
    sin_correspondencia: list[dict[str, Any]]
    sin_correspondencia_total: int
    resumen: dict[str, int]


class ColumnaPlantilla(TypedDict):
    """Una columna de la plantilla de la distribuidora nueva (ver `plantilla`)."""

    indice: int  # su posición en la planilla, desde 0
    encabezado: str  # tal como está escrito en la plantilla
    # La columna de la hoja de ingesta que la llena, o "" si no se reconoció
    # con seguridad o no la tenemos: sin dato, va entera en <<COMPLETAR>>.
    dato: str
    origen: str  # "encabezado" (se reconoció), "guardado" (ya venía elegido) o ""
    # Cuando el encabezado puede ser más de un dato. No se elige: se ofrecen.
    candidatos: list[str]
    # Si la plantilla limita esa columna a una lista de valores, y cuáles son
    # cuando se pudieron leer. La app no traduce sus valores a esa lista.
    con_lista: bool
    valores: list[str]


class PlantillaLeida(TypedDict):
    """Lo que `plantilla.leer` saca del archivo: dónde está el encabezado, qué
    columnas tiene y lo que hace falta para escribir debajo sin moverle nada."""

    formato: str  # "xlsx" o "csv"
    hoja: str  # la hoja que se llena ("" en un CSV)
    hojas: list[str]
    fila: int  # la fila del encabezado en el archivo, desde 1
    ultima: int  # la última fila con algo escrito; el catálogo va debajo
    filas_debajo: int  # cuántas filas traía la plantilla debajo del encabezado
    ancho: int  # cuántas columnas ocupa el encabezado, contando las vacías
    columnas: list[ColumnaPlantilla]
    separador: str  # de un CSV
    fin_de_linea: str
    # Lo que el archivo lleno no va a conservar de la plantilla: "listas"
    # (desplegables en un formato que no se sabe reescribir) o "formato".
    se_pierde: list[str]


class EntradaMapeo(TypedDict):
    encabezado: str
    dato: str


class MapeoGuardado(TypedDict):
    """El mapeo elegido, como viaja en el relevamiento guardado: por
    encabezado y no por posición, para que valga aunque la plantilla cambie
    de lugar una columna."""

    nombre: str  # el archivo de la plantilla, para decir de cuál era
    mapeo: list[EntradaMapeo]


class PlantillaElegida(TypedDict):
    """La plantilla con su mapeo ya decidido, lista para llenar."""

    nombre: str
    datos: bytes
    leida: PlantillaLeida
    mapeo: list[str]  # un dato por columna de `leida["columnas"]`; "" es «no la tengo»


class ArchivoDelPaquete(TypedDict):
    """La plantilla ya llena, como la recibe `paquete.build_zip`."""

    nombre: str  # con qué nombre queda en la raíz del ZIP
    contenido: bytes
    leeme: str  # su sección del LEEME


class ReleaseComparado(TypedDict):
    """Qué pasó con un release de un relevamiento guardado (ver `instantanea`)."""

    titulo: str
    anio: Anio
    # "migrado", "en_las_dos", "igual", "sin_youtube", "falta" o
    # "codigos_cambiados".
    estado: str
    distribuidora_antes: str
    distribuidoras_ahora: list[str]
    upc_antes: str
    upc_ahora: str
    isrc_cambiados: list[dict[str, str]]  # tema, antes, ahora
    isrc_perdidos: list[str]  # temas que tenían ISRC y hoy no
    # Lo mismo con el código que tenían, para el informe: tema, antes.
    isrc_que_no_estan: list[dict[str, str]]
    temas_que_faltan: list[str]


class Comparacion(TypedDict):
    """Lo que devuelve `instantanea.comparar`."""

    releases: list[ReleaseComparado]
    resumen: dict[str, int]  # estado -> cantidad
    # Lo que hay hoy y no estaba en el relevamiento guardado.
    nuevos: list[dict[str, str]]
    nuevos_total: int


class Hallazgo(TypedDict):
    """Un problema encontrado por la validación pre-entrega.

    `codigo` es la llave con la que la interfaz agrupa y el test busca, y no se
    traduce nunca. `mensaje` sí, y va en el idioma que el usuario eligió.
    """

    nivel: NivelHallazgo
    codigo: str
    mensaje: str
    producto: str
    track: str | None


class ResumenValidacion(TypedDict):
    productos: int
    tracks: int
    errores: int
    avisos: int


class ResultadoValidacion(TypedDict):
    """Lo que devuelve `validar.validar`.

    `apto` es lo único que decide si la entrega puede salir: es falso cuando hay
    al menos un error, y los avisos no lo tocan.
    """

    hallazgos: list[Hallazgo]
    errores: list[Hallazgo]
    avisos: list[Hallazgo]
    apto: bool
    resumen: ResumenValidacion


class ResumenSeleccion(TypedDict):
    """Lo que devuelve `productos.summarize`, para mostrar antes de descargar."""

    products: int
    tracks: int
    albums: int
    eps: int
    singles: int
    with_upc: int
    with_isrc: int
    views: int


class ResumenDistribuidora(TypedDict):
    """Lo que el relevamiento cuenta de cada distribuidora del canal."""

    videos: int
    views: int
    top: int  # las vistas del track más visto
    top_title: str


class EstadisticaCodigos(TypedDict):
    """Cuántos tracks consiguieron código en el cruce con Deezer.

    `fallas` son las consultas que no contestaron aun después de reintentar:
    no es lo mismo «Deezer no tiene el ISRC» que «Deezer no respondió».
    """

    matched: int
    isrc: int
    upc: int
    source: str
    fallas: int
    # Por qué no contestó, la mayoría de las veces; vacío si contestó siempre.
    motivo: NotRequired[str]


class Listado(TypedDict):
    """Lo que se le pidió a YouTube de un canal, antes de interpretarlo.

    Es lo que `relevar_core` guarda en memoria para no volver a listar el mismo
    link en la sesión: los videos tal como los devolvió la API, y lo que hace
    falta para contar cómo se llegó a ellos.
    """

    ch_id: str  # el canal que se relevó de verdad
    title: str
    canal_pedido: str  # el título del canal que se pegó
    via_topic: bool
    via: str  # "subidas" o "busqueda"
    busqueda: dict[str, Any]  # total_estimado, paginas, cortado_por_cuota
    videos: list[dict[str, Any]]


class CruceDeezer(TypedDict):
    """Lo que el cruce de códigos aprendió de Deezer y `completitud` reutiliza.

    Son datos de trabajo, no para mostrar: `albumes` trae cada álbum que se
    pidió, por id, y `verificados` el tracklist (título, posición, disco) de los
    que se comprobaron como releases de este catálogo. Guardarlos evita volver a
    pedirle a Deezer lo que ya contestó.
    """

    albumes: dict[int, dict[str, Any]]
    verificados: dict[int, list[tuple[str, int, int]]]
    # Lo pone `completitud.revisar`: el tracklist entero de cada release al que
    # le falta algo, para poder sumarlo sin volver a pedírselo a Deezer.
    discografia: NotRequired[dict[int, list["TemaFaltante"]]]
    # Lo pone `completitud.sumar_de_deezer`: lo que le falta a cada release
    # verificado que no se completó, por (álbum, distribuidora, fecha).
    incompletos: NotRequired[dict[tuple[str, str, str], list[str]]]


class Relevamiento(TypedDict):
    """Lo que devuelve `relevar_core.relevar`.

    Éste es el contrato que más se rompió en la práctica: `migrar_core` llegó a
    desempaquetarlo como si fuera una tupla. `tests/test_migrar_core.py` verifica
    que las claves de acá sigan estando en la función.
    """

    artist: str
    channel_title: str
    tracks: list[Track]
    distribs: dict[str, ResumenDistribuidora]
    total_views: int
    codes: EstadisticaCodigos | None

    # Diagnóstico del canal. Sin esto la app no puede contar que cambió de canal
    # ni que descartó videos, y el cambio ocurriría a espaldas del usuario.
    es_topic: bool
    via_topic: bool
    canal_pedido: str
    descartados: int

    # El canal que se relevó de verdad (el Topic, si se cambió a él).
    channel_id: str
    # Por dónde se listaron los videos: "subidas" (la lista de subidas, una
    # unidad de cuota cada cincuenta) o "busqueda" (el buscador, cien cada
    # cincuenta, y sin garantía de traer todo). Ver
    # `relevar_core.buscar_videos_del_canal`.
    via: str
    # Cuántos videos dice YouTube que hay, cuando se listó por el buscador. Es
    # una estimación suya; 0 si se listó por las subidas.
    total_estimado: int
    # La cuota se acabó a mitad del listado: el catálogo está incompleto.
    cortado_por_cuota: bool
    # Unidades de cuota de YouTube gastadas hasta acá.
    unidades: int
    # El listado es el de un relevamiento anterior de esta sesión: no se le
    # volvió a pedir a YouTube y no gastó cuota.
    reusado: bool
    # Lanzamientos cuya descripción no declara distribuidora.
    sin_distribuidora: int
    cruce: CruceDeezer


class CodigosDelRelevamiento(TypedDict):
    """Qué pasó con la búsqueda de códigos, para decirlo con palabras.

    «ISRC 0 de 27» puede querer decir tres cosas muy distintas: que no se
    pidieron, que el artista no está en Deezer, o que Deezer no contestó. Las
    tres se ven igual en una tabla y cada una pide algo distinto.
    """

    pedidos: bool
    encontrados: int
    fallas: int
    motivo: NotRequired[str]


class TemaFaltante(TypedDict):
    """Una grabación que Deezer tiene y no apareció en lo relevado de YouTube."""

    titulo: str
    isrc: str
    duracion_s: int
    # Dónde va en el release, según Deezer. 0 si Deezer no lo dijo.
    posicion: int
    disco: int
    artista: str  # el artista del tema en Deezer
    deezer_id: int


class ReleaseIncompleto(TypedDict):
    """Un release de Deezer al que le faltan grabaciones en lo relevado.

    `relevado` separa los dos casos, que piden cosas distintas: si es verdadero,
    el disco está en el catálogo y le faltan temas; si es falso, el disco entero
    no apareció en YouTube.
    """

    deezer_id: int
    titulo: str
    tipo: str  # "album", "ep" o "single", como lo declara Deezer
    fecha: str
    upc: str
    relevado: bool
    total: int  # cuántos temas tiene el release en Deezer
    temas: list[TemaFaltante]
    # Lo que faltaba se sumó al catálogo con los datos de Deezer: adentro del
    # disco si el disco está, o como un release aparte si no apareció.
    sumado: bool


class Completitud(TypedDict):
    """Lo que devuelve `completitud.revisar`.

    `revisada` es falso cuando no se pudo comparar (no se pidieron códigos, el
    artista no está en Deezer o Deezer no contestó), y entonces el resto no
    dice nada: «no falta nada» y «no se revisó» no son lo mismo.
    """

    revisada: bool
    artista_deezer: str
    artista_id: int  # el id de ese perfil en Deezer
    # Cómo se supo qué perfil es: "cruce" (el dueño de los álbumes verificados),
    # "nombre" (buscado por nombre y comprobado con sus temas) o "manual" (el
    # link que pegó el usuario).
    como: str
    releases: int  # cuántos releases tiene el artista en Deezer
    temas: int  # grabaciones distintas que faltan
    sin_respuesta: int  # releases que Deezer no contestó
    # ISRC que la búsqueda por texto no había encontrado y que salieron de la
    # discografía, por título y duración (ver `completitud.completar_isrc`).
    isrc_completados: int
    # Discos que el cruce no había verificado y que se verificaron por su lista
    # de temas (ver `completitud.verificar_por_tracklist`).
    verificados_por_tracklist: int
    # Temas a los que se les puso el ISRC de su release en vez del de otra
    # entrega de la misma grabación (ver `completitud.alinear_con_el_release`).
    isrc_del_release: int
    recortada: bool  # la discografía superó el tope y se revisó una parte
    faltan: list[ReleaseIncompleto]


class Diagnostico(TypedDict):
    """El subconjunto del relevamiento que `migrar_core` le pasa a la interfaz."""

    es_topic: bool
    canal: str
    via_topic: bool
    canal_pedido: str
    descartados: int
    codigos: CodigosDelRelevamiento
    # Cómo se listó el canal y cuánto costó. Ver `Relevamiento`.
    via: str
    total_estimado: int
    cortado_por_cuota: bool
    unidades: int
    reusado: bool
    sin_distribuidora: int
    temas: int  # cuántos lanzamientos quedaron
    completitud: Completitud


class InfoPortada(TypedDict):
    """El match de una portada en Apple, antes de bajarla.

    `match` es "upc" cuando se encontró por código, que es exacto, y "alta" o
    "media" cuando fue por texto; `ratio` es el parecido del título, de 0 a 1.
    """

    url100: str
    matched_album: str
    matched_artist: str
    match: str
    ratio: float


class OpcionDistribuidora(TypedDict):
    name: str
    count: int


class OpcionesFiltro(TypedDict):
    """Lo que el paso 2 necesita para armar los filtros."""

    distribuidoras: list[OpcionDistribuidora]
    año_min: int | None
    año_max: int | None
    total: int


class ValidacionParaUI(TypedDict):
    """La validación tal como viaja al frontend: sin las listas partidas."""

    apto: bool
    resumen: ResumenValidacion
    hallazgos: list[Hallazgo]


class PaqueteListo(TypedDict):
    """El resultado del paso 3 que muestra el paso 4."""

    archivo: str
    bytes: int
    descarga: str
    # Dónde pedir que el ZIP se copie a la carpeta Descargas, sin pasar por la
    # descarga de la ventana (ver `server.guardar_en_descargas`).
    guardar: str
    validacion: ValidacionParaUI
    portadas: int
    productos: int
    # El nombre con que quedó en el ZIP la planilla de la distribuidora nueva,
    # llena, o "" si el paquete no la lleva (ver `plantilla`).
    plantilla: str


class ResultadoMigracion(TypedDict):
    """Lo que devuelve `migrar()`, el flujo completo para scripts."""

    artista: str
    zip: str
    bytes: int
    productos: int
    resumen: ResumenSeleccion


class EntornoAudio(TypedDict):
    """Qué puede hacer esta máquina, según `audio.verificar_entorno`.

    La interfaz no ofrece opciones que no puedan funcionar, así que estos
    booleanos son los que deciden qué ve el usuario.
    """

    ffmpeg: bool
    ffmpeg_incluido: bool
    ffprobe: bool
    js_runtime: str | bool | None
    tiddl: bool
    yt_dlp: bool
    puede_flac: bool
    puede_referencia: bool
