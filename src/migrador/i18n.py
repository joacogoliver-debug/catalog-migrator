# -*- coding: utf-8 -*-
"""
Textos de la app en español e inglés.

Todo lo que el usuario lee sale de acá: los mensajes del log, los errores, los
rótulos de las planillas y el contenido de los archivos que van adentro del ZIP.
La interfaz tiene su propio catálogo en `app/web/i18n.js`, porque se dibuja en el
navegador y pedirle cada rótulo al servidor sería absurdo.

Cómo se usa:

    from migrador.i18n import T
    log(T("portadas.buscando", n=3, total=10))

Tres decisiones que el resto del código da por sentadas:

  - **La clave es el contrato, no el texto.** Si falta una traducción se cae al
    español, y si falta la clave entera se devuelve la clave. Nunca revienta: un
    texto sin traducir es un problema de traducción, no un motivo para que la app
    no arranque.

  - **El idioma es global y de un solo usuario.** Esto es una app de escritorio
    que corre para una persona, así que un módulo con estado alcanza y sobra. Si
    algún día sirviera a varios, esto hay que repensarlo.

  - **Las cabeceras de la hoja de ingesta no están acá y no se traducen.** Son
    los nombres de campo que espera la distribuidora, no texto para leer. Ver
    `paquete.COLUMNAS_INGESTA`.
"""

import os

IDIOMAS = ("es", "en")
POR_DEFECTO = "es"

_actual = POR_DEFECTO


# ============================================================
# Estado
# ============================================================


def idioma():
    """El idioma en uso, siempre uno de IDIOMAS."""
    return _actual


def poner_idioma(codigo):
    """Cambia el idioma. Devuelve el que quedó puesto.

    Acepta basura sin quejarse (un config.json editado a mano, una variable de
    entorno rara) y en ese caso deja el que había.
    """
    global _actual
    c = (codigo or "").strip().lower()[:2]
    if c in IDIOMAS:
        _actual = c
    return _actual


def idioma_forzado():
    """El idioma impuesto por `MIGRADOR_IDIOMA`, o "" si no está puesta.

    Gana sobre todo lo demás, incluso sobre lo que el usuario eligió en la app.
    Existe por dos motivos: permite arrancar la app en un idioma sin tocar la
    config, y hace que los tests y el CI sean deterministas en vez de depender
    del locale de la máquina que los corre.
    """
    v = (os.environ.get("MIGRADOR_IDIOMA") or "").strip().lower()[:2]
    return v if v in IDIOMAS else ""


def _aplicar_forzado():
    """Deja puesto `MIGRADOR_IDIOMA` apenas se importa el módulo.

    Sin esto, la variable sólo tenía efecto cuando el servidor resolvía el
    idioma al atender /api/config, y todo lo que corriera antes salía en
    español: el `--diagnostico` del launcher, un script que importe `paquete`
    para armar un ZIP, cualquier uso del motor sin servidor. El README dice que
    `MIGRADOR_IDIOMA=en` alcanza para tener la app en inglés, y ahora es cierto
    también fuera del servidor.

    No se mira el locale del sistema acá a propósito: eso es el último escalón
    de la prioridad y lo resuelve `server.idioma_guardado()`, que primero tiene
    que poder ver la config del usuario y el idioma.txt del instalador.
    """
    forzado = idioma_forzado()
    if forzado:
        poner_idioma(forzado)


def idioma_del_sistema():
    """El idioma que parece querer el sistema operativo.

    Se mira el entorno primero porque es lo que respeta un usuario que arranca
    la app con LANG puesto a mano, y recién después la config regional. Cualquier
    cosa que no sea inglés cae en español, que es el idioma del proyecto.
    """
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        v = (os.environ.get(var) or "").strip().lower()
        if v[:2] in IDIOMAS:
            return v[:2]

    try:
        import locale

        v = locale.getlocale()[0] or ""
        if not v:
            # En Windows getlocale() devuelve None hasta que alguien llama a
            # setlocale. getdefaultlocale está deprecada pero es lo único que
            # contesta sin efectos de borde.
            import warnings

            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                v = locale.getdefaultlocale()[0] or ""
        v = v.strip().lower()
        if v.startswith("en"):
            return "en"
        if v.startswith("es"):
            return "es"
        # Windows devuelve nombres largos tipo "English_United States".
        if v.startswith("english"):
            return "en"
        if v.startswith("spanish"):
            return "es"
    except Exception:  # noqa: BLE001 (el locale del sistema varia por plataforma)
        pass
    return POR_DEFECTO


# ============================================================
# Traducción
# ============================================================


def T(clave, **kw):
    """El texto de `clave` en el idioma actual, con los parámetros aplicados.

    Los parámetros van con formato de `str.format`: "{n} de {total}".
    """
    entrada = TEXTOS.get(clave)
    if entrada is None:
        return clave
    txt = entrada.get(_actual) or entrada.get(POR_DEFECTO) or clave
    if not kw:
        return txt
    try:
        return txt.format(**kw)
    except (KeyError, IndexError, ValueError):
        # Una llave de formato que no llegó no puede tumbar un relevamiento de
        # cuarenta minutos. Se devuelve el texto crudo y se sigue.
        return txt


def claves_sin_traducir(a="es", b="en"):
    """Las claves que existen en `a` y faltan en `b`. La usa el test."""
    return sorted(k for k, v in TEXTOS.items() if v.get(a) and not v.get(b))


# ============================================================
# Catálogo
#
# Ordenado por módulo. La clave lleva el prefijo del módulo que la emite, así
# buscar de dónde sale un texto es un grep y no una cacería.
# ============================================================

TEXTOS = {
    # ---- server ------------------------------------------------------------
    "server.idioma_invalido": {
        "es": "Idioma no reconocido. Los que hay son: {idiomas}.",
        "en": "Unknown language. The ones available are: {idiomas}.",
    },
    "server.falta_url": {
        "es": "Pegá el link del canal de YouTube.",
        "en": "Paste the YouTube channel link.",
    },
    "srv.deezer_link_invalido": {
        "es": (
            "Ese link no es el de un artista de Deezer. Tiene que ser el de su perfil, como "
            "https://www.deezer.com/es/artist/27"
        ),
        "en": (
            "That link is not a Deezer artist. It has to be the artist's profile, like "
            "https://www.deezer.com/en/artist/27"
        ),
    },
    "server.url_larga": {
        "es": "Ese link es demasiado largo para ser un canal de YouTube.",
        "en": "That link is too long to be a YouTube channel.",
    },
    # ---- errores de la YouTube Data API -------------------------------------
    # Lo que devuelve Google no está pensado para mostrarse: viene en inglés, con
    # jerga y a veces con HTML adentro. Acá está traducido y con la salida
    # concreta al lado.
    "yt.cuota_compartida": {
        "es": (
            "Se agotó el cupo diario de la API de YouTube. Si esta copia trae una "
            "clave compartida, el cupo se reparte entre todos los que la usan. "
            "Cargando tu propia clave tenés el cupo entero para vos, es gratis y se "
            "saca en tres pasos."
        ),
        "en": (
            "The YouTube API daily quota ran out. If this copy ships with a shared "
            "key, the quota is split across everyone using it. With your own key you "
            "get the whole quota to yourself; it is free and takes three steps."
        ),
    },
    "yt.cuota": {
        "es": (
            "Se agotó el cupo diario de la API de YouTube. Cargando tu propia clave "
            "tenés el cupo entero para vos, es gratis y se saca en tres pasos."
        ),
        "en": (
            "The YouTube API daily quota ran out. With your own key you get the whole "
            "quota to yourself; it is free and takes three steps."
        ),
    },
    "yt.rate_limit": {
        "es": (
            "YouTube está recibiendo demasiadas consultas seguidas desde esta clave. "
            "Esperá un minuto y probá de nuevo."
        ),
        "en": ("YouTube is getting too many requests in a row from this key. Wait a minute and try again."),
    },
    "yt.clave_invalida": {
        "es": (
            "YouTube rechazó la clave. Revisá que la hayas copiado entera y que sea "
            "una clave de API, no un ID de cliente."
        ),
        "en": (
            "YouTube turned the key down. Check that you copied it whole and that it "
            "is an API key, not a client ID."
        ),
    },
    "yt.api_sin_habilitar": {
        "es": (
            "El proyecto de esta clave no tiene habilitada la YouTube Data API v3. "
            "Entrá a Google Cloud Console, buscá esa API en la biblioteca y "
            "habilitala."
        ),
        "en": (
            "The project behind this key does not have YouTube Data API v3 enabled. "
            "Go to Google Cloud Console, find that API in the library and enable it."
        ),
    },
    "yt.clave_restringida": {
        "es": (
            "Las restricciones de esta clave no permiten usarla desde esta "
            "computadora. En Google Cloud Console, dejá la restricción de "
            "aplicación en «Ninguna» y restringila sólo por API."
        ),
        "en": (
            "This key's restrictions do not allow using it from this computer. In "
            'Google Cloud Console, set the application restriction to "None" and '
            "restrict it by API only."
        ),
    },
    "yt.prohibido": {
        "es": "YouTube no permitió la consulta con esta clave.",
        "en": "YouTube did not allow the request with this key.",
    },
    "yt.sin_lista": {
        "es": "YouTube no publica la lista de videos de este canal.",
        "en": "YouTube does not publish this channel's list of videos.",
    },
    "yt.error_generico": {
        "es": "YouTube respondió un error ({codigo}). {mensaje}",
        "en": "YouTube answered with an error ({codigo}). {mensaje}",
    },
    "yt.sin_conexion": {
        "es": "No pude hablar con la API de YouTube. Revisá que haya conexión a internet. ({detalle})",
        "en": "Could not reach the YouTube API. Check that there is an internet connection. ({detalle})",
    },
    "yt.certificado": {
        "es": (
            "Hay conexión, pero no pude verificar el certificado de YouTube. Suele pasar con un "
            "antivirus o una red de oficina que revisa el tráfico seguro: probá desde otra red. ({detalle})"
        ),
        "en": (
            "There is a connection, but YouTube's certificate could not be verified. This usually "
            "comes from an antivirus or an office network that inspects secure traffic: try another "
            "network. ({detalle})"
        ),
    },
    "yt.sin_respuesta": {
        "es": "No pude hablar con la API de YouTube. ({detalle})",
        "en": "Could not reach the YouTube API. ({detalle})",
    },
    "yt.url_no_reconocida": {
        "es": (
            "No pude sacar el canal de ese link. Sirve el link del canal (con @nombre o con "
            "/channel/UC…) o el de cualquier tema del artista."
        ),
        "en": (
            "Could not work out the channel from that link. Use the channel link (with @name "
            "or /channel/UC…) or the link of any of the artist's songs."
        ),
    },
    "yt.video_no_encontrado": {
        "es": "No encontré ese tema en YouTube. Revisá el link, o pegá el del canal.",
        "en": "Could not find that song on YouTube. Check the link, or paste the channel's.",
    },
    "yt.canal_no_encontrado": {
        "es": "No se encontró el canal ({canal}). Revisá la URL.",
        "en": "Channel not found ({canal}). Check the URL.",
    },
    "yt.falta_clave": {
        "es": "Falta la API key de YouTube en el servidor.",
        "en": "The YouTube API key is missing on the server.",
    },
    "yt.canal_vacio": {
        "es": "El canal no tiene productos para relevar.",
        "en": "The channel has no releases to survey.",
    },
    "yt.sin_lanzamientos": {
        "es": (
            "No encontré lanzamientos en este canal: ninguno de sus {n} videos tiene "
            "la descripción auto-generada de YouTube (la que dice «Provided to "
            "YouTube by»). Eso pasa cuando el canal es un OAC con videos subidos a "
            "mano. Probá pegando el link del canal «<artista> - Topic», que es el "
            "que YouTube genera solo con el catálogo distribuido."
        ),
        "en": (
            "No releases found on this channel: none of its {n} videos carries "
            "YouTube's auto-generated description (the one that says \"Provided to "
            'YouTube by"). That happens when the channel is an official artist '
            "channel with hand-uploaded videos. Try pasting the link to the "
            '"<artist> - Topic" channel, the one YouTube builds on its own from '
            "the distributed catalog."
        ),
    },
    # ---- relevamiento: el log del trabajo -----------------------------------
    "rel.resolviendo": {"es": "Resolviendo canal…", "en": "Working out the channel…"},
    "rel.buscando_topic": {
        "es": "El canal no es un Topic: buscando el Topic del artista…",
        "en": "This is not a Topic channel: looking up the artist's Topic…",
    },
    "rel.uso_topic": {"es": "Uso el canal Topic: {canal}", "en": "Using the Topic channel: {canal}"},
    "rel.listando": {"es": "Listando productos…", "en": "Listing releases…"},
    "rel.por_buscador": {
        "es": (
            "YouTube no publica la lista de este canal: lo listo por el buscador, "
            "que gasta 100 unidades de cuota cada 50 temas."
        ),
        "en": (
            "YouTube does not publish this channel's list: listing it through search, "
            "which costs 100 quota units per 50 tracks."
        ),
    },
    "rel.listado_reusado": {
        "es": "Este canal ya se listó en esta sesión: uso ese listado, sin gastar cuota de YouTube.",
        "en": "This channel was already listed in this session: reusing that, at no YouTube quota.",
    },
    "rel.bajando_metadata": {
        "es": "Bajando metadata de {n} productos…",
        "en": "Fetching metadata for {n} releases…",
    },
    "rel.descartados": {
        "es": "Descarté {n} videos que no son lanzamientos.",
        "en": "Left out {n} videos that are not releases.",
    },
    "rel.buscando_codigos": {
        "es": "Buscando códigos ISRC y UPC (Deezer)…",
        "en": "Looking up ISRC and UPC codes (Deezer)…",
    },
    "rel.armando_excel": {"es": "Armando el Excel…", "en": "Building the spreadsheet…"},
    "rel.listando_n": {"es": "Listando videos: {h} de {t}", "en": "Listing videos: {h} of {t}"},
    "rel.metadata_n": {"es": "Metadata: {h} de {t}", "en": "Metadata: {h} of {t}"},
    "rel.codigos_n": {"es": "Códigos: {h} de {t} tracks", "en": "Codes: {h} of {t} tracks"},
    "rel.deezer_motivo": {
        "es": "Lo que contestó Deezer: {motivo}",
        "en": "What Deezer answered: {motivo}",
    },
    "rel.deezer_fallas": {
        "es": (
            "Deezer no respondió {n} consultas: los códigos que faltan pueden estar ahí. "
            "Probá relevar de nuevo en un rato."
        ),
        "en": (
            "Deezer did not answer {n} requests: the missing codes may be there. Try surveying "
            "again in a while."
        ),
    },
    "rel.deezer_resultado": {
        "es": "Deezer: códigos para {matched} de {n} tracks, UPC de {albumes} álbumes",
        "en": "Deezer: codes for {matched} of {n} tracks, UPC for {albumes} albums",
    },
    "rel.musicbrainz": {
        "es": "MusicBrainz (respaldo): {n} sin ISRC",
        "en": "MusicBrainz (fallback): {n} without ISRC",
    },
    # ---- orquestador --------------------------------------------------------
    "mig.agrupados": {
        "es": "{productos} productos a partir de {tracks} tracks",
        "en": "{productos} releases out of {tracks} tracks",
    },
    "mig.via_topic": {
        "es": "Pegaste «{pedido}»; se relevó su Topic, «{topic}»",
        "en": 'You pasted "{pedido}"; its Topic was surveyed instead, "{topic}"',
    },
    "mig.descartados": {
        "es": "Quedaron afuera {n} videos que no son lanzamientos",
        "en": "{n} videos were left out because they are not releases",
    },
    "mig.comparando_deezer": {
        "es": "Comparando con la discografía del artista en Deezer…",
        "en": "Comparing against the artist's discography on Deezer…",
    },
    "mig.cortado_por_cuota": {
        "es": "La cuota de YouTube se acabó a mitad del listado: el catálogo quedó incompleto, con {n} temas",
        "en": "The YouTube quota ran out mid-listing: the catalog is incomplete, with {n} tracks",
    },
    "mig.comparacion_fallo": {
        "es": "No pude comparar con la discografía de Deezer; sigo con lo relevado de YouTube. ({detalle})",
        "en": "Could not compare against the Deezer discography; using YouTube's data only. ({detalle})",
    },
    "mig.verificados_por_tracklist": {
        "es": "Discos verificados contra Deezer por su lista de temas: {n}",
        "en": "Releases verified against Deezer by their tracklist: {n}",
    },
    "mig.isrc_de_discografia": {
        "es": "La discografía de Deezer completó ISRC que la búsqueda no había encontrado: {n}",
        "en": "The Deezer discography filled in ISRCs the search had not found: {n}",
    },
    "mig.faltan_en_youtube": {
        "es": "Deezer tiene {n} grabaciones, en {releases} lanzamientos, que no aparecieron en YouTube",
        "en": "Deezer has {n} recordings, across {releases} releases, that did not show up on YouTube",
    },
    "mig.seleccionados": {
        "es": "Seleccionados {n} de {total} productos",
        "en": "{n} of {total} releases selected",
    },
    "mig.seleccion_vacia": {
        "es": "La selección quedó vacía: revisá los filtros.",
        "en": "The selection came out empty: check the filters.",
    },
    "mig.falta_ffmpeg": {
        "es": "Audio: falta ffmpeg: no puedo extraer FLAC. Revisá la instalación.",
        "en": "Audio: ffmpeg is missing, so FLAC cannot be extracted. Check the install.",
    },
    "mig.sin_tidal": {
        "es": "Audio: sin cuenta de Tidal conectada: el audio será de referencia (lossy)",
        "en": "Audio: no Tidal account connected, so the audio will be a lossy reference",
    },
    "mig.sin_referencia": {
        "es": "Audio: falta yt-dlp o ffmpeg: no puedo bajar ni la referencia",
        "en": "Audio: yt-dlp or ffmpeg is missing, so not even the reference can be downloaded",
    },
    # ---- audio --------------------------------------------------------------
    "aud.codigo_expiro": {
        "es": "[tidal] el código expiró sin confirmación",
        "en": "[tidal] the code expired without confirmation",
    },
    "aud.sin_cuenta": {
        "es": "La cuenta de Tidal no está conectada.",
        "en": "The Tidal account is not connected.",
    },
    "aud.sesion_vencida": {
        "es": "La sesión de Tidal no es válida o venció. Volvé a conectar la cuenta.",
        "en": "The Tidal session is not valid or has expired. Connect the account again.",
    },
    "aud.artista_no_encontrado": {
        "es": (
            "[tidal] no encontré a '{artista}' en el catálogo de Tidal. Si el nombre "
            "difiere del de Tidal, el match por ISRC no se puede armar."
        ),
        "en": (
            "[tidal] could not find '{artista}' in Tidal's catalog. If the name differs "
            "from Tidal's, the ISRC match cannot be built."
        ),
    },
    "aud.no_pude_listar": {
        "es": "[tidal] no pude listar {filtro}: {error}",
        "en": "[tidal] could not list {filtro}: {error}",
    },
    "aud.releases": {
        "es": "[tidal] releases en la discografía: {n}",
        "en": "[tidal] releases in the discography: {n}",
    },
    "aud.indice": {
        "es": "[tidal] índice armado: {isrc} ISRC en {releases} releases",
        "en": "[tidal] index built: {isrc} ISRCs across {releases} releases",
    },
    "aud.match": {
        "es": "[tidal] match por ISRC: {hit} encontrados, {miss} sin match, "
        "{sin_isrc} sin ISRC en el relevamiento",
        "en": "[tidal] ISRC match: {hit} found, {miss} unmatched, {sin_isrc} with no ISRC in the survey",
    },
    "aud.fallo_descarga": {
        "es": "falló la descarga",
        "en": "the download failed",
    },
    "aud.sin_ytdlp": {"es": "yt-dlp no está instalado", "en": "yt-dlp is not installed"},
    "aud.timeout": {"es": "tardó demasiado y se canceló", "en": "it took too long and was cancelled"},
    "aud.sin_video": {
        "es": "no apareció en YouTube: no hay video del que sacar la referencia",
        "en": "it did not show up on YouTube: there is no video to take the reference from",
    },
    "aud.sin_archivo": {
        "es": "yt-dlp terminó pero no dejó ningún archivo",
        "en": "yt-dlp finished but left no file",
    },
    "aud.listos": {
        "es": "[audio] listos: {aptos} aptos para entrega, {ref} de referencia, {sin} sin audio",
        "en": "[audio] done: {aptos} fit for delivery, {ref} reference, {sin} with no audio",
    },
    # ---- servidor -----------------------------------------------------------
    "srv.aceptar_terminos": {
        "es": "Hay que aceptar los términos para usar la herramienta.",
        "en": "You have to accept the terms to use the tool.",
    },
    "srv.pega_clave": {
        "es": "Pegá la clave de la API de YouTube.",
        "en": "Paste the YouTube API key.",
    },
    "srv.clave_rara": {
        "es": "Eso no parece una clave de API.",
        "en": "That does not look like an API key.",
    },
    "srv.clave_no_funciono": {
        "es": "La clave no funcionó. {error}",
        "en": "The key did not work. {error}",
    },
    "srv.clave_sin_probar": {
        "es": "No se pudo probar la clave, así que no la guardé. {error}",
        "en": "The key could not be tested, so it was not saved. {error}",
    },
    "srv.trabajo_en_curso": {
        "es": "Ya hay un trabajo en curso. Esperá a que termine o cancelalo.",
        "en": "There is already a job running. Wait for it to finish or cancel it.",
    },
    "srv.falta_clave": {
        "es": "Falta configurar la clave de la API de YouTube.",
        "en": "The YouTube API key has not been set up.",
    },
    "srv.poco_espacio": {
        "es": (
            "Queda poco espacio en disco ({libre} GB libres) y este paquete necesita al "
            "menos {minimo} GB. Liberá espacio y probá de nuevo."
        ),
        "en": (
            "Disk space is running low ({libre} GB free) and this package needs at least "
            "{minimo} GB. Free up space and try again."
        ),
    },
    "srv.elegi_algo": {
        "es": "Elegí al menos una cosa para descargar.",
        "en": "Pick at least one thing to download.",
    },
    "srv.sin_seleccion": {
        "es": "No hay productos seleccionados.",
        "en": "No releases are selected.",
    },
    "srv.paquete_listo": {"es": "Paquete listo.", "en": "Package ready."},
    "srv.armando_zip": {"es": "Armando el ZIP", "en": "Building the ZIP"},
    "srv.audio_desactivado": {
        "es": "El módulo de audio está desactivado.",
        "en": "The audio module is turned off.",
    },
    "srv.sin_tidal_en_curso": {
        "es": "No hay una conexión de Tidal en curso.",
        "en": "There is no Tidal connection in progress.",
    },
    "srv.content_length": {
        "es": "El pedido trae un Content-Length inválido.",
        "en": "The request has an invalid Content-Length.",
    },
    "srv.productos_encontrados": {"es": "{n} productos encontrados.", "en": "{n} releases found."},
    "srv.productos_encontrados_uno": {"es": "{n} producto encontrado.", "en": "{n} release found."},
    "srv.preparando": {"es": "Preparando", "en": "Getting ready"},
    "job.listo": {"es": "Listo.", "en": "Done."},
    "job.cancelado": {"es": "Cancelado.", "en": "Cancelled."},
    "aud.tidal_conectada": {"es": "[tidal] cuenta conectada", "en": "[tidal] account connected"},
    "aud.tidal_artista": {
        "es": "[tidal] artista: {artista} (id {id})",
        "en": "[tidal] artist: {artista} (id {id})",
    },
    "aud.por_tidal": {
        "es": "[audio] {n} tracks por Tidal ({calidad})",
        "en": "[audio] {n} tracks from Tidal ({calidad})",
    },
    "aud.por_youtube": {
        "es": "[audio] {n} tracks por YouTube (referencia lossy)",
        "en": "[audio] {n} tracks from YouTube (lossy reference)",
    },
    "aud.uno": {
        "es": "[audio] {fuente} {i}/{n} {titulo} -> {estado}",
        "en": "[audio] {fuente} {i}/{n} {titulo} -> {estado}",
    },
    "aud.error": {"es": "ERROR {motivo}", "en": "ERROR {motivo}"},
    "aud.sin_audio": {"es": "SIN AUDIO ({motivo})", "en": "NO AUDIO ({motivo})"},
    "aud.motivo_desconocido": {"es": "motivo desconocido", "en": "unknown reason"},
    "srv.catalogo_cambio": {
        "es": "El catálogo cambió: se relevó otro artista en otra ventana. Recargá la app.",
        "en": "The catalog changed: another artist was surveyed in another window. Reload the app.",
    },
    "srv.sin_chunked": {
        "es": "El pedido llegó por partes y este servidor no lo acepta así.",
        "en": "The request came in chunks and this server does not take it that way.",
    },
    "srv.pedido_grande": {"es": "El pedido es demasiado grande.", "en": "The request is too large."},
    "srv.pedido_cortado": {"es": "El pedido llegó cortado.", "en": "The request arrived truncated."},
    "srv.json_invalido": {"es": "El pedido no es JSON válido.", "en": "The request is not valid JSON."},
    "srv.json_no_objeto": {
        "es": "El pedido tiene que ser un objeto JSON.",
        "en": "The request has to be a JSON object.",
    },
    "srv.sin_catalogo": {"es": "No hay un catálogo cargado.", "en": "No catalog is loaded."},
    "srv.archivo_vacio": {
        "es": "No llegó ningún archivo, o llegó dañado. Elegilo de nuevo.",
        "en": "No file arrived, or it arrived damaged. Pick it again.",
    },
    "srv.archivo_grande": {
        "es": "El archivo es demasiado grande (el tope es 5 MB).",
        "en": "The file is too large (the limit is 5 MB).",
    },
    "srv.comparacion_vencida": {
        "es": "Esa comparación ya no está: el catálogo cambió. Compará de nuevo con el archivo.",
        "en": "That comparison is gone: the catalog changed. Compare again with the file.",
    },
    "srv.no_se_pudo_guardar_informe": {
        "es": "No se pudo guardar el informe en la carpeta Descargas: {detalle}",
        "en": "The report could not be saved to the Downloads folder: {detalle}",
    },
    "srv.importacion_vencida": {
        "es": "Esa importación ya no vale: el catálogo cambió o ya se aplicó. Elegí el archivo de nuevo.",
        "en": (
            "That import is no longer valid: the catalog changed or it was already applied. "
            "Pick the file again."
        ),
    },
    "srv.zip_vencido": {
        "es": "El paquete ya no está disponible. Generalo de nuevo.",
        "en": "The package is no longer available. Build it again.",
    },
    "srv.no_se_pudo_guardar": {
        "es": "No se pudo guardar el paquete en la carpeta Descargas: {detalle}",
        "en": "The package could not be saved to the Downloads folder: {detalle}",
    },
    "srv.no_se_pudo_guardar_relevamiento": {
        "es": "No se pudo guardar el relevamiento en la carpeta Descargas: {detalle}",
        "en": "The survey could not be saved to the Downloads folder: {detalle}",
    },
    "srv.guardado_no_esta": {
        "es": "Ese archivo ya no está donde se guardó.",
        "en": "That file is no longer where it was saved.",
    },
    "srv.no_se_pudo_mostrar": {
        "es": "No se pudo abrir la carpeta: {detalle}",
        "en": "The folder could not be opened: {detalle}",
    },
    "srv.actualizacion_sin_respuesta": {
        "es": "No se pudo consultar cuál es la última versión. Revisá la conexión y probá de nuevo.",
        "en": "Could not check which version is the latest. Check your connection and try again.",
    },
    "srv.trabajo_no_existe": {"es": "Ese trabajo ya no existe.", "en": "That job no longer exists."},
    "srv.rechazado": {"es": "Pedido rechazado.", "en": "Request rejected."},
    "srv.rechazado_token": {
        "es": "Pedido rechazado. Recargá la app.",
        "en": "Request rejected. Reload the app.",
    },
    "srv.no_encontrado": {"es": "No encontrado.", "en": "Not found."},
    "srv.inesperado": {"es": "Error inesperado. {error}", "en": "Unexpected error. {error}"},
    "srv.falta_index": {"es": "Falta index.html.", "en": "index.html is missing."},
    # ---- trabajos -----------------------------------------------------------
    "job.error": {"es": "Hubo un error.", "en": "Something went wrong."},
    # ---- launcher -----------------------------------------------------------
    # El cuerpo del reporte de `--diagnostico` queda en español a propósito: no
    # es algo que se lea en el uso normal, es un volcado técnico para pegar en un
    # issue, y quien lo lee del otro lado es el autor.
    "app.nombre": {"es": "Migrador de Catálogos", "en": "Catalog Migrator"},
    "lau.h_puerto": {
        "es": "Puerto local. 0 = elegir uno libre (recomendado).",
        "en": "Local port. 0 = pick a free one (recommended).",
    },
    "lau.h_no_abrir": {
        "es": "No abrir la interfaz; sólo dejar el servidor escuchando.",
        "en": "Do not open the interface; just leave the server listening.",
    },
    "lau.h_navegador": {
        "es": "Abrir en el navegador normal, con pestañas y barra de direcciones.",
        "en": "Open in the regular browser, with tabs and an address bar.",
    },
    "lau.h_sin_ventana": {
        "es": "No usar la ventana propia; abrir con el motor web del sistema.",
        "en": "Do not use the app's own window; open with the system web engine.",
    },
    "lau.h_diagnostico": {
        "es": "Escribir un reporte de qué puede hacer la app y salir.",
        "en": "Write a report of what the app can do here, and exit.",
    },
    # Etiquetas del reporte de --diagnostico. El README pide mandarlo cuando algo
    # no arranca, asi que se lee, y tiene que leerse en el idioma de quien lo abre.
    "diag.fecha": {"es": "fecha", "en": "date"},
    "diag.plataforma": {"es": "plataforma", "en": "platform"},
    "diag.empaquetado": {"es": "empaquetado", "en": "packaged"},
    "diag.url": {"es": "url local", "en": "local url"},
    "diag.clave": {"es": "clave de YouTube configurada", "en": "YouTube key configured"},
    "diag.audio": {"es": "modulo de audio", "en": "audio module"},
    "diag.entorno": {"es": "entorno de audio:", "en": "audio environment:"},
    "diag.ventana": {"es": "ventana:", "en": "window:"},
    "diag.pywebview_ok": {"es": "  pywebview importa: si", "en": "  pywebview imports: yes"},
    "diag.pywebview_no": {
        "es": "  pywebview importa: no ({error})",
        "en": "  pywebview imports: no ({error})",
    },
    "diag.prueba_ventana": {
        "es": "  abrir una ventana de prueba: {resultado}",
        "en": "  open a test window: {resultado}",
    },
    "diag.abrio_si": {"es": "si", "en": "yes"},
    "diag.abrio_no": {"es": "no abrio", "en": "did not open"},
    "diag.prueba_fallo": {
        "es": "  abrir una ventana de prueba: FALLO ({tipo}: {error})",
        "en": "  open a test window: FAILED ({tipo}: {error})",
    },
    "diag.titulo_prueba": {"es": "Prueba de ventana", "en": "Window test"},
    "diag.detalle": {"es": "  detalle: {detalle}", "en": "  detail: {detalle}"},
    "diag.guardado": {"es": "Guardado en: {ruta}", "en": "Saved to: {ruta}"},
    "lau.ctrl_c": {"es": "Ctrl+C para cerrar.", "en": "Ctrl+C to close."},
    "lau.cerrando": {"es": "Cerrando…", "en": "Closing…"},
    "lau.escuchando": {"es": "Escuchando en {url}", "en": "Listening on {url}"},
    "lau.primera_vez": {
        "es": "Primera vez: la app te va a pedir la clave de la API de YouTube.",
        "en": "First run: the app will ask you for the YouTube API key.",
    },
    "lau.ventana_propia": {
        "es": "Abrí la app en su propia ventana. Al cerrarla, la app termina unos minutos después.",
        "en": "Opened the app in its own window. Once you close it, the app ends a few minutes later.",
    },
    "lau.en_navegador": {
        "es": "Abrí la app en tu navegador. Al cerrar la pestaña, la app termina unos minutos después.",
        "en": "Opened the app in your browser. Once you close the tab, the app ends a few minutes later.",
    },
    "lau.sin_ventanas": {
        "es": "No queda ninguna ventana de la app abierta: cierro.",
        "en": "No app window is left open: closing.",
    },
    "lau.cerrar_titulo": {"es": "Hay un trabajo en curso", "en": "A job is running"},
    "lau.cerrar_con_trabajo": {
        "es": "Si cerrás ahora, se pierde lo que está haciendo. ¿Cerrar igual?",
        "en": "If you close now, what it is doing is lost. Close anyway?",
    },
    "lau.cerrar_sin_guardar_titulo": {"es": "Hay cambios sin guardar", "en": "There are unsaved changes"},
    "lau.cerrar_sin_guardar": {
        "es": (
            "Cambiaste cosas a mano y no guardaste el relevamiento. Si cerrás ahora, se pierden. "
            "¿Cerrar igual?"
        ),
        "en": (
            "You changed things by hand and did not save the survey. If you close now, they are lost. "
            "Close anyway?"
        ),
    },
    "lau.no_arranco": {
        "es": "No se pudo iniciar la app: {error}",
        "en": "Could not start the app: {error}",
    },
    "lau.detalle_en": {"es": "El detalle quedó en: {ruta}", "en": "The detail is in: {ruta}"},
    # ---- portadas -----------------------------------------------------------
    # `cover_status` se muestra en el log y dentro del aviso "Sin portada: …",
    # así que se traduce. No se compara contra su texto en ningún lado.
    "por.sin_match": {"es": "no está en Apple Music", "en": "not on Apple Music"},
    "por.fallo_descarga": {
        "es": "está en Apple Music pero falló la descarga",
        "en": "it is on Apple Music but the download failed",
    },
    "por.bajo_minimo": {
        "es": "{px}x{px}, DEBAJO DEL MINIMO de ingesta ({min}x{min})",
        "en": "{px}x{px}, BELOW THE INGESTION MINIMUM ({min}x{min})",
    },
    "por.maximo_apple": {
        "es": "{px}x{px}, el máximo que tiene Apple",
        "en": "{px}x{px}, the largest Apple has",
    },
    "por.una": {
        "es": "Portada {i} de {total}, {titulo}: {estado}",
        "en": "Cover {i} of {total}, {titulo}: {estado}",
    },
    "por.total": {"es": "Portadas: {ok} de {total}", "en": "Covers: {ok} of {total}"},
    # ---- validar ------------------------------------------------------------
    # Estos mensajes viajan en cada hallazgo y terminan en tres lugares: la
    # pantalla 4, el informe de texto del ZIP y la hoja de validación. El
    # `codigo` del hallazgo no está acá porque no se traduce.
    "val.sin_titulo": {"es": "(sin título)", "en": "(untitled)"},
    "val.no_se_busco": {"es": "no se buscó", "en": "not looked up"},
    "val.portada_falta": {
        "es": "Sin portada: {motivo}.",
        "en": "No cover art: {motivo}.",
    },
    "val.portada_ilegible": {
        "es": "No se pudieron leer las dimensiones de la portada. Puede ser un formato no soportado.",
        "en": "Could not read the cover dimensions. It may be an unsupported format.",
    },
    "val.portada_no_cuadrada": {
        "es": "La portada es de {ancho}x{alto} y tiene que ser cuadrada.",
        "en": "The cover is {ancho}x{alto} and has to be square.",
    },
    "val.portada_chica": {
        "es": "La portada es de {ancho}x{alto}, por debajo del mínimo de {min}x{min}.",
        "en": "The cover is {ancho}x{alto}, below the {min}x{min} minimum.",
    },
    "val.portada_bajo_recomendado": {
        "es": "La portada es de {ancho}x{alto}. Entra, pero el recomendado es {rec}x{rec}.",
        "en": "The cover is {ancho}x{alto}. It passes, but {rec}x{rec} is the recommended size.",
    },
    "val.portada_modo_color": {
        "es": "La portada está {modo}. Varias tiendas la piden RGB y sin transparencia.",
        "en": "The cover is {modo}. Several stores ask for it in RGB and without transparency.",
    },
    "val.modo_gris": {"es": "en escala de grises", "en": "grayscale"},
    "val.modo_alfa": {"es": "con transparencia", "en": "transparent"},
    "val.modo_paleta": {"es": "en colores indexados (paleta)", "en": "indexed color (palette)"},
    "val.upc_ceros": {"es": "son todos ceros", "en": "it is all zeros"},
    "val.audio_no_apto": {
        "es": "{n} audio(s) de este producto son sólo de referencia (lossy): no son aptos para entregar.",
        "en": "{n} audio file(s) in this release are reference only (lossy): not fit for delivery.",
    },
    "val.isrc_confianza_media": {
        "es": (
            "El ISRC {isrc} salió de una coincidencia parecida pero no idéntica en Deezer. "
            "Verificalo contra lo que tiene tu distribuidora actual."
        ),
        "en": (
            "ISRC {isrc} came from a close but not identical match on Deezer. Check it against "
            "what your current distributor has."
        ),
    },
    "val.fecha_de_deezer": {
        "es": (
            "Lanzamientos con la fecha tomada de Deezer: {n}. YouTube no publica la fecha de "
            "esos discos; es la del álbum de Deezer contra el que se verificó cada uno, por su UPC."
        ),
        "en": (
            "Releases dated from Deezer: {n}. YouTube does not publish the date of those "
            "records; it is the date of the Deezer album each one was verified against, by its UPC."
        ),
    },
    "val.campos_a_completar": {
        "es": (
            "La hoja de ingesta trae campos que no salen de ninguna fuente pública (género, "
            "idioma, explicit, línea C, territorios): van marcados <<COMPLETAR>> y la "
            "distribuidora suele pedirlos."
        ),
        "en": (
            "The ingestion sheet has fields that do not come from any public source (genre, "
            "language, explicit, C line, territories): they are marked <<COMPLETAR>> and "
            "distributors usually ask for them."
        ),
    },
    "val.portada_cmyk": {
        "es": "La portada parece estar en CMYK y tiene que ser RGB.",
        "en": "The cover looks like CMYK and has to be RGB.",
    },
    "val.producto_sin_titulo": {
        "es": "El producto no tiene título.",
        "en": "The release has no title.",
    },
    "val.upc_no_verificado": {
        "es": (
            "Sin UPC. Deezer tiene estos temas en «{album}», que no parece este release, así que "
            "no se usó su UPC: habría sido el código de otro producto. Pedile el UPC de éste a tu "
            "distribuidora actual."
        ),
        "en": (
            'No UPC. Deezer has these songs on "{album}", which does not look like this release, '
            "so its UPC was not used: it would have been another release's code. Ask your current "
            "distributor for this one's UPC."
        ),
    },
    "val.upc_mezclado": {
        "es": (
            "Los tracks de este producto aparecen en Deezer bajo UPC distintos ({upcs}). "
            "Verificá cuál es el de este release antes de entregar."
        ),
        "en": (
            "The tracks of this release show up on Deezer under different UPCs ({upcs}). "
            "Check which one is this release's before delivering."
        ),
    },
    "val.release_en_dos_distribuidoras": {
        "es": (
            "Este release está en vivo en más de una distribuidora: {esta} y {otras}. Es lo normal a "
            "mitad de una migración, pero no para siempre: dalo de baja en la vieja recién cuando el "
            "nuevo esté publicado, y migrá uno solo de los dos."
        ),
        "en": (
            "This release is live at more than one distributor: {esta} and {otras}. That is normal "
            "halfway through a migration, but not forever: take it down at the old one only once the "
            "new one is live, and migrate just one of the two."
        ),
    },
    "val.artista_no_principal": {
        "es": (
            "El artista principal de este tema es {principal}, no {artista}. Puede ser un "
            "feat. en el disco de otro o un compilado: verificá quién controla el master antes "
            "de migrarlo."
        ),
        "en": (
            "This song's main artist is {principal}, not {artista}. It may be a feature on "
            "someone else's record or a compilation: check who controls the master before "
            "migrating it."
        ),
    },
    "val.upc_falta": {
        "es": "Sin UPC. La distribuidora va a asignar uno nuevo y se pierde la continuidad del release.",
        "en": "No UPC. The distributor will assign a new one and the release loses its continuity.",
    },
    "val.upc_invalido": {
        "es": "El UPC {upc} no es válido: {motivo}.",
        "en": "UPC {upc} is not valid: {motivo}.",
    },
    "val.upc_vacio": {"es": "vacío", "en": "empty"},
    "val.upc_no_digitos": {
        "es": "tiene caracteres que no son dígitos",
        "en": "it has characters that are not digits",
    },
    "val.upc_largo": {
        "es": "tiene {n} dígitos (se esperan 12 para UPC-A o 13 para EAN-13)",
        "en": "it has {n} digits (12 expected for UPC-A, 13 for EAN-13)",
    },
    "val.upc_check": {
        "es": "dígito verificador incorrecto (termina en {tiene}, debería ser {espera})",
        "en": "wrong check digit (it ends in {tiene}, it should be {espera})",
    },
    "val.anio_falta": {"es": "Sin año de lanzamiento.", "en": "No release year."},
    "val.anio_futuro": {
        "es": "El año de lanzamiento ({anio}) está en el futuro.",
        "en": "The release year ({anio}) is in the future.",
    },
    "val.anio_absurdo": {
        "es": "El año de lanzamiento ({anio}) no es plausible.",
        "en": "The release year ({anio}) is not plausible.",
    },
    "val.anio_invalido": {
        "es": "El año de lanzamiento ({anio}) no es un número.",
        "en": "The release year ({anio}) is not a number.",
    },
    "val.sello_falta": {
        "es": "Sin sello (℗). Varias distribuidoras lo piden.",
        "en": "No label (℗). Several distributors ask for it.",
    },
    "val.orden_sin_confirmar": {
        "es": "El orden de los tracks es estimado por fecha de subida y no está confirmado.",
        "en": "Track order is estimated from the upload date and is not confirmed.",
    },
    "val.corregido_a_mano": {
        "es": "Corregido a mano en la app: {que}.",
        "en": "Corrected by hand in the app: {que}.",
    },
    "val.corr_titulo": {
        "es": "el título (el relevamiento traía «{antes}»)",
        "en": "the title (the survey had “{antes}”)",
    },
    "val.corr_fecha": {
        "es": "la fecha (el relevamiento traía {antes})",
        "en": "the date (the survey had {antes})",
    },
    "val.corr_fecha_nueva": {
        "es": "la fecha (el relevamiento no traía ninguna)",
        "en": "the date (the survey had none)",
    },
    "val.corr_sello": {
        "es": "el sello (el relevamiento traía «{antes}»)",
        "en": "the label (the survey had “{antes}”)",
    },
    "val.corr_sello_nuevo": {
        "es": "el sello (el relevamiento no traía ninguno)",
        "en": "the label (the survey had none)",
    },
    "val.corr_temas_uno": {"es": "el título de 1 tema", "en": "the title of 1 track"},
    "val.corr_temas": {"es": "el título de {n} temas", "en": "the titles of {n} tracks"},
    "val.corr_orden": {"es": "el orden de los temas", "en": "the track order"},
    "val.corr_orden_confirmado": {
        "es": "el orden de los temas, que era estimado y se confirmó como estaba",
        "en": "the track order, which was estimated and was confirmed as it stood",
    },
    "val.solo_en_deezer": {
        "es": (
            "Este lanzamiento no apareció en YouTube: los datos son de Deezer y no se sabe qué "
            "distribuidora lo tiene hoy. Puede ser una colaboración que está en el canal de otro "
            "artista. Confirmá que es parte del catálogo antes de migrarlo."
        ),
        "en": (
            "This release did not show up on YouTube: the data comes from Deezer and its current "
            "distributor is unknown. It may be a collaboration that sits on another artist's "
            "channel. Confirm it belongs to the catalog before migrating it."
        ),
    },
    "val.solo_en_deezer_ajeno": {
        "es": (
            "Este lanzamiento no apareció en YouTube y en Deezer figura a nombre de {titular}, no "
            "de {artista}: es una colaboración, y lo más probable es que el master sea del otro "
            "artista. No lo migres sin confirmar de quién es."
        ),
        "en": (
            "This release did not show up on YouTube, and on Deezer it is credited to {titular}, "
            "not to {artista}: it is a collaboration, and the master most likely belongs to the "
            "other artist. Do not migrate it without confirming whose it is."
        ),
    },
    "val.temas_de_deezer": {
        "es": (
            "Temas de este disco que no aparecieron en YouTube y se sumaron con los datos de "
            "Deezer ({n}): {temas}. El disco es el mismo, lo dice el UPC; confirmá que siguen en él."
        ),
        "en": (
            "Tracks on this release that did not show up on YouTube and were added from Deezer "
            "({n}): {temas}. It is the same release, per its UPC; confirm they are still on it."
        ),
    },
    "val.upc_por_tracklist": {
        "es": (
            "El UPC es el de «{album}» en Deezer. Se lo reconoció por su lista de temas, que "
            "coincide con la de este disco, y no por la fecha de lanzamiento, que es otra o no se "
            "conoce. Suele ser el mismo release, con la fecha original de un lado y la de la "
            "edición digital del otro. Confirmalo."
        ),
        "en": (
            'The UPC is that of "{album}" on Deezer. It was recognized by its tracklist, which '
            "matches this record's, and not by the release date, which differs or is unknown. It "
            "is usually the same release, with the original date on one side and the digital "
            "edition's on the other. Confirm it."
        ),
    },
    "val.y_mas": {"es": "y {n} más", "en": "and {n} more"},
    "val.album_incompleto": {
        "es": (
            "Deezer tiene en este disco temas que no aparecieron en YouTube ({n}): {temas}. "
            "No están en el paquete. Revisá si son parte del disco antes de entregarlo."
        ),
        "en": (
            "Deezer has tracks on this release that did not show up on YouTube ({n}): {temas}. "
            "They are not in the package. Check whether they belong to the release before delivering it."
        ),
    },
    "val.track_sin_titulo": {"es": "El track no tiene título.", "en": "The track has no title."},
    "val.isrc_falta": {
        "es": "Sin ISRC. La distribuidora va a asignar uno nuevo y se pierde el historial de la grabación.",
        "en": "No ISRC. The distributor will assign a new one and the recording loses its history.",
    },
    "val.isrc_invalido": {
        "es": "El ISRC {isrc} no tiene el formato de 12 caracteres (CC-XXX-YY-NNNNN).",
        "en": "ISRC {isrc} does not follow the 12-character format (CC-XXX-YY-NNNNN).",
    },
    "val.duracion_falta": {"es": "Sin duración.", "en": "No length."},
    "val.duracion_larga": {
        "es": "Dura {minutos} minutos: puede ser un mix o un álbum entero en un solo video, no un track.",
        "en": "It runs {minutos} minutes: it may be a mix or a whole album in one video, not a track.",
    },
    "val.texto_como_formula": {
        "es": (
            "El texto empieza como una fórmula de planilla. En la hoja de ingesta va con un "
            "apóstrofo adelante para que no se ejecute al abrirla: revisá que el dato sea ése."
        ),
        "en": (
            "The text starts like a spreadsheet formula. In the ingestion sheet it carries a "
            "leading apostrophe so it does not run when opened: check that the value is right."
        ),
    },
    "val.titulo_con_ruido": {
        "es": "El título arrastra texto de YouTube, como (Official Video). Conviene limpiarlo.",
        "en": "The title carries YouTube text, such as (Official Video). Worth cleaning up.",
    },
    "val.isrc_duplicado": {
        "es": "el ISRC {isrc} está repetido adentro del mismo producto: aparece en '{uno}' y en '{otro}'",
        "en": "ISRC {isrc} is repeated within the same release: it shows up in '{uno}' and in '{otro}'",
    },
    # La misma grabación en dos releases, con el mismo código, es lo correcto:
    # el mensaje tiene que decir que se conserve, porque la salida obvia de un
    # «repetido» es pedir uno nuevo y eso parte el historial.
    "val.isrc_compartido": {
        "es": (
            "La misma grabación está en '{uno}' y en '{otro}', con el mismo ISRC ({isrc}). "
            "Es lo esperable si salió como single y después en el álbum: conservá el código, "
            "que es lo que mantiene su historial."
        ),
        "en": (
            "The same recording is in '{uno}' and in '{otro}', with the same ISRC ({isrc}). "
            "That is expected if it came out as a single and later on the album: keep the "
            "code, it is what preserves its history."
        ),
    },
    "val.isrc_compartidos": {
        "es": (
            "Grabaciones de este release que están también en otros, con el mismo ISRC ({n}): "
            "{temas}. Es lo esperable en un compilado, o cuando un single entró después en el "
            "álbum: conservá los códigos, que son lo que mantiene su historial."
        ),
        "en": (
            "Recordings on this release that are also on others, with the same ISRC ({n}): "
            "{temas}. That is expected on a compilation, or when a single later went onto the "
            "album: keep the codes, they are what preserves their history."
        ),
    },
    "val.isrc_otro_corte": {
        "es": (
            "El ISRC {isrc} está en '{uno}' y en '{otro}', con el mismo título y {n} segundos de "
            "diferencia. Suele ser la misma grabación entregada con otro corte, y entonces el "
            "código se conserva; si es una regrabación, lleva otro. Confirmalo antes de entregar."
        ),
        "en": (
            "ISRC {isrc} is in '{uno}' and in '{otro}', with the same title and {n} seconds apart. "
            "It is usually the same recording delivered with a different trim, and then the code "
            "is kept; if it is a re-recording, it takes another one. Confirm before delivering."
        ),
    },
    "val.isrc_match_dudoso": {
        "es": (
            "El ISRC {isrc} aparece en '{uno}' y en '{otro}', que no parecen la misma grabación "
            "(cambia el título o la duración). Lo más probable es que uno de los dos venga de una "
            "coincidencia equivocada: verificalo antes de entregar."
        ),
        "en": (
            "ISRC {isrc} shows up in '{uno}' and in '{otro}', which do not look like the same "
            "recording (the title or the length differ). Most likely one of them comes from a "
            "wrong match: check it before delivering."
        ),
    },
    "val.upc_duplicado_mismo_release": {
        "es": (
            "'{uno}' y '{otro}' son el mismo release en dos distribuidoras, con el mismo UPC "
            "({upc}). No se puede entregar dos veces: elegí uno solo de los dos."
        ),
        "en": (
            "'{uno}' and '{otro}' are the same release at two distributors, with the same UPC "
            "({upc}). It cannot be delivered twice: pick just one of the two."
        ),
    },
    "val.upc_duplicado": {
        "es": "el UPC {upc} está repetido: lo usan '{uno}' y '{otro}'",
        "en": "UPC {upc} is repeated: it is used by '{uno}' and '{otro}'",
    },
    # ---- validar: el informe de texto que va en el ZIP ----------------------
    "val.rep_titulo": {
        "es": "VALIDACIÓN PRE-ENTREGA: {artista}",
        "en": "PRE-DELIVERY VALIDATION: {artista}",
    },
    "val.rep_generado": {"es": "Generado: {fecha}", "en": "Generated: {fecha}"},
    "val.rep_productos": {"es": "Productos revisados", "en": "Releases checked"},
    "val.rep_tracks": {"es": "Tracks revisados", "en": "Tracks checked"},
    "val.rep_errores": {"es": "Errores", "en": "Errors"},
    "val.rep_avisos": {"es": "Avisos", "en": "Warnings"},
    "val.rep_sin_errores": {
        "es": "Sin errores de formato: nada de lo que se pudo revisar suele causar rechazo.",
        "en": "No format errors: nothing that could be checked usually causes a rejection.",
    },
    "val.rep_sin_errores_2": {
        "es": "No es una garantía de aceptación: mirá los avisos y lo que falta completar.",
        "en": "It does not guarantee acceptance: check the warnings and what is left to fill in.",
    },
    "val.rep_no_valida": {
        "es": (
            "Lo que esta validación NO mira: si la portada tiene texto, logos, URLs o precio, o\n"
            "si está agrandada; si los datos coinciden con lo que tu distribuidora actual\n"
            "tiene registrado; y las reglas propias de cada distribuidora."
        ),
        "en": (
            "What this validation does NOT look at: whether the cover has text, logos, URLs\n"
            "or a price, or has been upscaled; whether the data matches what your current\n"
            "distributor has on record; and each distributor's own rules."
        ),
    },
    "val.rep_con_errores_1": {
        "es": "! Hay errores que las distribuidoras suelen rechazar. Corregirlos",
        "en": "! There are errors distributors usually reject. Fix them",
    },
    "val.rep_con_errores_2": {
        "es": "  antes de la entrega.",
        "en": "  before delivering.",
    },
    "val.rep_h_errores": {"es": "ERRORES", "en": "ERRORS"},
    "val.rep_h_avisos": {"es": "AVISOS", "en": "WARNINGS"},
    "val.rep_catalogo": {"es": "(catálogo)", "en": "(catalog)"},
    # ---- paquete: cabeceras de las planillas --------------------------------
    # Estas SÍ se traducen: las lee el usuario. Las de la hoja de ingesta no,
    # porque son nombres de campo de la distribuidora (ver COLUMNAS_INGESTA).
    "paq.col_producto": {"es": "Producto", "en": "Release"},
    "paq.col_tipo": {"es": "Tipo", "en": "Type"},
    "paq.col_anio": {"es": "Año", "en": "Year"},
    "paq.col_track": {"es": "Track", "en": "Track"},
    "paq.col_duracion": {"es": "Duración", "en": "Length"},
    "paq.col_sello": {"es": "Sello", "en": "Label"},
    "paq.col_distribuidora": {"es": "Distribuidora", "en": "Distributor"},
    "paq.col_fuente": {"es": "Fuente / Calidad", "en": "Source / Quality"},
    "paq.col_archivo": {"es": "Archivo", "en": "File"},
    "paq.col_reproducciones": {"es": "Reproducciones", "en": "Plays"},
    "paq.col_url": {"es": "URL YouTube", "en": "YouTube URL"},
    # ---- paquete: nombres de archivo y de carpeta ---------------------------
    "paq.carpeta_raiz": {"es": "Migracion", "en": "Migration"},
    "paq.log_carpeta": {"es": "Carpeta {carpeta}", "en": "Folder {carpeta}"},
    "paq.log_zip_listo": {"es": "ZIP listo, {mb} MB", "en": "ZIP ready, {mb} MB"},
    # Va pegado al nombre del archivo de audio: es la última barrera para que un
    # lossy no se entregue por error, así que también tiene que leerse.
    "paq.tag_lossy": {"es": "[REFERENCIA-LOSSY]", "en": "[REFERENCE-LOSSY]"},
    # Va en el NOMBRE del archivo que se baja, asi que sin acentos ni espacios.
    "paq.f_zip_sufijo": {"es": "migracion", "en": "migration"},
    "paq.f_leeme": {"es": "_LEEME.txt", "en": "_READ ME.txt"},
    "paq.f_reporte": {"es": "_Reporte de migracion.txt", "en": "_Migration report.txt"},
    "paq.f_validacion": {"es": "_Validacion pre-entrega.txt", "en": "_Pre-delivery validation.txt"},
    "paq.f_catalogo": {"es": "_Catalogo completo.xlsx", "en": "_Full catalog.xlsx"},
    "paq.f_ingesta": {"es": "_Hoja de ingesta.csv", "en": "_Ingestion sheet.csv"},
    "paq.f_ingesta_xlsx": {"es": "_Hoja de ingesta.xlsx", "en": "_Ingestion sheet.xlsx"},
    "paq.f_datos": {"es": "datos.xlsx", "en": "data.xlsx"},
    "paq.f_portada": {"es": "portada.jpg", "en": "cover.jpg"},
    # ---- paquete: el reporte de migración -----------------------------------
    "paq.rep_titulo": {
        "es": "REPORTE DE MIGRACIÓN: {artista}",
        "en": "MIGRATION REPORT: {artista}",
    },
    "paq.rep_generado": {"es": "Generado: {fecha}", "en": "Generated: {fecha}"},
    "paq.rep_productos": {"es": "Productos seleccionados", "en": "Releases selected"},
    "paq.rep_tracks": {"es": "Tracks totales", "en": "Tracks in total"},
    "paq.rep_con_isrc": {"es": "Con ISRC", "en": "With ISRC"},
    "paq.rep_con_upc": {"es": "Productos con UPC", "en": "Releases with UPC"},
    "paq.rep_portadas": {"es": "Portadas obtenidas", "en": "Covers obtained"},
    "paq.rep_audio": {"es": "AUDIO", "en": "AUDIO"},
    "paq.rep_aptos": {
        "es": "Aptos para entrega (FLAC lossless)",
        "en": "Fit for delivery (lossless FLAC)",
    },
    "paq.rep_referencia": {"es": "Sólo referencia (lossy)", "en": "Reference only (lossy)"},
    "paq.rep_sin_audio": {"es": "Sin audio", "en": "No audio"},
    "paq.rep_sin_tidal": {
        "es": (
            "! No se conectó una cuenta de Tidal, así que NO hay audio apto para\n"
            "  entrega. Todo el audio de este paquete es referencia lossy de\n"
            "  YouTube. Para una entrega real hace falta el máster original."
        ),
        "en": (
            "! No Tidal account was connected, so there is NO audio fit for\n"
            "  delivery. Every audio file in this package is a lossy YouTube\n"
            "  reference. A real delivery needs the original master."
        ),
    },
    "paq.rep_algunos_aac": {
        "es": (
            "! Algunos tracks bajaron en AAC y no en FLAC: Tidal no tiene versión\n"
            "  lossless de esas grabaciones. Están marcados como lossy y NO\n"
            "  son aptos para entrega, hay que pedir el máster al sello/artista."
        ),
        "en": (
            "! Some tracks came down as AAC and not FLAC: Tidal has no lossless\n"
            "  version of those recordings. They are marked as lossy and are NOT\n"
            "  fit for delivery; ask the label or artist for the master."
        ),
    },
    "paq.rep_listado": {"es": "CÓMO SE LISTÓ EL CATÁLOGO", "en": "HOW THE CATALOG WAS LISTED"},
    "paq.rep_por_buscador": {
        "es": (
            "Por el buscador de YouTube. Temas: {n}. Unidades de cuota: {unidades}.\n"
            "YouTube ya no publica la lista de videos de los canales Topic, y su\n"
            "buscador no garantiza traer todo."
        ),
        "en": (
            "Through YouTube search. Tracks: {n}. Quota units: {unidades}.\n"
            "YouTube no longer publishes the list of videos of Topic channels, and\n"
            "its search does not guarantee a full listing."
        ),
    },
    "paq.rep_por_subidas": {
        "es": "Por la lista de subidas del canal. Temas: {n}. Unidades de cuota: {unidades}.",
        "en": "From the channel's uploads list. Tracks: {n}. Quota units: {unidades}.",
    },
    "paq.rep_cortado": {
        "es": (
            "ATENCIÓN: la cuota de YouTube se acabó a mitad del listado.\n"
            "Este catálogo está INCOMPLETO: faltan los temas más viejos."
        ),
        "en": (
            "WARNING: the YouTube quota ran out halfway through the listing.\n"
            "This catalog is INCOMPLETE: the oldest tracks are missing."
        ),
    },
    "paq.rep_sin_comparar": {
        "es": "No se comparó contra la discografía de Deezer: puede faltar algún tema sin que se note.",
        "en": "Not compared against the Deezer discography: a track may be missing without it showing.",
    },
    "paq.rep_completo": {
        "es": "Comparado con la discografía de {artista} en Deezer ({n} lanzamientos): no falta nada.",
        "en": "Compared against {artista}'s discography on Deezer ({n} releases): no recording is missing.",
    },
    "paq.rep_faltan": {
        "es": "EN DEEZER Y NO EN YOUTUBE. Grabaciones de {artista}: {n}",
        "en": "ON DEEZER BUT NOT ON YOUTUBE. Recordings by {artista}: {n}",
    },
    "paq.rep_faltan_nota": {
        "es": (
            "Puede ser que el buscador no las haya traído, que estén en el canal de\n"
            "otro artista (colaboraciones) o que nunca se hayan entregado a YouTube.\n"
            "Las marcadas como sumadas están en el catálogo con los datos de Deezer,\n"
            "y en este paquete sólo si se eligieron. Las demás hay que sumarlas a mano."
        ),
        "en": (
            "Search may not have returned them, they may sit on another artist's\n"
            "channel (collaborations) or they may never have been delivered to YouTube.\n"
            "Those flagged as added are in the catalog with Deezer's data, and in this\n"
            "package only if they were picked. The rest have to be added by hand."
        ),
    },
    "paq.rep_falta_relevado": {"es": "está en el catálogo, incompleto", "en": "in the catalog, incomplete"},
    "paq.rep_falta_no_relevado": {"es": "no apareció en YouTube", "en": "did not show up on YouTube"},
    "paq.rep_sumado_al_disco": {"es": "sumado a su disco", "en": "added to its release"},
    "paq.rep_sumado_aparte": {
        "es": "sumado como lanzamiento aparte, sólo en Deezer",
        "en": "added as a separate release, on Deezer only",
    },
    "paq.solo_en_deezer": {
        "es": "no apareció en YouTube: los datos son de Deezer y no se sabe su distribuidora",
        "en": "did not show up on YouTube: the data comes from Deezer and the distributor is unknown",
    },
    "paq.temas_de_deezer": {
        "es": "temas que no aparecieron en YouTube, sumados con los datos de Deezer ({n}): {temas}",
        "en": "tracks that did not show up on YouTube, added from Deezer ({n}): {temas}",
    },
    "paq.rep_faltan_parcial": {
        "es": "(la comparación quedó parcial: Deezer no contestó por todos los lanzamientos)",
        "en": "(the comparison is partial: Deezer did not answer for every release)",
    },
    "paq.falta_temas": {
        "es": "temas que Deezer tiene en este disco y no aparecieron en YouTube ({n}): {temas}",
        "en": "tracks Deezer has on this release that did not show up on YouTube ({n}): {temas}",
    },
    "paq.rep_pendientes": {"es": "PENDIENTES POR PRODUCTO", "en": "OPEN ITEMS BY RELEASE"},
    "paq.rep_sin_pendientes": {
        "es": "(ninguno: todos los productos quedaron completos)",
        "en": "(none: every release came out complete)",
    },
    "paq.rep_entorno": {"es": "ENTORNO", "en": "ENVIRONMENT"},
    "paq.si": {"es": "sí", "en": "yes"},
    "paq.no": {"es": "NO", "en": "NO"},
    "paq.falta_upc": {"es": "sin UPC", "en": "no UPC"},
    "paq.no_buscada": {"es": "no buscada", "en": "not looked up"},
    "paq.falta_portada": {"es": "sin portada ({motivo})", "en": "no cover ({motivo})"},
    "paq.falta_audio": {
        "es": "{n}/{total} tracks sin audio",
        "en": "{n}/{total} tracks with no audio",
    },
    "paq.falta_lossy": {
        "es": "{n} tracks sólo en calidad de referencia",
        "en": "{n} tracks at reference quality only",
    },
    "paq.falta_isrc": {"es": "{n} tracks sin ISRC", "en": "{n} tracks with no ISRC"},
    "paq.falta_orden": {
        "es": "orden de tracks sin confirmar (estimado por fecha de subida)",
        "en": "track order unconfirmed (estimated from the upload date)",
    },
    # ---- paquete: planillas -------------------------------------------------
    "paq.sin_audio": {"es": "sin audio", "en": "no audio"},
    "paq.hoja_catalogo": {"es": "Catálogo", "en": "Catalog"},
    "paq.hoja_producto": {"es": "Producto", "en": "Release"},
    "paq.hoja_ingesta": {"es": "Ingesta", "en": "Ingestion"},
    "paq.maestra_titulo": {
        "es": "{artista}: Catálogo para migración",
        "en": "{artista}: Catalog for migration",
    },
    "paq.maestra_sub": {
        "es": "Generado el {fecha}, {productos} productos, {tracks} tracks",
        "en": "Generated on {fecha}, {productos} releases, {tracks} tracks",
    },
    "paq.producto_sub": {
        "es": "{tipo}, {anio}, UPC {upc}, {tracks} tracks",
        "en": "{tipo}, {anio}, UPC {upc}, {tracks} tracks",
    },
    "paq.sin_fecha": {"es": "s/f", "en": "n/d"},
    "paq.sin_upc_par": {"es": "(sin UPC)", "en": "(no UPC)"},
    "mig.isrc_del_release": {
        "es": (
            "{n} temas tenían el ISRC de otra entrega de la misma grabación: se les puso el de su release."
        ),
        "en": (
            "{n} tracks had the ISRC of another delivery of the same recording: they now carry "
            "their own release's."
        ),
    },
    "val.isrc_otra_entrega": {
        "es": (
            "{n} grabaciones de este producto están en Deezer con dos ISRC, uno por cada entrega: "
            "{temas}. Se usa el de este release, que es el que corresponde a su UPC (por ejemplo "
            "{ejemplo}). Avisale a tu distribuidora: dos códigos para la misma grabación parten "
            "sus reproducciones."
        ),
        "en": (
            "{n} recordings in this release are on Deezer with two ISRCs, one per delivery: "
            "{temas}. This release's own is used, the one that goes with its UPC (for example "
            "{ejemplo}). Tell your distributor: two codes for the same recording split its plays."
        ),
    },
    # ---- evidencia: qué tan comprobado está cada código --------------------
    "val.isrc_inferido": {
        "es": (
            "{n} ISRC de este producto salieron de una sola fuente (la búsqueda por título, artista "
            "y duración) y no se pudieron comprobar en el tracklist del release: {temas}. Casi "
            "siempre son los correctos, pero conviene confirmarlos con tu distribuidora actual."
        ),
        "en": (
            "{n} ISRC(s) in this release came from a single source (the search by title, artist and "
            "length) and could not be checked against the release's tracklist: {temas}. They are "
            "almost always right, but it is worth confirming them with your current distributor."
        ),
    },
    "val.upc_inferido": {
        "es": (
            "El UPC {upc} salió de un álbum de Deezer que se llama igual, sin la fecha ni la lista "
            "de temas que lo confirmen como este release. Confirmalo con tu distribuidora actual."
        ),
        "en": (
            "UPC {upc} came from a Deezer album with the same title, with no date or tracklist to "
            "confirm it is this release. Confirm it with your current distributor."
        ),
    },
    "val.isrc_ambiguo": {
        "es": (
            "Hay más de una grabación que puede ser este tema, con el mismo título y la misma "
            "duración, y no se eligió ninguna: {codigos}. Elegí la correcta en la tabla del catálogo."
        ),
        "en": (
            "More than one recording could be this track, with the same title and length, and none "
            "was chosen: {codigos}. Pick the right one in the catalog table."
        ),
    },
    "val.campos_a_completar_parcial": {
        "es": (
            "Quedan campos sin cargar en algún producto: {campos}. En la hoja de ingesta van "
            "marcados <<COMPLETAR>>."
        ),
        "en": (
            "Some releases still have fields to fill in: {campos}. They are marked <<COMPLETAR>> "
            "in the ingestion sheet."
        ),
    },
    "paq.col_evidencia_isrc": {"es": "ISRC: qué tan comprobado", "en": "ISRC: how well checked"},
    "paq.col_evidencia_upc": {"es": "UPC: qué tan comprobado", "en": "UPC: how well checked"},
    "paq.nivel_confirmado": {"es": "confirmado", "en": "confirmed"},
    "paq.nivel_inferido": {"es": "inferido", "en": "inferred"},
    "paq.nivel_dudoso": {"es": "dudoso", "en": "doubtful"},
    "paq.nivel_manual": {"es": "cargado a mano", "en": "entered by hand"},
    "paq.nivel_importado": {"es": "del archivo de la distribuidora", "en": "from the distributor's file"},
    # ---- la hoja de pedido para la distribuidora actual ---------------------
    "paq.f_pedido": {
        "es": "_Pedido a la distribuidora actual.xlsx",
        "en": "_Request for your current distributor.xlsx",
    },
    "paq.hoja_pedido": {"es": "Pedido", "en": "Request"},
    "paq.ped_titulo": {"es": "{artista}: códigos del catálogo", "en": "{artista}: catalog codes"},
    "paq.ped_instrucciones": {
        "es": (
            "Para migrar este catálogo sin perder su historial necesitamos los códigos con que está "
            "entregado hoy.\n"
            "Por favor completen las columnas «UPC» e «ISRC» (las celdas en amarillo son las que no "
            "tenemos o no pudimos confirmar).\n"
            "Las columnas «que tenemos» son sólo de referencia: si un código no coincide, vale el de "
            "ustedes."
        ),
        "en": (
            "To move this catalog without losing its history we need the codes it is delivered "
            "with today.\n"
            "Please fill in the “UPC” and “ISRC” columns (the yellow cells are the ones we do not "
            "have or could not confirm).\n"
            "The “we have” columns are for reference only: if a code does not match, yours is the "
            "one that counts."
        ),
    },
    "paq.ped_distribuidora": {"es": "Distribuidora", "en": "Distributor"},
    "paq.ped_release": {"es": "Lanzamiento", "en": "Release"},
    "paq.ped_upc_tenemos": {"es": "UPC que tenemos", "en": "UPC we have"},
    "paq.ped_tema": {"es": "Tema", "en": "Track title"},
    "paq.ped_isrc_tenemos": {"es": "ISRC que tenemos", "en": "ISRC we have"},
    "paq.ped_pedido": {"es": "Qué necesitamos", "en": "What we need"},
    "paq.ped_falta": {"es": "falta el código", "en": "code missing"},
    "paq.ped_confirmar": {"es": "confirmar el código", "en": "confirm the code"},
    # ---- ediciones: lo que carga el usuario ---------------------------------
    "edi.producto_no_existe": {
        "es": "Ese producto ya no está en el catálogo. Relevalo de nuevo o recargá la ventana.",
        "en": "That release is no longer in the catalog. Survey it again or reload the window.",
    },
    "edi.track_no_existe": {
        "es": "Ese tema ya no está en el producto. Recargá la ventana.",
        "en": "That track is no longer in the release. Reload the window.",
    },
    "edi.isrc_invalido": {
        "es": (
            "«{isrc}» no tiene el formato de un ISRC: son 12 caracteres, dos letras del país, tres "
            "del registrante, dos dígitos del año y cinco del tema (AR-ABC-24-00001)."
        ),
        "en": (
            "“{isrc}” is not in ISRC format: 12 characters, two country letters, three registrant "
            "characters, two year digits and five for the track (AR-ABC-24-00001)."
        ),
    },
    "edi.upc_invalido": {
        "es": "«{upc}» no es un UPC válido: {motivo}.",
        "en": "“{upc}” is not a valid UPC: {motivo}.",
    },
    "edi.fecha_invalida": {
        "es": (
            "«{fecha}» no es una fecha que pueda leer. Escribila como 2019-03-08 o 8/3/2019, o "
            "sólo el año si no sabés el día."
        ),
        "en": (
            "I cannot read “{fecha}” as a date. Write it as 2019-03-08 or 8/3/2019 (day first), "
            "or just the year if you do not know the day."
        ),
    },
    "edi.campo_desconocido": {
        "es": "No se puede cargar ese campo desde acá: {campo}.",
        "en": "That field cannot be set from here: {campo}.",
    },
    # ---- importar: la planilla de la distribuidora actual -------------------
    "imp.no_se_lee": {
        "es": "No pude leer el archivo. Tiene que ser una planilla de Excel (.xlsx) o un CSV.",
        "en": "I could not read the file. It has to be an Excel spreadsheet (.xlsx) or a CSV.",
    },
    "imp.muy_grande": {
        "es": "El archivo es demasiado grande para ser una planilla de catálogo (el tope es 5 MB).",
        "en": "The file is too large to be a catalog spreadsheet (the limit is 5 MB).",
    },
    "imp.vacio": {"es": "El archivo está vacío.", "en": "The file is empty."},
    "imp.formato_no_soportado": {
        "es": "Ese formato no se puede leer. Guardalo como .xlsx o como CSV y volvé a elegirlo.",
        "en": "That format cannot be read. Save it as .xlsx or CSV and pick it again.",
    },
    "imp.sin_codigos": {
        "es": (
            "No encontré ninguna columna con ISRC o UPC válidos. Fijate que el archivo tenga una "
            "columna «ISRC» o «UPC» con los códigos."
        ),
        "en": (
            "I found no column with valid ISRCs or UPCs. Check that the file has an “ISRC” or "
            "“UPC” column with the codes."
        ),
    },
    # ---- plantilla: la planilla de carga de la distribuidora nueva -----------
    "pla.sin_encabezado": {
        "es": (
            "No encontré la fila de encabezados de la plantilla. Fijate que el archivo tenga una "
            "fila con los nombres de las columnas."
        ),
        "en": (
            "I could not find the template's header row. Check that the file has a row with the column names."
        ),
    },
    "pla.fila_vacia": {
        "es": (
            "Esa fila está vacía, o la plantilla no llega hasta ahí. Mirá en el archivo en qué fila "
            "están los nombres de las columnas."
        ),
        "en": (
            "That row is empty, or the template does not reach it. Check in the file which row "
            "holds the column names."
        ),
    },
    "pla.hoja_no_existe": {
        "es": "Esa hoja no está en la plantilla.",
        "en": "That sheet is not in the template.",
    },
    "pla.muy_grande": {
        "es": (
            "El archivo es demasiado grande para ser una plantilla vacía. Elegí la planilla tal "
            "como te la dio la distribuidora, sin datos cargados."
        ),
        "en": (
            "The file is too large to be an empty template. Pick the sheet as the distributor "
            "gave it to you, with no data in it."
        ),
    },
    "pla.con_macros": {
        "es": (
            "La plantilla trae macros (.xlsm) y la app no las puede conservar al llenarla. "
            "Guardala como .xlsx, sin macros, o como CSV, y volvé a elegirla."
        ),
        "en": (
            "The template has macros (.xlsm) and the app cannot keep them when filling it in. "
            "Save it as .xlsx, without macros, or as CSV, and pick it again."
        ),
    },
    "pla.no_se_puede_llenar": {
        "es": (
            "No puedo escribir debajo de los encabezados de esa plantilla: hay celdas combinadas "
            "donde van los temas. Descombinalas en el archivo y volvé a elegirlo."
        ),
        "en": (
            "I cannot write below that template's headers: there are merged cells where the "
            "tracks go. Unmerge them in the file and pick it again."
        ),
    },
    "pla.mapeo_invalido": {
        "es": "El mapeo de columnas no es válido. Recargá la ventana y elegí la plantilla de nuevo.",
        "en": "The column mapping is not valid. Reload the window and pick the template again.",
    },
    "srv.plantilla_vencida": {
        "es": "Esa plantilla ya no está cargada. Elegí el archivo de nuevo.",
        "en": "That template is no longer loaded. Pick the file again.",
    },
    # Sin extensión: la del archivo lleno es la de la plantilla que se subió
    # (ver `paquete.nombre_plantilla`).
    "paq.f_plantilla": {
        "es": "_Plantilla de la distribuidora nueva",
        "en": "_New distributor template",
    },
    "paq.log_plantilla": {"es": "Plantilla llena: {archivo}", "en": "Template filled in: {archivo}"},
    "paq.leeme_plantilla": {
        "es": """SOBRE LA PLANTILLA DE TU DISTRIBUIDORA NUEVA
--------------------------------------------
"{archivo}" es la planilla que elegiste en
la app ("{original}"), con una fila por tema: las mismas columnas, en el
mismo orden, y sin tocar lo que la plantilla traía arriba. Si traía filas de
ejemplo debajo de los encabezados, siguen ahí: borralas antes de cargarla.

Cada columna lleva el dato que le asignaste en la app, y dice lo mismo que
"{ingesta_xlsx}": salen del mismo lugar. Lo que no se pudo relevar, y
las columnas para las que la app no tiene un dato, van marcadas con
<<COMPLETAR>>. Buscá esa marca y reemplazala antes de cargar el archivo: una
celda marcada no es un valor.

LOS VALORES VAN COMO LOS TIENE LA APP, sin traducir a las palabras de tu
distribuidora. El tipo de release va como single, ep o album; las fechas,
como AAAA-MM-DD; la duración, como m:ss; el género, el idioma, los
territorios y "Explicit", tal como los cargaste. Si la plantilla pide otras
palabras u otro formato (una lista de opciones, "Yes" y "No", las fechas en
otro orden), cambialos en el archivo: la app no los adivina.

Si la plantilla es un Excel, conserva el formato de sus celdas; las imágenes
y las macros no, y algunas listas desplegables tampoco. Si es un CSV, sale
en UTF-8 y con el mismo separador.
""",
        "en": """ABOUT YOUR NEW DISTRIBUTOR'S TEMPLATE
-------------------------------------
"{archivo}" is the sheet you picked in the app
("{original}"), with one row per track: the same columns, in the same
order, and with whatever the template had above left untouched. If it had
example rows below the headers, they are still there: delete them before
loading it.

Each column carries the field you assigned to it in the app, and says the
same as "{ingesta_xlsx}": both come from the same place. What could
not be surveyed, and the columns the app has no field for, are marked with
<<COMPLETAR>>. Search for that mark and replace it before loading the file: a
marked cell is not a value.

THE VALUES GO AS THE APP HAS THEM, not translated into your distributor's
words. The release type goes as single, ep or album; dates, as YYYY-MM-DD;
length, as m:ss; genre, language, territories and "Explicit", as you entered
them. If the template asks for other words or another format (a list of
options, "Yes" and "No", dates in another order), change them in the file:
the app does not guess them.

If the template is an Excel file, it keeps its cell formatting; images and
macros are not kept, and neither are some drop-down lists. If it is a CSV,
it comes out in UTF-8 and with the same separator.
""",
    },
    "paq.leeme_plantilla_sin_dato": {
        "es": "Estas columnas quedaron sin dato, y van enteras en <<COMPLETAR>>:",
        "en": "These columns were left without a field, and are <<COMPLETAR>> all the way down:",
    },
    # ---- instantanea: el relevamiento guardado ------------------------------
    # ---- el informe de la verificación, después de migrar -------------------
    "paq.f_verificacion": {
        "es": "_Verificacion de la migracion.xlsx",
        "en": "_Migration check.xlsx",
    },
    "ver.titulo": {"es": "{artista}: verificación de la migración", "en": "{artista}: migration check"},
    "ver.contra": {
        "es": "Comparado contra el relevamiento guardado el {fecha}.",
        "en": "Compared against the survey saved on {fecha}.",
    },
    "ver.notas": {
        "es": (
            "Los códigos de hoy salen de Deezer, que puede tardar unos días en mostrar una entrega nueva.\n"
            "La hoja «Códigos» es para la distribuidora nueva; la hoja «Bajas», para la anterior."
        ),
        "en": (
            "Today's codes come from Deezer, which can take a few days to show a new delivery.\n"
            "The “Codes” sheet is for the new distributor; the “Takedowns” sheet, for the previous one."
        ),
    },
    "ver.hoja_resumen": {"es": "Verificación", "en": "Check"},
    "ver.hoja_codigos": {"es": "Códigos", "en": "Codes"},
    "ver.hoja_bajas": {"es": "Bajas", "en": "Takedowns"},
    "ver.codigos_bajada": {
        "es": (
            "Códigos que no son los mismos que antes de migrar. Para conservar el historial de cada "
            "grabación, la entrega tiene que llevar el código de la columna «Antes»."
        ),
        "en": (
            "Codes that are not the same as before migrating. To keep each recording's history, the "
            "delivery has to carry the code in the “Before” column."
        ),
    },
    "ver.bajas_bajada": {
        "es": "Releases que hoy están en las dos distribuidoras: falta darlos de baja en la anterior.",
        "en": (
            "Releases that are at both distributors today: they still have to be taken down at the "
            "previous one."
        ),
    },
    "ver.no_figura": {"es": "hoy no figura", "en": "not listed today"},
    "ver.c_estado": {"es": "Estado", "en": "Status"},
    "ver.c_release": {"es": "Release", "en": "Release"},
    "ver.c_anio": {"es": "Año", "en": "Year"},
    "ver.c_distribuidora_antes": {"es": "Distribuidora anterior", "en": "Previous distributor"},
    "ver.c_distribuidoras_hoy": {"es": "Distribuidoras hoy", "en": "Distributors today"},
    "ver.c_upc_antes": {"es": "UPC antes", "en": "UPC before"},
    "ver.c_upc_hoy": {"es": "UPC hoy", "en": "UPC today"},
    "ver.c_que_hacer": {"es": "Qué hacer", "en": "What to do"},
    "ver.c_tema": {"es": "Tema", "en": "Track"},
    "ver.c_codigo": {"es": "Código", "en": "Code"},
    "ver.c_antes": {"es": "Antes", "en": "Before"},
    "ver.c_hoy": {"es": "Hoy", "en": "Today"},
    "ver.e_codigos_cambiados": {"es": "cambió de código", "en": "code changed"},
    "ver.e_falta": {"es": "no aparece", "en": "missing"},
    "ver.e_sin_youtube": {"es": "no se ve en YouTube", "en": "not on YouTube"},
    "ver.e_en_las_dos": {"es": "en las dos", "en": "at both"},
    "ver.e_igual": {"es": "sin migrar", "en": "not migrated"},
    "ver.e_migrado": {"es": "migrado", "en": "migrated"},
    "ver.q_codigos_cambiados": {
        "es": "Pedirle a la distribuidora nueva que entregue con los códigos originales (hoja «Códigos»).",
        "en": "Ask the new distributor to deliver with the original codes (“Codes” sheet).",
    },
    "ver.q_falta": {
        "es": "Revisar: no aparece en el canal ni en Deezer. Puede no haberse entregado todavía.",
        "en": "Check: it is neither on the channel nor on Deezer. It may not have been delivered yet.",
    },
    "ver.q_sin_youtube": {
        "es": "Revisar: figura en Deezer y hoy no se ve en YouTube.",
        "en": "Check: it is on Deezer and does not show on YouTube today.",
    },
    "ver.q_en_las_dos": {
        "es": "Pedir la baja en la distribuidora anterior (hoja «Bajas»).",
        "en": "Request the takedown at the previous distributor (“Takedowns” sheet).",
    },
    "ver.q_igual": {
        "es": "Todavía está sólo en la distribuidora anterior: falta migrarlo.",
        "en": "It is still only at the previous distributor: it has yet to be migrated.",
    },
    "ver.q_migrado": {
        "es": "Nada: está en la distribuidora nueva con los mismos códigos.",
        "en": "Nothing: it is at the new distributor with the same codes.",
    },
    "paq.f_instantanea": {
        "es": "_Relevamiento (para reabrir en la app).json",
        "en": "_Survey (to reopen in the app).json",
    },
    "ins.no_es": {
        "es": (
            "Ese archivo no es un relevamiento guardado por la app. Elegí el archivo "
            "«_Relevamiento (para reabrir en la app).json» que viene en la raíz del paquete."
        ),
        "en": (
            "That file is not a survey saved by the app. Pick the “_Survey (to reopen in the app).json” "
            "file from the root of the package."
        ),
    },
    "ins.muy_grande": {
        "es": (
            "El archivo es demasiado grande. Si elegiste el ZIP entero, descomprimilo y elegí el "
            "archivo «_Relevamiento (para reabrir en la app).json» de adentro."
        ),
        "en": (
            "The file is too large. If you picked the whole ZIP, unzip it and pick the “_Survey (to "
            "reopen in the app).json” file inside."
        ),
    },
    "ins.mas_nueva": {
        "es": "Ese relevamiento lo guardó una versión más nueva de la app. Actualizala para abrirlo.",
        "en": "That survey was saved by a newer version of the app. Update it to open the file.",
    },
    # ---- paquete: el LEEME que va en la raíz del ZIP ------------------------
    "paq.leeme": {
        "es": """CÓMO ESTÁ ORGANIZADO ESTE PAQUETE
=================================

Una carpeta por producto (álbum / EP / single). Cada una trae:

  portada.jpg   La portada en la resolución más alta que tenía Apple Music
                (hasta 3000x3000).
  datos.xlsx    Los datos de ese producto: tracks, ISRC, UPC, sello, duración.
  NN - Tema.ext Los audios, numerados en el orden del release.

En la raíz:

  {catalogo}
      Todos los productos en una sola planilla.
  {ingesta}
      El archivo para cargar en la distribuidora nueva.
  {ingesta_xlsx}
      La misma hoja en Excel, para completar lo que falta.
  {pedido}
      Para mandarle a tu distribuidora actual: lo que falta y lo que conviene
      confirmar. Sólo viene si hay algo que pedir.
  {instantanea}
      El relevamiento tal como quedó, para la app: con él se reabre este
      catálogo sin volver a relevar, y se compara contra uno nuevo después
      de migrar. No es para leer ni para entregar.
  {validacion}
      Qué va a ser rechazado y qué conviene revisar.
  {reporte}
      Qué se pudo obtener y qué quedó pendiente.

EMPEZÁ POR LA VALIDACIÓN
------------------------
Abrí primero "{validacion}". Separa dos cosas:

  ERRORES  Las distribuidoras suelen rechazarlos (código con formato inválido, dígito
           verificador mal, código duplicado, portada chica o no cuadrada).
           Hay que corregirlos antes de entregar.

  AVISOS   Pasan la ingesta pero conviene revisarlos (falta un ISRC o un UPC y
           se va a asignar uno nuevo, un título arrastra texto de YouTube).

SOBRE LA HOJA DE INGESTA
------------------------
"{ingesta}" trae las columnas estándar que aceptan o
mapean casi todas las distribuidoras, y sus nombres van en inglés a
propósito: son los nombres de campo que espera la distribuidora, no texto
para leer. Lo que se pudo relevar viene completo. Lo que no puede salir de
fuentes públicas está marcado con <<COMPLETAR>>:

  Genre, Language, Explicit, C Line, Territories

y "Disc Number" cuando el disco no se pudo confirmar. Territories va a
completar porque los derechos del release original no salen de ningún lado
público: ponerle "Worldwide" por defecto abriría al mundo un catálogo
licenciado sólo para una región.

Esos campos los tiene que llenar el dueño del catálogo, están marcados en vez
de vacíos o inventados justamente para que no pasen desapercibidos.

NO EDITES EL CSV CON EXCEL. Al abrirlo, Excel convierte el UPC en un número
(pierde el cero de adelante y lo muestra como 8,86E+11), lee "3:20" como una
hora y, con la configuración en castellano, mete todo en una sola columna. Si
lo guardás así, la hoja queda rota. Para completar lo que falta usá
"{ingesta_xlsx}", que trae las mismas filas con todo como texto y lo que falta
resaltado; si tu distribuidora carga CSV, exportalo desde ahí como "CSV UTF-8".

La distribuidora puede pedir campos que la hoja no trae porque no salen de
ningún lado público: número de catálogo, subgénero, versión del título, año de
la línea C. Si los pide, agregalos a mano.

"P Line" es la línea ℗ tal como la publicó la distribuidora original, y
"Label" es su titular, sin la licencia ("under exclusive license to…"). Para un
artista independiente el titular suele ser el propio artista, y no siempre es
el sello con el que va a salir en la distribuidora nueva: revisalo.

Composer, Lyricist, Producer y Publisher vienen de los créditos que publica
YouTube en cada tema, cuando la distribuidora original los mandó; si no, van
en <<COMPLETAR>>. Verificá que sean los nombres legales que pide la
distribuidora nueva. "Additional Artists" trae los otros artistas que YouTube
nombra en el tema, sin decir si son invitados (feat.) o artistas principales:
revisalo antes de cargar.

Las dos fechas, "Release Date" y "Original Release Date", traen la fecha real
del lanzamiento, que YouTube publica en cada tema. En una migración el release
conserva su fecha; si la distribuidora nueva te pide otra fecha de salida, esa
va en "Release Date". Cuando YouTube no la trae, quedan en <<COMPLETAR>>: la
fecha de subida del video no es la del lanzamiento.

SOBRE LA CALIDAD DEL AUDIO: LEER ANTES DE ENTREGAR
---------------------------------------------------
La columna "Fuente / Calidad" de las planillas dice, track por track, de dónde
salió el audio:

  LOSSLESS (flac)  La copia sin pérdida que sirve Tidal. Apta para entregar
                si no tenés el archivo original, pero no siempre es el máster
                de estudio: puede tener menos resolución. Si lo tenés,
                entregá ese.

  LOSSY (m4a/opus/webm)  Audio ya comprimido. Sirve como referencia, inventario
                o verificación, pero NO es apto para entregar a una
                distribuidora: se subiría con pérdida de calidad. Estos casos
                están resaltados en ámbar en la planilla.

Si un track figura como LOSSY, hay que conseguir el máster original con el
artista o el sello antes de la entrega. El reporte lista exactamente cuáles.

ANTES DE DAR DE BAJA EN LA DISTRIBUIDORA ACTUAL
-----------------------------------------------
Conservar el ISRC de cada grabación, el UPC de cada release y la fecha
original es lo que hace que el release nuevo se una al que ya está en las
tiendas, con sus reproducciones, playlists y enlaces. Un código nuevo es un
release nuevo que arranca de cero. El orden que conviene:

  1. Pedile a la distribuidora actual lo que este paquete no pudo traer:
     los ISRC y UPC que faltan o no quedaron confirmados (mandale
     "{pedido}", que ya los lista), las fechas originales, los másters en
     WAV o FLAC y el arte original. Cuando te devuelva la planilla
     completa, importala en la app: carga los códigos sola y te muestra los
     que no coinciden.
  2. Completá lo marcado <<COMPLETAR>> en "{ingesta_xlsx}".
  3. Cargá el catálogo en la distribuidora nueva con esos mismos códigos y
     fechas, y esperá a que esté en vivo en las tiendas.
  4. Recién entonces hacé la baja en la distribuidora actual. Si la bajás
     antes, los temas pueden quedar fuera de las tiendas mientras tanto.

OTROS DATOS QUE SON ESTIMADOS
-----------------------------
YouTube no declara todo lo que necesita una ficha de release, así que dos campos
son aproximaciones y conviene verificarlos:

  Tipo (single/EP/álbum)  Se deduce de la cantidad de tracks (1-3 single,
                          4-6 EP, 7+ álbum). Un EP corto puede figurar como
                          single.

  Orden de los tracks     Cuando Deezer o Tidal tienen el mismo release, con
                          todos sus temas, el número de track es el real. Que
                          un tema esté en Tidal no alcanza: puede estar en el
                          single y en el álbum, con otro número. Si no, es un estimado por fecha
                          de subida: la columna "Track Order" de la hoja de
                          ingesta dice cuál es cuál, y el reporte lo marca como
                          "sin confirmar". Si lo confirmaste o lo cambiaste vos
                          en la app, dice "confirmed (manual)".
""",
        "en": """HOW THIS PACKAGE IS ORGANIZED
=============================

One folder per release (album / EP / single). Each one holds:

  cover.jpg     The cover at the highest resolution Apple Music had
                (up to 3000x3000).
  data.xlsx     That release's data: tracks, ISRC, UPC, label, length.
  NN - Song.ext The audio files, numbered in release order.

In the root:

  {catalogo}
      Every release in a single spreadsheet.
  {ingesta}
      The file to load into the new distributor.
  {ingesta_xlsx}
      The same sheet in Excel, to fill in what is missing.
  {pedido}
      To send to your current distributor: what is missing and what is worth
      confirming. Only included when there is something to ask for.
  {instantanea}
      The survey as it stood, for the app: it reopens this catalog without
      surveying again, and compares it against a new survey after you migrate.
      Not meant to be read or delivered.
  {validacion}
      What will be rejected and what is worth reviewing.
  {reporte}
      What could be obtained and what is still open.

START WITH THE VALIDATION
-------------------------
Open "{validacion}" first. It separates two things:

  ERRORS    Distributors usually reject these (badly formatted code, wrong check
            digit, duplicate code, cover too small or not square). They have to
            be fixed before delivering.

  WARNINGS  These pass ingestion but are worth reviewing (a missing ISRC or UPC
            that will get a new one assigned, a title carrying YouTube text).

ABOUT THE INGESTION SHEET
-------------------------
"{ingesta}" carries the standard columns that nearly
every distributor accepts or maps, and their names are in English on
purpose: they are the field names the distributor expects, not text to
read. What could be surveyed comes filled in. What cannot come from public
sources is marked <<COMPLETAR>>:

  Genre, Language, Explicit, C Line, Territories

and "Disc Number" when the disc could not be confirmed. Territories is to be
filled in because the original release's rights do not come from anywhere
public: defaulting to "Worldwide" would open to the whole world a catalog
licensed for a single region.

Those fields have to be filled in by the catalog owner. They are marked rather
than left empty or made up precisely so they do not slip through.

DO NOT EDIT THE CSV IN EXCEL. When it opens it, Excel turns the UPC into a
number (it drops the leading zero and shows it as 8.86E+11), reads "3:20" as a
time and, with some regional settings, puts everything in a single column. If
you save it like that, the sheet is broken. To fill in what is missing use
"{ingesta_xlsx}", which has the same rows with everything as text and what is
missing highlighted; if your distributor loads CSV, export it from there as
"CSV UTF-8".

The distributor may ask for fields the sheet does not carry because they do not
come from anywhere public: catalog number, subgenre, title version, C line
year. If it asks, add them by hand.

"P Line" is the ℗ line exactly as the original distributor published it, and
"Label" is its holder, without the license ("under exclusive license to…"). For
an independent artist the holder is often the artist themselves, and not always
the label the release will go out under at the new distributor: review it.

Composer, Lyricist, Producer and Publisher come from the credits YouTube
publishes for each song, when the original distributor sent them; otherwise
they are <<COMPLETAR>>. Check that they are the legal names the new
distributor asks for. "Additional Artists" carries the other artists YouTube
names on the song, without saying whether they are featured (feat.) or main
artists: review it before loading.

Both dates, "Release Date" and "Original Release Date", carry the real release
date, which YouTube publishes for every song. In a migration the release keeps
its date; if the new distributor asks you for a different go-live date, that one
goes in "Release Date". When YouTube does not have it, they stay as
<<COMPLETAR>>: the video's upload date is not the release date.

ABOUT AUDIO QUALITY: READ BEFORE DELIVERING
-------------------------------------------
The "Source / Quality" column of the spreadsheets says, track by track, where
the audio came from:

  LOSSLESS (flac)  The lossless copy Tidal streams. Fit for delivery if you
                do not have the original file, but it is not always the
                studio master: it can have a lower resolution. If you have
                that, deliver it.

  LOSSY (m4a/opus/webm)  Already compressed audio. Useful as a reference, for
                inventory or for checking, but NOT fit for delivering to a
                distributor: it would be uploaded with quality already lost.
                These cases are highlighted in amber in the spreadsheet.

If a track shows as LOSSY, get the original master from the artist or the label
before delivering. The report lists exactly which ones.

BEFORE TAKING THE CATALOG DOWN AT YOUR CURRENT DISTRIBUTOR
----------------------------------------------------------
Keeping each recording's ISRC, each release's UPC and the original date is
what makes the new release join the one already in stores, with its plays,
playlists and links. A new code is a new release that starts from zero. The
order that works:

  1. Ask your current distributor for what this package could not bring:
     the ISRCs and UPCs that are missing or unconfirmed (send them
     "{pedido}", which already lists them), the original dates, the masters
     as WAV or FLAC, and the original artwork. When they send the sheet back
     filled in, import it in the app: it loads the codes and shows you the
     ones that do not match.
  2. Fill in whatever is marked <<COMPLETAR>> in "{ingesta_xlsx}".
  3. Load the catalog into the new distributor with those same codes and
     dates, and wait until it is live in stores.
  4. Only then take it down at your current distributor. If you take it down
     first, the songs can be missing from stores in the meantime.

OTHER DATA THAT IS ESTIMATED
----------------------------
YouTube does not state everything a release needs, so two fields are
approximations and are worth checking:

  Type (single/EP/album)  Worked out from the track count (1-3 single, 4-6 EP,
                          7+ album). A short EP can show up as a single.

  Track order             When Deezer or Tidal has the same release, with all
                          its songs, the track number is the real one. A song
                          being on Tidal is not enough: it can be on the single
                          and on the album, with a different number.
                          Otherwise it is estimated from the upload date: the
                          "Track Order" column of the ingestion sheet says which
                          is which, and the report marks it as "unconfirmed".
                          If you confirmed or changed it yourself in the app,
                          it says "confirmed (manual)".
""",
    },
}


_aplicar_forzado()
