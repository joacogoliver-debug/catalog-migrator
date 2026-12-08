# Catalog Migrator

[Español](README.md) · **English**

**Switch distributors without losing your catalog's codes.** Paste the link to
the artist's YouTube channel and the app builds the package for the new
distributor: the **ISRCs** and **UPCs** that can be recovered from Deezer, the
**artwork** from Apple Music at the highest resolution there is, an **ingestion
sheet** to load, and a **pre-delivery validation** that flags what distributors
usually reject, before you send it.

Made by [Joaquín García Oliver](https://www.linkedin.com/in/joaquingarciaoliver/).
Open source and free of charge.

![tests](https://github.com/joacogoliver-debug/catalog-migrator/actions/workflows/tests.yml/badge.svg)

![The surveyed catalog, with the products missing something already flagged](docs/capturas/en/05-catalogo-1.png)

<sub>The screenshots use a sample catalog. The artist, the titles and the codes
are made up, so as not to publish anyone's catalog. They are generated with
`python build/capturas.py` against the real app while it runs, and a test checks
the findings they show against the ones the validation really emits. This English set comes from the same
command with `MIGRADOR_IDIOMA=en` and `--salida docs/capturas/en`.</sub>

---

## Who it is for

For whoever manages a catalog and is taking it to another distributor: a small
label, a manager, a distributor or the artist themselves. It works if the
catalog is yours or you manage it with the rights holder's authorization.

**It is not for you if** you need a DDEX XML (the app does not produce one, and
says why further down), if the catalog is not on YouTube with its Topic
channel, or if you are after downloading other people's music: the audio
module is optional, comes switched off and asks for your own paid account.

## Download

| Your system | Get |
|---|---|
| **Windows** | [The installer](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-windows-completa-instalador.exe): double click, Next, and it lands in the Start menu |
| **Mac with an Apple chip** (M1, M2, M3, M4…) | [The executable](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-macos-apple-silicon-completa), and the [five-minute guide](docs/INSTALAR-MAC.en.md) to open it |
| **Mac with Intel** | [The executable](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest/download/Migrador-de-Catalogos-macos-intel-completa), with the [same guide](docs/INSTALAR-MAC.en.md) |
| **Linux** | The `.deb` for Debian and Ubuntu, or the standalone executable, on [Releases](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest) |

These are the `completa` variants, which carry everything and open ready to go.
The rest (the `esencial` one, the no-install `.exe`, the Mac `.app`) and every
file's SHA256 are on [Releases](https://github.com/joacogoliver-debug/catalog-migrator/releases/latest);
what follows explains which is which.

### Windows

| | Who it's for |
|---|---|
| `...-windows-completa-instalador.exe` | **The recommended one.** Double click, Next, and it lands in the Start menu with its uninstaller. It does not ask for administrator rights. |
| `...-windows-completa.exe` | The same app as a single file, nothing installed. For a USB stick, or to try it out. |

### macOS

There are **two files and they are not interchangeable**, because an executable
serves the architecture it was compiled for and no other:

| If your Mac has | Download |
|---|---|
| An **Apple** chip (M1, M2, M3, M4…) | `...-macos-apple-silicon-completa` |
| An **Intel** processor | `...-macos-intel-completa` |

To find out which one you have:  menu → "About This Mac". If you download the
wrong one, the Terminal answers `bad CPU type in executable`, which explains
nothing.

There is a [step-by-step macOS guide](docs/INSTALAR-MAC.en.md) written for
someone who does not use the Terminal every day.

Two files are published for each architecture:

| File | What it is |
|---|---|
| no extension | **The tested one.** The standalone executable, opened from Terminal with the [guide](docs/INSTALAR-MAC.en.md). CI starts it on a GitHub Mac on every build and asks it for the page. |
| `...-app.zip` | A real `.app`: drag it to Applications and it lands in Launchpad, with its icon. It is more comfortable, but it is new and **has not been opened on a real Mac yet**; if it does not start, the standalone executable is the verified path. |

With the `.app`, the first time you have to open it with **right click → Open**,
and confirm. After that it opens with a double click like any other program. The
right click is needed because the binary is **unsigned and not notarized**, and
without it Gatekeeper blocks it with no way out. Notarizing requires an Apple
developer account, which costs money, and this tool is free.

If you prefer the bare executable, you run it from the Terminal, once per
download:

```bash
cd ~/Downloads
chmod +x Migrador-de-Catalogos-macos-apple-silicon-completa
xattr -c Migrador-de-Catalogos-macos-apple-silicon-completa
./Migrador-de-Catalogos-macos-apple-silicon-completa
```

The `xattr` line removes the quarantine flag macOS puts on everything downloaded
from the internet. It uses `-c` rather than `-d com.apple.quarantine` on purpose:
`-d` fails with `No such xattr` when the flag is not there, and that error
worries people for no reason.

### Linux

Two files are published:

| File | What it is |
|---|---|
| `migrador-catalogos_...deb` | For Debian and Ubuntu: it lands in the applications menu, with an icon, and uninstalls like any package. Tests check its structure, but it **has not been installed on a real Ubuntu yet**; if it fails, the standalone executable is the one CI starts on every build. |
| `Migrador-de-Catalogos-linux-...` | The bare executable, for any other distribution. |

```bash
sudo apt install ./migrador-catalogos_*-completa_amd64.deb
```

And to uninstall it, `sudo apt remove migrador-catalogos`.

The bare executable works the same on any distribution:

```bash
chmod +x Migrador-de-Catalogos-linux-completa
./Migrador-de-Catalogos-linux-completa
```

In both cases the native window needs GTK and WebKit installed. If they are not
there, the app opens in your default browser and works just the same.

If none of this appeals to you, on macOS and Linux you can also run it from
source (see below): two commands.

### The two variants

| Variant | What it carries |
|---|---|
| **completa** (full) | Everything, plus the audio module with ffmpeg inside, plus a YouTube key already configured. You open it and it works. |
| **esencial** (essential) | Survey, spreadsheet, validation, ingestion sheet and artwork. Lighter, no ffmpeg and **no bundled key**: you use your own. |

The full variant carries a YouTube Data API key so you don't have to create a
Google Cloud project just to try it out. It is a shared key, with a shared daily
quota, restricted to YouTube Data API v3 and capped. **Anyone who downloads the
binary can extract it**, and that is stated here because it is the truth: if you
would rather not depend on that, download the `esencial` variant, or load your
own from the app under "I'd rather use my own key".

### Your system is going to say the program is "unrecognized"

That is expected and does not mean anything is wrong. The binary is **not
signed**, because a signing certificate costs money per year and this tool is
free. How to go on:

- **Windows**: "More info" → "Run anyway".
- **macOS**: right click → "Open", or Settings → Privacy & Security →
  "Open Anyway".

Instead of a paid signature, trust rests on three verifiable things: the code is
public, **the executable is compiled here in GitHub Actions** from that code in
plain sight, and every release publishes the SHA256 and, while the repo is
public, a provenance attestation (if a release lacks one, the SHA256 is still
there). You can verify that the binary came out of this repo:

```bash
gh attestation verify Migrador-de-Catalogos-windows-completa.exe --repo joacogoliver-debug/catalog-migrator
```


---

## Language

The app is in **Spanish and English**, all of it: the interface, the survey log,
the error messages, and also what you download — the names of the files inside
the ZIP, the spreadsheet headers and the validation report.

The Windows installer asks for the language on its first screen and the app
starts in whichever one you picked. After that you can switch any time from the
selector in the header, with nothing to restart.

Running from source, the language comes from the first of these that exists: the
`MIGRADOR_IDIOMA` variable (`es` or `en`), the last one you picked in the app,
whatever the installer left behind, and failing that, the operating system's
language.

```bash
MIGRADOR_IDIOMA=en python app/launcher.py
```

---

## How it's used

**1. You paste the link** of the artist's channel, Topic or `@handle`. The
link of any of their songs works too: the app looks up the channel that uploaded it.

![The entry screen](docs/capturas/en/01-entrada.png)

**2. You choose what to migrate.** The catalog shows up grouped into products
(album / EP / single). You can tick them one by one, filter by year range or by
distributor, or search by title, ISRC or UPC. Each product can be expanded to see
its tracks, with how well checked each code is. That is also where you import
your distributor's codes, fix one by hand, enter the missing fields and fill
in the sheet your new distributor asks for: see
[Confirm, fill in and verify](#confirm-fill-in-and-verify).

![The catalog table, with what each product is missing](docs/capturas/en/05-catalogo-2.png)

**3. You choose what to download**: spreadsheet and validation, artwork, and
audio if you enabled that module.

![The three things you can download](docs/capturas/en/12-descargar.png)

**4. You download a ZIP** organized with one folder per product.

```
Artist - Migration 2026-09-14/
├── _Pre-delivery validation.txt   ← start here
├── _Ingestion sheet.csv           ← the file you load into the distributor
├── _Ingestion sheet.xlsx          ← the same one, to fill in with Excel
├── _New distributor template.xlsx ← their sheet, filled in (if you picked one)
├── _Request for your current distributor.xlsx   ← what is missing, to send them
├── _Survey (to reopen in the app).json
├── _Full catalog.xlsx
├── _Migration report.txt
├── _READ ME.txt
└── 2013 - Random Access Memories [886443919259]/
    ├── cover.jpg
    └── data.xlsx
```

![The finished package, with the pre-delivery validation grouped by kind of problem](docs/capturas/en/17-listo-1.png)

One folder per product, because in a migration each release is delivered as a
unit: one UPC, one cover, its data. That way each folder is already good to
upload, and the UPC in the name keeps an album from being confused with its
reissue.

## Confirm, fill in and verify

Surveying is half the job. The other half is what only you or your distributor
know, and checking afterwards that the migration went well. All of this happens
in step 2, above the table.

**How well checked each code is.** Not every code deserves the same trust, and
the app says so on each track and each release:

| Level | What it means |
|---|---|
| **confirmed** | It is the code that track carries in the tracklist of the Deezer album verified as its release, nearly always the same one the text search had found on its own; or your distributor's file confirmed it. |
| **inferred** | It came from a single source (the search by title, artist and length) and nothing else backs it. It is almost always right; it is the one worth confirming. |
| **doubtful** | The match was close but not identical. |
| **by hand** / **from your file** | You entered it, or it came from the spreadsheet you imported. |

In the two catalogs it was measured with, one of 221 tracks and one of 268,
205 and 235 ISRCs came out confirmed, and 14 and 6 inferred. The fourteen in
the first are stray remixes, which is exactly where a match by title can go
wrong. The ingestion sheet carries the level in two columns,
`ISRC Evidence` and `UPC Evidence`. When the survey finds two possible
recordings for a track it does not choose: it shows them, and you pick.

**Import your distributor's codes.** The package includes a request sheet
(`_Request for your current distributor.xlsx`) with what is missing and what
could not be confirmed, ready to send. When it comes back filled in, or if you
already have an export from their dashboard, “Import codes from your
distributor” reads it (xlsx or CSV, with no required format: it recognises the
columns by name, in English or Spanish) and reconciles it against the catalog.
What matches becomes confirmed, what was missing is filled in, and **what does
not match is left alone**: the file's code is shown next to the one that was
there, and you decide. A live version never takes the studio version's code,
which is the classic copy-and-paste mistake.

**Fix a code by hand.** With a release expanded, each ISRC and the UPC can be
changed. The format is validated before it is accepted (a mistyped ISRC is
rejected there, not at ingestion) and it can always be undone.

**Fix what the validation flags.** A release's or a track's title, the release
date and the label are changed there too. They are what the validation pointed
at (“label missing”, “the title carries YouTube text”) and could only be fixed
in the spreadsheet, after the package was built, where nothing validated them
again. The date is written as `2019-03-08`, `8/3/2019` (day first) or just the
year, if the day is not known: the date then stays as `<<COMPLETAR>>` and no
January 1st is made up. What the survey had is not lost: “undo” brings it
back, and the validation says what was corrected by hand and what was there.

**Confirm or change the track order.** When the order is estimated, you confirm
it as it stands or move tracks with the arrows. The slots are the ones that
exist: on a double album tracks swap places and the album stays double. The
ingestion sheet says so under `Track Order`: `confirmed (manual)`.

**Fill in the fields no source has.** Genre, language, explicit, C line,
territories and lyrics language are entered once, for the selected releases or
the whole catalog, and go into the ingestion sheet instead of staying as
`<<COMPLETAR>>`.

**Save the survey, and reopen it without using quota.** The catalog lives in
memory: what you enter by hand is lost if you close the app before saving it.
“Save the survey” leaves a file in your Downloads folder with the whole catalog
as it is, everything you entered included. The app tells you while there are
unsaved changes, and asks before closing if there are any. Saving again replaces that same file; it never overwrites
one it did not write itself in that session. Every package also carries the
survey of what you selected (`_Survey (to reopen in the app).json`). “Open a
saved survey”, in step 1, brings either one back to the screen without asking
YouTube or Deezer for anything.
**Fill in your new distributor's sheet.** Every distributor asks for its own
upload sheet: its columns, in its order, under its names. “Fill in your new
distributor's template” takes that empty sheet (xlsx or CSV, with whatever
instruction rows it has on top), finds the header row and suggests which
catalog field each column takes. It only suggests what it recognizes for
certain, in Spanish or in English: a bare “Title” or “Artist” could be the
track's or the release's, and those you choose yourself, with the candidates
on screen and, next to them, what the first track would get. If the app picked
the wrong header row, you tell it which one it is. The package then carries
one more file, `_New distributor template`, which is that same sheet with one
row per track: the same columns, in the same order, and with whatever it had
on top left untouched. The ingestion sheet is still generated as always, and
the two say the same thing because they come from the same place. What the app
does not have, and any column you did not assign a field to, is marked
`<<COMPLETAR>>`, never left empty. The mapping travels in the saved survey:
reopen it, pick the template again, and it comes back as you left it.

Three limits, stated up front. **Values are not translated** into the
template's vocabulary: release type goes as `single`, `ep` or `album`, dates
as `YYYY-MM-DD` and length as `m:ss`; if the sheet wants “Album”, “Yes” and
“No” or dates in another order, you change them in the filled-in file. When
the template declares the list of values a column accepts, the app shows it
and flags what falls outside, but does not correct it. **It is one row per
track, in a single sheet**: a template that wants releases on one sheet and
tracks on another is not filled in one go. And from an Excel file **cell
formatting is kept, images and macros are not** (an `.xlsm` is rejected with
that notice), and neither are some drop-down lists.

**Reopen a survey without using quota.** Every package carries the survey as it
stood (`_Survey (to reopen in the app).json`), with what you entered. “Open a
saved survey”, in step 1, brings it back to the screen without asking YouTube
or Deezer for anything.

**Verify the migration.** With the catalog already at the new distributor,
survey the channel again and use “Compare with a saved survey” with the file
from the old package. The app says, release by release, whether it is at the
new distributor with the same UPC and the same ISRCs, whether it is still at
both (the takedown at the old one is pending), whether it has not been migrated,
whether it is missing, or whether a code changed, which is what a migration has
to avoid. Today's codes come from Deezer, which can take a few days to show a
new delivery. “Save the report” leaves that comparison in Downloads, in a
three-sheet spreadsheet: each release with its status and what to do, the codes
that changed (one per row, with the one before and today's, to send to the new
distributor) and what is still at both (to request the takedown at the previous
one).

## The pre-delivery validation

It separates what usually causes a rejection from what merely deserves a look.
It is an aid and not a certificate: it does not guarantee the distributor will
accept the delivery, and the report always says what it does not look at.

**Errors** (these usually cause a rejection)
- ISRC with an invalid format
- UPC with a wrong check digit or the wrong length
- ISRC repeated within a release, or the same ISRC on two recordings that do
  not look like the same one (another title or another length)
- UPC repeated across products
- An all-zeros UPC
- Cover not square, below 1400×1400, or in CMYK
- Release year in the future or impossible
- Track with no title or no duration

**Warnings** (these pass ingestion, worth a look)
- A missing ISRC or UPC: a new one is going to be assigned and you lose the
  recording's history or the release's continuity
- The title drags YouTube text along (`(Official Video)`, `[Lyric Video]`…)
- Track order is estimated and not confirmed
- The label (℗) is missing
- The cover passes but is below the recommended 3000×3000
- The same recording is on two releases with the same ISRC, like the single
  that later went on the album. It is not an error: it is the right thing,
  and the warning is there so nobody "fixes" it by asking for a new code
- An ISRC that came from a close but not identical match
- A release's ISRCs that came from a single source, and a UPC that matches by
  release title only: they are exported all the same, and are worth confirming
- A track with more than one candidate recording, none of which was chosen
- What was corrected by hand in a release (title, date, label, order), with
  what the survey had: not a problem, it is where the data came from
- A recording that is in stores with two ISRCs, one per delivery: the release's
  own is used, and it is worth telling the distributor
- The cover is grayscale, indexed color or transparent
- The package carries reference-only audio
- The fields no public source has (genre, language, explicit, C line,
  territories) that distributors usually ask for

Codes are validated by their real rules: 12-character ISRC format and the GTIN
check digit for UPC-A and EAN-13.

## Where the data comes from

| Data | Source | Needs a key |
|---|---|---|
| Catalog, distributor, label, year, plays | YouTube Data API | yes |
| ISRC and UPC | [Deezer](https://developers.deezer.com/api) | no |
| Release date, when YouTube does not publish it | [Deezer](https://developers.deezer.com/api) | no |
| Which of the artist's recordings did not show up on YouTube | [Deezer](https://developers.deezer.com/api) | no |
| Artwork | [iTunes Search API](https://performance-partners.apple.com/search-api) | no |

**How the catalog is listed, and how much quota it costs.** Until September
2026 a Topic channel was listed from its uploads list, at one quota unit per
fifty tracks. Since then YouTube has stopped publishing that list for Topic
channels: the API answers that it does not exist, although the tracks are still
there. The app tries the list first and, if it is gone, lists the channel
through YouTube search, the only door of the official API that still shows
them. That changes two things, and the app says both on screen and in the
report:

- **It costs a hundred times more.** Each page of fifty tracks uses 100 of the
  10,000 daily units. The catalog this was measured on, with 290 tracks, used
  607. With the shared key of the full variant, that quota belongs to everyone
  using it; with your own key it is yours.
- **It does not guarantee a full listing.** Search is an index, not a list. So
  the app compares what it returned against the artist's discography on Deezer
  and says which recordings Deezer has that did not show up, release by release
  and with the UPC. On that same catalog there were 26: single tracks from four
  releases, two releases almost entirely and three singles. That they are
  missing does not say why: search may not have returned them, they may sit on
  another artist's channel, as collaborations do, or they may never have been
  delivered to YouTube. The app adds them to the catalog with Deezer's data: a
  track missing from a release goes into that release, in its place, and a
  release that did not show up is flagged "Deezer only" and left unselected,
  because its distributor is not known.
- **YouTube does not show each release whole.** It does not repeat a recording
  it already has on another one: of a fifty-track compilation it showed twelve.
  A release is delivered whole, so when it is verified against Deezer and its
  order is confirmed, the app completes it from its tracklist. What was added
  is flagged in the table, in the validation and in the report.

Surveying the same link again within the hour does not spend quota again: what
YouTube answered stays in memory, never written to disk, and only the codes are
looked up again. If the quota runs out halfway through the listing, what was
already fetched is not lost: the catalog is shown flagged as incomplete. And if YouTube publishes
the uploads list again, the app uses it on its own, with no change needed.

Deezer finds the recording, and the same recording is on the single, on the
album and on every compilation. That is why the UPC is only accepted when the
Deezer album is the same release as the product: otherwise it stays blank and
the validation says which other release it was found on, instead of delivering
another release's code.

The ISRC gets the same care. A recording can be delivered twice with two
codes: a label's original record and its redelivery by another. The search
returns either one, so once the track is placed in its release's tracklist, the
code that counts is the one at that position. The other is not lost: the
validation tells you that recording has two ISRCs in stores.

YouTube shows a record's title without its version: the anniversary edition is
named like the original. When a record's tracks do not all fit in the Deezer
album with the same name, the app searches the discography for the edition
that holds them all and uses that one, and says so in the validation. And if
YouTube does not publish the date of a verified record, it takes the date of
its Deezer album.

Artwork is requested at 3000×3000, but **the resolution Apple actually returned
is the one reported**, not the one requested: Apple serves the largest it has for
that release and answers with it even when it is smaller. If we claimed 3000×3000
about a 600×600 cover, the spreadsheet would state that it meets the ingestion
minimum when in fact it is going to be rejected.

## Frequently asked questions

**Does it work with my distributor?** It does not connect to any: it builds the
files and you do the upload. If your new distributor gives you its upload
sheet, the app fills it in: you pick it, check which field each column takes,
and the package brings it with one row per track and what is missing marked.
There is no list of distributors and no preloaded formats: it fills in the
sheet you give it, and whatever that sheet wants in its own words (“Album”
instead of `album`) you adjust in the file. If you do not have one, there is
the ingestion sheet, with the columns in common use and also in Excel so you
can adapt it.

**Do I need to know how to code?** No. On Windows you install it with a double
click. On a Mac you paste three lines into Terminal the first time, and the
[guide](docs/INSTALAR-MAC.en.md) says which.

**Is it legal?** The app reads public data: the YouTube channel, Deezer's
catalog and Apple's artwork. It is meant for migrating a catalog you own or
manage with the rights holder's authorization; the [terms](TERMS.md) say so in
detail. Audio is separate: the module comes switched off and uses your own
Tidal account.

**How much does it cost?** Nothing. There is no paid version and no account to
create.

**Where does my data go?** To no server of the author's: there is none. The app
queries YouTube with your key, and Deezer and Apple with public data. It is in
[Privacy](#privacy).

**How many catalogs can I survey per day?** It depends on their size: today
every fifty tracks use 100 of the key's 10,000 daily units, so a 300-track
catalog uses about 600. The catalog screen says how much each survey used. It
is explained under [Where the data comes from](#where-the-data-comes-from).

**The app says Deezer has recordings that did not show up. What do I do?** They
are already in the table, with their codes. Releases flagged "Deezer only" are
not selected by default: check one by one whether they are yours before
selecting them. Those "credited to" another artist are collaborations, and most
likely not part of your catalog.

**The app says it did not find my artist on Deezer, and they are there. What do
I do?** Paste the link to their Deezer profile in the field that notice carries
and press "Look up codes with this profile". The app takes the codes from their
discography, without spending YouTube quota again. If it found a profile but it
belongs to another artist with the same name, the notice has "Use another
profile".

**I am missing ISRCs or UPCs. What do I do?** Ask your current distributor for
them before accepting new codes: a new code is a new release, which starts
without the plays and playlists of the old one. The package includes the request
sheet ready to send, and when it comes back you import it in the app, which
loads the codes and shows you the ones that do not match. The catalog screen
says whether they are missing because the artist is not on Deezer or because
Deezer did not answer.

## If something does not work

If the app does not open, or something you expected is missing (the audio
option, say), the diagnostic report says what the app can do on your machine
and what it lacks. You get it once from a terminal, and it is saved as
`.migrador-catalogos/diagnostico.txt` inside your user folder:

- **Windows, with the installer.** Open Terminal and paste
  `& "$env:LOCALAPPDATA\Programs\Migrador de Catalogos\Migrador de Catalogos.exe" --diagnostico`
- **Windows, with the standalone `.exe`.** In the folder you downloaded it to,
  right click → "Open in Terminal", and `.\Migrador-de-Catalogos-windows-completa.exe --diagnostico`
- **macOS.** In Terminal, `~/Downloads/Migrador-de-Catalogos-macos-apple-silicon-completa --diagnostico`
  (or `-intel-completa`, depending on your Mac). With the `.app`, `"/Applications/Migrador de Catalogos.app/Contents/MacOS/Migrador de Catalogos" --diagnostico`.
- **Linux.** `migrador-catalogos --diagnostico` if you installed the `.deb`,
  or `./Migrador-de-Catalogos-linux-completa --diagnostico` with the standalone one.

If you open an issue, paste that file: it says the version, the system and
what it detected, and it does not include your key.

## What it does NOT do

- **It does not generate DDEX ERN.** Emitting valid ERN requires being a
  registered DDEX party with an identifier of your own, so an "almost DDEX" XML
  would be rejected anyway while giving the false impression of being ready.
  Instead we generate a CSV with the columns in common use in distributors'
  upload sheets, plus the same sheet in Excel and, if the new one gave you its
  sheet, that sheet filled in.
- **It does not translate values into each distributor's words.** The new
  distributor's sheet is filled in with what the app has, as it has it:
  `single`, `ep` or `album`, dates as `YYYY-MM-DD`, length as `m:ss`. If that
  sheet accepts other values, the app says so when it can read them and does
  not change them: guessing the word each distributor expects would be
  inventing metadata. Nor does it spread the data over two sheets: it is one
  row per track, on the sheet with the headers.
- **It does not invent metadata.** Whatever cannot come from public sources
  (genre, explicit, © line, territories) is marked `<<COMPLETAR>>` in the
  ingestion sheet, not left blank and not filled in by eye. Composers, lyricists,
  producers and publishers come from the credits YouTube publishes for each song
  when the original distributor sent them, and otherwise are to be filled in too.
- **It does not guess the track number.** YouTube does not expose it. When Deezer
  has the album and it was verified as the same release, the track and disc
  numbers are those of its tracklist. Otherwise the order is estimated from the
  upload date, flagged as unconfirmed, and the ingestion sheet says so in the
  `Track Order` column.
- **It does not know the release format.** Single / EP / album is inferred from
  the track count (1-3 / 4-6 / 7+), which is the distributors' convention but is
  still a heuristic.
- **It does not receive the releases assembled, it rebuilds them.** It groups
  songs by album, distributor and release date, which YouTube publishes for
  every song. When it does not, it uses the ℗ year and joins consecutive years,
  because a 1996 record with a ℗ 1997 song is the same record. Compilations are
  worth a check, and if the same release is at two distributors the app says so.

## Privacy

- **There are no accounts, no sign-up and no server of ours.** The app runs
  entirely on your machine: it raises a local server on `127.0.0.1` that is not
  exposed to the network and that, on top of it, demands its own session token on
  every request, so no page open in your browser can talk to it.
- **Your API key stays on your computer**, it is never sent anywhere other than
  Google.
- **The app does not store the catalog on its own.** It lives in memory while
  the app is open. The only thing left is what you download or save: the
  package, which carries the survey in a file, and the survey by itself when
  you press “Save the survey”, which goes to your Downloads folder. They are
  yours and stay wherever you leave them, to reopen or compare later.
- **The files you import never leave your machine.** Your distributor's
  spreadsheet and the saved survey are read by the local server, and nothing
  else.
- Deezer and iTunes are queried with public catalog data (artist name, title,
  duration).
- **It does not check for updates on its own.** Only when you press "Check
  for updates", at the foot of the window, does it ask GitHub which is the
  latest published version. That request carries nothing of yours or of your
  catalog.
- There is no telemetry of any kind.

## Terms of use

This tool is for **catalog administration**: surveying, documenting and migrating
material you own or administer with the rights holder's authorization. **It
neither endorses nor enables piracy.** The audio module ships disabled, is
optional, and requires your own paid account.

The detail is in [TERMS.md](TERMS.md). The app shows the terms the first time it
opens and keeps them reachable from the foot of the window.

---

---

**From here down, for whoever wants to run it from source, build it or change
it.**

## Running it from source

```bash
pip install -r requirements-app.txt
python app/launcher.py
```

Nothing from the project needs installing for that. If you would rather have it
installed, you can, and the extras say what each one brings:

```bash
pip install -e ".[app]"           # the app
pip install -e ".[app,audio]"     # and the audio module
pip install -e ".[app,dev]"       # and the developer tooling
```

On Windows you can use `scripts/abrir_app.bat`; on macOS and Linux,
`./scripts/abrir_app.sh`. Both install the dependencies the first time.

The app opens in **its own window**, not in the browser: it uses `pywebview` over
the system web engine (WebView2 on Windows, WebKit on macOS). If for some reason
it cannot, it falls back to the system engine in app mode —its own window, no
address bar and no tabs— and if that fails too, to the browser. In those two
cases closing the window tells nobody, so the page sends a heartbeat every 15
seconds and the app ends on its own about three minutes after the last one,
unless a job is running. In the native window, closing with a job in progress
asks for confirmation. `--diagnostico` writes a report of what the app can do on that machine, useful because the
executable is compiled without a console.

### Building

```bash
pip install -r requirements-build.txt   # PyInstaller, pinned
python build/build.py --con-audio                 # full variant
python build/build.py                             # essential variant
python build/build.py --con-audio --instalador    # and the Windows installer
```

It runs the tests, packages with [build/migrador.spec](build/migrador.spec) and
leaves the binary and its SHA256 in `dist/`. The installer needs
[Inno Setup 6](https://jrsoftware.org/isinfo.php)
(`winget install --id JRSoftware.InnoSetup -e`).

To embed a YouTube key in the binary, `--con-clave`. The key comes from the
`MIGRADOR_CLAVE_YT` variable or from your local config, **never from a file in
the repository**. In CI it comes from a GitHub secret.

The release notes come out of the CHANGELOG, they are not written by hand:
`python build/notas_release.py` builds them in both languages and **aborts if
the CHANGELOG has no entry for the version being published**. The workflow
uses them when a tag is pushed.

The icon is generated from code with `python build/icono.py`, out of the logo in
`docs/marca`. It uses the **compact variant** of the symbol and not the full
halftone: at 74 dots the logo is very good from 32 px up and a gray smudge below
that, and an application icon is seen at 16, 24 and 32 nearly all of the time.

### Audio module (optional, off by default)

The app can also download the audio, but it **does not ship enabled** in the
essential variant, and its dependencies are **not inside that executable**, on
purpose. From source:

```bash
pip install -r requirements-audio.txt   # tiddl + yt-dlp
# and ffmpeg on the PATH: https://ffmpeg.org/download.html
MIGRADOR_AUDIO=1 python app/launcher.py
```

It works at two levels, and every file is labeled by what it actually is:

| Level | Source | Format | Fit for delivery? |
|---|---|---|---|
| A | Tidal, with **your own** paid account | lossless FLAC | yes |
| B | YouTube | Opus / M4A | **no**, reference only |

Two things that matter:

- **YouTube audio is lossy and it cannot be fixed.** YouTube re-encodes
  everything that is uploaded to it. Converting it to WAV multiplies the weight
  without recovering anything, so the app keeps the original stream instead of
  faking quality.
- **The real codec of every file is verified**, not the quality that was asked
  for. Tidal can serve AAC for recordings without a lossless master even when
  LOSSLESS is requested. Anything that is not FLAC gets flagged in the
  spreadsheet, in the file name (`[REFERENCE-LOSSY]`) and in the report.

For a formal delivery the right thing is still the artist's or the label's
**original master**. This is a fallback for when that file does not turn up.

If you connect Tidal, the login is device-code: the app sends you to Tidal's own
site and **your password never passes through here**. The token lives only in the
session and is erased when it closes; of the profile, only the user ID and the
country are kept.

---

## How it's built

No frameworks and no build step, so that packaging is copying files:

- **Backend**: `http.server` from the standard library. It is a local,
  single-user app, so neither ASGI nor workers are needed, and in exchange the
  executable does not depend on uvicorn's dynamic imports, which are the usual
  reason a binary works in development and fails once packaged.

![The progress of a long job, with the current step written out](docs/capturas/en/16-progreso.png)

- **Frontend**: vanilla JavaScript and CSS over the tokens in `app/web/tokens/`,
  which follow [DESIGN.en.md](docs/DESIGN.en.md). No CDN, not even for the typefaces:
  the three `.woff2` travel inside (56 KB in total), so the app looks the same
  with no internet.
- **Long jobs** (surveying, packaging) run in threads with progress and
  cancellation; the frontend polls their state every 400 ms.

The engine is the `migrador` package, which lives in `src/` and knows nothing
about HTTP or windows. `app/` is the desktop app and consumes it. The arrow
points one way, which is why the core can be tested without a server.

| File | What it does |
|---|---|
| `app/launcher.py` | Entry point: free port, server, window or browser |
| `app/server.py` | JSON API, static file server and the local API's defenses |
| `app/jobs.py` | Background jobs with progress and cancellation |
| `app/web/` | The interface (html, css, js) |
| `app/web/tokens/` | Palette, typography, spacing and shape |
| `app/web/fonts/` | Funnel Sans, Funnel Display, Martian Mono and Doto, hosted locally |
| `src/migrador/i18n.py`, `app/web/i18n.js` | The two translation catalogs, one per process |
| `docs/marca/` | The logotype and its rules of use |
| `src/migrador/version.py` | The version, written in a single place |
| `src/migrador/contratos.py` | The shape of the data that travels between modules |
| `src/migrador/texto.py` | Text normalization and safe file names |
| `src/migrador/certificados.py` | certifi's certificates when the system has none (the macOS .app) |
| `src/migrador/migrar_core.py` | Orchestrates the 4 steps |
| `src/migrador/relevar_core.py` | YouTube survey + ISRC/UPC via Deezer |
| `src/migrador/completitud.py` | What the Deezer discography has that did not show up on YouTube |
| `src/migrador/evidencia.py` | How well checked each code is: confirmed, inferred or doubtful |
| `src/migrador/ediciones.py` | What the user enters: a corrected code, title, date, label or track order, and the fields nobody else has |
| `src/migrador/importar.py` | The current distributor's spreadsheet, read and reconciled against the catalog |
| `src/migrador/instantanea.py` | The saved survey: dumping it, reopening it and comparing it with a new one |
| `src/migrador/plantilla.py` | The new distributor's upload sheet: reading it, suggesting which field each column takes, and filling it in |
| `src/migrador/productos.py` | Groups tracks into products and filters the selection |
| `src/migrador/validar.py` | Pre-delivery validation |
| `src/migrador/portadas.py` | Artwork via the iTunes Search API |
| `src/migrador/paquete.py` | Spreadsheets, ingestion sheet, reports and ZIP |
| `src/migrador/audio.py` | Optional audio module |
| `build/` | Packaging, installer, icon and screenshots |
| `tests/` | The pytest suite, no network and no keys |
| `docs/` | The product and design decisions |

### On the local server's security

Listening only on `127.0.0.1` is not enough: any page open in that same machine's
browser can send requests to localhost. That is why there are three further
defenses, all three cheap and all three with a test of their own:

1. **Session token.** A new one is generated at every startup, injected into
   `index.html`, and every `/api/` route demands it. An external page cannot read
   it, because the origin is a different one. Downloading the ZIP is a link,
   which cannot send that header, so it goes through a single-use ticket that
   expires in a minute and can only be obtained with the token.
2. **`Host` check.** Only `127.0.0.1`, `localhost` or `[::1]` are accepted, which cuts off
   DNS rebinding, the classic way around the previous defense.
3. **CSP.** The page cannot request or execute anything from outside. The first
   two cut off whoever wants to get in; this one cuts off the opposite, because
   the content the app displays comes from YouTube, Deezer and Apple, and a title
   with HTML inside it must not be able to pull in a script or call anywhere.
   Inline scripts are forbidden, which is why even the one that picks the theme
   lives in its own file.

It is also consistent with an app that works with no internet: the typefaces and
everything else come from this same server, and the test checks both things, that
the header is intact and that the page does not break it.

Who each defense exists against, which test covers it and what is left out on
purpose is in the [threat model](docs/AMENAZAS.en.md).

## Tests

They run with no network, no keys and without the audio dependencies:

```bash
pip install -r requirements-dev.txt
pytest -q
```

And with coverage, which has a threshold in `pyproject.toml` and fails the build
if it drops:

```bash
pytest -q --cov
```

| File | What it covers |
|---|---|
| `tests/conftest.py` | Shared fixtures, the sample catalog and the pinned language |
| `tests/test_i18n.py` | Both translation catalogs, complete and in agreement |
| `tests/test_parse_description.py` | Parsing of YouTube descriptions |
| `tests/test_productos.py` | Grouping into products and filters |
| `tests/test_texto.py` | Text normalization, and that it stays deduplicated |
| `tests/test_contrato_youtube.py` | Contract with the YouTube Data API and `relevar()` end to end, against real recorded responses |
| `tests/test_contrato_apis.py` | Deezer and iTunes contract, against real recorded responses |
| `tests/test_dependencias.py` | That the extras and the requirements ask for the same |
| `tests/test_notas_release.py` | The release notes that come out of the CHANGELOG |
| `tests/test_paquete_deb.py` | The structure of the Linux `.deb`, without `dpkg` |
| `tests/test_validar.py` | Validation of codes, artwork and duplicates |
| `tests/test_portadas.py` | Real artwork resolution |
| `tests/test_paquete.py` | ZIP structure and quality labeling |
| `tests/test_app.py` | Backend, jobs, HTTP, and the three defenses |
| `tests/test_capturas.py` | That the screenshots' sample material says the same as the app |
| `tests/test_entrada_hostil.py` | That nothing coming from outside gets executed: yt-dlp, formulas, covers |
| `tests/test_lanzamiento.py` | The launch material, ready and under the app's rules: no scripts or outside resources, downloads that exist, a 1280×640 image |
| `tests/test_tidal_indice.py` | The Tidal match with a fake session: every appearance of an ISRC and the number from the release that is the product |
| `tests/test_cierre.py` | Really closing the app: the heartbeat watcher with a fake clock (suspend included) and the native window's confirmation |
| `tests/test_readme.py` | The README as a landing page: every download link exists in the release, usage before the technical part, no unmeasured figures |
| `tests/test_guia_migracion.py` | What the READ ME tells whoever migrates: keep the codes, take down last, and Tidal's copy is not the master |
| `tests/test_contraste.py` | Token contrast, read from `colors.css` in both themes: text at 4.5, controls and the main button at 3 |
| `tests/test_interfaz_js.py` | The interface tests (`tests/js/`, with `node --test`): external text arrives escaped, figures, plurals |
| `tests/test_rutas.py` | Server routes: surveying as a job, saving the key, Tidal switched off |
| `tests/test_textos_fijos.py` | That no user-facing text is written outside the translation catalogs |
| `tests/test_concurrencia.py` | One job at a time for real, an identified catalog and no leftover temp files |
| `tests/test_progreso.py` | Real progress, a cancel that responds and retries only where they help |
| `tests/test_listado.py` | How a channel is listed: through search when YouTube does not publish the uploads list, with its cap, its quota and the releases with no distributor |
| `tests/test_propiedades.py` | What has to hold for any input: names inside the ZIP, codes, the imported spreadsheet, the filled-in template and the saved survey |
| `tests/test_evidencia.py` | Which code is confirmed and which only inferred, plus the pacing and memo of the Deezer requests |
| `tests/test_ediciones.py` | What is entered by hand: validated, marked, undoable, and reaching the sheet |
| `tests/test_correcciones.py` | The title, date, label and order corrected by hand: undoable, also after saving and reopening, and stated in the package |
| `tests/test_importar.py` | The distributor's spreadsheet: what it confirms, what it fills in, and that a conflict is never applied on its own |
| `tests/test_instantanea.py` | The saved survey: that it comes back the same, that a foreign file does no harm, and the comparison |
| `tests/test_informe_verificacion.py` | The migration check report: that each sheet serves whoever receives it, and that nothing arrives as a formula |
| `tests/test_rutas_edicion.py` | The routes that change and save the catalog, behind the same defences as the rest |
| `tests/test_rutas_edicion.py` | The routes that change the catalog, behind the same defences as the rest |
| `tests/test_plantilla.py` | The new distributor's sheet: same columns and same order, the same as the ingestion sheet, nothing doubtful mapped on its own and what is missing marked |
| `tests/test_rutas_plantilla.py` | The template routes: uploading picks nothing, the mapping is validated, the file name is never a path, and the same defences |
| `tests/test_completitud.py` | What is missing against the Deezer discography: whose it is, what counts as the same recording and how far the notice reaches |
| `tests/test_ci.py` | The CI's supply chain rules: actions pinned by SHA, permissions, timeouts, auditing |
| `tests/test_secretos.py` | That the key does not leave where it belongs: header, permissions, history |
| `tests/test_validacion_honesta.py` | That the validation says what it looks at and what it does not: noise, codes, color, missing warnings |
| `tests/test_hoja_xlsx.py` | The ingestion sheet in Excel: the same rows as the CSV, everything as text |
| `tests/test_linea_p.py` | The whole ℗ line as the P Line, and its holder without the license as the label |
| `tests/test_creditos.py` | Artists per song and credits (composer, lyricist, producer, publisher) from YouTube |
| `tests/test_orden.py` | Disc and track numbers: the real ones from Deezer, or flagged as estimated |
| `tests/test_agrupacion.py` | Which tracks make up a release: release date, distributor and the no-date case |
| `tests/test_hoja_y_zip.py` | That the ingestion sheet and the spreadsheets name the files the ZIP carries |
| `tests/test_upc.py` | That each release's UPC is its own, not another release's with the same songs |
| `tests/test_fechas.py` | The real release date, kept apart from the YouTube upload date |
| `tests/test_urls_youtube.py` | What can be pasted in the link field, without mistaking one channel for another |
| `tests/test_versiones.py` | That a live, remix or remaster version does not take another version's code or cover |
| `tests/test_nombres_zip.py` | Names inside the ZIP: unique, short and never outside the root |
| `tests/test_migrar_core.py` | Orchestrator contract |
| `tests/test_errores_youtube.py` | Translation of YouTube Data API errors |
| `tests/test_certificados.py` | That HTTPS has certificates to verify against, also in the macOS .app |
| `tests/test_audio_tidal.py` | tiddl contract, skipped when it is not installed |

CI runs them on every push, deliberately **without** installing
`tiddl`/`yt-dlp`/`ffmpeg`, to verify that the core does not depend on them.
`build/build.py` runs the same suite before packaging and aborts if anything
fails.

The Deezer, iTunes and YouTube tests do not invent their responses: they read
the ones those APIs actually returned, stored in `tests/fixtures/` along with
the URL and the date they were recorded. They are re-taken with
`python build/grabar_fixtures.py` (and `--youtube` for YouTube, which needs a
key in the environment and never writes it anywhere), which is **the only thing
in the repository that touches the network**. If a test fails after re-recording, the question is
what changed in the API, not how to update the file.

### Before committing

```bash
pre-commit install     # once
```

From then on, every commit goes through the linter, the formatter and a check
that no API key is being committed. It is the same code CI runs, so that there
are not two similar checks that end up disagreeing with each other.

By hand, over the whole repository:

```bash
ruff check .           # errors and style
ruff format .          # formatting
pyright                # types
```

The configuration for all three is in [pyproject.toml](pyproject.toml).

- **ruff check** uses five rule families (`E`, `F`, `W`, `B`, `BLE`) and no
  more: the opinion families find little and generate a lot of noise, and a
  linter that warns about things nobody is going to fix ends up ignored. `BLE` is
  the one that forces every `except Exception` to be justified, and there are
  thirty-four of them: all wrapping a third-party library, the network or the
  operating system, each with the reason written next to it.
- **ruff format** is Black style. It has a cost worth stating: it collapses
  right-aligned comments, and this codebase uses a fair few. In exchange,
  formatting stops depending on each person's habits.
- **pyright** runs in progressive strict mode. It runs in `basic` with 34
  `strict` rules turned on, the ones the code already meets, and passes with
  zero errors. The goal is full `strict`, and the path is to turn on each rule
  once the code meets it; turning it all on at once leaves over a thousand
  errors nobody reads. `pyproject.toml` says which ones are missing and why. It
  runs in its own CI job, with the optional dependencies installed, so that it
  does not report as missing a `tiddl` that exists on a user's machine.

## Contributing

[CONTRIBUTING.en.md](CONTRIBUTING.en.md) says how to get started, what to run
before sending a pull request, and the six rules that are not up for
negotiation: the three server defenses, no frameworks, never invent metadata,
the key stays out of the repository, every string in both languages, and a
README that does not promise what is not done.

Security problems go privately, through the form pointed to by
[SECURITY.md](SECURITY.md), never as a public issue.

## Credits

- The technique for requesting high-resolution artwork from Apple's CDN comes
  from [`fchavonet/full_stack-itunes_artwork_finder`](https://github.com/fchavonet/full_stack-itunes_artwork_finder).
- The optional lossless audio module uses
  [`oskvr37/tiddl`](https://github.com/oskvr37/tiddl) (Apache 2.0) as a library.
- Typefaces [Funnel Sans and Funnel Display](https://github.com/Dicotype/Funnel),
  [Martian Mono](https://github.com/evilmartians/mono) and
  [Doto](https://github.com/oliverlalan/Doto), all three under the SIL Open Font
  License 1.1.
- The interface's motion uses [Motion](https://motion.dev) (MIT), copied as a
  single file into `app/web/vendor/` because the app requests nothing from
  outside. Some components are hand-ported, without their React code, from
  [Kokonut UI](https://kokonutui.com) (MIT: the glass card, the button that is
  attracted to the pointer, the rotating border and the sliding indicator) and
  from [Bklit](https://bklit.com) (MIT: the progress ring).
- The interface icons are traced by hand from [Lucide](https://lucide.dev) (ISC
  license). The app declares a CSP that does not allow requesting anything from
  outside, so a CDN library was ruled out, and pulling in a whole one for thirteen
  glyphs did not justify itself.
- The full variant includes [FFmpeg](https://ffmpeg.org) (GPLv3), unmodified and
  as a separate program.

## License

MIT — see [LICENSE](LICENSE). The intended use and its limits are in
[TERMS.md](TERMS.md).

This tool is for catalog owners to survey and migrate **their own** material.
Each user is responsible for holding the rights to the content they process and
for complying with the terms of the services it queries.
