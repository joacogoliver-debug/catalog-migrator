"""
Descarga de audio para la migración, en dos niveles de calidad claramente
separados y etiquetados.

  NIVEL A, Tidal (FLAC lossless).  Requiere que el usuario conecte SU PROPIA
    cuenta paga de Tidal. Es el único audio apto para entregar a una
    distribuidora, porque es el máster distribuido sin pérdida.

  NIVEL B, YouTube (lossy).  No requiere credenciales, sirve para cualquiera.
    Es audio ya comprimido por YouTube (Opus/AAC ~128-160 kbps): vale como
    referencia, inventario o verificación, NUNCA como entrega.

Dos decisiones de diseño que sostienen la honestidad de la herramienta:

1. **Verificamos el formato real, no el pedido.** Tidal puede servir AAC-en-MP4
   para tracks que no tienen máster lossless, incluso cuando pedís LOSSLESS. Así
   que cada archivo se etiqueta por lo que *efectivamente* llegó (mirando el
   codec), no por lo que pedimos. Un `.m4a` devuelto donde esperábamos `.flac`
   se reporta como lossy, no como máster.

2. **Aislamiento por usuario.** La herramienta la usan clientes externos, así
   que cada sesión tiene su token en memoria y su cache en un directorio propio
   que se borra al cerrar. No se escribe token a disco ni se toca el `~/.tiddl`
   global (que es de un solo usuario por diseño). Del perfil de Tidal guardamos
   sólo `user_id` y `country_code`, que es lo que la API necesita: nada de
   email, nombre, dirección ni teléfono, aunque el login los devuelva.
"""

import os
import re
import shutil
import sys
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

# `FORMATOS_LOSSLESS` vive en contratos y no acá, aunque acá sea donde el
# lector lo busca: es parte del contrato de lo que significa
# `Track.audio_format`, y quien arma el entregable lo necesita sin tener que
# importar este módulo, que es opcional y puede no estar instalado.
from .contratos import EntornoAudio, FORMATOS_LOSSLESS, Producto
from .i18n import T
from .texto import comparable as _norm

# Estas tres NO se traducen: se guardan en `audio_label` de cada track y hoy
# no se muestran en ningún lado. Si alguna vez se muestran, pasan al catálogo
# de i18n como todo lo demás.
ETIQUETA_LOSSLESS = "Tidal FLAC (lossless), apto para entrega"
ETIQUETA_LOSSY_TIDAL = "Tidal AAC (lossy, sin máster lossless en Tidal), NO apto para entrega"
ETIQUETA_YOUTUBE = "YouTube (lossy), REFERENCIA, NO apto para entrega"

# Tidal corta si le pegamos muy en paralelo, y además el límite de streams
# concurrentes por cuenta es bajo. Con 2 hilos va estable.
TIDAL_WORKERS = 2
YT_WORKERS = 3

# Tamaño de página al recorrer la discografía. La API topea en 100 por pedido.
PAGINA_TIDAL = 100


# ============================================================
# Chequeo de entorno
# ============================================================


def _ffmpeg_incluido():
    """Ruta al ffmpeg que viaja con la app, o None.

    Empaquetado: el build `--con-audio` lo copia a `ffmpeg/ffmpeg.exe` dentro del
    ejecutable. Desde el código: el que trae el paquete imageio-ffmpeg.
    """
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", None)
        if base:
            for nombre in ("ffmpeg.exe", "ffmpeg"):
                ruta = os.path.join(base, "ffmpeg", nombre)
                if os.path.isfile(ruta):
                    return ruta
        return None
    try:
        import imageio_ffmpeg

        ruta = imageio_ffmpeg.get_ffmpeg_exe()
        return ruta if os.path.isfile(ruta) else None
    except Exception:  # noqa: BLE001 (imageio-ffmpeg es opcional y falla de varias formas)
        return None


def preparar_ffmpeg():
    """Deja el ffmpeg incluido al alcance de todo el proceso. Devuelve su ruta.

    tiddl y yt-dlp invocan `ffmpeg` por NOMBRE y confían en el PATH, así que en
    vez de parchear a cada uno se agrega una carpeta al PATH de este proceso
    (no toca la configuración de la máquina).

    El binario de imageio-ffmpeg se llama `ffmpeg-win-x86_64-v7.1.exe`, así que
    agregar su carpeta al PATH no alcanza: `ffmpeg` a secas no existe ahí. Por eso
    se deja una copia con el nombre que todos esperan, en la carpeta de la app.

    Si la máquina ya tiene su propio ffmpeg, ese gana: respetamos lo que el
    usuario instaló en vez de imponerle el nuestro.
    """
    ya = shutil.which("ffmpeg")
    if ya:
        return ya

    origen = _ffmpeg_incluido()
    if not origen:
        return None

    esperado = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    if os.path.basename(origen).lower() == esperado:
        carpeta = os.path.dirname(origen)
    else:
        # Copia con el nombre canónico, una sola vez.
        carpeta = os.path.join(os.path.expanduser("~"), ".migrador-catalogos", "bin")
        destino = os.path.join(carpeta, esperado)
        try:
            os.makedirs(carpeta, exist_ok=True)
            if not os.path.exists(destino) or os.path.getsize(destino) != os.path.getsize(origen):
                shutil.copy2(origen, destino)
                if os.name != "nt":
                    os.chmod(destino, 0o755)
        except OSError:
            return None

    os.environ["PATH"] = carpeta + os.pathsep + os.environ.get("PATH", "")
    return shutil.which("ffmpeg")


def _existe(cmd):
    return shutil.which(cmd) is not None


def _runtime_js():
    """Runtime de JavaScript para yt-dlp, o None.

    YouTube exige resolver un desafío en JavaScript para armar las URLs de
    descarga. Sin un runtime, yt-dlp avisa que la extracción está deprecada, cae
    a un cliente alternativo y las URLs devuelven 403. Deno es el único que
    habilita solo; si hay Node lo pasamos explícitamente.
    """
    for nombre in ("deno", "node", "bun"):
        if _existe(nombre):
            return nombre
    return None


def verificar_entorno() -> EntornoAudio:
    """Qué capacidades están disponibles en esta máquina.

    Se llama antes de ofrecer opciones en la UI: no tiene sentido ofrecer FLAC
    si falta ffmpeg, ni referencia de YouTube si falta yt-dlp.
    """
    try:
        import tiddl  # noqa: F401

        tiene_tiddl = True
    except ImportError:
        tiene_tiddl = False

    # Con la misma regla con la que después se lo invoca: decir que está y no
    # poder correrlo era justamente el bug de la variante completa.
    tiene_ytdlp = comando_ytdlp() is not None

    # Antes de decidir qué se puede hacer, dejamos el ffmpeg incluido al alcance.
    preparar_ffmpeg()
    ffmpeg = _existe("ffmpeg")
    return {
        "ffmpeg": ffmpeg,
        "ffmpeg_incluido": bool(_ffmpeg_incluido()),
        # ffprobe es OPCIONAL y el ffmpeg que incluimos no lo trae. Verificado con
        # archivos reales: sin él, un FLAC-en-MP4 (lo que sirve Tidal cuando hay
        # máster lossless) igual se extrae a .flac, y un AAC-en-MP4 hace fallar el
        # remux, queda el contenedor original y el etiquetado lo marca LOSSY por
        # su extensión. O sea: sin ffprobe se pierde una optimización, no la
        # correccion del resultado.
        "ffprobe": _existe("ffprobe"),
        "js_runtime": _runtime_js(),
        "tiddl": tiene_tiddl,
        "yt_dlp": tiene_ytdlp,
        # FLAC necesita las dos cosas: tiddl para bajar y ffmpeg para extraer.
        "puede_flac": tiene_tiddl and ffmpeg,
        "puede_referencia": tiene_ytdlp and ffmpeg,
    }


def clases_tidal():
    """Devuelve (TidalAPI, TidalClient) de tiddl.

    El import está acá y no dentro del método que lo usa para poder verificarlo
    en un test sin credenciales. Nació de un bug real: decía `TidalApi` y la
    clase es `TidalAPI`. Como el import ocurría recién al usar la sesión, la
    conexión de Tidal se veía exitosa y después no bajaba ningún audio, sin
    ninguna pista de por qué.
    """
    from tiddl.core.api import TidalAPI, TidalClient

    return TidalAPI, TidalClient


# ============================================================
# Sesión de Tidal, aislada por usuario
# ============================================================


class TidalSession:
    """Sesión de Tidal de UN usuario. Token en memoria, cache en dir temporal
    propio, todo borrado en `close()`.

    Uso:
        s = TidalSession()
        info = s.iniciar_login()          # mostrarle el código al usuario
        ... s.esperar_login(info)         # poll hasta que confirme en tidal.com
        s.close()                         # borra token y cache
    """

    def __init__(self):
        self._token = None
        self._refresh_token = None
        self._expires_at = 0
        self.user_id = None
        self.country_code = None
        # Cache aislado: requests_cache guarda respuestas de la API, que pueden
        # incluir datos de la cuenta. No se comparte entre usuarios.
        self._cache_dir = tempfile.mkdtemp(prefix="migrador_tidal_")
        self._api = None

    # ---- login por device-code (la contraseña la pone el usuario en Tidal) ----

    def iniciar_login(self):
        """Arranca el flujo device-code. Devuelve los datos para mostrarle al
        usuario a dónde ir y qué código poner. Nunca pedimos su contraseña."""
        from tiddl.core.auth import AuthAPI

        d = AuthAPI().get_device_auth()
        return {
            "device_code": d.deviceCode,
            "user_code": d.userCode,
            "url": f"https://{d.verificationUriComplete}",
            "interval": d.interval,
            "expires_in": d.expiresIn,
        }

    def poll_login(self, device_code):
        """Consulta una vez si el usuario ya confirmó.
        Devuelve 'ok', 'pendiente', o un mensaje de error."""
        from tiddl.core.auth import AuthAPI, AuthClientError

        try:
            auth = AuthAPI().get_auth(device_code)
        except AuthClientError as e:
            # authorization_pending: la persona todavía no confirmó.
            # slow_down: confirmamos demasiado seguido; tampoco es un error, sólo
            # hay que esperar un poco más. Devolver "error: slow_down" hacía que
            # la interfaz mostrara un código crudo por algo que estaba yendo bien.
            if e.error in ("authorization_pending", "slow_down"):
                return "pendiente"
            return f"error: {e.error}"

        # Guardamos SÓLO lo que la API necesita. El resto del perfil (email,
        # nombre, dirección, teléfono, cumpleaños) se descarta a propósito.
        self._token = auth.access_token
        self._refresh_token = getattr(auth, "refresh_token", None)
        self._expires_at = int(time.time()) + int(auth.expires_in)
        self.user_id = str(auth.user_id)
        self.country_code = auth.user.countryCode
        self._api = None
        return "ok"

    def esperar_login(self, info, log=print):
        """Poll hasta que el usuario confirme o expire el código."""
        limite = time.time() + info["expires_in"]
        while time.time() < limite:
            time.sleep(max(int(info.get("interval") or 2), 1))
            estado = self.poll_login(info["device_code"])
            if estado == "ok":
                log(T("aud.tidal_conectada"))
                return True
            if estado != "pendiente":
                log(f"[tidal] {estado}")
                return False
        log(T("aud.codigo_expiro"))
        return False

    @property
    def conectada(self):
        return bool(self._token) and time.time() < self._expires_at

    def _refrescar_si_hace_falta(self):
        if self._token and time.time() >= self._expires_at - 60 and self._refresh_token:
            from tiddl.core.auth import AuthAPI

            try:
                auth = AuthAPI().refresh_token(self._refresh_token)
                self._token = auth.access_token
                self._expires_at = int(time.time()) + int(auth.expires_in)
                self._api = None
            except Exception:  # noqa: BLE001 (si el refresco falla, la sesion sigue con el token viejo)
                pass

    @property
    def api(self):
        """TidalApi de esta sesión, con cache propio."""
        if not self._token:
            raise RuntimeError(T("aud.sin_cuenta"))
        self._refrescar_si_hace_falta()
        if self._api is None:
            TidalAPI, TidalClient = clases_tidal()
            client = TidalClient(
                token=self._token,
                cache_name=os.path.join(self._cache_dir, "api_cache"),
            )
            # Los dos se llenan al completar el login, y `_token` de arriba ya
            # garantiza que ocurrió. Se comprueba igual porque la API los pide
            # como texto y un None acá saldría como un 400 sin explicación.
            if not self.user_id or not self.country_code:
                raise RuntimeError(T("aud.sin_cuenta"))
            self._api = TidalAPI(client, self.user_id, self.country_code)
        return self._api

    def close(self):
        """Borra token y cache. Llamar siempre al terminar la sesión."""
        self._token = self._refresh_token = None
        self._expires_at = 0
        self.user_id = self.country_code = self._api = None
        shutil.rmtree(self._cache_dir, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


# ============================================================
# Índice por ISRC, el corazón del matcheo exacto
# ============================================================


class TidalAuthError(RuntimeError):
    """La sesión de Tidal no sirve (token vencido o revocado).

    Se distingue de "no encontré al artista" a propósito: son dos problemas con
    soluciones distintas, y confundirlos manda al usuario a buscar por el lado
    equivocado. Si el token venció hay que reconectar la cuenta, no revisar el
    nombre del artista.
    """


def buscar_artista_tidal(session, nombre):
    """Encuentra el artist_id en Tidal. Devuelve (id, nombre) o (None, None).

    Lanza TidalAuthError si el problema es la sesión y no la búsqueda.
    """
    try:
        res = session.api.get_search(nombre)
    except Exception as e:
        texto = str(e).lower()
        if "401" in texto or "token" in texto or "unauthorized" in texto:
            raise TidalAuthError(T("aud.sesion_vencida")) from e
        return None, None
    artistas = getattr(res, "artists", None)
    items = getattr(artistas, "items", None) or []
    if not items:
        return None, None

    objetivo = _norm(nombre)
    for a in items:  # coincidencia exacta primero
        if _norm(getattr(a, "name", "")) == objetivo:
            return getattr(a, "id", None), getattr(a, "name", "")
    a = items[0]  # si no, el primero que ranquea Tidal
    return getattr(a, "id", None), getattr(a, "name", "")


def construir_indice_isrc(session, artista, log=print):
    """Baja la discografía completa del artista en Tidal y arma un índice
    {ISRC -> lista de apariciones}.

    Esto es lo que permite matchear por código en vez de por título: el ISRC
    identifica la grabación de forma única, así que un match por ISRC es exacto.
    Pero la misma grabación está en el single, en el álbum y en cada compilado,
    y cada aparición trae su número de track y su UPC. Antes se guardaba una
    sola, la del último release procesado, y el tema del álbum podía quedar con
    el número y el UPC del single, marcado como orden confirmado.
    """
    try:
        artist_id, nombre_tidal = buscar_artista_tidal(session, artista)
    except TidalAuthError as e:
        log(f"[tidal] {e}")
        return {}, None
    if not artist_id:
        log(T("aud.artista_no_encontrado", artista=artista))
        return {}, None

    log(T("aud.tidal_artista", artista=nombre_tidal, id=artist_id))
    indice = {}
    items = []
    # Dos cosas que hay que pedir explícitamente:
    #  - filter: por defecto la API devuelve SÓLO "ALBUMS". Sin pedir también
    #    "EPSANDSINGLES" ningún single ni EP entra al índice, que en un catálogo
    #    DIY es la mayor parte del material.
    #  - paginación: el límite por defecto es 10 álbumes (máximo 100 por página),
    #    así que sin paginar una discografía grande queda cortada en el ítem 10.
    for filtro in ("ALBUMS", "EPSANDSINGLES"):
        offset = 0
        while True:
            try:
                pagina = session.api.get_artist_albums(
                    artist_id, limit=PAGINA_TIDAL, offset=offset, filter=filtro
                )
            except Exception as e:  # noqa: BLE001 (lo que devuelva Tidal se informa y se corta el listado)
                log(T("aud.no_pude_listar", filtro=filtro, error=e))
                break
            lote = getattr(pagina, "items", None) or []
            items.extend(lote)
            total = getattr(pagina, "totalNumberOfItems", 0) or 0
            offset += len(lote)
            if not lote or offset >= total:
                break
    log(T("aud.releases", n=len(items)))

    for al in items:
        album_id = getattr(al, "id", None)
        if not album_id:
            continue
        tracks = []
        # Idem con los tracks: el límite por defecto es 20 y un álbum largo o un
        # recopilado se cortaría por la mitad.
        offset = 0
        while True:
            try:
                pagina = session.api.get_album_items(album_id, limit=PAGINA_TIDAL, offset=offset)
            except Exception:  # noqa: BLE001 (idem, sin album items no hay mas paginas)
                break
            lote = getattr(pagina, "items", None) or []
            tracks.extend(lote)
            total = getattr(pagina, "totalNumberOfItems", 0) or 0
            offset += len(lote)
            if not lote or offset >= total:
                break

        for it in tracks:
            t = getattr(it, "item", it)
            isrc = (getattr(t, "isrc", "") or "").upper().strip()
            if not isrc:
                continue
            indice.setdefault(isrc, []).append(
                {
                    "track_id": getattr(t, "id", None),
                    "album_id": album_id,
                    "album_title": getattr(al, "title", ""),
                    "album_tracks": len(tracks),
                    "upc": getattr(al, "upc", "") or "",
                    "track_number": getattr(t, "trackNumber", None),
                    "volume_number": getattr(t, "volumeNumber", None),
                    "title": getattr(t, "title", ""),
                    # Etiquetas de calidad que declara Tidal (a confirmar al bajar).
                    "tags": list(getattr(getattr(t, "mediaMetadata", None), "tags", []) or []),
                }
            )

    log(T("aud.indice", isrc=len(indice), releases=len(items)))
    return indice, artist_id


def _digitos(upc):
    """El UPC sin ceros adelante: el mismo código con 12 y con 13 dígitos."""
    return re.sub(r"\D", "", upc or "").lstrip("0")


def release_de_tidal(p, indice):
    """El release de Tidal que es este producto, o None.

    Por UPC si el producto lo tiene y Tidal lo trae. Si no, el release que
    contiene más ISRC del producto y, entre los que empatan, el de tamaño más
    parecido: un single de un tema y el álbum de doce contienen los dos al
    tema, pero sólo uno es este producto.
    """
    isrcs = {(t.get("isrc") or "").upper().strip() for t in p["tracks"]} - {""}
    por_album = {}
    for isrc in isrcs:
        for ap in indice.get(isrc) or []:
            por_album.setdefault(ap["album_id"], {})[isrc] = ap
    if not por_album:
        return None
    upc = _digitos(p.get("upc"))
    if upc:
        for album_id, aps in por_album.items():
            if any(_digitos(a.get("upc")) == upc for a in aps.values()):
                return album_id

    def cercania(album_id):
        aps = por_album[album_id]
        tamano = next(iter(aps.values())).get("album_tracks") or len(aps)
        return (len(aps), -abs(tamano - p["track_count"]))

    return max(por_album, key=cercania)


def matchear_por_isrc(productos: list[Producto], indice, log=print):
    """Cruza el catálogo relevado contra el índice de Tidal por ISRC.

    Para bajar el audio sirve cualquier aparición: es la misma grabación. El
    número de track, el disco y el UPC, en cambio, sólo se toman del release de
    Tidal que es este producto (`release_de_tidal`), y sólo si ese release trae
    todos sus tracks: el álbum que tiene dos de los tres temas de un compilado
    no es el compilado, y sus números no son los de éste.
    """
    hit = miss = sin_isrc = 0
    for p in productos:
        encontrados = 0
        propio = release_de_tidal(p, indice)
        suyas = []
        for t in p["tracks"]:
            isrc = (t.get("isrc") or "").upper().strip()
            if not isrc:
                t["tidal"] = None
                sin_isrc += 1
                continue
            apariciones = indice.get(isrc) or []
            mia = next((a for a in apariciones if a["album_id"] == propio), None)
            t["tidal"] = mia or (apariciones[0] if apariciones else None)
            if not t["tidal"]:
                miss += 1
                continue
            hit += 1
            encontrados += 1
            if mia and mia.get("track_number"):
                suyas.append((t, mia))

        # Un orden que confirmó o cambió el usuario no se toca: lo que dice
        # quien conoce el disco vale más que el tracklist de una tienda, y la
        # hoja lo anuncia como «confirmed (manual)».
        a_mano = p.get("orden_como") == "manual"
        if propio is not None and len(suyas) == p["track_count"] and a_mano:
            upc = next((m.get("upc") for _t, m in suyas if m.get("upc")), "")
            if upc and not p.get("upc"):
                p["upc"] = upc
        elif propio is not None and len(suyas) == p["track_count"]:
            for t, mia in suyas:
                # Deezer ya verificó el mismo release: su número se respeta.
                if t.get("orden_fuente") != "deezer":
                    t["track_number"] = mia["track_number"]
                    if mia.get("volume_number"):
                        t["disc_number"] = mia["volume_number"]
                    t["orden_fuente"] = "tidal"
            upc = next((m.get("upc") for _t, m in suyas if m.get("upc")), "")
            if upc and not p.get("upc"):
                p["upc"] = upc
            p["tracks"].sort(key=lambda t: (t.get("disc_number") or 1, t.get("track_number") or 0))
            p["order_unconfirmed"] = False
        p["tidal_cobertura"] = f"{encontrados}/{p['track_count']}"

    log(T("aud.match", hit=hit, miss=miss, sin_isrc=sin_isrc))
    return productos


# ============================================================
# Descarga NIVEL A, Tidal FLAC
# ============================================================


def bajar_flac(session, track_id, dest_dir, calidad="LOSSLESS"):
    """Baja un track de Tidal y devuelve (ruta, etiqueta_calidad, formato).

    Verifica el formato REAL de lo que llegó: `extract_flac` sondea el codec y
    devuelve `.m4a` si Tidal sirvió AAC porque no hay máster lossless. En ese
    caso el archivo se etiqueta como lossy, no como apto para entrega.
    """
    from pathlib import Path
    from tiddl.core.utils import get_track_stream_data
    from tiddl.core.utils.ffmpeg import extract_flac
    from tiddl.core.metadata import add_track_metadata

    stream = session.api.get_track_stream(track_id, calidad)
    data, ext = get_track_stream_data(stream)

    tmp = Path(dest_dir) / f"tidal_{track_id}{ext}"
    tmp.write_bytes(data)

    # Sólo intentamos extraer FLAC si Tidal dice que sirvió lossless.
    if getattr(stream, "audioQuality", "") in ("LOSSLESS", "HI_RES_LOSSLESS"):
        try:
            tmp = extract_flac(tmp)
        except Exception:  # noqa: BLE001 (sin extraer, queda el contenedor original y se etiqueta lossy)
            pass  # nos quedamos con el contenedor original

    try:
        add_track_metadata(tmp, session.api.get_track(track_id))
    except Exception:  # noqa: BLE001 (sin metadata embebida, pero el audio sirve)
        pass  # sin metadata embebida, pero el audio sirve

    formato = tmp.suffix.lower()
    etiqueta = ETIQUETA_LOSSLESS if formato in FORMATOS_LOSSLESS else ETIQUETA_LOSSY_TIDAL
    return tmp, etiqueta, formato


# ============================================================
# Descarga NIVEL B, YouTube (referencia lossy)
# ============================================================


def _falla(motivo, video_id, log, errores):
    """Registra el motivo del fallo y devuelve la terna vacía."""
    log(f"[yt] {video_id}: {motivo}")
    if errores is not None:
        errores.append(motivo)
    return None, None, None


# El argumento con el que el ejecutable empaquetado se corre a sí mismo como
# yt-dlp. Lo atiende `app/launcher.py` antes de levantar nada.
ARG_YTDLP_EMPAQUETADO = "--yt-dlp"


def _buscar_en_path(nombre):
    """Ruta absoluta de un ejecutable, buscada SÓLO en las carpetas del PATH.

    No se usa `shutil.which` porque en Windows antepone la carpeta de trabajo a
    la búsqueda, y el ejecutable portable se abre con doble clic desde
    Descargas: un `yt-dlp.exe` que una página haya dejado ahí se ejecutaría en
    lugar del de verdad. Las carpetas relativas del PATH se saltean por lo
    mismo.
    """
    exts = [""]
    if os.name == "nt":
        exts += [e.lower() for e in os.environ.get("PATHEXT", ".EXE;.BAT;.CMD").split(";") if e]
    for carpeta in os.environ.get("PATH", "").split(os.pathsep):
        if not carpeta or not os.path.isabs(carpeta):
            continue
        for ext in exts:
            candidato = os.path.join(carpeta, nombre + ext)
            if os.path.isfile(candidato) and os.access(candidato, os.X_OK):
                return candidato
    return None


def comando_ytdlp():
    """Cómo invocar yt-dlp, como lista, o None si no hay.

    Primero el módulo, que es lo mismo que mira `verificar_entorno()` para
    decir que yt-dlp está: antes se detectaba el módulo y se llamaba a un
    programa `yt-dlp` del PATH, así que la variante completa, que trae el
    módulo adentro, decía que podía bajar audio y fallaba al intentarlo en
    cualquier máquina sin yt-dlp instalado aparte. Empaquetado, el intérprete
    es el propio ejecutable, que se atiende a sí mismo con ARG_YTDLP_EMPAQUETADO.
    """
    try:
        import yt_dlp  # noqa: F401

        if getattr(sys, "frozen", False):
            return [sys.executable, ARG_YTDLP_EMPAQUETADO]
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        pass
    ruta = _buscar_en_path("yt-dlp")
    return [ruta] if ruta else None


def argumentos_ytdlp(video_id, salida, js=None):
    """Los argumentos para bajar un audio de referencia, sin el ejecutable.

    `--ignore-config` es seguridad, no preferencia: sin eso yt-dlp lee un
    `yt-dlp.conf` de la carpeta de trabajo, y ahí un `--exec` plantado corre lo
    que diga. El `--` antes de la URL deja claro que lo que sigue no es una
    opción, aunque hoy la URL la armemos nosotros.
    """
    args = ["--ignore-config", "-f", "bestaudio", "--no-playlist", "--quiet", "--no-warnings"]
    if js:
        # Sin runtime de JS, YouTube deprecó la extracción y las URLs dan 403.
        args += ["--js-runtimes", js]
    return args + ["-o", str(salida), "--", f"https://www.youtube.com/watch?v={video_id}"]


def bajar_referencia_youtube(video_id, dest_dir, log=print, errores=None):
    """Baja el mejor audio disponible de YouTube, SIN recomprimir.

    Si `errores` es una lista, se le agrega el motivo del fallo. Sin eso el
    usuario ve "sin audio" y no tiene forma de saber si el video se borró, si es
    privado o si hay un problema de red.

    No convertimos a WAV a propósito: la fuente ya es lossy, así que pasarla a
    WAV multiplicaría el peso por ~50 sin recuperar nada. Guardamos el stream
    original (Opus/M4A), que es lo más fiel a lo que YouTube tiene.
    """
    from pathlib import Path

    salida = Path(dest_dir) / f"yt_{video_id}.%(ext)s"
    base = comando_ytdlp()
    if not base:
        return _falla(T("aud.sin_ytdlp"), video_id, log, errores)
    cmd = base + argumentos_ytdlp(video_id, salida, _runtime_js())
    try:
        # `cwd` en la carpeta del trabajo, que creamos nosotros: nada que haya
        # en la carpeta desde la que se abrió la app puede meterse en la corrida.
        subprocess.run(cmd, capture_output=True, text=True, timeout=600, check=True, cwd=str(dest_dir))
    except FileNotFoundError:
        return _falla(T("aud.sin_ytdlp"), video_id, log, errores)
    except subprocess.CalledProcessError as e:
        # yt-dlp explica el motivo real en stderr ("Video unavailable", "Private
        # video", "Sign in to confirm your age"...). Es justo lo que el usuario
        # necesita saber para decidir qué hacer con ese track.
        crudo = (e.stderr or "").strip().splitlines()
        motivo = next(
            (x.replace("ERROR:", "").strip() for x in reversed(crudo) if "ERROR" in x.upper()),
            crudo[-1] if crudo else T("aud.fallo_descarga"),
        )
        return _falla(motivo[:160], video_id, log, errores)
    except subprocess.TimeoutExpired:
        return _falla(T("aud.timeout"), video_id, log, errores)

    for f in Path(dest_dir).glob(f"yt_{video_id}.*"):
        return f, ETIQUETA_YOUTUBE, f.suffix.lower()
    return _falla(T("aud.sin_archivo"), video_id, log, errores)


# ============================================================
# Orquestación
# ============================================================


def fetch_audio(
    productos, session=None, usar_referencia=True, dest_dir=None, calidad="LOSSLESS", log=print, avance=None
):
    """Baja el audio de todos los tracks de los productos seleccionados.

    Estrategia: si hay sesión de Tidal y el track matcheó por ISRC, va por FLAC.
    Si no y `usar_referencia`, cae a YouTube etiquetado como referencia. Cada
    track queda con `audio_path`, `audio_label` y `audio_format`.

    `avance(hechos, total)` se llama al terminar cada descarga, para la barra:
    es la fase más larga del armado y antes no informaba nada.
    """
    dest_dir = dest_dir or tempfile.mkdtemp(prefix="migrador_audio_")
    os.makedirs(dest_dir, exist_ok=True)
    tracks = [t for p in productos for t in p["tracks"]]

    con_tidal = [
        t for t in tracks if session and session.conectada and (t.get("tidal") or {}).get("track_id")
    ]
    sin_tidal = [t for t in tracks if t not in con_tidal]

    def _init(t):
        t["audio_path"] = t["audio_label"] = t["audio_format"] = None

    for t in tracks:
        _init(t)

    hechos = {"n": 0}

    def _avanzar():
        hechos["n"] += 1
        if avance:
            avance(hechos["n"], max(len(tracks), hechos["n"]))

    # --- Nivel A: Tidal ---
    def _tidal(t):
        try:
            ruta, etiqueta, fmt = bajar_flac(session, t["tidal"]["track_id"], dest_dir, calidad)
            t["audio_path"], t["audio_label"], t["audio_format"] = str(ruta), etiqueta, fmt
        except Exception as e:  # noqa: BLE001 (el motivo va al track y el resto del lote sigue)
            t["audio_error"] = str(e)[:160]
        return t

    if con_tidal:
        log(T("aud.por_tidal", n=len(con_tidal), calidad=calidad))
        with ThreadPoolExecutor(max_workers=TIDAL_WORKERS) as ex:
            for i, t in enumerate(ex.map(_tidal, con_tidal), 1):
                _avanzar()
                estado = t.get("audio_format") or T("aud.error", motivo=t.get("audio_error", ""))
                # Sin caracteres fuera de cp1252: la consola de Windows los
                # rechaza y cortaría la migración con UnicodeEncodeError.
                log(
                    T("aud.uno", fuente="tidal", i=i, n=len(con_tidal), titulo=t["track"][:40], estado=estado)
                )

    # --- Nivel B: YouTube como referencia ---
    fallidos = [t for t in con_tidal if not t.get("audio_path")]
    pendientes = (sin_tidal + fallidos) if usar_referencia else []

    def _yt(t):
        errs = []
        if not t.get("video_id"):
            # Un tema que no apareció en YouTube (se sumó de Deezer): no hay
            # video del que sacar la referencia.
            t["audio_error"] = T("aud.sin_video")
            return t
        ruta, etiqueta, fmt = bajar_referencia_youtube(
            t.get("video_id"), dest_dir, log=lambda *_: None, errores=errs
        )
        if ruta:
            t["audio_path"], t["audio_label"], t["audio_format"] = str(ruta), etiqueta, fmt
        elif errs:
            # Antes esto se descartaba y el usuario veía "sin audio" sin motivo.
            t["audio_error"] = errs[-1]
        return t

    if pendientes:
        log(T("aud.por_youtube", n=len(pendientes)))
        with ThreadPoolExecutor(max_workers=YT_WORKERS) as ex:
            for i, t in enumerate(ex.map(_yt, pendientes), 1):
                _avanzar()
                motivo = t.get("audio_error") or T("aud.motivo_desconocido")
                estado = t.get("audio_format") or T("aud.sin_audio", motivo=motivo)
                log(T("aud.uno", fuente="yt", i=i, n=len(pendientes), titulo=t["track"][:40], estado=estado))

    aptos = sum(1 for t in tracks if (t.get("audio_format") or "") in FORMATOS_LOSSLESS)
    ref = sum(
        1 for t in tracks if t.get("audio_path") and (t.get("audio_format") or "") not in FORMATOS_LOSSLESS
    )
    log(T("aud.listos", aptos=aptos, ref=ref, sin=len(tracks) - aptos - ref))
    return productos, dest_dir
