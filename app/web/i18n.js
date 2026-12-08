/* ============================================================
   Textos de la interfaz, en español e inglés.

   Se carga antes que app.js, así que `T` ya existe cuando la primera vista se
   dibuja. El catálogo vive acá y no en el servidor porque la interfaz se pinta
   en el navegador: pedirle cada rótulo a /api/ sería un viaje por palabra.

   Lo que genera Python (el log, los errores del relevamiento, los archivos que
   van adentro del ZIP) tiene su propio catálogo en `i18n.py`. Son dos porque son
   dos procesos, no por gusto: la planilla se escribe del lado del servidor y ahí
   no llega este archivo.

   Uso:
       T('paso1.titulo')
       T('paso2.mostrando', {n: 4, total: 12})

   Si falta la traducción se cae al español; si falta la clave, se devuelve la
   clave. Un rótulo sin traducir se ve feo, que es exactamente lo que queremos:
   que se note y se arregle, no que la pantalla quede en blanco.

   Sobre el plural: no hay motor de pluralización. Donde importa hay dos claves,
   una en singular y otra en plural, y quien las usa elige. Con dos idiomas que
   pluralizan igual, un ICU MessageFormat sería una dependencia para nada.
   ============================================================ */

'use strict';

const IDIOMAS = ['es', 'en'];
const IDIOMA_POR_DEFECTO = 'es';

let _idioma = IDIOMA_POR_DEFECTO;

function idioma() {
  return _idioma;
}

function ponerIdioma(codigo) {
  const c = String(codigo || '').trim().toLowerCase().slice(0, 2);
  if (IDIOMAS.includes(c)) {
    _idioma = c;
    document.documentElement.setAttribute('lang', c);
  }
  return _idioma;
}

/* Reemplaza {n} por params.n. Sin motor de plantillas: alcanza para lo que hay
   y no agrega una dependencia a una app que se empaqueta como ejecutable. */
function _formatear(txt, params) {
  if (!params) return txt;
  return txt.replace(/\{(\w+)\}/g, (m, k) => (k in params ? String(params[k]) : m));
}

function T(clave, params) {
  const entrada = TEXTOS[clave];
  if (!entrada) return clave;
  return _formatear(entrada[_idioma] || entrada[IDIOMA_POR_DEFECTO] || clave, params);
}

/* Rellena el HTML estático marcado con data-t. Lo usa index.html, que tiene
   unos pocos textos fijos y no vale la pena pasarlos por render(). */
function traducirEstaticos(raiz) {
  (raiz || document).querySelectorAll('[data-t]').forEach((el) => {
    el.textContent = T(el.getAttribute('data-t'));
  });
  (raiz || document).querySelectorAll('[data-t-title]').forEach((el) => {
    el.setAttribute('title', T(el.getAttribute('data-t-title')));
  });
  (raiz || document).querySelectorAll('[data-t-aria]').forEach((el) => {
    el.setAttribute('aria-label', T(el.getAttribute('data-t-aria')));
  });
}

/* ============================================================
   Catálogo

   Ordenado por pantalla. La clave lleva el prefijo de dónde se usa, así buscar
   de dónde sale un texto es un grep y no una cacería.
   ============================================================ */

const TEXTOS = {
  /* ---------------------------------------------------------- app */
  'app.nombre': {
    es: 'Migrador de Catálogos',
    en: 'Catalog Migrator',
  },

  /* ---------------------------------------------------------- cabecera y pie */
  // El mismo nombre que `app.nombre`: eran dos grafías de la app en la misma pantalla.
  'cabecera.titulo': { es: 'Migrador de Catálogos', en: 'Catalog Migrator' },
  'cabecera.pasos': { es: 'Pasos', en: 'Steps' },
  'cabecera.idioma': { es: 'Idioma', en: 'Language' },
  'cabecera.tema': { es: 'Cambiar entre claro y oscuro', en: 'Switch between light and dark' },
  'cabecera.ir_a_claro': { es: 'Cambiar a modo claro', en: 'Switch to light mode' },
  'cabecera.ir_a_oscuro': { es: 'Cambiar a modo oscuro', en: 'Switch to dark mode' },
  'pie.hecho_por': { es: 'Hecho por', en: 'Made by' },
  'pie.terminos': { es: 'Términos de uso', en: 'Terms of use' },
  'pie.buscar_actualizacion': { es: 'Buscar actualizaciones', en: 'Check for updates' },
  'pie.buscando_actualizacion': { es: 'Buscando…', en: 'Checking…' },
  'pie.al_dia': { es: 'Tenés la última versión', en: 'You have the latest version' },
  'pie.hay_version': { es: 'Hay una versión nueva: bajar la {version}', en: 'New version available: get {version}' },
  'pie.actualizacion_fallo': { es: 'No se pudo consultar; reintentar', en: 'Could not check; retry' },

  /* ---------------------------------------------------------- stepper */
  'stepper.paso1': { es: 'Pegá el link', en: 'Paste the link' },
  'stepper.paso2': { es: 'Elegí productos', en: 'Pick releases' },
  'stepper.paso3': { es: 'Elegí qué descargar', en: 'Pick what to download' },
  'stepper.paso4': { es: 'Descargá', en: 'Download' },

  /* ---------------------------------------------------------- título del documento */
  'titulo.terminos': { es: 'Términos de uso, {app}', en: 'Terms of use, {app}' },
  'titulo.clave': { es: 'Clave de YouTube, {app}', en: 'YouTube key, {app}' },
  'titulo.paso2': { es: '{artista}, elegir productos', en: '{artista}, pick releases' },
  'titulo.paso3': { es: '{artista}, qué descargar', en: '{artista}, what to download' },
  'titulo.paso4_armando': { es: '{artista}, armando el paquete', en: '{artista}, building the package' },
  'titulo.paso4_listo': { es: '{artista}, paquete listo', en: '{artista}, package ready' },

  /* ---------------------------------------------------------- comunes */
  'comun.volver': { es: 'Volver', en: 'Back' },
  'comun.cancelar': { es: 'Cancelar', en: 'Cancel' },
  'comun.continuar': { es: 'Continuar', en: 'Continue' },
  'comun.reintentar': { es: 'Reintentar', en: 'Try again' },
  'fatal.desconocido': { es: 'error desconocido', en: 'unknown error' },
  'comun.n_productos': { es: '{n} productos', en: '{n} releases' },
  'comun.n_productos_uno': { es: '{n} producto', en: '{n} release' },
  'comun.n_tracks': { es: '{n} tracks', en: '{n} tracks' },
  'comun.n_tracks_uno': { es: '{n} track', en: '{n} track' },
  'comun.n_errores': { es: '{n} errores', en: '{n} errors' },
  'comun.n_errores_uno': { es: '{n} error', en: '{n} error' },
  'comun.n_avisos': { es: '{n} avisos', en: '{n} warnings' },
  'comun.n_avisos_uno': { es: '{n} aviso', en: '{n} warning' },

  /* ---------------------------------------------------------- red */
  'red.timeout': {
    es: 'La app tardó demasiado en responder.',
    en: 'The app took too long to answer.',
  },
  'red.sin_conexion': {
    es: 'Se perdió la conexión con la app.',
    en: 'Lost the connection to the app.',
  },
  'red.sin_conexion_larga': {
    es: 'Se perdió la conexión con la app. Puede que se haya cerrado la ventana del servidor.',
    en: 'Lost the connection to the app. The server window may have been closed.',
  },
  'red.error_http': { es: 'Error {codigo}', en: 'Error {codigo}' },
  'red.proceso_fallo': { es: 'El proceso falló.', en: 'The job failed.' },

  /* ---------------------------------------------------------- arranque */
  'arranque.sin_motor_titulo': {
    es: 'No pude conectar con el motor de la app.',
    en: 'Could not reach the app engine.',
  },
  'arranque.sin_motor_detalle': {
    es: 'Cerrala y volvé a abrirla.',
    en: 'Close it and open it again.',
  },

  /* ---------------------------------------------------------- error irrecuperable */
  'fatal.titulo': {
    es: 'La app se encontró con un problema',
    en: 'The app ran into a problem',
  },
  'fatal.detalle': {
    es: 'El motor sigue andando. Reiniciá la interfaz y, si se repite, el detalle de abajo es lo que sirve para reportarlo.',
    en: 'The engine is still running. Restart the interface, and if it happens again, the detail below is what to report.',
  },
  'fatal.reiniciar': { es: 'Reiniciar la interfaz', en: 'Restart the interface' },

  /* ---------------------------------------------------------- progreso */
  'progreso.preparando': { es: 'Preparando', en: 'Getting ready' },
  'progreso.trabajando': { es: 'Trabajando', en: 'Working' },
  'progreso.aria_barra': { es: 'Avance del trabajo', en: 'Job progress' },

  /* ---------------------------------------------------------- términos */
  'terminos.titulo': { es: 'Términos de uso', en: 'Terms of use' },
  'terminos.bajada': {
    es: 'Se leen una vez. Después no vuelven a aparecer, y quedan siempre disponibles desde el pie de la ventana.',
    en: 'You read them once. After that they stay out of the way, and remain available from the footer.',
  },
  'terminos.aceptar': {
    es: 'Acepto y quiero usar la herramienta',
    en: 'I accept and want to use the tool',
  },
  'terminos.si_no': {
    es: 'Si no estás de acuerdo, cerrá la ventana.',
    en: 'If you do not agree, close the window.',
  },
  'terminos.cuerpo': {
    es: `
    <h4>Qué es esta herramienta</h4>
    <p>El Migrador de Catálogos es un programa gratuito y de código abierto para
    <strong>administrar catálogos musicales</strong>. Sirve para relevar el catálogo
    distribuido de un artista, recuperar sus códigos ISRC y UPC, reunir las portadas y
    armar la planilla de ingesta que pide una distribuidora nueva. Su finalidad es esa
    y no otra.</p>

    <h4>Quién puede usarla y para qué</h4>
    <p>Está pensada para titulares de derechos, sellos, distribuidoras, managers y
    artistas que trabajan sobre <strong>material propio, o sobre material que
    administran con autorización del titular</strong>.</p>
    <p>Al usarla declarás que tenés los derechos o la autorización necesaria sobre el
    contenido que procesás, y que vas a cumplir los términos de servicio de las
    plataformas que la herramienta consulta, entre ellas YouTube, Deezer, Apple y
    Tidal.</p>

    <h4>Qué no está permitido</h4>
    <p>Esta herramienta no avala ni habilita la piratería. Lo que sigue queda
    expresamente fuera de su finalidad y de esta licencia de uso.</p>
    <ul>
      <li>Descargar, copiar o redistribuir material sobre el que no tenés derechos.</li>
      <li>Usar el módulo de audio para obtener grabaciones ajenas, o para eludir
      medidas técnicas de protección.</li>
      <li>Revender, redistribuir o publicar el contenido obtenido sin autorización del
      titular.</li>
      <li>Compartir credenciales de cuentas de terceros, o usar una cuenta de
      streaming fuera de los términos del servicio que la provee.</li>
      <li>Eludir restricciones de las APIs que la herramienta consulta, o automatizar
      consultas por encima de los límites que esas APIs fijan.</li>
    </ul>
    <p>El módulo de audio es opcional, viene desactivado y requiere que conectes tu
    propia cuenta paga. Existe para que un titular de catálogo recupere sus propios
    másters cuando el archivo original no aparece. No reemplaza al máster entregado
    por el artista o el sello, y así está dicho en la documentación y en los reportes
    que genera.</p>

    <h4>Tus datos</h4>
    <p>La app corre entera en tu computadora. No hay cuentas, ni registro, ni un
    servidor del autor. La clave de la API queda guardada en tu carpeta personal, el
    catálogo relevado vive en memoria mientras la app está abierta, y no se envía nada
    a ningún destino que no sean las APIs públicas que la herramienta consulta para
    hacer su trabajo.</p>

    <h4>Sin garantía</h4>
    <p>El software se entrega tal cual, sin garantía de ningún tipo, expresa o
    implícita. Los datos provienen de fuentes públicas de terceros y pueden estar
    incompletos o desactualizados. <strong>La validación previa a la entrega es una
    ayuda, no un certificado</strong>, y no reemplaza la revisión de la distribuidora
    ni el criterio de quien entrega el material.</p>
    <p>El autor no responde por daños directos ni indirectos derivados del uso de la
    herramienta, ni por decisiones tomadas a partir de los datos que produce, ni por
    el uso que cada persona haga del material que procesa. La responsabilidad sobre el
    contenido es enteramente de quien lo usa.</p>

    <h4>Licencia y marcas</h4>
    <p>El código se distribuye bajo licencia MIT, cuyo texto completo está en el
    archivo LICENSE del repositorio. Las marcas y nombres de terceros mencionados
    pertenecen a sus titulares, y la herramienta no está afiliada ni patrocinada por
    ninguno de ellos.</p>

    <h4>Cambios</h4>
    <p>Estos términos pueden actualizarse en versiones siguientes. La versión vigente
    es la que acompaña a la copia que estás usando, y está en el repositorio público
    junto al código.</p>

    <p class="small muted">La versión en español es la de referencia. La traducción al
    inglés se ofrece por comodidad y, si difieren, vale esta.</p>`,
    en: `
    <h4>What this tool is</h4>
    <p>Catalog Migrator is a free, open-source program for <strong>managing music
    catalogs</strong>. It surveys an artist's distributed catalog, recovers its ISRC
    and UPC codes, gathers the cover art and builds the ingestion sheet a new
    distributor asks for. That is its purpose and no other.</p>

    <h4>Who may use it, and what for</h4>
    <p>It is meant for rights holders, labels, distributors, managers and artists
    working on <strong>their own material, or material they administer with the
    owner's permission</strong>.</p>
    <p>By using it you state that you hold the rights or the permission you need over
    the content you process, and that you will honor the terms of service of the
    platforms the tool queries, among them YouTube, Deezer, Apple and Tidal.</p>

    <h4>What is not allowed</h4>
    <p>This tool neither endorses nor enables piracy. What follows is expressly
    outside its purpose and this license of use.</p>
    <ul>
      <li>Downloading, copying or redistributing material you hold no rights to.</li>
      <li>Using the audio module to obtain someone else's recordings, or to get around
      technical protection measures.</li>
      <li>Reselling, redistributing or publishing the content obtained without the
      owner's permission.</li>
      <li>Sharing third-party account credentials, or using a streaming account
      outside the terms of the service that provides it.</li>
      <li>Getting around the limits of the APIs the tool queries, or automating
      requests beyond what those APIs allow.</li>
    </ul>
    <p>The audio module is optional, ships turned off and requires you to connect your
    own paid account. It exists so a catalog owner can recover their own masters when
    the original file cannot be found. It does not replace the master delivered by the
    artist or the label, and the documentation and the reports it produces say so.</p>

    <h4>Your data</h4>
    <p>The app runs entirely on your computer. There are no accounts, no sign-up and
    no server of ours. The API key is stored in your home folder, the surveyed catalog
    lives in memory while the app is open, and nothing is sent anywhere other than the
    public APIs the tool queries to do its work.</p>

    <h4>No warranty</h4>
    <p>The software is provided as is, without warranty of any kind, express or
    implied. The data comes from third-party public sources and may be incomplete or
    out of date. <strong>Pre-delivery validation is a help, not a certificate</strong>,
    and it does not replace the distributor's review or the judgement of whoever
    delivers the material.</p>
    <p>The author is not liable for direct or indirect damages arising from the use of
    the tool, nor for decisions made from the data it produces, nor for the use each
    person makes of the material they process. Responsibility over the content rests
    entirely with whoever uses it.</p>

    <h4>License and trademarks</h4>
    <p>The code is distributed under the MIT license, whose full text is in the
    LICENSE file of the repository. Third-party trademarks and names mentioned belong
    to their owners, and the tool is neither affiliated with nor sponsored by any of
    them.</p>

    <h4>Changes</h4>
    <p>These terms may be updated in later versions. The version in force is the one
    shipped with the copy you are using, and it is in the public repository alongside
    the code.</p>

    <p class="small muted">The Spanish version is the reference one. This English
    translation is offered for convenience and, where they differ, the Spanish text
    prevails.</p>`,
  },

  /* ---------------------------------------------------------- clave de YouTube */
  'clave.titulo': { es: 'Conectá tu clave de YouTube', en: 'Connect your YouTube key' },
  'clave.titulo_propia': { es: 'Usar tu propia clave de YouTube', en: 'Use your own YouTube key' },
  'clave.bajada': {
    es: 'Se pide una sola vez. Queda guardada en tu computadora y no se comparte con nadie.',
    en: 'Asked for once. It stays on your computer and is not shared with anyone.',
  },
  'clave.bajada_propia': {
    es: 'La clave que cargues acá reemplaza a la que trae esta copia, y queda guardada sólo en tu computadora.',
    en: 'The key you enter here replaces the one this copy ships with, and stays only on your computer.',
  },
  'clave.como_titulo': { es: 'Cómo conseguirla, en tres pasos.', en: 'How to get one, in three steps.' },
  'clave.paso1': {
    es: 'Entrá a <a href="https://console.cloud.google.com/apis/credentials" target="_blank" rel="noopener noreferrer">Google Cloud Console, en Credenciales</a>, y creá un proyecto.',
    en: 'Go to <a href="https://console.cloud.google.com/apis/credentials" target="_blank" rel="noopener noreferrer">Google Cloud Console, Credentials</a>, and create a project.',
  },
  'clave.paso2': {
    es: 'Activá <em>YouTube Data API v3</em> en la biblioteca de APIs.',
    en: 'Enable <em>YouTube Data API v3</em> in the API library.',
  },
  'clave.paso3': {
    es: 'Creá una <em>clave de API</em> y pegala acá abajo.',
    en: 'Create an <em>API key</em> and paste it below.',
  },
  'clave.gratis': {
    es: 'Es gratis. Google da 10.000 unidades por día. Desde fines de 2026 YouTube obliga a listar los canales Topic por su buscador, que gasta 100 unidades cada 50 temas: un catálogo de 300 temas usa unas 600, y pegar un canal común suma 100 por la búsqueda del Topic.',
    en: 'It is free. Google gives 10,000 units a day. Since late 2026 YouTube only lets Topic channels be listed through search, which costs 100 units per 50 songs: a 300-song catalog uses about 600, and pasting a regular channel adds 100 for the Topic lookup.',
  },
  'clave.rotulo': { es: 'Clave de la API de YouTube', en: 'YouTube API key' },
  'clave.ayuda': {
    es: 'La verificamos con una consulta de prueba antes de guardarla.',
    en: 'We check it with a test request before saving it.',
  },
  'clave.guardar': { es: 'Verificar y guardar', en: 'Check and save' },
  'clave.pega_antes': { es: 'Pegá la clave antes de guardar.', en: 'Paste the key before saving.' },
  'clave.verificando': { es: 'Verificando', en: 'Checking' },
  'clave.no_se_guardo': { es: 'No se pudo guardar.', en: 'Could not save it.' },

  /* ---------------------------------------------------------- paso 1 */
  'paso1.titulo': { es: '¿Qué catálogo querés migrar?', en: 'Which catalog do you want to migrate?' },
  'paso1.bajada': {
    es: 'Pegá el link del canal de YouTube del artista. Lo ideal es el <strong>canal Topic</strong>, el que se llama <span class="mono">«&lt;artista&gt; - Topic»</span>.',
    en: 'Paste the link to the artist\'s YouTube channel. The Topic channel is the one you want, the one named <span class="mono">"&lt;artist&gt; - Topic"</span>.',
  },
  'paso1.rotulo_link': { es: 'Link del canal', en: 'Channel link' },
  'paso1.ayuda_link': {
    es: 'Acepta la URL del canal, un <span class="mono">@handle</span> o el link de cualquier tema del artista.',
    en: 'Takes the channel URL, an <span class="mono">@handle</span> or the link of any of the artist\'s songs.',
  },
  'paso1.falta_link': { es: 'Pegá el link del canal.', en: 'Paste the channel link.' },
  'paso1.ya_relevado': {
    es: 'Tenés relevado el catálogo de {artista}. Relevar otro lo reemplaza.',
    en: 'You already surveyed {artista}. Surveying another one replaces it.',
  },
  'paso1.volver_catalogo': { es: 'Volver a ese catálogo', en: 'Back to that catalog' },
  'paso1.topic_titulo': { es: 'Conviene pegar el canal Topic.', en: 'Paste the Topic channel if you can.' },
  'paso1.topic_cuerpo': {
    es: 'Es el que YouTube genera solo con el catálogo distribuido, y el único que trae distribuidora, álbum, año y sello en cada descripción.',
    en: 'It is the one YouTube builds on its own from the distributed catalog, and the only one carrying distributor, album, year and label in every description.',
  },
  'paso1.topic_detalle': {
    es: 'Si pegás el canal oficial del artista igual funciona, porque la app busca su Topic y usa ese. Pero esa búsqueda gasta parte del cupo diario, y en artistas con nombres parecidos puede elegir el Topic equivocado. Pegando el Topic directo eso no pasa.',
    en: 'Pasting the artist\'s official channel works too, because the app looks up its Topic and uses that. But the lookup spends part of the daily quota, and with artists whose names are alike it can pick the wrong Topic. Pasting the Topic directly avoids that.',
  },
  'paso1.codigos_titulo': { es: 'Buscar códigos ISRC y UPC', en: 'Look up ISRC and UPC codes' },
  'paso1.codigos_detalle': {
    es: 'El ISRC identifica cada grabación y el UPC cada lanzamiento. Los busca en Deezer, sin clave ni costo. Tarda un poco más, pero son los códigos que la distribuidora nueva necesita.',
    en: 'The ISRC identifies each recording and the UPC each release. Looked up on Deezer, no key and no cost. It takes a little longer, but these are the codes the new distributor needs.',
  },
  'paso1.clave_incluida': {
    es: 'Esta copia trae una clave de YouTube compartida: el cupo diario es uno solo para todos los que la usan.',
    en: 'This copy ships with a shared YouTube key: the daily quota is a single one for everyone using it.',
  },
  'paso1.prefiero_mia': { es: 'Prefiero usar la mía', en: 'I would rather use mine' },
  'paso1.cargar_clave': { es: 'Cargar mi propia clave', en: 'Enter my own key' },
  'paso1.error_titulo': { es: 'No se pudo relevar.', en: 'The survey failed.' },
  'paso1.relevar': { es: 'Relevar catálogo', en: 'Survey catalog' },

  /* ---------------------------------------------------------- paso 2 */
  'paso2.bajada': {
    es: 'Catálogo relevado. Los datos salen de YouTube, Deezer y Apple.',
    en: 'Catalog surveyed. The data comes from YouTube, Deezer and Apple.',
  },
  'paso2.resumen': {
    es: '{productos} y {tracks}, con {views} reproducciones.',
    en: '{productos} and {tracks}, with {views} plays.',
  },
  'paso2.otro_artista': { es: 'Relevar otro artista', en: 'Survey another artist' },
  'paso2.productos': { es: 'Productos', en: 'Releases' },
  'paso2.mostrando': { es: 'Mostrando {n} de {total}', en: 'Showing {n} of {total}' },
  'paso2.aria_filtro': { es: 'Filtro', en: 'Filter' },
  'paso2.filtro_todos': { es: 'Todos', en: 'All' },
  'paso2.filtro_anio': { es: 'Por año', en: 'By year' },
  'paso2.filtro_distrib': { es: 'Por distribuidora', en: 'By distributor' },
  'paso2.buscar_placeholder': { es: 'Título, ISRC o UPC', en: 'Title, ISRC or UPC' },
  'paso2.aria_buscar': { es: 'Buscar en el catálogo', en: 'Search the catalog' },
  'paso2.desde_anio': { es: 'Desde el año', en: 'From year' },
  'paso2.hasta_anio': { es: 'Hasta el año', en: 'To year' },
  'paso2.rango_anios': {
    es: 'El catálogo va de {desde} a {hasta}. Los productos sin año quedan afuera.',
    en: 'The catalog runs from {desde} to {hasta}. Releases with no year are left out.',
  },
  'paso2.sin_anios': {
    es: 'Ningún producto tiene año de lanzamiento declarado. Usá otro filtro.',
    en: 'No release states a year. Use another filter.',
  },
  'paso2.vacio_titulo': {
    es: 'Ningún producto coincide con el filtro',
    en: 'No release matches the filter',
  },
  'paso2.vacio_detalle': {
    es: 'Probá ampliar el filtro o limpiar la búsqueda.',
    en: 'Try widening the filter or clearing the search.',
  },
  'paso2.vacio_sin_distrib_titulo': {
    es: 'No hay ninguna distribuidora marcada',
    en: 'No distributor is ticked',
  },
  'paso2.vacio_sin_distrib_detalle': {
    es: 'Marcá al menos una para ver sus productos.',
    en: 'Tick at least one to see its releases.',
  },
  'paso2.vacio_nada_falta_titulo': {
    es: 'A ningún producto le falta nada',
    en: 'No release is missing anything',
  },
  'paso2.vacio_nada_falta_detalle': {
    es: 'Todos tienen UPC, ISRC en cada track y el orden confirmado.',
    en: 'All of them have a UPC, an ISRC on every track and a confirmed order.',
  },
  'paso2.solo_faltantes': {
    es: 'Sólo los que tienen algo que completar',
    en: 'Only those with something to fill in',
  },
  'paso2.ocultos': {
    es: '{n} elegidos no se ven por el filtro, pero van en el paquete.',
    en: '{n} picked releases are hidden by the filter, but they go into the package.',
  },
  'paso2.ocultos_uno': {
    es: '1 elegido no se ve por el filtro, pero va en el paquete.',
    en: '1 picked release is hidden by the filter, but it goes into the package.',
  },
  'paso2.ver_todos': { es: 'Ver todos', en: 'Show all' },
  'paso2.limpiar_filtro': { es: 'Limpiar el filtro', en: 'Clear the filter' },
  'paso2.leyenda': {
    es: 'Conservar el ISRC, el UPC y la fecha original es lo que hace que cada release nuevo se una al que ya está en las tiendas, con sus reproducciones y playlists. Lo que falta pedíselo primero a tu distribuidora actual: la app no inventa códigos ni orden.',
    en: 'Keeping the ISRC, the UPC and the original date is what makes each new release join the one already in stores, with its plays and playlists. Ask your current distributor for what is missing first: the app makes up neither codes nor track order.',
  },
  'paso2.elegidos': {
    es: 'Elegidos: {n} de {total}, {tracks}',
    en: 'Picked: {n} of {total}, {tracks}',
  },
  'paso2.marcar_todos': { es: 'Marcar todos', en: 'Select all' },
  'paso2.desmarcar_todos': { es: 'Desmarcar todos', en: 'Clear selection' },
  'paso2.marcar_visibles': { es: 'Marcar los que se ven', en: 'Select the visible ones' },
  'paso2.deshacer': { es: 'Deshacer', en: 'Undo' },
  'paso2.desmarcar_visibles': { es: 'Desmarcar los que se ven', en: 'Clear the visible ones' },
  'paso2.relevamiento': { es: 'Cómo se relevó', en: 'How it was surveyed' },
  'paso2.rel_topic': { es: 'Topic: {topic}', en: 'Topic: {topic}' },
  'paso2.rel_reusado': { es: 'listado de esta sesión, sin gastar cupo', en: 'listing from this session, no quota spent' },
  'paso2.rel_buscador': { es: '{n} temas por el buscador', en: '{n} tracks through search' },
  'paso2.rel_unidades': { es: '{n} unidades de cupo', en: '{n} quota units' },
  'paso2.rel_sin_comparar': { es: 'sin comparar con Deezer', en: 'not compared with Deezer' },
  'paso2.rel_perfil': { es: 'códigos de «{artista}» en Deezer', en: 'codes from "{artista}" on Deezer' },
  'paso2.rel_sin_distrib': { es: '{n} temas sin distribuidora', en: '{n} tracks with no distributor' },
  'paso2.rel_sin_distrib_uno': { es: '1 tema sin distribuidora', en: '1 track with no distributor' },
  'paso2.rel_descartados': { es: '{n} videos afuera', en: '{n} videos left out' },
  'paso2.rel_descartados_uno': { es: '{n} video afuera', en: '{n} video left out' },
  'paso2.rel_sin_codigos': { es: 'sin buscar códigos', en: 'codes not looked up' },
  'paso2.canal_comun': { es: 'un canal común', en: 'a regular channel' },
  'paso2.via_topic': {
    es: 'Pegaste {pedido}, que no es un canal Topic, así que busqué y relevé {topic}.',
    en: 'You pasted {pedido}, which is not a Topic channel, so I looked up and surveyed {topic}.',
  },
  'paso2.que_es_topic': {
    es: 'El Topic es el que YouTube genera solo con el catálogo distribuido, y es el único que trae distribuidora, álbum, año y sello.',
    en: 'The Topic channel is the one YouTube builds on its own from the distributed catalog, and the only one carrying distributor, album, year and label.',
  },
  'paso2.cortado_titulo': {
    es: 'Este catálogo está incompleto: la cuota de YouTube se acabó a mitad del listado.',
    en: 'This catalog is incomplete: the YouTube quota ran out halfway through the listing.',
  },
  'paso2.cortado_cuerpo': {
    es: 'Llegué a traer {n} temas y no se pierden, pero faltan los más viejos. Para tenerlo entero, relevá de nuevo mañana, cuando la cuota se renueva, o cargá tu propia clave.',
    en: 'I got {n} tracks and they are not lost, but the oldest ones are missing. To get all of it, survey again tomorrow, when the quota resets, or add your own key.',
  },
  'paso2.por_buscador': {
    es: 'YouTube dejó de publicar la lista de videos de los canales Topic, así que este se listó por su buscador: {n} temas, que gastaron {unidades} de las 10.000 unidades diarias de la clave.',
    en: 'YouTube stopped publishing the list of videos of Topic channels, so this one was listed through search: {n} tracks, which used {unidades} of the key\'s 10,000 daily units.',
  },
  'paso2.por_buscador_reusado': {
    es: 'YouTube dejó de publicar la lista de videos de los canales Topic, así que este se listó por su buscador: {n} temas.',
    en: 'YouTube stopped publishing the list of videos of Topic channels, so this one was listed through search: {n} tracks.',
  },
  'paso2.reusado': {
    es: 'Este canal ya se había listado en esta sesión, hace menos de una hora, así que usé ese listado y no gasté cuota de YouTube. Los códigos sí se buscaron de nuevo.',
    en: 'This channel had already been listed in this session, less than an hour ago, so I reused that listing at no YouTube quota. The codes were looked up again.',
  },
  'paso2.relistar': { es: 'Volver a listar', en: 'List it again' },
  'paso2.buscador_completo': {
    es: 'El buscador no garantiza traer todo, así que lo comparé con la discografía de {artista} en Deezer, que tiene {n} lanzamientos: no falta ninguna grabación.',
    en: 'Search does not guarantee a full listing, so I compared it against {artista}\'s discography on Deezer, which has {n} releases: no recording is missing.',
  },
  'paso2.buscador_sin_comparar': {
    es: 'El buscador no garantiza traer todo, y esta vez no pude compararlo contra la discografía de Deezer: puede faltar algún tema sin que se note.',
    en: 'Search does not guarantee a full listing, and this time I could not compare it against the Deezer discography: a track may be missing without it showing.',
  },
  'paso2.faltan_titulo': {
    es: 'Deezer tiene {n} grabaciones de {artista} que no aparecieron en YouTube.',
    en: 'Deezer has {n} recordings by {artista} that did not show up on YouTube.',
  },
  'paso2.faltan_titulo_uno': {
    es: 'Deezer tiene una grabación de {artista} que no apareció en YouTube.',
    en: 'Deezer has one recording by {artista} that did not show up on YouTube.',
  },
  'paso2.faltan_cuerpo': {
    es: 'Las que pude las sumé al catálogo con los datos de Deezer. Lo marcado «sólo en Deezer» quedó sin elegir: revisalo antes de elegirlo.',
    en: 'Those I could, I added to the catalog with Deezer\'s data. What is flagged "Deezer only" was left unselected: review it before selecting it.',
  },
  'paso2.faltan_detalle': {
    es: 'Lo que faltaba en un disco quedó adentro del disco, en su lugar. De los lanzamientos que no aparecieron no se sabe la distribuidora, y varios pueden ser colaboraciones que están en el canal de otro artista.',
    en: 'What was missing from a release went into that release, in its place. For releases that did not show up the distributor is unknown, and several may be collaborations that sit on another artist\'s channel.',
  },
  'paso2.faltan_sumado_disco': { es: 'sumado a su disco', en: 'added to its release' },
  'paso2.faltan_sumado_aparte': { es: 'sumado aparte, sin elegir', en: 'added separately, not selected' },
  'paso2.faltan_sin_sumar': { es: 'sin sumar', en: 'not added' },
  'paso2.faltan_parcial': {
    es: 'La comparación quedó parcial, porque Deezer no contestó por todos los lanzamientos.',
    en: 'The comparison is partial, because Deezer did not answer for every release.',
  },
  'paso2.faltan_ver': { es: 'Ver cuáles', en: 'Show which' },
  'paso2.faltan_ocultar': { es: 'Ocultar la lista', en: 'Hide the list' },
  'paso2.faltan_relevados': {
    es: 'Discos que sí están en el catálogo, a los que les faltan temas',
    en: 'Releases that are in the catalog but are missing tracks',
  },
  'paso2.faltan_no_relevados': {
    es: 'Lanzamientos que no aparecieron en YouTube',
    en: 'Releases that did not show up on YouTube',
  },
  'paso2.faltan_de': { es: 'Faltan {n} de {total}:', en: '{n} of {total} missing:' },
  'paso2.faltan_de_uno': { es: 'Falta {n} de {total}:', en: '{n} of {total} missing:' },
  'paso2.sin_distribuidora': {
    es: '{n} temas no declaran distribuidora en YouTube: son entregas viejas, que no traen esa línea. Están en el catálogo, con la distribuidora vacía.',
    en: '{n} tracks do not state a distributor on YouTube: they are old deliveries, which lack that line. They are in the catalog, with the distributor left empty.',
  },
  'paso2.sin_distribuidora_uno': {
    es: 'Un tema no declara distribuidora en YouTube: es una entrega vieja, que no trae esa línea. Está en el catálogo, con la distribuidora vacía.',
    en: 'One track does not state a distributor on YouTube: it is an old delivery, which lacks that line. It is in the catalog, with the distributor left empty.',
  },
  'paso2.sin_distribuidora_opcion': { es: 'Sin distribuidora declarada', en: 'No distributor stated' },
  'paso2.descartados_uno': {
    es: 'Dejé afuera {n} video que no es un lanzamiento, como un videoclip, un vivo o una entrevista. Sin la descripción auto-generada de YouTube no tiene álbum ni códigos, así que no sirve para una migración.',
    en: 'I left out {n} video that is not a release, such as a music video, a live set or an interview. Without YouTube\'s auto-generated description it carries no album and no codes, so it is no use for a migration.',
  },
  'paso2.descartados': {
    es: 'Dejé afuera {n} videos que no son lanzamientos, como videoclips, vivos y entrevistas. Sin la descripción auto-generada de YouTube no tienen álbum ni códigos, así que no sirven para una migración.',
    en: 'I left out {n} videos that are not releases, such as music videos, live sets and interviews. Without YouTube\'s auto-generated description they carry no album and no codes, so they are no use for a migration.',
  },
  'paso2.codigos_no_pedidos': {
    es: 'No se buscaron los códigos, así que ISRC y UPC quedan vacíos. Para traerlos, relevá de nuevo con «Buscar códigos ISRC y UPC» marcado.',
    en: 'Codes were not looked up, so ISRC and UPC are empty. To bring them in, survey again with "Look up ISRC and UPC codes" ticked.',
  },
  'paso2.no_esta_en_deezer_titulo': {
    es: 'No se encontró a {artista} en Deezer.',
    en: '{artista} was not found on Deezer.',
  },
  'paso2.no_esta_en_deezer_cuerpo': {
    es: 'Por eso no hay ISRC ni UPC. Si el artista tiene perfil en Deezer, pegá acá su link y la app busca los códigos en su discografía. Si no lo tiene, pedíselos a tu distribuidora actual antes de aceptar códigos nuevos.',
    en: 'That is why there is no ISRC or UPC. If the artist has a Deezer profile, paste its link here and the app looks the codes up in their discography. If not, ask your current distributor for them before accepting new codes.',
  },
  'paso2.deezer_link_label': { es: 'Link del artista en Deezer', en: "The artist's Deezer link" },
  'paso2.deezer_usar': { es: 'Buscar códigos con este perfil', en: 'Look up codes with this profile' },
  'paso2.deezer_perfil_usado': { es: 'Los códigos salen del perfil de Deezer «{artista}».', en: 'The codes come from the Deezer profile "{artista}".' },
  'paso2.deezer_otro_perfil': { es: 'Usar otro perfil', en: 'Use another profile' },
  'paso2.deezer_falta_link': { es: 'Pegá el link del perfil.', en: 'Paste the profile link.' },
  'paso2.deezer_perfil_vacio': {
    es: 'Con ese perfil no se encontró ningún tema del canal. Revisá que sea el del artista.',
    en: 'No track from the channel was found with that profile. Check that it is the artist\'s.',
  },
  'paso2.deezer_no_respondio': {
    es: 'Deezer no respondió {n} consultas, aun después de reintentar. Algunos códigos pueden faltar por eso y no porque no existan: relevar de nuevo más tarde puede completarlos.',
    en: 'Deezer did not answer {n} lookups, even after retrying. Some codes may be missing because of that and not because they do not exist: surveying again later may fill them in.',
  },
  'paso2.deezer_motivo': { es: 'Lo que contestó: {motivo}.', en: 'What it answered: {motivo}.' },
  'paso2.deezer_no_respondio_uno': {
    es: 'Deezer no respondió una consulta, aun después de reintentar. Algún código puede faltar por eso y no porque no exista: relevar de nuevo más tarde puede completarlo.',
    en: 'Deezer did not answer one lookup, even after retrying. A code may be missing because of that and not because it does not exist: surveying again later may fill it in.',
  },

  /* ---------------------------------------------------------- tabla */
  'tabla.col_producto': { es: 'Producto', en: 'Release' },
  'tabla.col_tipo': { es: 'Tipo', en: 'Type' },
  'tabla.col_anio': { es: 'Año', en: 'Year' },
  'tabla.col_estado': { es: 'Estado', en: 'Status' },
  'tabla.col_distribuidora': { es: 'Distribuidora', en: 'Distributor' },
  'tabla.sin_distribuidora': { es: 'sin declarar', en: 'not stated' },
  'tabla.col_n': { es: 'N', en: 'No.' },
  'tabla.col_track': { es: 'Track', en: 'Track' },
  'tabla.col_duracion': { es: 'Duración', en: 'Length' },
  'tabla.col_reproducciones': { es: 'Reproducciones', en: 'Plays' },
  'tabla.sin_upc': { es: 'sin UPC', en: 'no UPC' },
  'tabla.sin_isrc': { es: 'sin ISRC', en: 'no ISRC' },
  'tabla.sin_fecha': { es: 'sin fecha', en: 'no date' },
  'tabla.isrc_de': { es: 'ISRC {n} de {total}', en: 'ISRC {n} of {total}' },
  'tabla.orden_estimado': { es: 'orden estimado', en: 'order estimated' },
  'tabla.solo_deezer': { es: 'sólo en Deezer', en: 'Deezer only' },
  'tabla.de_deezer': { es: '{n} temas de Deezer', en: '{n} tracks from Deezer' },
  'tabla.de_deezer_uno': { es: '{n} tema de Deezer', en: '{n} track from Deezer' },
  'tabla.tema_de_deezer': { es: '(sumado de Deezer: YouTube no lo muestra en este disco)', en: '(added from Deezer: YouTube does not show it on this release)' },
  'tabla.a_nombre_de': { es: 'a nombre de {artista}', en: 'credited to {artista}' },
  'tabla.faltan_temas': { es: 'faltan {n} temas', en: '{n} tracks missing' },
  'tabla.faltan_temas_uno': { es: 'falta {n} tema', en: '{n} track missing' },
  'tabla.faltan_detalle': {
    es: 'En Deezer este disco tiene además:',
    en: 'On Deezer this release also has:',
  },
  'tabla.completo': { es: 'completo', en: 'complete' },
  'tabla.aria_elegir': { es: 'Elegir {titulo}', en: 'Select {titulo}' },
  'tabla.aria_ver_tracks': { es: 'Ver los tracks de {titulo}', en: 'Show the tracks of {titulo}' },
  'tabla.aria_marcar_todos': {
    es: 'Marcar todos los productos del filtro',
    en: 'Select every release in the filter',
  },

  /* ---------------------------------------------------------- paso 3 */
  'paso3.titulo': { es: '¿Qué querés descargar?', en: 'What do you want to download?' },
  'paso3.elegidos': {
    es: 'Elegiste {productos}, {tracks}.',
    en: 'You picked {productos}, {tracks}.',
  },
  'paso3.contenido': { es: 'Contenido del paquete', en: 'What goes in the package' },
  'paso3.planilla': { es: 'Planilla y validación', en: 'Spreadsheet and validation' },
  'paso3.planilla_detalle': {
    es: 'Excel con los datos y códigos, hoja de ingesta en CSV para la distribuidora, y el informe de validación previa.',
    en: 'Excel with the data and codes, ingestion sheet as CSV for the distributor, and the pre-delivery validation report.',
  },
  'paso3.portadas': { es: 'Portadas', en: 'Cover art' },
  'paso3.portadas_detalle': {
    es: 'La resolución más alta que tenga Apple Music. Te avisamos si queda por debajo del mínimo de ingesta.',
    en: 'The highest resolution Apple Music has. We tell you if it lands below the ingestion minimum.',
  },
  'paso3.audios': { es: 'Audios', en: 'Audio' },
  'paso3.audios_detalle': {
    es: 'FLAC lossless con tu propia cuenta de Tidal. La referencia de YouTube casi siempre falla, porque YouTube la bloquea.',
    en: 'Lossless FLAC with your own Tidal account. The YouTube reference almost always fails, because YouTube blocks it.',
  },
  // Una instrucción por sistema: `winget` en una Mac es una instrucción que no
  // se puede seguir.
  'paso3.falta_ffmpeg_windows': {
    es: 'Falta <strong>ffmpeg</strong>, el programa que arma los archivos de audio. Se instala una sola vez: abrí la Terminal de Windows y pegá <code>winget install --id Gyan.FFmpeg -e</code>. Después cerrá y volvé a abrir la app.',
    en: '<strong>ffmpeg</strong>, the program that puts the audio files together, is missing. You install it once: open Windows Terminal and paste <code>winget install --id Gyan.FFmpeg -e</code>. Then close and reopen the app.',
  },
  'paso3.falta_ffmpeg_mac': {
    es: 'Falta <strong>ffmpeg</strong>, el programa que arma los archivos de audio. Se instala una sola vez con Homebrew: abrí la Terminal y pegá <code>brew install ffmpeg</code>. Después cerrá y volvé a abrir la app.',
    en: '<strong>ffmpeg</strong>, the program that puts the audio files together, is missing. You install it once with Homebrew: open Terminal and paste <code>brew install ffmpeg</code>. Then close and reopen the app.',
  },
  'paso3.falta_ffmpeg_linux': {
    es: 'Falta <strong>ffmpeg</strong>, el programa que arma los archivos de audio. Instalalo con el gestor de paquetes de tu sistema, por ejemplo <code>sudo apt install ffmpeg</code>, y volvé a abrir la app.',
    en: '<strong>ffmpeg</strong>, the program that puts the audio files together, is missing. Install it with your system\'s package manager, for example <code>sudo apt install ffmpeg</code>, and reopen the app.',
  },
  'paso3.falta_modulo': {
    es: 'Esta versión de la app no incluye el módulo de audio. Necesitás la versión completa.',
    en: 'This build does not include the audio module. You need the full build.',
  },
  'paso3.falta_generico': {
    es: 'No disponible en esta computadora. El README explica, en «Si algo no anda», cómo sacar el diagnóstico que dice qué falta.',
    en: 'Not available on this computer. The README explains, under "If something does not work", how to get the diagnostic report that says what is missing.',
  },
  'paso3.resumen_zip': {
    es: 'Se va a generar un ZIP con una carpeta por producto.',
    en: 'A ZIP will be built, with one folder per release.',
  },
  'paso3.generar': { es: 'Generar paquete', en: 'Build package' },
  'paso3.sin_seleccion': { es: 'No hay productos elegidos.', en: 'No releases picked.' },
  'paso3.cancelado': {
    es: 'Cancelaste el armado del paquete. Lo que elegiste sigue como estaba.',
    en: 'You cancelled building the package. What you chose is still as it was.',
  },

  /* ---------------------------------------------------------- Tidal */
  'tidal.conectada_titulo': { es: 'Cuenta de Tidal conectada.', en: 'Tidal account connected.' },
  'tidal.conectada_detalle': {
    es: 'El audio va a bajar en FLAC lossless: la copia sin pérdida que sirve Tidal. Sirve para entregar cuando no tenés el archivo original, pero no siempre es el máster de estudio; si lo tenés, entregá ese.',
    en: 'Audio will download as lossless FLAC: the lossless copy Tidal streams. It works for delivery when you do not have the original file, but it is not always the studio master; if you have that, deliver it.',
  },
  'tidal.desconectar': { es: 'Desconectar', en: 'Disconnect' },
  'tidal.conecta_titulo': {
    es: 'Conectá tu cuenta en el sitio de Tidal.',
    en: 'Connect your account on the Tidal site.',
  },
  'tidal.abri': { es: 'Abrí {url}', en: 'Open {url}' },
  'tidal.con_codigo': { es: 'y usá el código {codigo}', en: 'and use the code {codigo}' },
  'tidal.ya_confirme': { es: 'Ya confirmé', en: 'I confirmed' },
  'tidal.conecta_para_audio': {
    es: 'Conectá Tidal para poder bajar el audio.',
    en: 'Connect Tidal to be able to download audio.',
  },
  'tidal.sin_cuenta_detalle': {
    es: 'Sin cuenta conectada sólo se puede intentar la referencia de YouTube, y hoy falla en la mayoría de los casos: YouTube sólo le entrega el audio a un navegador con la sesión iniciada, y buena parte de la música está protegida contra copia. Cuando falla, el reporte te dice el motivo track por track.',
    en: 'With no account connected the only option is the YouTube reference, and today it fails most of the time: YouTube only hands the audio to a browser with a signed-in session, and much of the music is copy protected. When it fails, the report tells you why, track by track.',
  },
  'tidal.conectar': { es: 'Conectar mi cuenta de Tidal', en: 'Connect my Tidal account' },
  'tidal.password': {
    es: 'Tu contraseña nunca pasa por esta app, porque te autenticás en el sitio de Tidal.',
    en: 'Your password never goes through this app, because you sign in on the Tidal site.',
  },
  'tidal.consultando': { es: 'Consultando', en: 'Checking' },
  'tidal.aun_no_confirmaste': {
    es: 'Todavía no confirmaste en Tidal. Completá el acceso en la otra pestaña, y en cuanto lo hagas se conecta solo, sin volver a apretar.',
    en: 'You have not confirmed on Tidal yet. Finish signing in on the other tab, and it connects on its own as soon as you do, with no need to click again.',
  },
  'tidal.err_corte': {
    es: 'Se cortó la comunicación con la app. Probá de nuevo.',
    en: 'The connection to the app dropped. Try again.',
  },
  'tidal.err_vencido': {
    es: 'El código venció. Cerrá esto y volvé a conectar la cuenta.',
    en: 'The code expired. Close this and connect the account again.',
  },
  'tidal.err_pendiente': {
    es: 'Todavía no me llegó la confirmación de Tidal.',
    en: 'Tidal has not confirmed yet.',
  },
  'tidal.err_rechazo': {
    es: 'Tidal rechazó la conexión. Volvé a intentar desde el principio.',
    en: 'Tidal turned the connection down. Start again from the top.',
  },
  'tidal.err_red': {
    es: 'No pude hablar con Tidal. Revisá que haya conexión a internet.',
    en: 'Could not reach Tidal. Check that there is an internet connection.',
  },
  'tidal.err_generico': { es: 'No se pudo conectar.', en: 'Could not connect.' },

  /* ---------------------------------------------------------- paso 4 */
  'paso4.armando': { es: 'Armando el paquete', en: 'Building the package' },
  'paso4.armando_detalle': {
    es: 'Tarda según cuántos tracks elegiste y qué pediste. Podés seguir en otra cosa con la ventana abierta: el avance queda acá.',
    en: 'It takes as long as the tracks you picked and what you asked for. You can do something else with the window open: the progress stays here.',
  },
  'paso4.error_titulo': { es: 'No se pudo generar', en: 'Could not build it' },
  'paso4.listo': { es: 'Tu paquete está listo', en: 'Your package is ready' },
  'paso4.zip_disponible': {
    es: 'El ZIP queda disponible mientras la app esté abierta.',
    en: 'The ZIP stays available while the app is open.',
  },
  'paso4.que_sigue': { es: 'Qué sigue', en: 'What comes next' },
  'paso4.sigue_completar': {
    es: 'Descomprimí el ZIP y abrí la hoja de ingesta en Excel. Lo que dice <code>&lt;&lt;COMPLETAR&gt;&gt;</code> hay que llenarlo antes de subir: es lo que no sale de ninguna fuente pública.',
    en: 'Unzip it and open the ingestion sheet in Excel. Whatever says <code>&lt;&lt;COMPLETAR&gt;&gt;</code> has to be filled in before uploading: it is what no public source has.',
  },
  'paso4.sigue_pedir': {
    es: 'Pedile a tu distribuidora actual lo que falte: mandale la hoja de pedido que viene en el ZIP, que ya lista los ISRC y UPC que faltan o no quedaron confirmados, y pedile también las fechas originales, los másters en WAV o FLAC y el arte original. Cuando te la devuelva completa, importala en el paso 2.',
    en: 'Ask your current distributor for whatever is missing: send them the request sheet in the ZIP, which already lists the missing or unconfirmed ISRCs and UPCs, and also ask for the original dates, the masters as WAV or FLAC, and the original artwork. When it comes back filled in, import it in step 2.',
  },
  'paso4.sigue_cargar': {
    es: 'Cargá el catálogo en la distribuidora nueva con los mismos ISRC, UPC y fecha original. Es lo que une cada release al que ya está en las tiendas.',
    en: 'Load the catalog into the new distributor with the same ISRCs, UPCs and original dates. That is what joins each release to the one already in stores.',
  },
  'paso4.sigue_baja': {
    es: 'Hacé la baja en la distribuidora vieja recién cuando el catálogo nuevo esté en vivo en las tiendas. Si la bajás antes, los temas pueden quedar afuera mientras tanto.',
    en: 'Take the catalog down at the old distributor only once the new one is live in stores. If you take it down first, the songs can be missing in the meantime.',
  },
  'paso4.otros_productos': { es: 'Elegir otros productos', en: 'Pick other releases' },
  'paso4.descargar': { es: 'Descargar el paquete ({peso})', en: 'Download the package ({peso})' },
  'paso4.guardando': { es: 'Guardando el paquete…', en: 'Saving the package…' },
  'paso4.guardado': { es: 'El paquete quedó guardado en', en: 'The package was saved to' },
  'paso4.mostrar': { es: 'Mostrar en la carpeta', en: 'Show in folder' },
  'paso4.no_bajo': { es: '¿No se descargó?', en: 'Did it not download?' },
  'paso4.guardar_en_descargas': { es: 'Guardarlo en la carpeta Descargas', en: 'Save it to the Downloads folder' },

  /* ---------------------------------------------------------- validación */
  'validacion.titulo': { es: 'Validación previa', en: 'Pre-delivery validation' },
  'validacion.sin_nada_titulo': {
    es: 'Validación sin observaciones.',
    en: 'Validation came back clean.',
  },
  'validacion.sin_nada_detalle': {
    es: 'Nada de lo que las distribuidoras suelen rechazar.',
    en: 'None of what distributors usually reject.',
  },
  'validacion.errores_titulo': {
    es: '{n} errores que suelen causar rechazo.',
    en: '{n} errors that usually cause a rejection.',
  },
  'validacion.errores_titulo_uno': {
    es: '{n} error que suele causar rechazo.',
    en: '{n} error that usually causes a rejection.',
  },
  'validacion.errores_detalle_uno': {
    es: 'Conviene corregirlo antes de entregar. El detalle también está en {archivo}, dentro del ZIP.',
    en: 'Worth fixing before delivering. The detail is also in {archivo}, inside the ZIP.',
  },
  'validacion.errores_detalle': {
    es: 'Conviene corregirlos antes de entregar. El detalle también está en {archivo}, dentro del ZIP.',
    en: 'Worth fixing before delivering. The detail is also in {archivo}, inside the ZIP.',
  },
  'validacion.sin_errores': { es: 'Sin errores de rechazo.', en: 'No rejection errors.' },
  'validacion.hay_avisos': { es: 'Hay {n} avisos para revisar.', en: 'There are {n} warnings to look at.' },
  'validacion.hay_avisos_uno': { es: 'Hay {n} aviso para revisar.', en: 'There is {n} warning to look at.' },
  'validacion.cuenta_tracks': { es: '{tracks} en {productos}', en: '{tracks} across {productos}' },

  /* ---------------------------------------------------------- nombres de archivo del ZIP
     Estos NO son rótulos: son el nombre real del archivo que escribe
     `paquete.py`, y tienen que decir exactamente lo mismo que `paq.f_validacion`
     en `i18n.py`. Si uno cambia, cambia el otro: si no, la interfaz manda a
     buscar adentro del ZIP un archivo que no existe. */
  'archivos.validacion': {
    es: '_Validacion pre-entrega.txt',
    en: '_Pre-delivery validation.txt',
  },

  /* ---------------------------------------------------------- títulos de hallazgo */
  /* ---- evidencia: qué tan comprobado está cada código ---- */
  'matriz.aria': {
    es: 'El catálogo como una matriz de luz: una columna por cada uno de los {n} lanzamientos, del más viejo al más nuevo, y un punto por tema.',
    en: 'The catalog as a matrix of light: one column for each of the {n} releases, oldest to newest, and one dot per track.',
  },
  'matriz.pie': {
    es: 'Una columna por lanzamiento, del más viejo al más nuevo. Tocá una para ir a su fila.',
    en: 'One column per release, oldest to newest. Click one to jump to its row.',
  },
  'anillo.rotulo': { es: 'confirmados, de {n} temas', en: 'confirmed, of {n} tracks' },
  'anillo.aria': {
    es: 'El {pct} % de los {n} temas tiene su ISRC confirmado. El anillo de afuera es el ISRC; el de adentro, el UPC de cada lanzamiento.',
    en: '{pct}% of the {n} tracks have a confirmed ISRC. The outer ring is the ISRC; the inner one, each release\'s UPC.',
  },
  'tira.ok': { es: 'confirmado', en: 'confirmed' },
  'tira.propio': { es: 'cargado por vos', en: 'entered by you' },
  'tira.inferido': { es: 'de una sola fuente', en: 'single source' },
  'tira.dudoso': { es: 'dudoso', en: 'doubtful' },
  'tira.falta': { es: 'sin código', en: 'no code' },
  'tira.aria': { es: 'Códigos de {n} temas. {detalle}', en: 'Codes for {n} tracks. {detalle}' },
  'tira.aria_upc': { es: 'UPC de {n} lanzamientos. {detalle}', en: 'UPCs for {n} releases. {detalle}' },
  'tira.aria_portadas': { es: 'Portadas: {con} de {n} lanzamientos', en: 'Covers: {con} of {n} releases' },
  'lectura.isrc_pie': { es: 'temas con ISRC', en: 'tracks with an ISRC' },
  'lectura.upc_pie': { es: 'lanzamientos con UPC', en: 'releases with a UPC' },
  'lectura.errores': { es: 'Errores', en: 'Errors' },
  'lectura.errores_pie': { es: 'suelen causar rechazo', en: 'usually cause a rejection' },
  'lectura.avisos': { es: 'Avisos', en: 'Warnings' },
  'lectura.avisos_pie': { es: 'conviene mirarlos', en: 'worth a look' },
  'lectura.portadas': { es: 'Portadas', en: 'Covers' },
  'lectura.portadas_pie': { es: 'lanzamientos con portada', en: 'releases with a cover' },
  'nivel.confirmado': { es: 'confirmado', en: 'confirmed' },
  'nivel.confirmado_ayuda': {
    es: 'Es el código que lleva este tema en el tracklist de su release verificado en Deezer, o el que confirmó tu distribuidora.',
    en: 'It is the code this track carries in the tracklist of its verified release on Deezer, or the one your distributor confirmed.',
  },
  'nivel.inferido': { es: 'inferido', en: 'inferred' },
  'nivel.inferido_ayuda': {
    es: 'Salió de una sola fuente y nada más lo respalda. Casi siempre es el correcto; conviene confirmarlo con tu distribuidora actual.',
    en: 'It came from a single source and nothing else backs it. It is almost always right; confirm it with your current distributor.',
  },
  'nivel.dudoso': { es: 'dudoso', en: 'doubtful' },
  'nivel.dudoso_ayuda': {
    es: 'La coincidencia fue parecida y no idéntica. Verificalo antes de entregarlo.',
    en: 'The match was close but not identical. Check it before you deliver it.',
  },
  'nivel.manual': { es: 'a mano', en: 'by hand' },
  'nivel.manual_ayuda': { es: 'Lo cargaste vos.', en: 'You entered it.' },
  'nivel.importado': { es: 'de tu archivo', en: 'from your file' },
  'nivel.importado_ayuda': {
    es: 'Salió de la planilla que importaste.',
    en: 'It came from the spreadsheet you imported.',
  },
  'paso2.evidencia_isrc': {
    es: '{confirmados} ISRC confirmados y {n} de una sola fuente.',
    en: '{confirmados} ISRCs confirmed and {n} from a single source.',
  },
  'paso2.evidencia_isrc_uno': {
    es: '{confirmados} ISRC confirmados y {n} de una sola fuente.',
    en: '{confirmados} ISRCs confirmed and {n} from a single source.',
  },
  'paso2.evidencia_upc': {
    es: '{n} UPC coinciden sólo por el título.',
    en: '{n} UPCs match by title only.',
  },
  'paso2.evidencia_upc_uno': {
    es: '{n} UPC coincide sólo por el título.',
    en: '{n} UPC matches by title only.',
  },
  'paso2.evidencia_que_hacer': {
    es: 'Van marcados «inferido»: conviene confirmarlos con tu distribuidora.',
    en: 'They are marked “inferred”: confirm them with your distributor.',
  },
  'paso2.abierto_titulo': {
    es: 'Relevamiento guardado el {fecha}.',
    en: 'Survey saved on {fecha}.',
  },
  'paso2.abierto_cuerpo': {
    es: 'Salió de un archivo: no se le pidió nada a YouTube ni a Deezer, y no gastó cupo. Lo que cambió en el canal desde ese día no está acá; para verlo, relevá de nuevo.',
    en: 'It came from a file: nothing was asked of YouTube or Deezer, and it used no quota. Whatever changed on the channel since that day is not here; survey again to see it.',
  },
  'paso1.abrir_ayuda': {
    es: '¿Ya lo relevaste antes? Cada paquete trae su relevamiento guardado, y abrirlo no gasta cupo.',
    en: 'Surveyed it before? Every package carries its saved survey, and opening it uses no quota.',
  },
  'paso1.abrir': { es: 'Abrir un relevamiento guardado', en: 'Open a saved survey' },
  'tabla.col_evidencia': { es: 'Evidencia', en: 'Evidence' },
  'tabla.upc_del_producto': { es: 'UPC del producto', en: 'Release UPC' },
  'tabla.por_confirmar': { es: '{n} códigos por confirmar', en: '{n} codes to confirm' },
  'tabla.por_confirmar_uno': { es: '{n} código por confirmar', en: '{n} code to confirm' },
  'hallazgo.isrc_inferido': { es: 'ISRC de una sola fuente', en: 'Single-source ISRC' },
  'hallazgo.upc_inferido': { es: 'UPC que coincide sólo por el título', en: 'UPC matched by title only' },
  'hallazgo.isrc_ambiguo': { es: 'ISRC con más de un candidato', en: 'ISRC with more than one candidate' },
  'hallazgo.isrc_otra_entrega': { es: 'Grabación con dos ISRC en las tiendas', en: 'Recording with two ISRCs in stores' },

  /* ---- edición de códigos en el lugar ---- */
  'edicion.cargar': { es: 'cargar', en: 'enter' },
  'edicion.cambiar': { es: 'cambiar', en: 'change' },
  'edicion.deshacer': { es: 'deshacer', en: 'undo' },
  'edicion.guardar': { es: 'Guardar', en: 'Save' },
  'edicion.cancelar': { es: 'Cancelar', en: 'Cancel' },
  'edicion.de': { es: 'el ISRC de {titulo}', en: 'the ISRC of {titulo}' },
  'edicion.aria_isrc': { es: 'ISRC del tema', en: 'Track ISRC' },
  'edicion.aria_upc': { es: 'UPC del producto', en: 'Release UPC' },
  'edicion.elegir_entre': { es: 'Elegí:', en: 'Pick one:' },
  'edicion.aria_titulo': { es: 'el título del producto', en: 'the release title' },
  'edicion.aria_fecha': { es: 'la fecha de lanzamiento: 2019-03-08, 8/3/2019 o sólo el año', en: 'the release date: 2019-03-08, 8/3/2019 (day first) or just the year' },
  'edicion.aria_sello': { es: 'el sello', en: 'the label' },
  'edicion.aria_tema': { es: 'el título del tema', en: 'the track title' },
  'edicion.el_titulo_de': { es: 'el título de {titulo}', en: 'the title of {titulo}' },
  'edicion.corregido': { es: 'corregido', en: 'corrected' },
  'edicion.antes': { es: 'Lo corregiste vos. El relevamiento traía: {antes}', en: 'You corrected it. The survey had: {antes}' },
  'edicion.antes_nada': { es: 'Lo corregiste vos. «Deshacer» vuelve a lo que traía el relevamiento.', en: 'You corrected it. “Undo” goes back to what the survey had.' },
  'edicion.subir': { es: 'Subir {titulo} un lugar', en: 'Move {titulo} up one place' },
  'edicion.bajar': { es: 'Bajar {titulo} un lugar', en: 'Move {titulo} down one place' },
  'orden.rotulo': { es: 'Orden', en: 'Order' },
  'orden.estimado': { es: 'Es estimado, por fecha de subida. Movelos con las flechas, o', en: 'It is estimated from the upload date. Move tracks with the arrows, or' },
  'orden.confirmar': { es: 'confirmá que está bien así', en: 'confirm it is right as it is' },
  'orden.a_mano': { es: 'Es el que dejaste vos.', en: 'It is the one you set.' },
  'tabla.ficha_titulo': { es: 'Título', en: 'Title' },
  'tabla.ficha_fecha': { es: 'Fecha', en: 'Date' },
  'tabla.ficha_sello': { es: 'Sello', en: 'Label' },
  'tabla.sin_sello': { es: 'sin sello', en: 'no label' },
  'hallazgo.corregido_a_mano': { es: 'Corregido a mano', en: 'Corrected by hand' },
  'herr.guardar': { es: 'Guardar el relevamiento', en: 'Save the survey' },
  'herr.guardando': { es: 'Guardando', en: 'Saving' },
  'herr.guardar_ayuda': {
    es: 'Deja en Descargas un archivo con el catálogo entero como está ahora, con lo que cargaste a mano. Se reabre desde el paso 1, sin gastar cuota.',
    en: 'Leaves a file in Downloads with the whole catalog as it is now, including what you entered by hand. Reopen it from step 1, at no quota cost.',
  },
  'herr.sin_guardar': { es: 'Hay cambios a mano sin guardar.', en: 'There are unsaved changes made by hand.' },
  'herr.guardado': { es: 'Guardado en Descargas: {archivo}.', en: 'Saved to Downloads: {archivo}.' },
  'herr.mostrar': { es: 'Mostrar en la carpeta', en: 'Show in folder' },

  /* ---- herramientas del paso 2 ---- */
  'herr.importar': { es: 'Importar códigos de tu distribuidora', en: 'Import codes from your distributor' },
  'herr.datos': { es: 'Completar datos de la hoja', en: 'Fill in sheet fields' },
  'herr.comparar': { es: 'Comparar con un relevamiento guardado', en: 'Compare with a saved survey' },
  'herr.leyendo': { es: 'Leyendo el archivo', en: 'Reading the file' },
  'herr.muy_grande': {
    es: 'El archivo pesa más de 5 MB. Si es el ZIP de un paquete, descomprimilo y elegí el archivo del relevamiento que trae adentro.',
    en: 'The file is over 5 MB. If it is a package ZIP, unzip it and pick the survey file inside.',
  },

  /* ---- la planilla de carga de la distribuidora nueva ---- */
  'herr.plantilla': { es: 'Llenar la plantilla de tu distribuidora nueva', en: 'Fill in your new distributor\'s template' },
  'pla.muy_grande': {
    es: 'El archivo pesa más de 5 MB: no parece una plantilla vacía. Elegí la planilla tal como te la dio la distribuidora.',
    en: 'The file is over 5 MB: it does not look like an empty template. Pick the sheet as the distributor gave it to you.',
  },
  'pla.sin_nombre': { es: 'la plantilla', en: 'the template' },
  'pla.titulo': { es: 'Qué va en cada columna de {archivo}', en: 'What goes in each column of {archivo}' },
  'pla.bajada': {
    es: 'Elegí a qué dato del catálogo corresponde cada columna. La app propone sólo las que reconoce con seguridad; las demás quedan para que las elijas. Una columna sin dato va marcada <<COMPLETAR>> en todas las filas, nunca vacía. La hoja de ingesta de siempre se sigue generando igual.',
    en: 'Pick which catalog field each column takes. The app only suggests the ones it recognizes for certain; the rest are yours to choose. A column with no field is marked <<COMPLETAR>> in every row, never left empty. The usual ingestion sheet is still generated as always.',
  },
  'pla.leida': {
    es: 'Encabezados en la fila {fila}. {columnas} columnas, {con} con dato.',
    en: 'Headers in row {fila}. {columnas} columns, {con} with a field.',
  },
  'pla.leida_hoja': {
    es: 'Hoja «{hoja}», encabezados en la fila {fila}. {columnas} columnas, {con} con dato.',
    en: 'Sheet “{hoja}”, headers in row {fila}. {columnas} columns, {con} with a field.',
  },
  'pla.col_plantilla': { es: 'Columna de la plantilla', en: 'Template column' },
  'pla.col_dato': { es: 'Dato del catálogo', en: 'Catalog field' },
  'pla.col_muestra': { es: 'Qué lleva en el primer tema ({tema})', en: 'What it gets for the first track ({tema})' },
  'pla.no_la_tengo': { es: 'No la tengo: va <<COMPLETAR>>', en: 'I do not have it: goes as <<COMPLETAR>>' },
  'pla.aria_dato': { es: 'Dato para la columna {columna}', en: 'Field for the {columna} column' },
  'pla.puede_ser': { es: 'Puede ser {datos}: elegí cuál.', en: 'Could be {datos}: pick one.' },
  'pla.puede_ser_uno': {
    es: 'Parece {datos}, pero no es seguro: elegilo si lo es.',
    en: 'Looks like {datos}, but it is not certain: pick it if it is.',
  },
  'pla.guardado': { es: 'Como lo habías elegido.', en: 'As you had chosen it.' },
  'pla.va_marcada': { es: 'Toda la columna va marcada.', en: 'The whole column goes marked.' },
  'pla.sin_valor': { es: 'La app no lo tiene para este tema.', en: 'The app does not have it for this track.' },
  'pla.vacio': { es: 'Vacío en este tema: no hay otros artistas.', en: 'Empty for this track: no other artists.' },
  'pla.al_armar': { es: 'Se sabe recién al armar el paquete.', en: 'Only known when the package is built.' },
  'pla.lista': {
    es: 'La plantilla admite: {valores}. La app no traduce sus valores a esa lista.',
    en: 'The template accepts: {valores}. The app does not translate its values into that list.',
  },
  'pla.lista_sin_leer': {
    es: 'La plantilla limita esta columna a una lista de valores. La app no traduce los suyos.',
    en: 'The template restricts this column to a list of values. The app does not translate its own.',
  },
  'pla.vocabulario': {
    es: 'Los valores van como los tiene la app, sin traducirlos a las palabras de la plantilla: el tipo de release como single, ep o album; las fechas como AAAA-MM-DD; la duración como m:ss; el resto, tal como lo cargaste. Revisalos en el archivo lleno: {columnas}.',
    en: 'Values go as the app has them, not translated into the template\'s words: release type as single, ep or album; dates as YYYY-MM-DD; length as m:ss; the rest, as you entered it. Check them in the filled-in file: {columnas}.',
  },
  'pla.filas_debajo': {
    es: 'La plantilla trae {n} filas debajo de los encabezados (ejemplos o aclaraciones). Se dejan como están y el catálogo va a continuación: si son ejemplos, borralos del archivo lleno.',
    en: 'The template has {n} rows below the headers (examples or notes). They are left as they are and the catalog goes after them: if they are examples, delete them from the filled-in file.',
  },
  'pla.filas_debajo_uno': {
    es: 'La plantilla trae {n} fila debajo de los encabezados (un ejemplo o una aclaración). Se deja como está y el catálogo va a continuación: si es un ejemplo, borralo del archivo lleno.',
    en: 'The template has {n} row below the headers (an example or a note). It is left as it is and the catalog goes after it: if it is an example, delete it from the filled-in file.',
  },
  'pla.pierde_listas': {
    es: 'La plantilla trae listas desplegables en un formato que no se puede volver a escribir: el archivo lleno no las va a tener.',
    en: 'The template has drop-down lists in a format that cannot be written back: the filled-in file will not have them.',
  },
  'pla.pierde_formato': {
    es: 'Parte del formato de la plantilla no se puede conservar al escribirla. Las columnas y su orden, sí.',
    en: 'Some of the template\'s formatting cannot be kept when writing it. The columns and their order are.',
  },
  'pla.otra_fila': { es: '¿No son ésos los encabezados?', en: 'Not the right headers?' },
  'pla.otra_fila_detalle': {
    es: 'Decile a la app en qué fila están los nombres de las columnas.',
    en: 'Tell the app which row holds the column names.',
  },
  'pla.hoja': { es: 'Hoja', en: 'Sheet' },
  'pla.fila': { es: 'Fila de los encabezados', en: 'Header row' },
  'pla.releer': { es: 'Leer de nuevo', en: 'Read again' },
  'pla.aplicar': { es: 'Usar este mapeo', en: 'Use this mapping' },
  'pla.hecho': {
    es: 'La plantilla quedó elegida: el paquete la trae llena, con una fila por tema, además de la hoja de ingesta.',
    en: 'The template is set: the package brings it filled in, one row per track, alongside the ingestion sheet.',
  },
  'pla.elegida': {
    es: 'Plantilla {archivo}: {con} de {total} columnas con dato. Va llena en el paquete, además de la hoja de ingesta.',
    en: 'Template {archivo}: {con} of {total} columns with a field. It goes filled in with the package, alongside the ingestion sheet.',
  },
  'pla.sin_dato': {
    es: 'Sin dato, marcadas <<COMPLETAR>>: {columnas}.',
    en: 'No field, marked <<COMPLETAR>>: {columnas}.',
  },
  'pla.fuera_de_lista': {
    es: '«{columna}» lleva valores que la lista de la plantilla no admite ({valores}). Van como los tiene la app: cambialos en el archivo lleno.',
    en: '“{columna}” carries values the template\'s list does not accept ({valores}). They go as the app has them: change them in the filled-in file.',
  },
  'pla.cambiar': { es: 'Cambiar el mapeo', en: 'Change the mapping' },
  'pla.quitar': { es: 'Quitar la plantilla', en: 'Remove the template' },
  'pla.quitada': { es: 'La plantilla ya no va en el paquete.', en: 'The template no longer goes in the package.' },
  'pla.recordada': {
    es: 'Este relevamiento se guardó con el mapeo de «{archivo}». Elegí esa plantilla de nuevo y vuelve como lo habías dejado.',
    en: 'This survey was saved with the mapping for “{archivo}”. Pick that template again and it comes back as you left it.',
  },
  'paso3.con_plantilla': {
    es: 'Suma la plantilla de tu distribuidora nueva, llena ({archivo}).',
    en: 'Adds your new distributor\'s template, filled in ({archivo}).',
  },
  'paso4.con_plantilla': {
    es: 'El paquete trae la plantilla de tu distribuidora nueva, llena: {archivo}. Lo marcado <<COMPLETAR>> hay que reemplazarlo antes de cargarla.',
    en: 'The package includes your new distributor\'s template, filled in: {archivo}. Whatever is marked <<COMPLETAR>> has to be replaced before loading it.',
  },

  /* ---- importar la planilla de la distribuidora ---- */
  'imp.titulo': { es: 'Lo que trae {archivo}', en: 'What {archivo} brings' },
  'imp.leido': {
    es: '{filas} filas con códigos. Columnas que se tomaron:',
    en: '{filas} rows with codes. Columns used:',
  },
  'imp.col_isrc': { es: 'ISRC', en: 'ISRC' },
  'imp.col_upc': { es: 'UPC', en: 'UPC' },
  'imp.col_track': { es: 'tema', en: 'track' },
  'imp.col_album': { es: 'release', en: 'release' },
  'imp.col_duracion': { es: 'duración', en: 'length' },
  'imp.col_numero': { es: 'número', en: 'number' },
  'imp.col_version': { es: 'versión', en: 'version' },
  'imp.t_conflicto': { es: 'No coinciden', en: 'Do not match' },
  'imp.d_conflicto': {
    es: 'El archivo dice un código y el catálogo otro. No se cambia ninguno si no lo marcás.',
    en: 'The file says one code and the catalog another. Nothing changes unless you tick it.',
  },
  'imp.t_ambiguo': { es: 'Hay más de una fila posible', en: 'More than one possible row' },
  'imp.d_ambiguo': {
    es: 'Dos filas del archivo pueden ser el mismo tema. Elegí cuál.',
    en: 'Two rows in the file could be the same track. Pick one.',
  },
  'imp.t_completa': { es: 'Completa lo que faltaba', en: 'Fills in what was missing' },
  'imp.d_completa': {
    es: 'El catálogo no tenía el código y el archivo lo trae.',
    en: 'The catalog had no code and the file has it.',
  },
  'imp.t_confirma': { es: 'Confirma lo que ya había', en: 'Confirms what was there' },
  'imp.d_confirma': {
    es: 'El archivo trae el mismo código: pasa a «confirmado».',
    en: 'The file has the same code: it becomes “confirmed”.',
  },
  'imp.t_sobran': { es: 'En el archivo y no en el catálogo', en: 'In the file, not in the catalog' },
  'imp.d_sobran': {
    es: 'Tu distribuidora tiene estos códigos y el relevamiento no encontró a qué corresponden.',
    en: 'Your distributor has these codes and the survey found nothing they belong to.',
  },
  'imp.del_catalogo': { es: 'en el catálogo, {nivel}', en: 'in the catalog, {nivel}' },
  'imp.fila': { es: 'fila {n}', en: 'row {n}' },
  'imp.aria_aplicar': { es: 'Aplicar el cambio de {titulo}', en: 'Apply the change to {titulo}' },
  'imp.nada': {
    es: 'El archivo no cambia nada: los códigos que trae ya estaban confirmados, o no corresponden a ningún tema del catálogo.',
    en: 'The file changes nothing: its codes were already confirmed, or match no track in the catalog.',
  },
  'imp.aplicar': { es: 'Aplicar {n} cambios', en: 'Apply {n} changes' },
  'imp.aplicar_uno': { es: 'Aplicar {n} cambio', en: 'Apply {n} change' },
  'imp.descartar': { es: 'Descartar', en: 'Discard' },
  'imp.nota_decisiones': {
    es: 'Lo que no coincide y lo que tiene más de una fila posible no se aplica solo: quedan como están si no los marcás.',
    en: 'Mismatches and rows with more than one candidate are never applied on their own: they stay as they are unless you tick them.',
  },
  'imp.hecho': {
    es: 'Listo. Códigos cargados: {cargados}. Confirmados con tu archivo: {confirmados}.',
    en: 'Done. Codes loaded: {cargados}. Confirmed by your file: {confirmados}.',
  },

  /* ---- los campos que ninguna fuente trae ---- */
  'datos.titulo': { es: 'Datos que ninguna fuente pública trae', en: 'Fields no public source has' },
  'datos.bajada': {
    es: 'Cargalos una vez y van a la hoja de ingesta de cada producto, en vez de quedar como <<COMPLETAR>>. Un campo que dejes vacío no cambia nada.',
    en: 'Enter them once and they go into each release\'s ingestion sheet, instead of staying as <<COMPLETAR>>. A field left empty changes nothing.',
  },
  'datos.c_c_line': { es: 'Línea ©', en: 'C line' },
  'datos.p_c_line': { es: 'ej.: © 2024 Nombre del titular', en: 'e.g. © 2024 Rights holder' },
  'datos.c_genre': { es: 'Género', en: 'Genre' },
  'datos.p_genre': { es: 'ej.: Cuarteto', en: 'e.g. Latin' },
  'datos.c_language': { es: 'Idioma del release', en: 'Release language' },
  'datos.p_language': { es: 'ej.: Español', en: 'e.g. Spanish' },
  'datos.c_territories': { es: 'Territorios', en: 'Territories' },
  'datos.p_territories': { es: 'ej.: Mundo', en: 'e.g. Worldwide' },
  'datos.c_explicit': { es: 'Explicit', en: 'Explicit' },
  'datos.p_explicit': { es: 'ej.: No', en: 'e.g. No' },
  'datos.c_lyrics_language': { es: 'Idioma de la letra', en: 'Lyrics language' },
  'datos.p_lyrics_language': { es: 'ej.: Español', en: 'e.g. Spanish' },
  'datos.ya': { es: 'cargado en {n} de {total}', en: 'set on {n} of {total}' },
  'datos.linea_c_titulo': {
    es: 'Armar la línea © de cada producto con su año y el titular de la línea ℗',
    en: 'Build each release\'s C line from its year and the P line\'s rights holder',
  },
  'datos.linea_c_detalle': {
    es: 'En un catálogo independiente suelen ser el mismo titular. Si no es tu caso, escribila.',
    en: 'For an independent catalog they are usually the same holder. If not, type it in.',
  },
  'datos.aria_alcance': { es: 'A qué productos se aplica', en: 'Which releases it applies to' },
  'datos.a_elegidos': { es: 'A los {n} elegidos', en: 'To the {n} selected' },
  'datos.a_todos': { es: 'A los {n} del catálogo', en: 'To all {n}' },
  'datos.guardar': { es: 'Cargar', en: 'Apply' },
  'datos.cerrar': { es: 'Cerrar', en: 'Close' },
  'datos.nada_que_guardar': { es: 'No escribiste ningún dato para cargar.', en: 'You typed nothing to apply.' },
  'datos.hecho': { es: 'Listo: datos cargados en {n} productos.', en: 'Done: fields set on {n} releases.' },
  'datos.hecho_uno': { es: 'Listo: datos cargados en {n} producto.', en: 'Done: fields set on {n} release.' },

  /* ---- comparar con un relevamiento guardado ---- */
  'comp.titulo': { es: 'Contra el relevamiento del {fecha}', en: 'Against the survey of {fecha}' },
  'comp.bajada': {
    es: 'Qué pasó con cada release de aquel relevamiento, según lo que hay hoy en el canal. Sirve para comprobar una migración: que cada uno esté en la distribuidora nueva con su mismo UPC y sus mismos ISRC.',
    en: 'What happened to each release in that survey, going by what is on the channel today. It checks a migration: each one at the new distributor with the same UPC and the same ISRCs.',
  },
  'comp.otro_artista': {
    es: 'Ese relevamiento es de {artista}, no del artista que tenés en pantalla. La comparación no dice nada.',
    en: 'That survey belongs to {artista}, not the artist on screen. The comparison means nothing.',
  },
  'comp.e_migrado': { es: 'migrado', en: 'migrated' },
  'comp.d_migrado': {
    es: 'Está en otra distribuidora, con el mismo UPC y los mismos ISRC.',
    en: 'It is at another distributor, with the same UPC and the same ISRCs.',
  },
  'comp.e_en_las_dos': { es: 'en las dos', en: 'at both' },
  'comp.d_en_las_dos': {
    es: 'Está en la distribuidora de antes y en otra: falta darlo de baja en la de antes.',
    en: 'It is at the old distributor and at another: the takedown at the old one is pending.',
  },
  'comp.e_igual': { es: 'sin migrar', en: 'not migrated' },
  'comp.d_igual': {
    es: 'Sigue sólo en la distribuidora de antes.',
    en: 'It is still at the old distributor only.',
  },
  'comp.e_sin_youtube': { es: 'no se ve en YouTube', en: 'not on YouTube' },
  'comp.d_sin_youtube': {
    es: 'Hoy no aparece en el canal, aunque figura en Deezer.',
    en: 'It is not on the channel today, though Deezer lists it.',
  },
  'comp.e_falta': { es: 'no aparece', en: 'missing' },
  'comp.d_falta': {
    es: 'No está en lo relevado hoy. Puede estar dado de baja, o no haber llegado todavía.',
    en: 'It is not in today\'s survey. It may be taken down, or not live yet.',
  },
  'comp.e_codigos_cambiados': { es: 'cambió de código', en: 'code changed' },
  'comp.d_codigos_cambiados': {
    es: 'Está en otra distribuidora con otro UPC o con algún ISRC distinto: perdió su historial.',
    en: 'It is at another distributor with a different UPC or ISRC: it lost its history.',
  },
  'imp.descartada_por_orden': {
    es: 'Cambiaste el orden de los temas, y la propuesta de la planilla los nombraba por su lugar: ya no vale. Importá el archivo de nuevo.',
    en: 'You changed the track order, and the spreadsheet proposal named tracks by their place: it is no longer valid. Import the file again.',
  },
  'comp.guardar': { es: 'Guardar el informe', en: 'Save the report' },
  'comp.guardar_ayuda': {
    es: 'Deja en Descargas una planilla con tres hojas: el estado de cada release y qué hacer, los códigos que cambiaron (para la distribuidora nueva) y lo que sigue en las dos (para pedir la baja en la anterior).',
    en: 'Leaves a spreadsheet in Downloads with three sheets: each release with its status and what to do, the codes that changed (for the new distributor) and what is still at both (to request the takedown at the previous one).',
  },
  'comp.faltan_temas': { es: 'Temas que hoy no están: {temas}', en: 'Tracks not there today: {temas}' },
  'comp.isrc_perdidos': {
    es: 'Tenían ISRC y hoy no se les encuentra: {temas}',
    en: 'Had an ISRC and none is found today: {temas}',
  },
  'comp.nada': {
    es: 'Ese relevamiento no tiene releases para comparar.',
    en: 'That survey has no releases to compare.',
  },
  'comp.nuevos': {
    es: 'Hoy hay {n} releases que no estaban en aquel relevamiento: {titulos}',
    en: 'There are {n} releases today that were not in that survey: {titulos}',
  },
  'comp.nuevos_uno': {
    es: 'Hoy hay {n} release que no estaba en aquel relevamiento: {titulos}',
    en: 'There is {n} release today that was not in that survey: {titulos}',
  },
  'comp.limite': {
    es: 'Los códigos de hoy salen de Deezer, que puede tardar unos días en mostrar una entrega nueva: mientras el release esté en las dos distribuidoras, puede seguir mostrando los códigos de la anterior.',
    en: 'Today\'s codes come from Deezer, which can take a few days to show a new delivery: while the release is at both distributors, it may still show the previous one\'s codes.',
  },

  'hallazgo.upc_falta': { es: 'Sin UPC', en: 'No UPC' },
  'hallazgo.portada_modo_color': { es: 'Portada en gris, paleta o transparente', en: 'Cover in gray, palette or transparent' },
  'hallazgo.audio_no_apto': { es: 'Audio sólo de referencia', en: 'Reference-only audio' },
  'hallazgo.isrc_confianza_media': { es: 'ISRC de confianza media', en: 'Medium-confidence ISRC' },
  'hallazgo.campos_a_completar': { es: 'Campos a completar', en: 'Fields to fill in' },
  'hallazgo.artista_no_principal': { es: 'Otro artista principal', en: 'Another main artist' },
  'hallazgo.fecha_de_deezer': { es: 'Fecha tomada de Deezer', en: 'Date taken from Deezer' },
  'hallazgo.upc_por_tracklist': { es: 'UPC verificado por la lista de temas', en: 'UPC verified by the tracklist' },
  'hallazgo.isrc_otro_corte': { es: 'Mismo ISRC, otra duración', en: 'Same ISRC, different length' },
  'hallazgo.solo_en_deezer': { es: 'Lanzamiento que sólo está en Deezer', en: 'Release found on Deezer only' },
  'hallazgo.temas_de_deezer': { es: 'Temas sumados desde Deezer', en: 'Tracks added from Deezer' },
  'hallazgo.album_incompleto': { es: 'Disco al que le faltan temas', en: 'Release missing tracks' },
  'hallazgo.release_en_dos_distribuidoras': { es: 'Release en dos distribuidoras', en: 'Release at two distributors' },
  'hallazgo.upc_no_verificado': { es: 'UPC de otro release, descartado', en: 'Another release\'s UPC, dropped' },
  'hallazgo.upc_mezclado': { es: 'UPC distintos en un producto', en: 'Different UPCs in one release' },
  'hallazgo.isrc_falta': { es: 'Sin ISRC', en: 'No ISRC' },
  'hallazgo.sello_falta': { es: 'Sin sello', en: 'No label' },
  'hallazgo.anio_falta': { es: 'Sin año de lanzamiento', en: 'No release year' },
  'hallazgo.orden_sin_confirmar': { es: 'Orden de tracks estimado', en: 'Track order estimated' },
  'hallazgo.portada_falta': { es: 'Sin portada', en: 'No cover art' },
  'hallazgo.portada_bajo_recomendado': {
    es: 'Portada por debajo del recomendado',
    en: 'Cover below the recommended size',
  },
  'hallazgo.portada_chica': {
    es: 'Portada por debajo del mínimo',
    en: 'Cover below the minimum size',
  },
  'hallazgo.portada_no_cuadrada': { es: 'Portada no cuadrada', en: 'Cover is not square' },
  'hallazgo.portada_cmyk': { es: 'Portada en CMYK', en: 'Cover is CMYK' },
  'hallazgo.portada_ilegible': { es: 'Portada ilegible', en: 'Cover cannot be read' },
  'hallazgo.texto_como_formula': {
    es: 'Texto que parece una fórmula',
    en: 'Text that looks like a formula',
  },
  'hallazgo.titulo_con_ruido': {
    es: 'Título con texto de YouTube',
    en: 'Title carries YouTube text',
  },
  'hallazgo.duracion_larga': { es: 'Duración sospechosa', en: 'Suspicious length' },
  'hallazgo.duracion_falta': { es: 'Sin duración', en: 'No length' },
  'hallazgo.isrc_invalido': { es: 'ISRC inválido', en: 'Invalid ISRC' },
  'hallazgo.upc_invalido': { es: 'UPC inválido', en: 'Invalid UPC' },
  'hallazgo.isrc_duplicado': { es: 'ISRC repetido en un producto', en: 'ISRC repeated within a release' },
  'hallazgo.isrc_compartido': { es: 'Misma grabación en dos productos', en: 'Same recording on two releases' },
  'hallazgo.isrc_match_dudoso': { es: 'ISRC en grabaciones distintas', en: 'ISRC on different recordings' },
  'hallazgo.upc_duplicado': { es: 'UPC repetido', en: 'Duplicate UPC' },
  'hallazgo.anio_futuro': { es: 'Año en el futuro', en: 'Year in the future' },
  'hallazgo.anio_absurdo': { es: 'Año imposible', en: 'Impossible year' },
  'hallazgo.anio_invalido': { es: 'Año no numérico', en: 'Year is not a number' },
  'hallazgo.producto_sin_titulo': { es: 'Producto sin título', en: 'Release with no title' },
  'hallazgo.track_sin_titulo': { es: 'Track sin título', en: 'Track with no title' },
};
