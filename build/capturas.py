# -*- coding: utf-8 -*-
"""
Genera las capturas de pantalla de la app.

    python build/capturas.py                 las del README (oscuro, 1600x900)
    python build/capturas.py --todo          todas, claro y oscuro, 3200x1800
    python build/capturas.py --todo --salida "C:\\donde\\quieras"

Está acá, y no son imágenes sueltas subidas a mano, por la misma razón que el
icono: si la interfaz cambia, las capturas se rehacen con un comando en vez de
quedar mintiendo durante meses.

Cómo funciona. Levanta el servidor real de la app, deja una página temporal
(`_capturas.html`) al lado de la interfaz que carga el CSS y el JS de verdad con
`fetch` interceptado, y le saca la foto con Chrome en modo headless. Lo que se ve
es la aplicación real corriendo, no una maqueta.

Todo sale en **16:9**, que es el formato de una slide.

Las vistas más altas que el cuadro NO se desplazan con scroll. En headless,
`scrollTo` y la captura no componen bien: la cabecera sticky termina dibujada en
el medio de la imagen y arriba queda una franja vacía. En vez de eso se renderiza
cada vista a su alto natural, en una sola pasada, y de esa imagen se recortan los
cuadros de 16:9 que hagan falta. Es determinístico y sale más de una captura útil
por render.

**Los datos son de ejemplo.** El artista, los títulos, los ISRC y los UPC son
inventados, para no publicar el catálogo de nadie. Los problemas que se ven (un
producto sin UPC, otro con ISRC incompletos, un orden estimado) están puestos a
propósito, porque una captura donde todo está perfecto no muestra para qué sirve
la herramienta.
"""

import argparse
import http.client
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(RAIZ, "app", "web")
PAGINA = os.path.join(WEB, "_capturas.html")

# `src` primero, igual que en app/launcher.py y en el spec: el paquete
# `migrador` tiene que resolverse ahí y no en cualquier carpeta homónima.
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "app"))
sys.path.insert(0, os.path.join(RAIZ, "src"))

# Sólo el contrato, que no importa nada del proyecto: el resto se importa
# adentro de cada función, cuando ya se eligió el idioma.
from migrador.contratos import PaqueteListo  # noqa: E402

# 16:9. El contenedor de la app llega a 1440, así que a 1600 quedan márgenes
# naturales a los costados en vez de texto pegado al borde.
ANCHO, ALTO = 1600, 900

# Paso de la trama del lienzo, en px de CSS (app.css, `body`). Lo usa el
# detector de fin de contenido para saber qué es fondo y qué no.
TRAMA = 88


# ============================================================
# Las vistas
# ============================================================
#
# `prep`   JavaScript que corre con la app ya cargada, justo antes de render().
# `alto`   alto del viewport para que la vista entre entera, sin scroll.
# `cortes` de qué altura arranca cada cuadro 16:9 que se recorta de ese render.
# `readme` marca las pocas que van commiteadas.

VISTAS = [
    # --- entrada ---
    dict(nombre="entrada", readme=True, alto=1000, prep=""),
    dict(
        nombre="entrada-error-cuota",
        alto=1180,
        cortes=[0, 280],
        prep="""
        S.error = 'Se agotó el cupo diario de la API de YouTube. Si esta copia trae '
                + 'una clave compartida, el cupo se reparte entre todos los que la usan. '
                + 'Cargando tu propia clave tenés el cupo entero para vos, es gratis y '
                + 'se saca en tres pasos.';
        S.errorCodigo = 'cuota';""",
    ),
    dict(nombre="clave-propia", alto=1000, prep="S.vista = 'clave';"),
    dict(nombre="terminos", alto=4000, cortes=[0, 850, 1700, 2550], prep="S.vista = 'terminos';"),
    # --- catálogo ---
    dict(nombre="catalogo", readme=True, alto=1340, cortes=[0, 440], prep="CAT();"),
    dict(nombre="catalogo-detalle", alto=1950, cortes=[620, 1050], prep="CAT(); S.expandidos.add('p2');"),
    dict(
        nombre="catalogo-seleccion",
        alto=1340,
        cortes=[440],
        prep="CAT(); S.seleccion.delete('p3'); S.seleccion.delete('p4');",
    ),
    dict(
        nombre="catalogo-filtro-fecha",
        alto=1480,
        cortes=[420],
        prep="CAT(); S.filtro.modo='fechas'; S.filtro.anioDesde=2022; S.filtro.anioHasta=2024;",
    ),
    dict(
        nombre="catalogo-filtro-distribuidora",
        alto=1480,
        cortes=[420],
        prep="CAT(); S.filtro.modo='distribuidora'; S.filtro.distribs=new Set(['DistroKid']);",
    ),
    dict(nombre="catalogo-busqueda", alto=1200, cortes=[300], prep="CAT(); S.filtro.texto='jacar';"),
    dict(nombre="catalogo-vacio", alto=1150, cortes=[260], prep="CAT(); S.filtro.texto='zzz';"),
    # --- qué descargar ---
    dict(nombre="descargar", readme=True, alto=1060, prep="CAT(); S.paso=3;"),
    dict(
        nombre="descargar-audio", alto=1320, cortes=[0, 420], prep="CAT(); S.paso=3; S.opciones.audio=true;"
    ),
    dict(
        nombre="descargar-tidal-conectando",
        alto=1320,
        cortes=[380],
        prep="""
        CAT(); S.paso = 3; S.opciones.audio = true;
        S.tidal = {url: 'https://link.tidal.com/ABC12', codigo: 'ABC12',
                   device_code: 'x', esperando: true};""",
    ),
    dict(
        nombre="descargar-tidal-ok",
        alto=1180,
        cortes=[280],
        prep="""
        CAT(); S.paso = 3; S.opciones.audio = true;
        S.config.tidal_conectada = true;""",
    ),
    # --- trabajo y resultado ---
    # Las lineas del log salen de log_portadas(), en el idioma de la captura.
    dict(
        nombre="progreso",
        readme=True,
        alto=1000,
        prep="""
        CAT(); S.paso = 4; S.ocupado = true;
        S.job = {progreso: 0.65, mensaje: LOG[LOG.length - 1], log: LOG.slice()};""",
    ),
    dict(nombre="listo", readme=True, alto=1300, cortes=[0, 400], prep="CAT(); S.paso=4; S.resultado = RES;"),
    dict(
        nombre="listo-avisos",
        alto=1500,
        cortes=[420],
        prep="""
        CAT(); S.paso = 4; S.resultado = RES;
        DESPUES = function () {
          var d = document.querySelectorAll('details.acordeon');
          if (d[0]) d[0].open = false;
          if (d[1]) d[1].open = true;
        };""",
    ),
]


def navegador():
    for ruta in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if ruta and os.path.exists(ruta):
            return ruta
    for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        r = shutil.which(n)
        if r:
            return r
    sys.exit("No encontré Chrome ni Edge para sacar las capturas.")


# ============================================================
# Datos de ejemplo
# ============================================================


def catalogo_demo() -> dict[str, Any]:
    # `Any` y no un TypedDict porque es el JSON de `catalogo_json()` del
    # servidor, que tampoco tiene contrato todavía: lo que lo fija es que la
    # pantalla lo dibuje, y eso lo prueban las capturas.
    def tracks(n, titulos, prefijo, con_isrc, inferidos=()):
        return [
            {
                "n": i + 1,
                "titulo": titulos[i],
                "isrc": f"AR{prefijo}{2400000 + i:07d}"[:12] if i < con_isrc else "",
                "duracion": f"{2 + (i % 3)}:{(17 + i * 7) % 60:02d}",
                "views": 48210 - i * 3100,
                "url": "#",
                # Qué tan comprobado está el código: casi todos confirmados, y
                # alguno que salió de una sola fuente, que es lo que la tabla
                # tiene que dejar ver.
                "nivel": ("inferido" if i in inferidos else "confirmado") if i < con_isrc else "",
                "editado": False,
                "candidatos": [],
            }
            for i in range(n)
        ]

    productos = [
        {
            "id": "p1",
            "titulo": "Cartografía del ruido",
            "tipo": "album",
            "anio": 2021,
            "fecha": "2021-04-16",
            "upc": "0885012345678",
            "sello": "Cerro Bayo",
            "distribuidora": "DistroKid",
            "tracks": 9,
            "views": 412_338,
            "orden_estimado": False,
            "con_isrc": 9,
            "upc_nivel": "confirmado",
            "detalle": tracks(
                9,
                [
                    "Andén norte",
                    "Cartografía del ruido",
                    "Bagual",
                    "Tarde de abril",
                    "Sin señal",
                    "Kerosén",
                    "La última pieza",
                    "Nadie mira el río",
                    "Cierre",
                ],
                "CB1",
                9,
            ),
        },
        {
            "id": "p2",
            "titulo": "Ducha fría",
            "tipo": "EP",
            "anio": 2023,
            "fecha": "2023-08-02",
            "upc": "0885012345685",
            "sello": "Cerro Bayo",
            "distribuidora": "DistroKid",
            "tracks": 5,
            # Uno de sus temas no apareció en YouTube y entró de Deezer.
            "de_deezer": 1,
            "origen": "",
            "artista": "Delta Serrano",
            "views": 188_402,
            "orden_estimado": False,
            "con_isrc": 3,
            "upc_nivel": "confirmado",
            "sin_confirmar": 1,
            "detalle": tracks(
                5, ["Ducha fría", "Mediodía", "Pileta vacía", "Hormiga", "Nueve y cuarto"], "CB2", 3, (2,)
            ),
        },
        {
            "id": "p3",
            "titulo": "Sesiones del jacarandá",
            "tipo": "album",
            "anio": 2022,
            "fecha": "2022-12-27",
            "upc": "",
            "sello": "",
            "distribuidora": "Believe",
            "tracks": 12,
            "views": 96_771,
            "orden_estimado": True,
            "con_isrc": 0,
            "detalle": tracks(
                12,
                [
                    "Walsh",
                    "Quimeras",
                    "Desenredo",
                    "Vidrio",
                    "Telón de plomo",
                    "Calavera",
                    "Generala",
                    "Cornisa",
                    "Velasco",
                    "Engranaje",
                    "Nagasaki",
                    "Abejorro azul",
                ],
                "CB3",
                0,
            ),
        },
        {
            "id": "p4",
            "titulo": "Muéstrame la mini",
            "tipo": "Single",
            "anio": 2024,
            "fecha": "2024-02-09",
            "upc": "0885012345708",
            "sello": "Garra",
            "distribuidora": "ONErpm",
            "tracks": 1,
            "views": 731_005,
            "orden_estimado": False,
            "con_isrc": 1,
            "upc_nivel": "confirmado",
            "detalle": tracks(1, ["Muéstrame la mini"], "CB4", 1),
        },
    ]
    return {
        "artista": "Delta Serrano",
        "evidencia": {"isrc": {"confirmado": 12, "inferido": 1}, "upc": {"confirmado": 3}},
        "campos": ["c_line", "genre", "language", "territories", "explicit", "lyrics_language"],
        "diagnostico": {
            "via_topic": True,
            "canal": "Delta Serrano - Topic",
            "canal_pedido": "Delta Serrano",
            "descartados": 17,
            # Como los manda el backend: con códigos pedidos y encontrados no
            # hay aviso, que es el caso de las capturas.
            "codigos": {"pedidos": True, "encontrados": 13, "fallas": 0},
            # Cómo se lista hoy un canal Topic, y lo que eso deja a la vista:
            # el buscador, su costo, y lo que Deezer tiene de más. Es lo primero
            # que ve quien releva un catálogo, así que va en la captura.
            "via": "busqueda",
            "temas": 26,
            "unidades": 203,
            "total_estimado": 27,
            "cortado_por_cuota": False,
            "reusado": False,
            "sin_distribuidora": 0,
            "completitud": {
                "revisada": True,
                "artista_deezer": "Delta Serrano",
                "releases": 6,
                "temas": 3,
                "sin_respuesta": 0,
                "isrc_completados": 2,
                "verificados_por_tracklist": 1,
                "recortada": False,
                "faltan": [
                    {
                        "deezer_id": 1,
                        "titulo": "Ducha fría",
                        "tipo": "ep",
                        "fecha": "2022-09-02",
                        "upc": "0885012345685",
                        "relevado": True,
                        "total": 5,
                        "sumado": True,
                        "temas": [{"titulo": "Vapor", "isrc": "ARCB22400004", "duracion_s": 201}],
                    },
                    {
                        "deezer_id": 2,
                        "titulo": "Mapa de sal",
                        "tipo": "single",
                        "fecha": "2023-03-10",
                        "upc": "0885012345722",
                        "relevado": False,
                        "total": 2,
                        "sumado": True,
                        "temas": [
                            {"titulo": "Mapa de sal", "isrc": "ARCB52300001", "duracion_s": 188},
                            {"titulo": "Mapa de sal (Acústico)", "isrc": "ARCB52300002", "duracion_s": 204},
                        ],
                    },
                ],
            },
        },
        "productos": productos,
        "resumen": {"products": 4, "tracks": 27, "with_upc": 3, "with_isrc": 13, "views": 1_428_516},
        "filtros": {
            "distribuidoras": [
                {"name": "DistroKid", "count": 2},
                {"name": "Believe", "count": 1},
                {"name": "ONErpm", "count": 1},
            ],
            "anio_min": 2021,
            "anio_max": 2024,
        },
    }


# Los hallazgos de validación y las líneas del log son texto que la app arma en
# el momento, así que en las capturas se arman acá. Salen del mismo catálogo que
# usan `validar.py` y `portadas.py`, con `T()`, y no escritos a mano: escritos a
# mano ya se habían desviado (el log decía «no esta en Apple Music», sin tilde,
# cuando la app escribe «no está») y cada cambio de redacción los dejaba viejos
# sin que nada avisara. Así además salen solos en el idioma de la captura.
#
# Los títulos de los discos NO se traducen, y está bien: son los de un artista
# inventado que canta en castellano, y eso es exactamente lo que ve quien migra
# un catálogo latino desde una distribuidora que le habla en inglés.


def hallazgos_demo():
    from migrador.i18n import T

    return [
        T("val.upc_falta"),
        T("val.isrc_invalido", isrc="ARCB2240000"),
        T("val.orden_sin_confirmar"),
        T("val.sello_falta"),
        T("val.portada_bajo_recomendado", ancho=1400, alto=1400, rec=3000),
        T("val.titulo_con_ruido"),
    ]


def log_portadas():
    from migrador.i18n import T

    def una(i, titulo, estado):
        return T("por.una", i=i, total=4, titulo=titulo, estado=estado)

    return [
        una(1, "Cartografía del ruido", "3000x3000"),
        una(2, "Ducha fría", T("por.maximo_apple", px=1400)),
        una(3, "Sesiones del jacarandá", T("por.sin_match")),
    ]


def idioma():
    """El idioma de las capturas, el mismo que va a usar la app."""
    from migrador import i18n

    return i18n.idioma()


def resultado_demo() -> PaqueteListo:
    msg = hallazgos_demo()
    sufijo = "migracion" if idioma() == "es" else "migration"
    return {
        "archivo": f"delta-serrano-{sufijo}.zip",
        "bytes": 1_284_003_112,
        "descarga": "#",
        "guardar": "/api/guardar/demo",
        "plantilla": "",
        "productos": 4,
        "portadas": 3,
        "validacion": {
            "apto": False,
            # Los niveles son los que emite validar.py: la falta de UPC es un
            # aviso, no un error, y una captura que dijera otra cosa mostraría
            # una validación que la app no hace.
            # Con los productos y tracks del catálogo de ejemplo, como manda
            # el backend: una captura con un resumen más flaco que el real
            # probaría una pantalla que la app nunca recibe.
            "resumen": {"productos": 4, "tracks": 27, "errores": 1, "avisos": 5},
            "hallazgos": [
                # El `codigo` es lo que agrupa los hallazgos y lo que les pone
                # titulo. Sin el, la app los mete a todos en la misma bolsa y la
                # captura muestra la validacion agrupando mal: son los mismos
                # codigos que emite validar.py.
                {
                    "nivel": "aviso",
                    "codigo": "upc_falta",
                    "producto": "Sesiones del jacarandá",
                    "track": "",
                    "mensaje": msg[0],
                },
                {
                    "nivel": "error",
                    "codigo": "isrc_invalido",
                    "producto": "Ducha fría",
                    "track": "Hormiga",
                    "mensaje": msg[1],
                },
                {
                    "nivel": "aviso",
                    "codigo": "orden_sin_confirmar",
                    "producto": "Sesiones del jacarandá",
                    "track": "",
                    "mensaje": msg[2],
                },
                {
                    "nivel": "aviso",
                    "codigo": "sello_falta",
                    "producto": "Sesiones del jacarandá",
                    "track": "",
                    "mensaje": msg[3],
                },
                {
                    "nivel": "aviso",
                    "codigo": "portada_bajo_recomendado",
                    "producto": "Ducha fría",
                    "track": "",
                    "mensaje": msg[4],
                },
                {
                    "nivel": "aviso",
                    "codigo": "titulo_con_ruido",
                    "producto": "Muéstrame la mini",
                    "track": "",
                    "mensaje": msg[5],
                },
            ],
        },
    }


CONFIG = {
    # La version sale de `app/server.py`, que es la fuente: escrita a mano acá
    # se queda vieja y las capturas terminan mostrando una version que no existe.
    "version": None,
    # Sin esto la pagina cae a `navigator.language`, y las capturas salian en el
    # idioma del Chrome que las saca y no en el que se pidio: el juego en
    # castellano tenia la interfaz en ingles.
    "idioma": None,
    "idiomas": ["es", "en"],
    "terminos_aceptados": True,
    "terminos_version": "1.0",
    "tiene_clave": True,
    "clave_incluida": True,
    "audio_habilitado": True,
    "entorno": {
        "ffmpeg": True,
        "ffmpeg_incluido": True,
        "ffprobe": True,
        "js_runtime": True,
        "tiddl": True,
        "yt_dlp": True,
        "puede_flac": True,
        "puede_referencia": True,
    },
    "tidal_conectada": False,
    "catalogo_cargado": False,
    "trabajo_en_curso": False,
}


# ============================================================
# La página de capturas
# ============================================================


def escribir_pagina():
    """index.html con `fetch` interceptado y el estado puesto a mano.

    Se toca lo mínimo: el CSS y el JS son los de la app, sin copiar ni recortar
    nada. Si mañana cambia un botón, la captura lo muestra sola."""
    with open(os.path.join(WEB, "index.html"), encoding="utf-8") as f:
        html = f.read()

    html = html.replace("{{TOKEN}}", "capturas")  # nunca sale un pedido de verdad

    # Solo para capturar: la app estira `main` para que el pie quede pegado al
    # fondo de la ventana. Renderizando a un alto generoso eso deja un hueco
    # entre el contenido y el pie, y el recorte automatico no puede distinguir
    # ese hueco del final de la pagina. Sin el estiramiento, el render termina
    # exactamente donde termina el contenido.
    #
    # Y sin animaciones: la de entrada dura 240 ms, y como el reloj virtual de
    # Chrome corre solo, la foto caia a veces en la mitad del fade y salia toda
    # lavada. Una captura no tiene que depender de cuando se disparo.
    html = html.replace(
        "</head>",
        '<style id="sin-animacion">'
        "*,*::before,*::after{animation:none!important;transition:none!important}"
        "</style></head>",
    )

    preps = {v["nombre"]: v.get("prep", "") for v in VISTAS}

    stub = """
<script>
/* Interceptamos fetch ANTES de app.js: la app arranca pidiendo /api/config y sin
   esto mostraría el cartel de "no pude conectar". */
(function () {
  const RESP = {
    '/api/config': %(config)s,
    '/api/catalogo': %(catalogo)s
  };
  window.fetch = function (ruta) {
    const datos = RESP[String(ruta).split('?')[0]] || {};
    return Promise.resolve({
      ok: true, status: 200, json: () => Promise.resolve(datos)
    });
  };
})();
</script>
<script src="app.js"></script>
<script>
(function () {
  const q = new URLSearchParams(location.search);
  const vista = q.get('vista') || 'entrada';
  const tema = q.get('tema') || 'claro';
  const PREPS = %(preps)s;
  const CATALOGO = %(catalogo)s;
  const RES = %(resultado)s;
  const LOG = %(log)s;
  /* Atajo para las vistas que arrancan con el catálogo ya relevado. */
  const CAT = () => adoptarCatalogo(JSON.parse(JSON.stringify(CATALOGO)));
  let DESPUES = null;

  if (tema === 'claro') document.documentElement.setAttribute('data-theme', 'claro');
  else document.documentElement.removeAttribute('data-theme');

  /* Por defecto se suelta el shell para poder renderizar la vista entera de una
     sola vez. Con ?shell=1 se deja como es de verdad, que es lo que sirve para
     mirar la composicion. */
  if (q.get('shell') !== '1') {
    const st = document.createElement('style');
    st.textContent = 'html,body{height:auto;overflow:visible}'
      + '.app{height:auto;padding:0;min-height:0}'
      + '.shell{height:auto;border-radius:0;box-shadow:none}'
      + 'main{overflow:visible;padding-bottom:0}';
    document.head.appendChild(st);
  }

  /* app.js arranca de forma asincrónica; esperamos a que tenga su config y
     recién ahí ponemos el estado de la vista que queremos fotografiar.
     Se mira `S` a secas y no `window.S`: en un script clásico un `const` de
     nivel superior queda en el ámbito léxico global y NUNCA aparece como
     propiedad de window, así que preguntar por window.S esperaba para siempre. */
  (function esperar() {
    if (typeof S === 'undefined' || !S.config) return setTimeout(esperar, 20);
    aplicarTema(tema);
    try { eval(PREPS[vista] || ''); } catch (e) { console.error('prep', vista, e); }
    render();
    if (DESPUES) DESPUES();
    document.documentElement.setAttribute('data-listo', vista);
  })();
})();
</script>
""" % {
        "config": json.dumps(CONFIG, ensure_ascii=False),
        "catalogo": json.dumps(catalogo_demo(), ensure_ascii=False),
        "resultado": json.dumps(resultado_demo(), ensure_ascii=False),
        "preps": json.dumps(preps, ensure_ascii=False),
        "log": json.dumps(log_portadas(), ensure_ascii=False),
    }

    html = html.replace('<script src="app.js"></script>', stub)
    with open(PAGINA, "w", encoding="utf-8") as f:
        f.write(html)


def recortar(render, carpeta, base, cortes, escala, tema):
    """Saca los cuadros de 16:9 del render y los deja numerados.

    Recortar en vez de hacer scroll es lo que evita el artefacto de headless, y
    de paso cada render rinde mas de una captura util."""
    from PIL import Image

    ancho_px, alto_px = ANCHO * escala, ALTO * escala
    img = Image.open(render).convert("RGB")

    # Dónde termina de verdad el contenido. Adivinar el alto de cada vista a
    # mano no escala: el primer intento dejó dos capturas de los términos en
    # blanco. Esto lo mide sobre el render y ajusta los cortes solo.
    fondo_fin = _fin_del_contenido(img, periodo=TRAMA * escala)
    tope = max(0, fondo_fin - alto_px)

    # Cortes dentro de lo que existe, sin repetidos ni cuadros vacíos.
    ys, vistos = [], set()
    for corte in cortes:
        y = max(0, min(corte * escala, tope))
        if y not in vistos:
            vistos.add(y)
            ys.append(y)

    hechas = 0
    for n, y in enumerate(ys, 1):
        cuadro = img.crop((0, y, ancho_px, y + alto_px))
        nombre = base if len(ys) == 1 else f"{base}-{n}"
        salida = os.path.join(carpeta, nombre + ".png")
        cuadro.save(salida, optimize=True)
        print(f"    {tema:7} {nombre + '.png':44} {os.path.getsize(salida) / 1024:6.0f} KB")
        hechas += 1
    return hechas


def _fin_del_contenido(img, margen=48, periodo=TRAMA):
    """Última fila del render que no es fondo, más un margen.

    El fondo dejó de ser plano: el lienzo lleva una trama de líneas de 1 px que
    se repite cada TRAMA px, así que "toda la fila del mismo color" ya no
    distingue nada, y devolvía el alto entero del render. Con eso los cortes se
    calculaban sobre vacío y la segunda captura del catálogo salía con la mitad
    de abajo en blanco.

    Ahora se toma como referencia la banda de abajo del render, que siempre es
    fondo porque cada vista se pide más alta que su contenido, y cada fila se
    compara contra la fila de referencia que le toca según su fase dentro de la
    trama."""
    pix = img.load()
    ancho, alto = img.size
    # Muestreo cada 8 px: con 3200 de ancho, recorrer la fila entera es medio
    # millón de lecturas al pedo.
    xs = list(range(0, ancho, 8))
    if periodo < 1 or alto <= periodo:
        return alto

    referencia = {y % periodo: [pix[x, y] for x in xs] for y in range(alto - periodo, alto)}

    for y in range(alto - periodo - 1, -1, -1):
        fila = referencia[y % periodo]
        for i, x in enumerate(xs):
            if pix[x, y] != fila[i]:
                return min(alto, y + margen)
    return alto


def main():
    ap = argparse.ArgumentParser(description="Capturas de la app, en 16:9.")
    ap.add_argument(
        "--todo", action="store_true", help="Todas las vistas, en claro y oscuro, al doble de resolución."
    )
    ap.add_argument("--salida", default=None, help="Carpeta destino. Por defecto docs/capturas.")
    args = ap.parse_args()

    destino = args.salida or os.path.join(RAIZ, "docs", "capturas")
    # Las del README van commiteadas, así que a 1x para no engordar el repo. Las
    # del set completo son para armar slides, y ahí conviene el doble.
    escala = 2 if args.todo else 1
    # Las del README van en oscuro porque es el tema con el que la app se abre
    # (ver `app/web/tema.js`): mostrarla en claro es mostrar algo que el que la
    # baja no va a ver hasta que toque el interruptor.
    temas = ("oscuro", "claro") if args.todo else ("oscuro",)
    # El numero sale de la lista completa, asi los nombres no se corren
    # cuando se marca o desmarca una vista como del README.
    vistas = [(i, v) for i, v in enumerate(VISTAS, 1) if args.todo or v.get("readme")]

    import server as backend

    CONFIG["version"] = backend.VERSION
    CONFIG["idioma"] = idioma()

    escribir_pagina()
    chrome = navegador()
    print(f"    navegador: {chrome}")
    print(f"    destino:   {destino}")
    print(f"    tamano:    {ANCHO * escala}x{ALTO * escala} (16:9)")

    srv = backend.crear_servidor(0)
    # Que el cierre espere a los hilos de cada pedido. En la app son daemon a
    # propósito, porque la ventana se cierra y listo; acá el proceso termina
    # apenas sale la última captura, y un hilo que todavía estaba atendiendo a
    # Chrome escribía en stderr mientras el intérprete se apagaba. Eso es un
    # `Fatal Python error: _enter_buffered_busy` y un código de salida distinto
    # de cero, con las siete capturas bien hechas: la verificación salía roja
    # por algo que no era un problema de las capturas. Se pide antes del primer
    # pedido porque `daemon_threads` se lee al crear cada hilo.
    srv.daemon_threads = False
    srv.block_on_close = True
    puerto = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    for _ in range(100):
        try:
            c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=1)
            try:
                c.request("GET", "/_capturas.html")
                if c.getresponse().status == 200:
                    break
            finally:
                # Cerrada, y no abandonada: con keep-alive el hilo que la
                # atiende se queda esperando el pedido siguiente hasta el
                # timeout del handler, y ahora el cierre lo espera.
                c.close()
        except Exception:  # noqa: BLE001 (el servidor todavia no levanto, se reintenta)
            time.sleep(0.05)
    # En un temporal del sistema y no en `build/migrador/`. Una carpeta con ese
    # nombre al lado del path es justo la trampa que el ciclo 1 sacó de
    # PyInstaller: Python la toma como paquete de espacio de nombres `migrador`.
    trabajo = tempfile.mkdtemp(prefix="migrador_capturas_")
    perfil = os.path.join(trabajo, "perfil")
    crudo = os.path.join(trabajo, "render.png")
    hechas = 0
    try:
        for tema in temas:
            carpeta = os.path.join(destino, tema) if args.todo else destino
            os.makedirs(carpeta, exist_ok=True)
            for i, v in vistas:
                alto = v.get("alto", ALTO)
                url = f"http://127.0.0.1:{puerto}/_capturas.html?vista={v['nombre']}&tema={tema}"
                if os.path.exists(crudo):
                    os.remove(crudo)
                r = subprocess.run(
                    [
                        chrome,
                        "--headless=new",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        f"--user-data-dir={perfil}",
                        "--no-first-run",
                        f"--window-size={ANCHO},{alto}",
                        f"--force-device-scale-factor={escala}",
                        # Tiempo virtual: Chrome adelanta el reloj hasta que la
                        # pagina se queda quieta, asi no hay que adivinar cuanto
                        # tardan las fuentes.
                        "--virtual-time-budget=6000",
                        f"--screenshot={crudo}",
                        url,
                    ],
                    capture_output=True,
                    text=True,
                )
                if not os.path.exists(crudo):
                    print(r.stdout[-600:])
                    print(r.stderr[-600:])
                    sys.exit(f"No se genero el render de {v['nombre']}")
                hechas += recortar(
                    crudo, carpeta, f"{i:02d}-{v['nombre']}", v.get("cortes", [0]), escala, tema
                )
    finally:
        srv.shutdown()
        srv.server_close()
        if os.path.exists(PAGINA):
            os.remove(PAGINA)
        shutil.rmtree(trabajo, ignore_errors=True)

    print(f"\n    {hechas} capturas en {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
