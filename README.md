# Migrador de Catálogos

**Español** · [English](README.en.md)

**Cambiá de distribuidora sin perder los códigos de tu catálogo.** Pegás el link
del canal de YouTube del artista y la app arma el paquete para la distribuidora
nueva: los **ISRC** y los **UPC** que se pueden recuperar de Deezer, las
**portadas** de Apple Music en la resolución más alta que haya, una **hoja de
ingesta** para cargar, y una **validación pre-entrega** que marca lo que las
distribuidoras suelen rechazar, antes de que lo mandes.

Hecha por [Joaquín García Oliver](https://www.linkedin.com/in/joaquingarciaoliver/).
Código abierto y sin costo.

![tests](https://github.com/joacogoliver-debug/catalog-migrator/actions/workflows/tests.yml/badge.svg)

![El catálogo relevado, con los productos a los que les falta algo ya marcados](docs/capturas/05-catalogo-1.png)

<sub>Las capturas usan un catálogo de ejemplo. El artista, los títulos y los
códigos son inventados, para no publicar el catálogo de nadie. Se generan con
`python build/capturas.py` sobre la app real corriendo, y un test compara los
hallazgos que muestran con los que la validación emite de verdad. Las de la versión en inglés salen del mismo
comando con `MIGRADOR_IDIOMA=en` y `--salida docs/capturas/en`.</sub>

---

## Para quién es

Para quien administra un catálogo y lo va a llevar a otra distribuidora: un
sello chico, un manager, una distribuidora o el propio artista. Sirve si el
catálogo es tuyo o lo administrás con autorización del titular.

**No es para vos si** necesitás un XML DDEX (la app no lo genera, y dice por qué
más abajo), si el catálogo no está en YouTube con su canal Topic, o si buscás
bajar música de otros: el módulo de audio es opcional, viene apagado y pide tu
propia cuenta paga.

## Descargar

| Tu sistema | Bajá |
|---|---|
| **Windows** | [El instalador](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-windows-completa-instalador.exe): doble clic, Siguiente, y queda en el menú Inicio |
| **Mac con chip Apple** (M1, M2, M3, M4…) | [El ejecutable](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-macos-apple-silicon-completa), y la [guía de cinco minutos](docs/INSTALAR-MAC.md) para abrirlo |
| **Mac con Intel** | [El ejecutable](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-macos-intel-completa), con la [misma guía](docs/INSTALAR-MAC.md) |
| **Linux** | El `.deb` para Debian y Ubuntu, o el ejecutable suelto, en [Releases](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest) |

Son las variantes `completa`, que traen todo y se abren andando. Las demás
(la `esencial`, el `.exe` sin instalar, el `.app` de Mac) y el SHA256 de cada
archivo están en [Releases](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest);
lo que sigue explica cuál es cuál.

### Windows

| | Para quién |
|---|---|
| `...-windows-completa-instalador.exe` | **La recomendada.** Doble clic, Siguiente, y queda en el menú Inicio con su desinstalador. No pide permisos de administrador. |
| `...-windows-completa.exe` | La misma app en un solo archivo, sin instalar nada. Para un pendrive o para probarla. |

### macOS

Hay **dos archivos y no son intercambiables**, porque un ejecutable sirve para la
arquitectura en la que se compiló y para ninguna otra:

| Si tu Mac tiene | Bajá |
|---|---|
| Chip **Apple** (M1, M2, M3, M4…) | `...-macos-apple-silicon-completa` |
| Procesador **Intel** | `...-macos-intel-completa` |

Para saber cuál tenés: menú  → "Acerca de esta Mac". Si bajás el que no es, la
Terminal responde `bad CPU type in executable`, que no explica nada.

Hay una [guía paso a paso para macOS](docs/INSTALAR-MAC.md) pensada para alguien
que no usa la Terminal todos los días.

De cada arquitectura se publican dos archivos:

| Archivo | Qué es |
|---|---|
| sin extensión | **El probado.** El ejecutable suelto, que se abre desde la Terminal con la [guía](docs/INSTALAR-MAC.md). El CI lo arranca en una Mac de GitHub en cada build y le pide la página. |
| `...-app.zip` | Un `.app` de verdad: lo arrastrás a Aplicaciones y queda en el Launchpad, con su icono. Es más cómodo, pero es nuevo y **todavía no se abrió en una Mac real**; si no arranca, el ejecutable suelto es el camino verificado. |

Con el `.app`, la primera vez hay que abrirlo con **clic derecho → Abrir**, y
confirmar. Después se abre con doble clic como cualquier otro programa. El clic
derecho hace falta porque el binario está **sin firmar y sin notarizar**, y si no
Gatekeeper lo bloquea sin ofrecer alternativa. Notarizar requiere la cuenta de
desarrollador de Apple, que es paga, y esta herramienta es gratis.

Si preferís el ejecutable suelto, se corre desde la Terminal, una vez por
descarga:

```bash
cd ~/Downloads
chmod +x Migrador-de-Catalogos-macos-apple-silicon-completa
xattr -c Migrador-de-Catalogos-macos-apple-silicon-completa
./Migrador-de-Catalogos-macos-apple-silicon-completa
```

La línea del `xattr` saca la marca de cuarentena que macOS le pone a todo lo que
se baja de internet. Se usa `-c` y no `-d com.apple.quarantine` a propósito: `-d`
falla con `No such xattr` cuando la marca no está, y ese error asusta sin motivo.

### Linux

Se publican dos archivos:

| Archivo | Qué es |
|---|---|
| `migrador-catalogos_...deb` | Para Debian y Ubuntu: queda en el menú de aplicaciones, con icono, y se desinstala como cualquier paquete. Su estructura la verifican los tests, pero **todavía no se instaló en un Ubuntu real**; si falla, el ejecutable suelto es el que el CI arranca en cada build. |
| `Migrador-de-Catalogos-linux-...` | El ejecutable suelto, para cualquier otra distribución. |

```bash
sudo apt install ./migrador-catalogos_*-completa_amd64.deb
```

Y para desinstalarlo, `sudo apt remove migrador-catalogos`.

El ejecutable suelto funciona igual en cualquier distribución:

```bash
chmod +x Migrador-de-Catalogos-linux-completa
./Migrador-de-Catalogos-linux-completa
```

En los dos casos, la ventana nativa necesita GTK y WebKit instalados. Si no
están, la app se abre en tu navegador por defecto y funciona igual.

Si nada de esto te cierra, en macOS y Linux también se puede correr desde el
código (ver más abajo): son dos comandos.

### Las dos variantes

| Variante | Qué trae |
|---|---|
| **completa** | Todo, más el módulo de audio con ffmpeg adentro, más una clave de YouTube ya configurada. Se abre y funciona. |
| **esencial** | Relevamiento, planilla, validación, hoja de ingesta y portadas. Más liviana, sin ffmpeg y **sin clave incluida**: usás la tuya. |

La variante completa trae una clave de la YouTube Data API para que no tengas que
crear un proyecto en Google Cloud sólo para probarla. Es una clave compartida,
con cupo diario compartido, restringida a la YouTube Data API v3 y con tope de
cuota. **Cualquiera que baje el binario la puede extraer**, y está dicho acá
porque es la verdad: si preferís no depender de eso, bajá la variante `esencial`,
o cargá la tuya desde la app en «Prefiero usar mi propia clave».

### El sistema va a decir que el programa "no es reconocido"

Es esperable y no significa que haya algo mal. El binario **no está firmado**
porque un certificado de firma cuesta plata por año y esta herramienta es gratis.
Cómo seguir:

- **Windows**: "Más información" → "Ejecutar de todas formas".
- **macOS**: clic derecho → "Abrir", o Configuración → Privacidad y seguridad →
  "Abrir de todos modos".

En vez de una firma paga, la confianza se apoya en tres cosas verificables: el
código es público, **el ejecutable se compila acá en GitHub Actions** desde ese
código a la vista de todos, y cada release publica el SHA256 y, mientras el repo
sea público, una atestación de procedencia (si un release no la trae, el SHA256
está igual). Podés verificar que el binario salió de este repo:

```bash
gh attestation verify Migrador-de-Catalogos-windows-completa.exe --repo joacogoliver-debug/catalog-migrator
```


---

## Idioma

La app está en **castellano y en inglés**, entera: la interfaz, el log del
relevamiento, los mensajes de error, y también lo que se descarga (los nombres
de los archivos del ZIP, los encabezados de la planilla y el informe de
validación).

El instalador de Windows pregunta el idioma en la primera pantalla y la app
arranca en el que hayas elegido. Después se puede cambiar cuando quieras desde
el selector del encabezado, sin reiniciar nada.

Corriendo desde el código, el idioma sale de la primera de estas cosas que
exista: la variable `MIGRADOR_IDIOMA` (`es` o `en`), lo último que hayas elegido
en la app, lo que dejó el instalador, y si no, el idioma del sistema
operativo.

```bash
MIGRADOR_IDIOMA=en python app/launcher.py
```

---

## Cómo se usa

**1. Pegás el link** del canal, Topic o `@handle` del artista. También sirve
el link de cualquiera de sus temas: la app busca el canal que lo subió.

![La pantalla de entrada](docs/capturas/01-entrada.png)

**2. Elegís qué productos migrar.** El catálogo aparece agrupado en productos
(álbum / EP / single). Podés marcarlos uno por uno, filtrar por rango de años,
por distribuidora, o buscar por título, ISRC o UPC. Cada producto se puede
desplegar para ver sus tracks, con qué tan comprobado está cada código. Ahí
mismo se importan los códigos de tu distribuidora, se corrige uno a mano, se
cargan los datos que faltan y se llena la planilla que pide la distribuidora
nueva: está en
[Confirmar, completar y verificar](#confirmar-completar-y-verificar).

![La tabla del catálogo, con lo que le falta a cada producto](docs/capturas/05-catalogo-2.png)

**3. Elegís qué descargar**: planilla y validación, portadas, y audios si
activaste ese módulo.

![Las tres cosas que se pueden descargar](docs/capturas/12-descargar.png)

**4. Descargás un ZIP** organizado con una carpeta por producto.

![El paquete listo, con la validación previa agrupada por tipo de problema](docs/capturas/17-listo-1.png)

```
Artista - Migracion 2026-09-14/
├── _Validacion pre-entrega.txt    ← empezá por acá
├── _Hoja de ingesta.csv           ← el archivo para cargar en la distribuidora
├── _Hoja de ingesta.xlsx          ← la misma, para completarla en Excel
├── _Plantilla de la distribuidora nueva.xlsx   ← su planilla, llena (si la elegiste)
├── _Pedido a la distribuidora actual.xlsx   ← lo que falta, para mandárselo
├── _Relevamiento (para reabrir en la app).json
├── _Catalogo completo.xlsx
├── _Reporte de migracion.txt
├── _LEEME.txt
└── 2013 - Random Access Memories [886443919259]/
    ├── portada.jpg
    └── datos.xlsx
```

Es una carpeta por producto porque en una migración cada release se entrega como
una unidad: un UPC, una portada, sus datos. Así cada carpeta ya queda lista para
subir, y el UPC en el nombre evita confundir un álbum con su reedición.

## Confirmar, completar y verificar

Relevar es la mitad del trabajo. La otra mitad es lo que sólo sabés vos o tu
distribuidora, y comprobar después que la migración salió bien. Todo esto se
hace en el paso 2, arriba de la tabla.

**Qué tan comprobado está cada código.** No todos los códigos merecen la misma
confianza, y la app lo dice en cada tema y en cada producto:

| Nivel | Qué quiere decir |
|---|---|
| **confirmado** | Es el código que lleva ese tema en el tracklist del álbum de Deezer verificado como su release, casi siempre el mismo que la búsqueda por texto había encontrado por su cuenta; o lo confirmó el archivo de tu distribuidora. |
| **inferido** | Salió de una sola fuente (la búsqueda por título, artista y duración) y nada más lo respalda. Casi siempre es el correcto; es el que conviene confirmar. |
| **dudoso** | La coincidencia fue parecida y no idéntica. |
| **a mano** / **de tu archivo** | Lo cargaste vos, o salió de la planilla que importaste. |

En los dos catálogos con que se midió, uno de 221 temas y otro de 268, quedaron
confirmados 205 y 235 ISRC, e inferidos 14 y 6. Los catorce del primero son
remixes sueltos, que es justo donde un cruce por título se puede equivocar. La hoja de ingesta lleva el nivel en dos columnas,
`ISRC Evidence` y `UPC Evidence`. Cuando el relevamiento encuentra dos
grabaciones posibles para un tema no elige: las muestra, y elegís vos.

**Importar los códigos de tu distribuidora.** El paquete trae una hoja de
pedido (`_Pedido a la distribuidora actual.xlsx`) con lo que falta y lo que no
quedó confirmado, lista para mandar. Cuando vuelve completa, o si ya tenés un
export de su panel, «Importar códigos de tu distribuidora» lo lee (xlsx o CSV,
sin pedirle un formato: reconoce las columnas por su nombre, en castellano o en
inglés) y lo concilia contra el catálogo. Lo que coincide pasa a confirmado, lo
que faltaba se completa, y **lo que no coincide no se toca**: se muestra el
código del archivo al lado del que había, y decidís vos. Una versión en vivo no
se queda con el código de la de estudio, que es el error clásico de copiar y
pegar.

**Corregir un código a mano.** Desplegando un producto, cada ISRC y el UPC se
pueden cambiar. Se valida el formato antes de aceptarlo (un ISRC mal tipeado se
rechaza ahí y no en la ingesta) y siempre se puede deshacer.

**Corregir lo que la validación marca.** El título de un producto o de un
tema, la fecha de lanzamiento y el sello también se cambian ahí. Es lo que la
validación señalaba («falta el sello», «el título arrastra texto de YouTube»)
y antes sólo se podía arreglar en la planilla, después de armado el paquete,
donde ya nadie volvía a validar. La fecha se escribe como `2019-03-08`,
`8/3/2019` o sólo el año, si el día no se sabe: en ese caso la fecha sigue
como `<<COMPLETAR>>` y no se inventa un 1 de enero. Lo que traía el
relevamiento no se pierde: «deshacer» lo devuelve, y la validación dice qué se
corrigió a mano y qué había.

**Confirmar o cambiar el orden de los temas.** Cuando el orden es estimado, lo
confirmás como está o movés los temas con las flechas. Los lugares son los que
hay: en un disco doble los temas cambian de lugar y el disco sigue doble. La
hoja de ingesta lo dice en `Track Order`: `confirmed (manual)`.

**Completar los datos que ninguna fuente trae.** Género, idioma, explicit,
línea ©, territorios e idioma de la letra se cargan una vez, para los productos
elegidos o para todo el catálogo, y van a la hoja de ingesta en vez de quedar
como `<<COMPLETAR>>`.

**Guardar el relevamiento, y reabrirlo sin gastar cupo.** El catálogo vive en
memoria: lo que cargás a mano se pierde si cerrás la app antes de guardarlo.
«Guardar el relevamiento» deja en tu carpeta Descargas un archivo con el
catálogo entero como está, con todo lo cargado. La app avisa mientras haya
cambios sin guardar, y pregunta antes de cerrarse si los hay. Guardar otra vez reemplaza ese mismo archivo; nunca pisa
uno que no haya escrito ella en esa sesión. Cada paquete trae además el
relevamiento de lo que elegiste (`_Relevamiento (para reabrir en la app).json`).
«Abrir un relevamiento guardado», en el paso 1, devuelve cualquiera de los dos
a la pantalla sin pedirle nada a YouTube ni a Deezer.
**Llenar la planilla de tu distribuidora nueva.** Cada distribuidora pide su
propia planilla de carga: sus columnas, en su orden, con sus nombres. «Llenar
la plantilla de tu distribuidora nueva» recibe esa planilla vacía (xlsx o CSV,
con las filas de instrucciones que traiga arriba), encuentra la fila de
encabezados y propone a qué dato del catálogo corresponde cada columna. Propone
sólo lo que reconoce con seguridad, en castellano o en inglés: un «Título» o un
«Artist» a secas pueden ser el del tema o el del release, y ésos los elegís
vos, con los candidatos a la vista y, al lado, lo que llevaría el primer tema.
Si la app eligió mal la fila de encabezados, se le dice cuál es. El paquete
trae entonces un archivo más, `_Plantilla de la distribuidora nueva`, que es
esa misma planilla con una fila por tema: las mismas columnas, en el mismo
orden, y sin tocar lo que traía arriba. La hoja de ingesta se sigue generando
igual, y las dos dicen lo mismo porque salen del mismo lugar. Lo que la app no
tiene, y toda columna a la que no le asignaste un dato, va marcado
`<<COMPLETAR>>`, nunca vacío. El mapeo viaja en el relevamiento guardado: al
reabrirlo y elegir la plantilla de nuevo, vuelve como lo dejaste.

Tres límites, dichos de entrada. **Los valores no se traducen** al vocabulario
de la plantilla: el tipo de release va como `single`, `ep` o `album`, las
fechas como `AAAA-MM-DD` y la duración como `m:ss`; si la planilla pide
«Album», «Yes» y «No» o las fechas en otro orden, se cambian en el archivo
lleno. Cuando la plantilla declara la lista de valores que admite una columna,
la app la muestra y avisa qué quedó afuera, pero no lo corrige. **Va una fila
por tema, en una sola hoja**: una plantilla que pide los releases en una hoja
y los temas en otra no se llena de una vez. Y de un Excel **se conserva el
formato de las celdas, no las imágenes ni las macros** (un `.xlsm` se rechaza
con ese aviso), y algunas listas desplegables tampoco.

**Reabrir un relevamiento sin gastar cupo.** Cada paquete trae el relevamiento
tal como quedó (`_Relevamiento (para reabrir en la app).json`), con lo que
cargaste. «Abrir un relevamiento guardado», en el paso 1, lo devuelve a la
pantalla sin pedirle nada a YouTube ni a Deezer.

**Verificar la migración.** Con el catálogo ya en la distribuidora nueva,
relevá el canal de nuevo y usá «Comparar con un relevamiento guardado» con el
archivo del paquete viejo. La app dice, release por release, si ya está en la
distribuidora nueva con su mismo UPC y sus mismos ISRC, si todavía está en las
dos (falta la baja en la anterior), si sigue sin migrar, si no aparece, o si
cambió de código, que es lo que una migración tiene que evitar. Los códigos de
hoy salen de Deezer, que puede tardar unos días en mostrar una entrega nueva.
«Guardar el informe» deja esa comparación en Descargas, en una planilla de tres
hojas: cada release con su estado y qué hacer, los códigos que cambiaron (uno
por fila, con el de antes y el de hoy, para mandarle a la distribuidora nueva)
y lo que sigue en las dos (para pedirle la baja a la anterior).

## La validación pre-entrega

Separa lo que suele causar rechazo de lo que sólo conviene revisar. Es una ayuda
y no un certificado: no garantiza que la distribuidora acepte la entrega, y el
informe dice siempre qué no mira.

**Errores** (suelen causar rechazo)
- ISRC con formato inválido
- UPC con dígito verificador incorrecto o largo equivocado
- ISRC repetido adentro de un producto, o el mismo ISRC en dos grabaciones
  que no parecen la misma (otro título u otra duración)
- UPC repetido entre productos
- UPC de todos ceros
- Portada no cuadrada, por debajo de 1400×1400, o en CMYK
- Año de lanzamiento en el futuro o imposible
- Track sin título o sin duración

**Avisos** (pasan la ingesta, conviene mirarlos)
- Falta un ISRC o un UPC: se va a asignar uno nuevo y se pierde el historial de
  la grabación o la continuidad del release
- El título arrastra texto de YouTube (`(Official Video)`, `[Lyric Video]`…)
- El orden de los tracks es estimado y no está confirmado
- Falta el sello (℗)
- La portada entra pero está por debajo de los 3000×3000 recomendados
- La misma grabación está en dos productos con el mismo ISRC, como el single
  que después entró en el álbum. No es un error: es lo correcto, y el aviso
  está para que nadie lo «arregle» pidiendo un código nuevo
- Un ISRC que salió de una coincidencia parecida pero no idéntica
- Los ISRC de un producto que salieron de una sola fuente, y el UPC que
  coincide sólo por el título del release: se exportan igual, y conviene
  confirmarlos
- Un tema con más de una grabación candidata, entre las que no se eligió
- Lo que se corrigió a mano en un producto (título, fecha, sello, orden), con
  lo que traía el relevamiento: no es un problema, es de dónde salió el dato
- Una grabación que está en las tiendas con dos ISRC, uno por cada entrega: se
  usa el del release, y conviene avisarle a la distribuidora
- La portada está en escala de grises, en colores indexados o con transparencia
- El paquete trae audio que es sólo de referencia
- Los campos que ninguna fuente pública trae (género, idioma, explicit, línea C,
  territorios) y que la distribuidora suele pedir

Los códigos se validan por sus reglas reales: formato ISRC de 12 caracteres y
dígito verificador GTIN de UPC-A y EAN-13.

## De dónde salen los datos

| Dato | Fuente | Necesita clave |
|---|---|---|
| Catálogo, distribuidora, sello, año, reproducciones | YouTube Data API | sí |
| ISRC y UPC | [Deezer](https://developers.deezer.com/api) | no |
| Fecha de lanzamiento, cuando YouTube no la publica | [Deezer](https://developers.deezer.com/api) | no |
| Qué grabaciones del artista no aparecieron en YouTube | [Deezer](https://developers.deezer.com/api) | no |
| Portadas | [iTunes Search API](https://performance-partners.apple.com/search-api) | no |

Los términos de uso nombran también a MusicBrainz: el código tiene un respaldo
que lo consulta, pero viene apagado y la app no lo ofrece, así que hoy no se le
manda nada.

**Cómo se lista el catálogo, y cuánta cuota gasta.** Hasta septiembre de 2026 un
canal Topic se listaba por su lista de subidas, a una unidad de cuota cada
cincuenta temas. Desde entonces YouTube dejó de publicar esa lista para los
canales Topic: la API contesta que no existe, aunque los temas siguen ahí. La
app prueba primero la lista y, si no está, lista el canal por el buscador de
YouTube, que es la única puerta de la API oficial que los sigue mostrando. Eso
cambia dos cosas, y la app las dice en la pantalla y en el reporte:

- **Cuesta cien veces más.** Cada página de cincuenta temas gasta 100 unidades
  de las 10.000 diarias. El catálogo con que se midió, de 290 temas, gastó 607.
  Con la clave compartida de la variante completa, ese cupo es de todos los que
  la usan; con tu propia clave es tuyo.
- **No garantiza traer todo.** El buscador es un índice, no un listado. Por eso
  la app compara lo que trajo contra la discografía del artista en Deezer y
  dice qué grabaciones tiene Deezer que no aparecieron, disco por disco y con
  su UPC. En ese mismo catálogo eran 26: temas sueltos de cuatro discos, dos
  discos casi enteros y tres singles. Que falten no dice por qué: puede ser que
  el buscador no las trajo, que estén en el canal de otro artista, como pasa
  con las colaboraciones, o que nunca se hayan entregado a YouTube. La app las
  suma al catálogo con los datos de Deezer: el tema que faltaba en un disco
  entra al disco, en su lugar, y el disco que no apareció queda marcado «sólo
  en Deezer» y sin elegir, porque de él no se conoce la distribuidora.
- **YouTube no muestra cada disco entero.** No repite una grabación que ya
  tiene en otro: de un compilado de cincuenta temas mostraba doce. Un release
  se entrega entero, así que cuando el disco está verificado contra Deezer y
  tiene el orden confirmado, la app lo completa con su tracklist. Lo sumado va
  marcado en la tabla, en la validación y en el reporte.

Relevar de nuevo el mismo link dentro de la hora no vuelve a gastar cuota: lo
que YouTube contestó queda en memoria, sin escribirse en el disco, y sólo se
vuelven a buscar los códigos. Si la cuota se acaba a mitad del listado, lo que
ya se trajo no se pierde: el catálogo se muestra marcado como incompleto. Y si YouTube vuelve a publicar la
lista de subidas, la app la usa sola, sin cambiar nada.

Deezer encuentra la grabación, y la misma grabación está en el single, en el
álbum y en cada compilado. Por eso el UPC se acepta sólo cuando el álbum de
Deezer es el mismo release que el producto: si no, queda en blanco y la
validación dice en qué otro release lo encontró, en vez de entregar el código
de otro producto.

El ISRC tiene el mismo cuidado. Una grabación puede estar entregada dos veces
con dos códigos: el disco original de un sello y su reentrega por otro. La
búsqueda devuelve cualquiera de las dos, así que cuando el tema quedó ubicado
en el tracklist de su release, el código que vale es el de ese lugar. El otro
no se pierde: la validación avisa que esa grabación tiene dos ISRC en las
tiendas.

YouTube muestra el título de un disco sin su versión: la edición aniversario
se llama igual que el original. Cuando los temas de un disco no entran todos
en el álbum de Deezer que se llama igual, la app busca en la discografía la
edición que los tiene a todos y usa ésa, y lo avisa en la validación. Y si
YouTube no publica la fecha de un disco verificado, lleva la de su álbum de
Deezer.

Las portadas se piden en 3000×3000, pero **se reporta la resolución que Apple
efectivamente devolvió**, no la que pedimos: Apple sirve el máximo que tiene para
ese release y responde igual aunque sea más chico. Si dijéramos 3000×3000 sobre
una portada de 600×600, la planilla afirmaría que cumple el mínimo de ingesta
cuando en realidad la van a rechazar.

## Preguntas frecuentes

**¿Funciona con mi distribuidora?** No se conecta con ninguna: arma los archivos
y la carga la hacés vos. Si tu distribuidora nueva te da su planilla de carga,
la app la llena: la elegís, revisás a qué dato corresponde cada columna y el
paquete la trae con una fila por tema y lo que falta marcado. No hay una lista
de distribuidoras ni formatos precargados: llena la planilla que le des, y lo
que esa planilla pida con palabras propias («Album» en vez de `album`) lo
ajustás vos en el archivo. Si no tenés una, está la hoja de ingesta, con las
columnas de uso común y también en Excel para adaptarla.

**¿Necesito saber programar?** No. En Windows se instala con doble clic. En Mac
hay que pegar tres líneas en la Terminal la primera vez, y la
[guía](docs/INSTALAR-MAC.md) dice cuáles.

**¿Es legal?** La app lee datos públicos: el canal de YouTube, el catálogo de
Deezer y las portadas de Apple. Está pensada para migrar un catálogo propio o
que administrás con autorización del titular; los [términos](TERMINOS.md) lo
dicen con detalle. El audio es aparte: el módulo viene apagado y usa tu propia
cuenta de Tidal.

**¿Cuánto cuesta?** Nada. No hay versión paga ni cuenta que crear.

**¿Adónde van mis datos?** A ningún servidor del autor: no hay. La app consulta
YouTube con tu clave, y Deezer y Apple con datos públicos. Está en
[Privacidad](#privacidad).

**¿Cuántos catálogos puedo relevar por día?** Depende del tamaño: hoy cada
cincuenta temas gastan 100 de las 10.000 unidades diarias de la clave, así que
un catálogo de 300 temas usa unas 600. La pantalla del catálogo dice cuánto
gastó cada relevamiento. Está explicado en
[De dónde salen los datos](#de-dónde-salen-los-datos).

**La app dice que Deezer tiene grabaciones que no aparecieron. ¿Qué hago?**
Ya están en la tabla, con sus códigos. Los lanzamientos marcados «sólo en
Deezer» no vienen elegidos: revisá uno por uno si son tuyos antes de elegirlos.
Los que dicen «a nombre de» otro artista son colaboraciones, y lo más probable
es que no sean parte de tu catálogo.

**La app dice que no encontró a mi artista en Deezer, y está. ¿Qué hago?**
Pegá el link de su perfil de Deezer en el campo que trae ese mismo aviso y tocá
«Buscar códigos con este perfil». La app saca los códigos de su discografía, sin
volver a gastar cupo de YouTube. Si encontró un perfil pero es el de otro
artista que se llama igual, el aviso tiene «Usar otro perfil».

**Me faltan ISRC o UPC. ¿Qué hago?** Pedíselos a tu distribuidora actual antes
de aceptar códigos nuevos: un código nuevo es un release nuevo, que arranca sin
las reproducciones ni las playlists del anterior. El paquete trae la hoja de
pedido ya armada, y cuando te la devuelven se importa en la app, que carga los
códigos y te muestra los que no coinciden. La pantalla del catálogo dice si
faltan porque el artista no está en Deezer o porque Deezer no respondió.

## Si algo no anda

Si la app no abre, o falta algo que esperabas ver (la opción de audio, por
ejemplo), el diagnóstico dice qué puede hacer la app en tu máquina y qué le
falta. Se saca una vez desde una terminal, y queda guardado en
`.migrador-catalogos/diagnostico.txt`, adentro de tu carpeta de usuario:

- **Windows, con el instalador.** Abrí la Terminal y pegá
  `& "$env:LOCALAPPDATA\Programs\Migrador de Catalogos\Migrador de Catalogos.exe" --diagnostico`
- **Windows, con el `.exe` suelto.** En la carpeta donde lo bajaste, clic
  derecho → «Abrir en Terminal», y `.\Migrador-de-Catalogos-windows-completa.exe --diagnostico`
- **macOS.** En la Terminal, `~/Downloads/Migrador-de-Catalogos-macos-apple-silicon-completa --diagnostico`
  (o `-intel-completa`, según tu Mac). Con el `.app`, `"/Applications/Migrador de Catalogos.app/Contents/MacOS/Migrador de Catalogos" --diagnostico`.
- **Linux.** `migrador-catalogos --diagnostico` si lo instalaste con el `.deb`,
  o `./Migrador-de-Catalogos-linux-completa --diagnostico` con el suelto.

Si abrís un issue, pegá ese archivo: dice la versión, el sistema y qué detectó,
y no incluye tu clave.

## Qué NO hace

- **No genera DDEX ERN.** Emitir ERN válido requiere ser una parte registrada de
  DDEX con identificador propio, así que un XML "casi DDEX" se rechazaría igual
  dando falsa sensación de que está listo. En su lugar generamos un CSV con las
  columnas de uso común en las hojas de carga de las distribuidoras, más la
  misma hoja en Excel y, si la nueva te dio su planilla, esa planilla llena.
- **No traduce los valores a las palabras de cada distribuidora.** La planilla
  de la distribuidora nueva se llena con lo que la app tiene, tal como lo
  tiene: `single`, `ep` o `album`, las fechas como `AAAA-MM-DD`, la duración
  como `m:ss`. Si esa planilla admite otros valores, la app lo avisa cuando
  puede leerlos y no los cambia: adivinar la palabra que espera cada
  distribuidora sería inventar metadata. Tampoco reparte los datos en dos
  hojas: va una fila por tema, en la hoja de los encabezados.
- **No inventa metadata.** Lo que no puede salir de fuentes públicas (género,
  explicit, línea ©, territorios) queda marcado `<<COMPLETAR>>` en la hoja de
  ingesta, no vacío ni rellenado a ojo. Los compositores, letristas, productores y
  editoriales salen de los créditos que YouTube publica en cada tema cuando la
  distribuidora original los mandó, y si no, también quedan a completar.
- **No adivina el número de track.** YouTube no lo expone. Cuando Deezer tiene el
  álbum y se verificó que es el mismo release, el número de track y de disco son
  los de su tracklist. Si no, el orden se estima por fecha de subida, se marca como
  no confirmado, y la hoja de ingesta lo dice en la columna `Track Order`.
- **No sabe el formato del release.** Single / EP / álbum se deduce de la cantidad
  de tracks (1-3 / 4-6 / 7+), que es la convención de las distribuidoras pero
  sigue siendo una heurística.
- **No recibe los releases armados, los reconstruye.** Agrupa los temas por
  álbum, distribuidora y fecha de lanzamiento, que YouTube publica en cada tema.
  Si no la publica, usa el año ℗ y junta años seguidos, porque un disco de 1996
  con un tema de ℗ 1997 es el mismo disco. Conviene revisar los compilados, y
  si el mismo release está en dos distribuidoras la app lo avisa.

## Privacidad

- **No hay cuentas, registro ni servidor nuestro.** La app corre entera en tu
  máquina: levanta un servidor local en `127.0.0.1` que no queda expuesto en la
  red, y que además exige un token de sesión propio en cada pedido, así ninguna
  página abierta en tu navegador puede hablarle.
- **Tu clave de la API queda en tu computadora**, nunca se manda a ningún lado
  que no sea Google.
- **La app no guarda el catálogo por su cuenta.** Vive en memoria mientras
  está abierta. Lo único que queda es lo que vos bajás o guardás: el paquete,
  que trae el relevamiento en un archivo, y el relevamiento suelto cuando
  tocás «Guardar el relevamiento», que va a tu carpeta Descargas. Son tuyos y
  quedan donde los dejes, para reabrirlos o compararlos más adelante.
- **Los archivos que importás no salen de tu máquina.** La planilla de tu
  distribuidora y el relevamiento guardado los lee el servidor local, y nada
  más.
- Deezer e iTunes se consultan con datos públicos del catálogo (nombre de
  artista, título, duración).
- **No busca actualizaciones por su cuenta.** Sólo cuando tocás «Buscar
  actualizaciones», en el pie de la ventana, le pregunta a GitHub cuál es la
  última versión publicada. Ese pedido no lleva nada tuyo ni de tu catálogo.
- No hay telemetría de ningún tipo.

## Términos de uso

Esta herramienta es para **administración de catálogos**: relevar, documentar y
migrar material propio o administrado con autorización del titular. **No avala ni
habilita la piratería.** El módulo de audio viene desactivado, es opcional y
requiere tu propia cuenta paga.

El detalle está en [TERMINOS.md](TERMINOS.md). La app los muestra la primera vez
que se abre y los deja siempre accesibles desde el pie de la ventana.

---

---

**De acá para abajo, para quien quiere correrla desde el código, compilarla o
cambiarla.**

## Correrla desde el código

```bash
pip install -r requirements-app.txt
python app/launcher.py
```

No hace falta instalar nada del proyecto para eso. Si preferís tenerlo instalado,
también se puede, y ahí los extras dicen qué trae cada cosa:

```bash
pip install -e ".[app]"           # la app
pip install -e ".[app,audio]"     # y el módulo de audio
pip install -e ".[app,dev]"       # y las herramientas de desarrollo
```

En Windows podés usar `scripts/abrir_app.bat`; en macOS y Linux,
`./scripts/abrir_app.sh`. Los dos instalan las dependencias la primera vez.

La app abre en **su propia ventana**, no en el navegador: usa `pywebview` sobre
el motor web del sistema (WebView2 en Windows, WebKit en macOS). Si por algo no
puede, cae al motor del sistema en modo aplicación —ventana propia, sin barra de
direcciones ni pestañas—, y si tampoco, al navegador. En esos dos casos cerrar
la ventana no avisa nada, así que la página late cada 15 segundos y la app
termina sola unos tres minutos después del último latido, salvo que haya un
trabajo corriendo. En la ventana nativa, cerrar con un trabajo en curso pide
confirmación. `--diagnostico` escribe un
reporte de qué puede hacer la app en esa máquina, útil porque el ejecutable se
compila sin consola.

### Compilar

```bash
pip install -r requirements-build.txt   # PyInstaller, con versión fija
python build/build.py --con-audio                 # variante completa
python build/build.py                             # variante esencial
python build/build.py --con-audio --instalador    # y el instalador de Windows
```

Corre los tests, empaqueta con [build/migrador.spec](build/migrador.spec) y deja
el binario y su SHA256 en `dist/`. El instalador necesita
[Inno Setup 6](https://jrsoftware.org/isinfo.php)
(`winget install --id JRSoftware.InnoSetup -e`).

Para incluir una clave de YouTube en el binario, `--con-clave`. La clave sale de
la variable `MIGRADOR_CLAVE_YT` o de tu config local, **nunca de un archivo del
repositorio**. En el CI viene de un secreto de GitHub.

Las notas del release salen del CHANGELOG, no se escriben a mano:
`python build/notas_release.py` las arma en los dos idiomas y **aborta si el
CHANGELOG no tiene una entrada para la versión que se está publicando**. El
workflow las usa al empujar un tag.

El icono se genera desde código con `python build/icono.py`, a partir del logo
de `docs/marca`. Usa la **variante compacta** del símbolo y no el semitono
completo: con 74 puntos el logo es muy bueno de 32 px para arriba y una mancha
gris por debajo, y un icono de aplicación se ve casi siempre a 16, 24 y 32.

### Módulo de audio (opcional, apagado por defecto)

La app puede además bajar los audios, pero **no viene activado** en la variante
esencial y sus dependencias **no están adentro de ese ejecutable** a propósito.
Desde el código:

```bash
pip install -r requirements-audio.txt   # tiddl + yt-dlp
# y ffmpeg en el PATH: https://ffmpeg.org/download.html
MIGRADOR_AUDIO=1 python app/launcher.py
```

Funciona en dos niveles, y cada archivo queda etiquetado por lo que realmente es:

| Nivel | Fuente | Formato | ¿Apto para entrega? |
|---|---|---|---|
| A | Tidal, con **tu propia** cuenta paga | FLAC lossless | sí |
| B | YouTube | Opus / M4A | **no**, sólo referencia |

Dos cosas que importan:

- **El audio de YouTube es lossy y no se puede arreglar.** YouTube recodifica
  todo lo que se sube. Pasarlo a WAV multiplica el peso sin recuperar nada, así
  que la app guarda el stream original en vez de fingir calidad.
- **Se verifica el codec real de cada archivo**, no la calidad pedida. Tidal
  puede servir AAC para grabaciones sin máster lossless incluso cuando se pide
  LOSSLESS. Todo lo que no sea FLAC queda marcado en la planilla, en el nombre
  del archivo (`[REFERENCIA-LOSSY]`) y en el reporte.

Para una entrega formal lo correcto sigue siendo el **máster original** del
artista o del sello. Esto es un respaldo para cuando ese archivo no aparece.

Si conectás Tidal, el login es por device-code: la app te manda al sitio de Tidal
y **tu contraseña nunca pasa por acá**. El token vive sólo en la sesión y se borra
al cerrarla; del perfil se guarda únicamente el ID de usuario y el país.

---

## Cómo está hecha

Sin frameworks ni build step, para que empaquetar sea copiar archivos:

- **Backend**: `http.server` de la biblioteca estándar. Es una app local de un
  usuario, así que no hacen falta ASGI ni workers, y a cambio el ejecutable no
  depende de los imports dinámicos de uvicorn, que son la causa habitual de que
  un binario ande en desarrollo y falle empaquetado.

![El avance de un trabajo largo, con el paso actual escrito](docs/capturas/16-progreso.png)

- **Frontend**: JavaScript vanilla y CSS sobre los tokens de `app/web/tokens/`,
  que siguen a [DESIGN.md](docs/DESIGN.md). Nada de CDN, ni siquiera para las
  tipografías: los tres `.woff2` viajan adentro (56 KB en total), así la app se
  ve igual sin internet.
- **Trabajos largos** (relevar, empaquetar) corren en hilos con progreso y
  cancelación; el frontend consulta el estado cada 400 ms.

El motor es el paquete `migrador`, que vive en `src/` y no sabe nada de HTTP
ni de ventanas. `app/` es la app de escritorio y lo consume. La flecha va en
un solo sentido, y por eso el núcleo se puede probar sin levantar un servidor.

| Archivo | Qué hace |
|---|---|
| `app/launcher.py` | Punto de entrada: puerto libre, servidor, ventana o navegador |
| `app/server.py` | API JSON, servidor de estáticos y las defensas de la API local |
| `app/jobs.py` | Trabajos en segundo plano con progreso y cancelación |
| `app/web/` | La interfaz (html, css, js) |
| `app/web/tokens/` | Paleta, tipografía, espaciado y forma |
| `app/web/fonts/` | Funnel Sans, Funnel Display, Martian Mono y Doto, hospedadas localmente |
| `src/migrador/i18n.py`, `app/web/i18n.js` | Los dos catálogos de traducción, uno por proceso |
| `docs/marca/` | El logotipo y sus reglas de uso |
| `src/migrador/version.py` | La versión, escrita en un solo lugar |
| `src/migrador/contratos.py` | La forma de los datos que viajan entre los módulos |
| `src/migrador/texto.py` | Normalización de texto y nombres de archivo |
| `src/migrador/certificados.py` | Certificados de certifi cuando el sistema no tiene (el .app de macOS) |
| `src/migrador/migrar_core.py` | Orquesta los 4 pasos |
| `src/migrador/relevar_core.py` | Relevamiento de YouTube + ISRC/UPC por Deezer |
| `src/migrador/completitud.py` | Qué tiene la discografía de Deezer que no apareció en YouTube |
| `src/migrador/evidencia.py` | Qué tan comprobado está cada código: confirmado, inferido o dudoso |
| `src/migrador/ediciones.py` | Lo que carga el usuario: un código, un título, una fecha, un sello o el orden corregidos, y los campos que nadie más trae |
| `src/migrador/importar.py` | La planilla de la distribuidora actual, leída y conciliada contra el catálogo |
| `src/migrador/instantanea.py` | El relevamiento guardado: volcarlo, reabrirlo y compararlo con uno nuevo |
| `src/migrador/plantilla.py` | La planilla de carga de la distribuidora nueva: leerla, proponer qué dato va en cada columna y llenarla |
| `src/migrador/productos.py` | Agrupa tracks en productos y filtra la selección |
| `src/migrador/validar.py` | Validación pre-entrega |
| `src/migrador/portadas.py` | Portadas vía iTunes Search API |
| `src/migrador/paquete.py` | Planillas, hoja de ingesta, reportes y ZIP |
| `src/migrador/audio.py` | Módulo de audio opcional |
| `build/` | Empaquetado, instalador, icono y capturas |
| `tests/` | La suite de pytest, sin red y sin claves |
| `docs/` | Las decisiones de producto y de diseño |

### Sobre la seguridad del servidor local

Escuchar sólo en `127.0.0.1` no alcanza: cualquier página abierta en el navegador
de esa misma máquina puede mandarle pedidos a localhost. Por eso hay tres
defensas más, las tres baratas y las tres con test propio:

1. **Token de sesión.** Se genera uno nuevo en cada arranque, se inyecta en
   `index.html` y toda ruta `/api/` lo exige. Una página externa no lo puede
   leer, porque el origen es distinto. La descarga del ZIP es un enlace, que
   no puede mandar esa cabecera, así que pasa por un ticket de un solo uso que
   vence en un minuto y que sólo se obtiene con el token.
2. **Control de `Host`.** Se acepta sólo `127.0.0.1`, `localhost` o `[::1]`, lo que corta
   el rebinding de DNS, que es la vuelta clásica para saltear lo anterior.
3. **CSP.** La página no puede pedir ni ejecutar nada de afuera. Las dos
   primeras cortan a quien quiera entrar; ésta corta lo contrario, porque el
   contenido que la app muestra viene de YouTube, de Deezer y de Apple, y un
   título con HTML adentro no tiene que poder traer un script ni llamar a ningún
   lado. Los scripts inline quedan prohibidos, y por eso hasta el que elige el
   tema vive en su propio archivo.

Es además consistente con una app que funciona sin internet: las tipografías y
todo lo demás salen de este mismo servidor, y el test verifica las dos cosas, que
la cabecera esté entera y que la página no la incumpla.

Contra quién existe cada defensa, qué test la cubre y qué queda afuera a
propósito está en el [modelo de amenazas](docs/AMENAZAS.md).

## Tests

Corren sin red, sin claves y sin las dependencias de audio:

```bash
pip install -r requirements-dev.txt
pytest -q
```

Y con la cobertura, que tiene un umbral en `pyproject.toml` y hace fallar el
build si baja:

```bash
pytest -q --cov
```

| Archivo | Qué cubre |
|---|---|
| `tests/conftest.py` | Las fixtures compartidas, el catálogo de ejemplo y el idioma fijado |
| `tests/test_i18n.py` | Los dos catálogos de traducción, completos y de acuerdo |
| `tests/test_parse_description.py` | Parseo de las descripciones de YouTube |
| `tests/test_productos.py` | Agrupación en productos y filtros |
| `tests/test_texto.py` | Normalización de texto, y que no se vuelva a duplicar |
| `tests/test_contrato_apis.py` | Contrato con Deezer e iTunes, contra respuestas reales grabadas |
| `tests/test_contrato_youtube.py` | Contrato con la YouTube Data API y `relevar()` de punta a punta, contra respuestas reales grabadas |
| `tests/test_dependencias.py` | Que los extras y los requirements pidan lo mismo |
| `tests/test_notas_release.py` | Las notas del release que salen del CHANGELOG |
| `tests/test_paquete_deb.py` | La estructura del `.deb` de Linux, sin `dpkg` |
| `tests/test_validar.py` | Validación de códigos, portadas y duplicados |
| `tests/test_portadas.py` | Resolución real de las portadas |
| `tests/test_paquete.py` | Estructura del ZIP y etiquetado de calidad |
| `tests/test_app.py` | Backend, trabajos, HTTP, y las tres defensas |
| `tests/test_capturas.py` | Que el material de ejemplo de las capturas diga lo mismo que la app |
| `tests/test_entrada_hostil.py` | Que nada de lo que entra de afuera se ejecute: yt-dlp, fórmulas, portadas |
| `tests/test_lanzamiento.py` | El material de lanzamiento listo y con las reglas de la app: sin scripts ni recursos de afuera, descargas que existen, imagen de 1280×640 |
| `tests/test_tidal_indice.py` | El cruce con Tidal con una sesión de mentira: todas las apariciones de un ISRC y el número del release que es el producto |
| `tests/test_cierre.py` | Cerrar la app de verdad: el vigía de latidos con un reloj de mentira (suspensión incluida) y la confirmación de la ventana nativa |
| `tests/test_readme.py` | El README como entrada: que cada enlace de descarga exista en el release, lo de uso antes de lo técnico, sin cifras sin medir |
| `tests/test_guia_migracion.py` | Lo que el LEEME le dice a quien migra: conservar los códigos, la baja al final y que la copia de Tidal no es el máster |
| `tests/test_contraste.py` | El contraste de los tokens, leído de `colors.css` en los dos temas: texto a 4,5, controles y botón principal a 3 |
| `tests/test_interfaz_js.py` | Los tests de la interfaz (`tests/js/`, con `node --test`): que lo de afuera llegue escapado, cifras, plurales |
| `tests/test_rutas.py` | Las rutas del servidor: relevar como trabajo, guardar la clave, Tidal apagado |
| `tests/test_textos_fijos.py` | Que ningún texto para el usuario se escriba fuera de los catálogos de traducción |
| `tests/test_concurrencia.py` | Un trabajo por vez de verdad, catálogo identificado y temporales que no quedan |
| `tests/test_progreso.py` | Avance real, cancelación que responde y reintentos sólo donde sirven |
| `tests/test_listado.py` | Cómo se lista un canal: por el buscador cuando YouTube no publica la lista de subidas, con su tope, su cuota y los lanzamientos sin distribuidora |
| `tests/test_propiedades.py` | Lo que tiene que ser cierto para cualquier entrada: nombres adentro del ZIP, códigos, la planilla importada, la plantilla llena y el relevamiento guardado |
| `tests/test_evidencia.py` | Qué código está confirmado y cuál sólo inferido, y el ritmo y la memoria de los pedidos a Deezer |
| `tests/test_ediciones.py` | Lo que se carga a mano: validado, marcado, que se pueda deshacer, y que llegue a la hoja |
| `tests/test_correcciones.py` | El título, la fecha, el sello y el orden corregidos a mano: que se puedan deshacer, también después de guardar y reabrir, y que el paquete lo diga |
| `tests/test_importar.py` | La planilla de la distribuidora: qué confirma, qué completa, y que un conflicto no se aplique solo |
| `tests/test_instantanea.py` | El relevamiento guardado: que vuelva igual, que un archivo ajeno no haga daño, y la comparación |
| `tests/test_informe_verificacion.py` | El informe de la verificación: que cada hoja le sirva a quien la recibe, y que nada llegue como fórmula |
| `tests/test_rutas_edicion.py` | Las rutas por las que se cambia y se guarda el catálogo, con las mismas defensas que el resto |
| `tests/test_rutas_edicion.py` | Las rutas por las que se cambia el catálogo, con las mismas defensas que el resto |
| `tests/test_plantilla.py` | La planilla de la distribuidora nueva: mismas columnas y mismo orden, lo mismo que la hoja de ingesta, lo dudoso sin mapear y lo que falta marcado |
| `tests/test_rutas_plantilla.py` | Las rutas de la plantilla: subirla no elige nada, el mapeo se valida, el nombre del archivo nunca es una ruta, y las mismas defensas |
| `tests/test_completitud.py` | Qué falta respecto de la discografía de Deezer: de quién es, qué cuenta como la misma grabación y hasta dónde llega el aviso |
| `tests/test_ci.py` | Las reglas de supply chain del CI: acciones por SHA, permisos, timeouts, auditoría |
| `tests/test_secretos.py` | Que la clave no salga de donde tiene que estar: cabecera, permisos, historia |
| `tests/test_validacion_honesta.py` | Que la validación diga lo que mira y lo que no: ruido, códigos, color, avisos que faltaban |
| `tests/test_hoja_xlsx.py` | La hoja de ingesta en Excel: las mismas filas que el CSV, todo como texto |
| `tests/test_linea_p.py` | La línea ℗ entera en la P Line, y el titular sin la licencia como sello |
| `tests/test_creditos.py` | Artistas por tema y créditos (compositor, letrista, productor, editorial) desde YouTube |
| `tests/test_orden.py` | El número de disco y de track: el real de Deezer, o marcado como estimado |
| `tests/test_agrupacion.py` | Qué tracks forman un release: fecha de lanzamiento, distribuidora y el caso sin fecha |
| `tests/test_hoja_y_zip.py` | Que la hoja de ingesta y las planillas nombren los archivos que el ZIP trae |
| `tests/test_upc.py` | Que el UPC de cada producto sea el suyo, y no el de otro release con los mismos temas |
| `tests/test_fechas.py` | La fecha de lanzamiento real, separada de la de subida a YouTube |
| `tests/test_urls_youtube.py` | Qué se puede pegar en el campo del link, sin confundir un canal con otro |
| `tests/test_versiones.py` | Que un vivo, un remix o un remaster no se queden con el código ni la portada de otra versión |
| `tests/test_nombres_zip.py` | Nombres adentro del ZIP: únicos, cortos y sin salirse de la raíz |
| `tests/test_migrar_core.py` | Contrato del orquestador |
| `tests/test_errores_youtube.py` | Traducción de los errores de la YouTube Data API |
| `tests/test_certificados.py` | Que HTTPS tenga certificados contra qué verificar, también en el .app de macOS |
| `tests/test_audio_tidal.py` | Contrato con tiddl, se saltea si no está instalado |

CI los corre en cada push, a propósito **sin** instalar `tiddl`/`yt-dlp`/`ffmpeg`,
para verificar que el núcleo no dependa de ellos. `build/build.py` corre la misma
suite antes de empaquetar y aborta si algo falla.

Los tests de contrato contra Deezer, iTunes y YouTube no inventan las respuestas:
leen las que esas APIs dieron de verdad, guardadas en `tests/fixtures/` con la URL y la
fecha de cuándo se grabaron. Se vuelven a tomar con
`python build/grabar_fixtures.py` (y `--youtube` para YouTube, que pide una
clave en el entorno y no la escribe en ningún lado), que es **lo único del
repositorio que toca la red**. Si después de regrabarlas un test se cae, la pregunta es qué cambió
en la API, no cómo actualizar el archivo.

### Antes de commitear

```bash
pre-commit install     # una sola vez
```

A partir de ahí, cada commit pasa por el linter, el formateador y un control de
que no se esté commiteando una clave de API. Es el mismo código que corre el CI,
para que no haya dos controles parecidos que terminen discrepando.

A mano, sobre todo el repositorio:

```bash
ruff check .           # errores y estilo
ruff format .          # formato
pyright                # tipos
```

La configuración de los tres está en [pyproject.toml](pyproject.toml).

- **ruff check** usa cinco familias de reglas (`E`, `F`, `W`, `B`, `BLE`) y no
  más: las familias de opinión encuentran poco y generan mucho ruido, y un linter
  que avisa de cosas que nadie va a arreglar termina ignorado. `BLE` es la que
  obliga a justificar cada `except Exception`, y hay treinta y cuatro en el
  código: todos rodean una librería de terceros, la red o el sistema operativo, y
  cada uno lleva escrito al lado por qué está.
- **ruff format** es estilo Black. Tiene un costo que conviene decir, colapsa los
  comentarios alineados a la derecha, y acá se usan bastante. A cambio, el
  formato deja de depender de la costumbre de cada uno.
- **pyright** va en estricto progresivo. Corre en modo `basic` con 34 reglas
  de `strict` prendidas, las que el código ya cumple, y pasa en cero errores. El
  objetivo es `strict` entero, y el camino es prender cada regla cuando el
  código ya la cumple; prenderlo de golpe deja más de mil errores que nadie lee.
  `pyproject.toml` dice cuáles faltan y por qué.
  Corre en su propio job del CI, con las dependencias opcionales instaladas, para
  no reportar como faltante un `tiddl` que en la máquina de un usuario existe.

## Contribuir

[CONTRIBUTING.md](CONTRIBUTING.md) dice cómo arrancar, qué correr antes de
mandar un pull request, y las seis reglas que no se negocian: las tres
defensas del servidor, nada de frameworks, no inventar metadata, la clave
fuera del repositorio, todo el texto en los dos idiomas, y un README que no
promete lo que no está hecho.

Los problemas de seguridad van en privado, por el formulario que indica
[SECURITY.md](SECURITY.md), nunca como issue público.

## Créditos

- La técnica para pedir portadas en alta resolución al CDN de Apple viene de
  [`fchavonet/full_stack-itunes_artwork_finder`](https://github.com/fchavonet/full_stack-itunes_artwork_finder).
- El módulo opcional de audio lossless usa
  [`oskvr37/tiddl`](https://github.com/oskvr37/tiddl) (Apache 2.0) como librería.
- Tipografías [Funnel Sans y Funnel Display](https://github.com/Dicotype/Funnel),
  [Martian Mono](https://github.com/evilmartians/mono) y
  [Doto](https://github.com/oliverlalan/Doto), las tres bajo SIL Open Font
  License 1.1.
- El movimiento de la interfaz usa [Motion](https://motion.dev) (MIT), copiado
  como un solo archivo en `app/web/vendor/` porque la app no pide nada afuera.
  Algunos componentes están portados a mano, sin su código de React, de
  [Kokonut UI](https://kokonutui.com) (MIT: la tarjeta de vidrio, el botón que
  se deja atraer, el borde que gira y el indicador que se desliza) y de
  [Bklit](https://bklit.com) (MIT: el anillo de progreso).
- Los iconos de la interfaz son trazados a mano a partir de
  [Lucide](https://lucide.dev) (licencia ISC). La app declara una CSP que no
  permite pedir nada afuera, así que una librería por CDN estaba descartada y
  traer una entera por trece glifos no se justificaba.
- La variante completa incluye [FFmpeg](https://ffmpeg.org) (GPLv3), sin
  modificar y como programa separado.

## Licencia

MIT — ver [LICENSE](LICENSE). El uso previsto y sus límites están en
[TERMINOS.md](TERMINOS.md).

Esta herramienta es para que dueños de catálogo releven y migren **su propio**
material. Cada usuario es responsable de tener los derechos sobre el contenido
que procesa y de cumplir los términos de los servicios que consulta.
