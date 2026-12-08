# Changelog

[Español](CHANGELOG.md) · **English**

What changed in every published version. The numbers follow
[SemVer](https://semver.org/), and the downloads are in
[Releases](https://github.com/joacogoliver-debug/catalog-migrator/releases).

## [Unreleased]

### Added
- **How well checked each code is.** An ISRC that came from searching “title
  artist” on Deezer and one that also appears with that same code in its
  release's tracklist looked the same: twelve characters in a cell. Now every
  track and every release says whether its code is **confirmed** (it is the
  one in its release's tracklist), **inferred** (a single source, with nothing
  else behind it) or
  **doubtful** (a close match). It is in the table, the spreadsheet, two new
  columns of the ingestion sheet (`ISRC Evidence`, `UPC Evidence`) and the
  validation. In the catalog it was measured with, 221 tracks, 205 ISRCs came
  out confirmed and 14 inferred: all fourteen, stray remixes.
- **Import your current distributor's codes.** The spreadsheet your distributor
  sends you (or the export from their dashboard) is read as it comes, xlsx or
  CSV, and reconciled against the catalog. What matches becomes confirmed, what
  was missing is filled in, and what does not match is left alone: both codes
  are shown and you decide. It also lists what your distributor has that the
  survey did not find.
- **The request sheet.** The package includes
  `_Request for your current distributor.xlsx` with what is missing and what
  could not be confirmed, ready to send. When it comes back filled in, you
  import it.
- **Fix a code by hand**, with the release expanded. The format is validated
  before it is accepted and it can be undone.
- **Pick between candidates.** When two recordings could be the same track, the
  app still does not choose, but it now shows them so you can. Before, the
  track was left with “no ISRC” and nothing said there were candidates.
- **Fill in, in the app, the fields no source has.** Genre, language, explicit,
  C line, territories and lyrics language are entered once, for the selection
  or the whole catalog, and go into the ingestion sheet instead of staying as
  `<<COMPLETAR>>`. The C line can be built from each release's year and rights
  holder.
- **Fix what the validation flags.** A release's or a track's title, the
  release date and the label are changed with the release expanded. The
  validation said “label missing” or “the title carries YouTube text” and the
  only way out was fixing it in the spreadsheet, after the package was built.
  The date is written as `2019-03-08`, `8/3/2019` (day first) or just the year.
  It can be undone, and the validation says what was corrected by hand and
  what was there.
- **Confirm or change the track order.** An estimated order is confirmed as it
  stands, or tracks are moved with two arrows. The ingestion sheet says so:
  `confirmed (manual)`.
- **Save the survey.** What was entered by hand lived only in memory until a
  package was built: closing the app before that lost it. “Save the survey”
  leaves the whole catalog as it is in Downloads. The app tells you while there
  are unsaved changes, and asks before closing if there are any. Saving again replaces that file and never
  overwrites one it did not write itself.
- **Reopen a survey without using quota.** Every package carries the survey as
  it stood, with what you entered. “Open a saved survey”, in step 1, brings it
  back without asking YouTube or Deezer for anything.
- **The migration check report.** The comparison after migrating is saved as a
  spreadsheet, with a sheet for each recipient: the codes that changed, for the
  new distributor, and what is still at both, to request the takedown at the
  previous one.
- **Verify the migration.** “Compare with a saved survey” says, release by
  release, whether it is at the new distributor with the same UPC and ISRCs,
  still at both, not migrated, missing, or with a changed code.
- **Fill in your new distributor's sheet.** Every distributor asks for its own
  upload sheet, and moving the ingestion sheet into those columns meant
  copying and pasting them one by one. Now you pick that empty sheet (xlsx or
  CSV, with whatever instructions it has on top), the app suggests which
  catalog field each column takes and the package brings it filled in: the
  same columns, in the same order, one row per track. Only what is recognized
  for certain is suggested, in Spanish or in English; a bare “Title” or
  “Artist” is left for you to choose, with the candidates on screen and what
  the first track would get next to them. What the app does not have is marked
  `<<COMPLETAR>>`, never left empty. The usual ingestion sheet is still
  generated as always, and the two say the same thing. Values are not
  translated into the template's words (`album` does not become “Album”): the
  app says so, and when the template declares which values a column accepts,
  it shows which ones fall outside. The mapping travels in the saved survey,
  so you do not redo it when reopening.

### Improved
- **The interface, rebuilt from scratch.** The idea behind it is that
  certainty is light: a confirmed code is lit, one that came from a single
  source is dim and a missing one is off. Each view opens with a black stage
  (in the light theme too) with a teal light that moves depending on the step.
  On the catalog, a ring says how much of the ISRCs is confirmed, two glass
  readings count ISRCs and UPCs with dot-matrix numerals, and the catalog
  matrix shows one column per release and one dot per track: tapping a column
  takes you to its row. The same light repeats on every row of the table. New
  typefaces (Funnel Sans, Funnel Display, Martian Mono and Doto) and motion
  with [Motion](https://motion.dev): the stage springs in, numbers count up to
  their value, the ring draws itself and the matrix lights up in a cascade.
  Some pieces are hand-ported from [Kokonut UI](https://kokonutui.com) and
  [Bklit](https://bklit.com). With the system's "reduce motion" on, nothing
  animates. The palette is the same as always. `docs/DESIGN.en.md` describes
  the system.
- **A release's detail no longer folds and reopens on every correction.** The
  unfolding animation ran on each change made inside it.
- **Deezer no longer throttles the requests.** The app asked faster than it
  allows (fifty every five seconds): in the measured catalog, 28 of 422
  requests came back rejected and were retried with waits of up to eight
  seconds, and when that was not enough the track was left with no code and the
  notice “Deezer did not answer”. It now keeps to the pace Deezer allows and
  never asks for the same thing twice in one survey.
- **The fields-to-fill-in notice names the ones left**, and goes away when they
  are all entered.

### Fixed
- **Each track carries its own release's ISRC, not that of another delivery of
  the same recording.** A record can be in stores twice, delivered by two
  labels with different codes: the original, and a redelivery that was given
  new ISRCs. The app already picked correctly which of the two was the
  channel's (by title, date and label), and took the UPC and the order from
  it. But each track kept the ISRC the search returned, which could be the
  other delivery's. In a real catalog, 43 tracks of 268 came out with one
  release's UPC and another's ISRC. The code is now the one the track carries
  in its release's tracklist, and the validation tells you that recording has
  two codes in stores, which is something to raise with the distributor.
- **A pasted link with a bracket no longer gives an error in library English.**
  Pasting “[link]”, the way a chat copies it with its formatting, ended in
  “Invalid IPv6 URL”. It now says the same as any other text that is not a
  link.

### For developers
- **Property-based tests**, with Hypothesis (development only: the app neither
  uses nor ships it). Instead of hand-written cases, rules (“a folder name
  never leaves the root”, “reconciling never changes the catalog”) and a tool
  that looks for the input that breaks them. They found the fix above, and two
  more in the spreadsheet reader before it shipped.
- Four new engine modules: `evidencia`, `ediciones`, `importar` and
  `instantanea`. None of them touches the network.
- 145 new Python tests and 8 for the interface. The imported file and the saved
  survey are outside data: there are tests that nothing they carry is executed,
  used as a path or let in unescaped.
- `docs/MEJORAS-3.md` keeps the record of the cycle: what was measured, what
  was decided and what is left.
- One more engine module, `plantilla`, which does not touch the network
  either. It reuses file reading and header recognition from `importar` (which
  now exposes `es_xlsx`, `fila_de_encabezado`, `_hojas_xlsx`, `_texto_de_csv`
  and `_separador_csv` as functions, with no change in behaviour) and takes
  its values from `paquete.filas_ingesta`. Three new routes (`/api/plantilla`,
  `/api/plantilla/aplicar` and `/api/plantilla/quitar`), behind the same three
  defences.
- 111 more Python tests and 9 for the interface, among them the round trip of
  a template with headers in Spanish and in English, in xlsx and in CSV. The
  template is one more piece of outside data: there are tests that its name is
  never a path, that a title that looks like a formula does not reach the
  filled-in file alive, and that nothing it carries is let in unescaped. Two
  new rules in the property-based tests found a title made only of whitespace
  that came out as an empty cell instead of a marked one.

## [1.3.5] — 2026-11-24

### Changed
- **The package carries everything that is ticked, even if the filter hides
  it.** It used to carry only what was picked and visible: searching for a title
  to check it and pressing "Continue" built a package with that single release,
  and the warning was a small line at the other end of the screen. The filter
  is now for looking. If it hides something picked, the bar says so ("3 picked
  releases are hidden by the filter, but they go into the package"), and with a
  filter on, the buttons read "Select the visible ones" and "Clear the visible
  ones".
- **The table is in view when step 2 opens.** Above it sat five full-width
  notices, up to nine, and in a regular window no release was visible. Now only
  what asks for action stays in view (the quota cut the listing, Deezer has
  recordings that did not show up, Deezer did not answer, the artist was not
  found). What only informs goes together in a folded, one-line strip, "How it
  was surveyed", with the numbers visible and the detail on unfolding.
- **The table, for large catalogs.**
  - It sorts by clicking the header: by release, distributor, type, year or
    status. The third click goes back to the survey's order.
  - It shows each release's distributor, which could be filtered and searched
    but not seen.
  - The "Missing" column is now "Status" and has two levels: amber for what is
    missing for delivery, neutral for what came from Deezer.
  - The selected row is tinted, not only its checkbox.
  - Shift selects a whole run of rows.
  - Columns have a fixed width: they no longer jump around when filtering.
- **Track rows are half as tall**, with 13 px text instead of 11. Through a
  style clash they inherited the height of release rows: an unfolded 12-track
  album took up almost the whole window.
- **Sentences use the reading font.** The note under the table, which is the
  most important advice on the screen (keep the ISRC, UPC and original date),
  was in mono, small caps and 10 px, like three-word labels. Same for the bar
  notes in steps 3 and 4.
- **Bulk select and clear can be undone.** "Clear selection" sits next to
  "Continue", and one extra click wiped out what had been picked by hand with no
  way back.
- **"Survey another artist" no longer throws the package away.** From step 4 it
  discarded a ZIP that had not been downloaded yet; now step 4 stays reachable
  until another catalog is surveyed.
- **"Cancel" looks like a button** while a long job runs. It was loose text at
  the far end of the line.

### Improved
- **More ISRCs, more UPCs and more records with a confirmed order.** Measured on
  seven real catalogs (1,221 tracks, 460 releases): tracks with an ISRC went
  from 91% to 97%, releases with a UPC from 93% to 97%, and records with a
  confirmed order from 77% to 89%. On the worst catalog, from 67% to 99% for
  ISRC and from 70% to 98% for UPC. No code that was already found changed.
  What did it, by weight:
  - **The version stated in the record's title applies to its tracks.** On the
    record "En Vivo En El Teatro Colonial", YouTube titles a track "Alma Mía"
    and Deezer "Alma Mía (En Vivo)". Compared title against title they were
    two different versions, and whole live and acoustic records ended up
    without a single code. Now what each side says, track and record, is put
    together. Not the other way round: if YouTube says "(Live)" and Deezer
    says it nowhere, it is the studio one.
  - **Records are also searched by their title**, not only in the artist's
    discography. A various-artists compilation is filed under "Various
    Artists" and sits in nobody's discography. To accept an album found this
    way, every track has to be credited to the artist.
  - **More ways to recognise the same release** when the date differs: YouTube
    showing almost the whole album (four tracks or more, and four out of
    five), or every track being there with the ISRC the match found. And a
    January 1st is compared by year: that is how YouTube loads records whose
    year is all that is known.
  - **Tie-breaks between releases with the same name**: by ISRC, by the label
    YouTube states, and leaving each one the album nobody else has taken. Two
    singles with the same title no longer end up with the same UPC.
  - **The track left over goes to the slot left over.** With almost the whole
    record placed beyond doubt, the last track is placed by its title even if
    the length differs, so the record can be ordered; its ISRC stays blank.
- What did not improve, and why: megamix cuts and records that are not on
  Deezer still have no code, because there is nowhere to take it from.
  MusicBrainz was tried and does not carry the artists used for measuring.

### Fixed
- **The app said an artist "is not on Deezer" while their profile was there,
  and brought no ISRC or UPC.** The match looked each track up in Deezer's
  search, which is text-based. If the artist is spelled differently on YouTube
  ("Q' Lokura" and "Q’Lokura"), or the search does not return the track among
  its first results, nothing showed up; with no track found there was no way to
  tell which profile was the artist's, and the comparison against their
  discography, which does not depend on the search, never ran. Now, when the
  match finds nothing, the profile is searched by name and checked against its
  top tracks: the one holding tracks from the channel, with the same title and
  length, is accepted, not the one that merely shares the name. With the
  profile, the codes come from its discography. Tested on two real catalogs
  with the search disabled entirely: from 0 tracks with an ISRC to 246 of 290
  and 210 of 220, and from 0 releases with a UPC to 27 of 31 and 26 of 42.
- **Deezer's exact search stopped working, and it was the first query for every
  track.** Its artist filter returns zero for any artist, including the example
  in its own documentation. The app already fell back to the free search, but
  spent half of its requests on the one that does not answer. The free search
  now goes first, with fifteen results instead of five: a track with a common
  title did not make it among those of other artists.
- **The notice no longer blames the source.** It said "it is not the app
  failing, the source does not have them", which was not always true.

### Added
- **The artist's Deezer link can be pasted.** When the app does not find the
  profile, the notice carries a field to paste it and look the codes up again
  with it. And when it does find it, it says which profile the codes came from
  and lets you change it, in case it picked a namesake. Looking up again costs
  no YouTube quota: the channel listing is the session's. It was requested by
  someone testing the app with an artist the app could not find.

## [1.3.4] — 2026-11-17

### Added
- **A button to check for updates**, at the foot of the window, next to the
  version number. The app does not update itself and nobody knew which version
  they were testing. Pressing it asks GitHub which is the latest published
  one: if it is yours, it says so; if there is a newer one, the same button
  opens the page to get it. It only checks when you press it.

## [1.3.3] — 2026-11-17

### Fixed
- **On a Mac, "Download" did nothing.** The app's own window on macOS drops
  downloads silently: the page asked for the package, the server delivered it
  and the "Save" dialog never opened. No error was shown. It was reported by
  the first person to use the app on a Mac, and reproduced on both CI Macs
  (Apple Silicon and Intel). Now, in that window, "Download" saves the package
  straight to the Downloads folder and shows where it went, with a button to
  reveal it. On Windows and Linux the download works as before, and the same
  way out sits below the button ("Did it not download? Save it to the
  Downloads folder") in case the window does not fetch the file.

### Added
- **Why Deezer did not answer.** When Deezer does not answer, the app said so
  but not what happened: an outage, a block or the request limit. The notice
  now carries what it answered ("HTTP 403", "timeout", the request limit),
  which is where the search starts.
- **Requests to Deezer carry the app's name**, instead of a generic program
  name, which is the first thing an automated-traffic filter stops.
- **A test of the real window.** `build/prueba_ventana.py` opens the native
  window, presses "Download" and checks the file arrives whole; it runs on the
  CI Macs, where nobody on the project can test by hand.

## [1.3.2] — 2026-11-17

### Fixed
- **A record is no longer verified against the wrong edition.** YouTube shows
  a record's title without its version: it calls the 31-track anniversary
  edition "Homework". The search for its best-known tracks lands on the
  original 16-track "Homework", so the record ended up with the original's
  UPC, 13 tracks without a position and an estimated order, while the
  anniversary edition came in separately, whole, as a release that "is only on
  Deezer". Now, when a record does not fit entirely in the album it was
  verified against, the discography is searched for the edition whose
  tracklist holds every track, each on a different position, and the record
  moves to that one: with its UPC, its order and the tracks YouTube did not
  show. If YouTube publishes the record's date, the edition has to share that
  date or have exactly the same tracks; and between a record and its edition,
  the one named as on YouTube wins. When the UPC comes from the tracklist and
  not from the date, the validation says so.
- **The same goes for records that could not be verified** because their
  Deezer title carries an addition ("… (Original Motion Picture Soundtrack)",
  "… (Radio Edit)"). On the second real catalog used for testing, records with
  a UPC went from 22 to 29 out of 42, and those with a confirmed order from 18
  to 22.
- **The same track with an addition in its title is no longer a "doubtful
  match".** On the soundtrack it is "Overture (From "TRON: Legacy"/Score)" and
  on its complete edition, "Overture": same ISRC, same length. It showed up as
  a rejection error, once per track.

### Added
- **The release date, when YouTube does not publish it.** On an old catalog,
  more than half of the records carry no date on YouTube, and the ingestion
  sheet left it to be filled in by hand. If the record is verified against a
  Deezer album by its UPC, it takes that album's date, and the validation says
  how many records took it from there. YouTube's date is never overwritten. On
  the test catalog, undated records went from 22 to 2.

## [1.3.1] — 2026-11-17

### Fixed
- **Two tracks with the same name no longer land on the same position.** A
  single may carry two "Radio Edit" tracks, 236 and 321 seconds long, which on
  Deezer are the "Short Radio Edit" and the "Radio Edit". The matcher places by
  title: it put both on position 2, called the order confirmed with a repeated
  number, and when completing the release it added from Deezer a track that
  was already there. They are now told apart by ISRC and length, and when there
  is nothing to go on the release keeps an estimated order: two tracks on the
  same position are never a confirmed order. This showed up while testing
  against a second real catalog.

## [1.3.0] — 2026-11-17

### Added
- **What is only on Deezer goes into the catalog.** The previous version said
  which recordings Deezer had that did not show up on YouTube, and they had to
  be added by hand. Now they come in on their own, with their ISRC, UPC and
  order. If the release is in the catalog and was missing a track, the track
  goes into the release in its place, provided the release was verified against
  Deezer and its order is confirmed. If the whole release did not show up, it
  is built from Deezer's tracklist, flagged "Deezer only" and **not selected by
  default**: its distributor is unknown, and it may be a collaboration that
  sits on another artist's channel. In that case it is credited to whoever
  Deezer credits, and the validation says so. On the catalog this was measured
  on, 3 tracks went into their releases and 6 releases came in separately, 4 of
  them collaborations.
- **A release comes out whole.** YouTube does not repeat a recording it already
  has on another release: of a fifty-track compilation it showed twelve, and
  the ingestion sheet came out with a twelve-track "album" numbered 2, 17, 18,
  19… When the release is verified against Deezer and its order is confirmed,
  what is missing from its tracklist goes in, in place. If the recording is on
  YouTube under another release, the track carries that video, which is where
  the reference audio comes from. It is not completed with another artist's
  tracks: a split release stays as it is, with a notice of what it lacks.
- **Releases verified by their tracklist.** A release was left with no UPC and
  an estimated order when each of its tracks was also on a compilation and
  Deezer's search returned the compilation. It is now looked up the other way
  round, in the discography: the album with the same name that holds all its
  tracks, by title and length. If the date matches too, it is the same release.
  If the date does not match but the tracklist is exactly the same, it is
  accepted and the validation says so, because it is usually the original date
  on one side and the digital edition's on the other. With two editions that
  fit equally, none is picked. On the catalog this was measured on, releases
  with a UPC went from 23 to 27 out of 31, and those with a confirmed order
  from 18 to 24 out of 28.
- **More ISRCs, without searching more.** The artist's discography is already
  fetched whole for the comparison, and it holds tracks that Deezer's text
  search had not returned. Tracks left without a code get the one from the
  discography when title, version and length agree, and only if that leaves a
  single code. On the catalog this was measured on, tracks without an ISRC went
  from 53 to 41; those still empty are cuts from a megamix, named like the song
  and a third as long.

### Fixed
- **On a catalog with more than 500 tracks, videos could be skipped.** YouTube
  search orders by day, not by second: the tracks of a release, published
  minutes apart, come back shuffled. When a pass was cut off partway through a
  day, the next one resumed from the time of the oldest video seen and skipped
  those from that same day that had not arrived yet. It now resumes from the end
  of that day. This showed up while recording real search answers for the tests.
- **A release with more than 25 tracks never had its order confirmed.** Deezer
  embeds only the first twenty-five tracks in the album record, and the order
  was built from that list: from track 26 on, nothing was placed. The whole list
  is now requested.
- **A title truncated by YouTube no longer leaves the release unordered.**
  YouTube cuts titles at a hundred characters. A six-song medley did not match
  Deezer's, stayed unplaced and was also reported missing when it was there. It
  is now recognised by its beginning and its length.
- **A compilation no longer floods the validation with repeated notices.** All
  its tracks are also on their original release, and there was one notice per
  track. It is now one per release, with the count.
- **The same track delivered by two distributors is no longer a "rejection
  error".** The matcher gives each track Deezer's ISRC when the length agrees
  within four seconds, but the validation demanded three between two tracks
  sharing a code: it flagged as an error what the matcher itself had accepted.
  With the same title and up to eight seconds apart it is now a notice, which
  says it is usually the same recording with a different trim and sometimes a
  re-recording. Beyond that, or with another title, it is still an error. On
  the catalog this was measured on, errors went from 9 to 1.
- **A title typed slightly differently no longer makes two recordings.** "La
  Llamada Del Amor" on one release and "La Llamada de Amor" on another, with
  the same length and ISRC, are the same track. Not when the version or a
  number changes: "Part 1" and "Part 2" are still two.
- **The same release at two distributors is recognised even when the titles do
  not match.** "Las 50 Mejores Canciones…" from one and "Los 50 Mejores
  Canciones…" from the other were the same release, with the same UPC, and
  nothing was said. They are now tied by the Deezer album their tracks were
  placed on, and if both are selected the error says what to do: migrate just
  one.
- **A release spelled with different capitalisation on two tracks was
  completed twice.** For grouping they were the same release, but for
  completing it they were two, and the release could come out with repeated
  positions.

### Changed
- **If the comparison against Deezer fails, the catalog is not lost.** It was
  already listed and it cost quota: on Deezer data in a shape that was not
  foreseen, the app carries on with what YouTube gave and the log says so.
- **The notice about what Deezer has on top is shorter.** With three notices
  above it, the release table fell below the first screen. The essentials stay
  in view and the detail moves inside "Show which".
- The README screenshots show what a freshly surveyed catalog looks like today:
  listed through search, with the quota it used and what was added from Deezer.

### For developers
- **Listing through search has its recorded contract.** What YouTube answers
  today for a Topic channel (the uploads list that does not exist and one page
  of search) is in `tests/fixtures/`, recorded with
  `python build/grabar_fixtures.py --youtube-busqueda`. Until now that path was
  only tested against hand-written answers.
- **The cancellation test no longer depends on luck.** Its "slow Deezer" did
  not wait at all, because another fixture in the same file disables
  `time.sleep`, and whether any request was left unsent depended on how the
  threads were scheduled. It failed the first time this version was built,
  with nothing broken, which is why it was published from a later commit than
  the one first tagged.

## [1.2.0] — 2026-11-16

### Added
- **The app says what the catalog is missing.** YouTube search does not
  guarantee a full listing and does not say when it falls short, so what was
  surveyed is compared against the artist's discography on Deezer. The artist
  comes from the albums already verified as releases of the catalog, not from
  searching the name, which is how you end up with a namesake's discography.
  The catalog screen, the validation and the ZIP report say which recordings
  Deezer has that did not show up: those on releases that are in the catalog,
  flagged on each release, and the releases that did not show up, with their
  UPC. On the catalog this was measured on there were 26. They are not added to
  the package, because their distributor is not known.
- **The app says how it listed the catalog and how much quota it used.**
  Through search, every fifty tracks cost 100 of the 10,000 daily units, a
  hundred times more than before: a 290-track catalog used 607. The number is
  on screen and in the report, and the key help no longer says a channel costs
  "one per 25 songs".
- **Surveying the same channel again no longer spends quota again.** The app
  tells you to survey again when the codes were not requested or when Deezer
  did not answer, and neither has anything to do with YouTube: each retry paid
  for the whole listing again. Now what YouTube answered stays in memory for an
  hour, never written to disk, and the retry reuses it. The screen says so, and
  has "List it again" for when you know the channel changed.
- **If the quota runs out halfway through the listing, what was already fetched
  is not lost.** The catalog is shown flagged as incomplete, with the button to
  add your own key, instead of failing outright after spending the quota.
- **There is somewhere to ask a question**: an "A question" issue template,
  for what is neither a bug nor an idea ("does it work with my
  distributor?"). With blank issues turned off, there was nowhere for it.
- **The app explains the number one rule of a migration**: keeping the ISRC,
  the UPC and the original date is what joins each new release to the one
  already in stores, with its plays and playlists, and taking the catalog down
  at the old distributor comes only once the new one is live. The catalog
  screen says it, so does a "What comes next" list on the final screen and a
  new section of the ZIP's READ ME, with what to ask your current distributor
  for.
- **The catalog screen says why codes are missing**: whether they were not
  requested, the artist is not on Deezer (in those words, as PRODUCT.md asks)
  or Deezer did not answer. All three used to look like "ISRC 0 of 27".
- **"If something does not work" in the README**, with the diagnostic command
  for each system and each way of installing.
- **"Only those with something to fill in" filter** on the step 2 table: it
  keeps releases with no UPC, missing ISRCs or an unconfirmed order. In a big
  catalog, "what am I missing?" used to be answered by scrolling.
- If Deezer did not answer, the log says so. Before, it looked the same as "no
  codes for this artist".
- **The ingestion sheet also comes in Excel**, `_Ingestion sheet.xlsx`, with
  the same rows as the CSV, every cell as text and what is missing
  highlighted. The CSV does not survive going through Excel: the UPC loses its
  leading zero and turns into scientific notation, `3:20` is read as a time and,
  with some regional settings, everything falls into one column. The READ ME
  says so, and also names the fields a distributor may ask for that the sheet
  does not carry because they do not come from anywhere public.
- **The ingestion sheet carries the credits YouTube publishes.** Each Art
  Track says who composed, wrote the lyrics and produced the song, when the
  original distributor sent it, and the sheet marked it as impossible to get.
  In real data, 46 of 50 songs had a composer. They now go in `Composer`,
  `Lyricist`, `Producer` and `Publisher`, and what is missing is still to be
  filled in.
- Each song's artist is the one YouTube names, and the others go in the new
  `Additional Artists` column. Before, every song came out under the channel's
  name and the featured artists were lost. If the channel's artist is not a
  song's main artist, the validation warns to check who controls that master.
- **Track and disc numbers are the real ones when Deezer has the album.** The
  app already downloaded the tracklist and threw it away, and the sheet carried
  the order estimated from the upload date with no mark at all. Now, if the
  Deezer album was verified as the same release, each song takes its position
  and disc. Otherwise the order is still estimated and the sheet's
  `Track Order` column says so. On real data, a 22-song double album keeps its
  two discs, and two songs Deezer places on the same record stop showing up as
  two releases.
- The ingestion sheet has an `Original Release Date` column, with the same
  real date as `Release Date`, because each distributor asks for it in one of
  the two. The READ ME explains which one to use if the new distributor asks
  for a different go-live date.
- The link field also takes a bare `UC…` ID, `/user/` and `/c/` links, and
  the link of any of the artist's songs (`watch?v=`, `youtu.be`, `/shorts/`,
  YouTube Music): the app looks up the channel that uploaded it, for one unit of
  quota.

### Fixed
- **The app could not survey any Topic channel.** Between late September and
  November 2026 YouTube stopped publishing the uploads list of Topic channels:
  the API answers that the list does not exist, although the tracks are still
  there. As that was the only way the app listed a channel, every survey ended
  in "YouTube answered with an error (404)". Now, if the list is gone, the
  channel is listed through YouTube search, page by page and past its cap of
  about five hundred results. If YouTube publishes the list again, the app uses
  it on its own.
- **Releases without the "Provided to YouTube by" line were dropped** as if
  they were music videos. They are old deliveries, with the same
  YouTube-generated description but without that first line: on the catalog
  where this was found they were two whole albums, seventeen tracks. They now
  come in, with their album, ℗, date and credits, and with the distributor left
  empty, which is what YouTube says about them. The distributor filter has a
  box to show them.
- **Pasting a regular channel did not switch to the Topic** when the Topic had
  no uploads list, which today is always.
- **A request rejected without reading its body dropped the connection**
  instead of answering. When the local server rejects a request that comes
  chunked or is over the size limit, what the client sent is left unread, and
  closing like that aborts the connection: on Windows, one time in six the
  client got "connection aborted" instead of the 400 with the reason. The
  server now finishes answering and discards what keeps arriving, for a short,
  bounded while, before closing. It was also the cause of a test that failed at
  random.
- **On Mac the app could not talk to YouTube**: the .app did not find the
  system certificates and every request failed with `CERTIFICATE_VERIFY_FAILED`,
  both when surveying and when testing your own key. It now uses `certifi`'s,
  bundled inside, when the system has none. And if a certificate is still
  rejected (an antivirus or an office network), the message says so instead of
  pointing at the internet connection or blaming the key.
- **With Tidal connected, an album song could end up with the single's
  number and UPC, and the order marked as confirmed.** The ISRC index kept a
  single appearance of each recording, the one from the last release
  processed, and singles are processed after albums. It now keeps them all,
  picks the Tidal release that is the product (by UPC, or the one that has all
  its songs and the closest size) and takes the number, disc and UPC only from
  that one. The sheet says "confirmed (Tidal)" only in that case.
- **Closing the app in the browser really closes it.** Closing the tab told
  nobody and the binary has no console, so a server kept running forever, one
  more per double click. Now the page sends a heartbeat every 15 seconds and
  the app ends on its own about three minutes after the last one, unless a job
  is running, and without closing because the machine was suspended.
- **Closing the window in the middle of a job asks first**, instead of losing
  the survey or the package without warning.
- **The package could not be downloaded from the app.** The "Download" button
  was a direct link to the API, and a link cannot send the header with the
  session token, so the server turned it down. It had been like that since the
  first public version, and the native window also had downloads switched off.
  The button now asks first for a single-use ticket, which expires in a minute
  and can only be obtained with the token, and the download works in the window
  and in the browser without loosening any of the three defenses.
- **Claims that could not be backed**: the validation "flags what is
  usually" rejected, not "what will be rejected"; ISRCs and UPCs are "the ones
  that can be recovered from Deezer"; gone are "nearly every distributor",
  "the same stance as yt-dlp" and the quota of "around 500 catalogs a day",
  which came from no calculation. The interface now says what each survey
  costs.
- **The Mac `.app` is no longer presented as the recommended one**: it has
  never been opened on a real Mac, and the README and the Mac guide, which now
  mention it, say so. Same with the `.deb`, checked by structure and never
  installed. The tested one is the standalone executable, which CI starts on
  every build.
- **The `.deb` command no longer names version 1.0.2**, which no longer
  exists.
- **The README says what happens with MusicBrainz**, which the terms name:
  there is a fallback in the code, switched off, and nothing is sent to it
  today.
- **The provenance attestation is described as it is**: conditional on the
  repository being public, and not stopping the release if it fails.
  SECURITY.md and the README presented it as guaranteed.
- **Tidal's FLAC is no longer presented as "the master".** It is the
  lossless copy the platform streams, fine for delivery when there is nothing
  else, but it can have a lower resolution than the studio master.
- **The instruction to install ffmpeg is the one for your system.** `winget`
  in PowerShell was offered on Mac and Linux too.
- **Less jargon and no unbacked promises**: gone are "origin token" and "DRM",
  the instruction to open the app with `--diagnostico` (which cannot be
  followed with a double click) and the "We will tell you when it is ready",
  which had no notification behind it. ISRC and UPC are defined where they are
  asked for.
- **The table header and the "Continue" bar stay put.** The header stopped
  being sticky because of a horizontal scroll on its container, and with five
  hundred rows "Continue" sat at the very end.
- **Picked releases the filter hides are pointed out.** They do not go into
  the package, because what goes out is what is picked among what is shown,
  and the bar now says so with a "Show all" next to it.
- **Unticking every distributor no longer shows everything**: it shows
  nothing, and the notice says none is ticked instead of talking about years.
- **In the light theme, the main button could not be seen**: it was bone on a
  bone card, 1 to 1. In light it is now graphite, which is what contrasts most.
- **Field and checkbox borders are visible.** They were 1.3 to 1 against their
  background, and with low vision the link field and the table checkboxes could
  not be told apart. They are now 3.6 to 4.7, above the 3 to 1 WCAG asks for,
  and a test measures it on the real colors in both themes.
- **Focus is not lost.** Opening a product's detail or going back to a step
  with the keyboard sent focus to the top of the page; now it stays on the
  control, and on every screen change it goes to the new heading.
- **Errors are announced** to screen readers, and the ES and EN buttons have a
  name ("Español", "English") instead of being read as syllables.
- **The pasted link no longer disappears.** Every time the screen was redrawn
  the field came back empty: if the survey failed, the error sat under a blank
  field and you could not see what you had pasted. Same with the codes
  checkbox, which always came back ticked.
- **Loading your own key clears the quota-exhausted banner**, which was
  exactly what you were fixing, and the screen goes back to the top.
- **Cancelling the package build is no longer shown as a failure.** It used to
  appear in red, under "Could not build it"; now it goes back to step 3 with
  your selection intact and a notice saying it was cancelled.
- **The window footer clears when a job ends.** It kept saying "Cover 3 of 4"
  about something that had already finished.
- **The key is pasted in plain view**, so you can see whether all of it went
  in, and "Checking" has its animated indicator: it used a class that did not
  exist.
- With the app in English, job progress and the audio module's log were still
  in Spanish ("Listo.", "Preparando", "productos encontrados", "tracks por
  YouTube"). They now come from the catalog, and a test that reads the code
  stops text from being written outside it again.
- Plurals were missing: with a single release it read "1 releases picked, 1
  tracks". Each step's summaries were rewritten so they agree, and figures use
  the language's format.
- The header spelled the app's name differently from everywhere else ("Catalog
  migrator" against "Catalog Migrator").
- With two windows open, if another artist was surveyed in one, the other built
  that artist's package with the releases it had picked from the previous one.
  The catalog now has an identifier and the server refuses it with a warning.
- Cancelling the package halfway through the audio downloads left several GB in
  the temporary folder until the next day, and a new package left the previous
  one's ZIP behind. Both are now removed right away.
- A request with no releases picked built the package of the whole catalog. The
  interface does not send it that way, but it is now an error.
- **"Cancel" took tens of seconds to respond during the code lookup**, and the
  bar stayed stuck at 55%. With 600 songs it measured 24 seconds, and meanwhile
  the app refused a new survey as "job in progress". The Deezer lookup, the
  video listing and the metadata now report progress at every step, and
  cancelling stops there. Building the package goes by stages (covers, audio,
  ZIP) instead of sitting at 85% during the longest phase.
- A `Retry-After` with a date brought the whole survey down, with the YouTube
  quota already spent.
- Deezer retried any error six times, with waits, including "no data", which is
  permanent: nine seconds lost per request. It now retries only the rate limit
  and a busy service, with growing waits. YouTube also retries its rate limit,
  which used to stop on the spot.
- "(En Vivo)" and "(Live Session)" showed up as YouTube text carried into
  the title, and they are part of a version's real title. Meanwhile "(Audio)",
  "(Letra)", "[MV]" or "(Videoclip Oficial)" slipped through, and the
  release title was not checked.
- The same UPC written with 12 and with 13 digits was not caught as a duplicate,
  an all-zeros UPC passed as valid, and the ISRC was exported with whatever
  dashes or lowercase it came with.
- **The Label column carried the whole ℗ line, license included**: "Small
  Label under exclusive license to Warner". It is now the holder, without the
  license, and real lines with more than one ℗ no longer give "℗ Distributed
  exclusively by…". The P Line, on the other hand, goes whole and exactly as
  the original distributor published it; before, it was built from the release
  year, and a 2023 edition with ℗ 2013 recordings came out with a ℗ that is not
  the real one.
- `Territories` was fixed to `Worldwide` and `Disc Number` to 1. Both were
  made up: a catalog licensed for one region was opened to the world, and a
  double album came out entirely on the first disc. They are now to be filled
  in when not known.
- Two releases with the same title but released years apart (the original and
  its anniversary edition) got crossed: the new edition's songs took the
  original's UPC and tracklist. The date now has to match too.
- **A release could come out split into two, or two releases merged into
  one.** Songs were grouped by album and ℗ year, and that year belongs to each
  recording: a record's anniversary edition, with original ℗ 2013 songs and new
  ℗ 2023 ones released the same day, came out as two releases with the same UPC.
  And the same album delivered by two distributors was merged into one with the
  tracks duplicated. A release is now built by album, distributor and release
  date, its year is the release year, and if the same record is at two
  distributors there is a warning, which is what happens halfway through a
  migration. On fifty real songs, the fifteen releases of before became eleven,
  each one a release that exists.
- **The ingestion sheet named files that were not in the ZIP.** The audio
  column carried the temporary file's name (`tidal_998877.flac`) while the ZIP
  called it `01 - Song.flac`, and the cover column said `portada.jpg` even when
  in English the file was `cover.jpg`, or when no covers had been asked for. In
  a bulk upload the distributor matches each row with its file by that name, so
  it found none. The sheet, the spreadsheets and the ZIP now take the name from
  the same place, with the path inside the package, and what was not included
  stays empty.
- **A single could end up with the album's UPC, and with its cover.** Deezer
  finds the recording, which is on the single, on the album and on every
  compilation, and the UPC of any of them landed on the release without checking
  it was the same one. Since the cover is looked up by UPC first, it also
  downloaded the other one's artwork. The UPC is now accepted only if the Deezer
  album is this release; otherwise it stays blank and the validation says where
  it was found. On fifty real songs, the seven that get dropped are all from
  another release (a single against the album, the standard edition against the
  anniversary one). It also warns when the tracks of one release bring different
  UPCs.
- **The release date in the ingestion sheet was the YouTube upload date.**
  For back catalog that can be decades off: in real data, a 2001 song shows as
  uploaded in 2024, and the migrated release went out with that date. When it
  was missing, a January 1st was also built from the year, which is making the
  value up. The date YouTube publishes for every song, in "Released on:", is
  used now, and if it is not there the field stays as `<<COMPLETAR>>`.
- **An `@handle` with an accent or an ñ could survey another artist's
  catalog.** The browser copies `youtube.com/@pe%C3%B1a`, encoded, and the app
  stopped at the `%`: it asked for `@pe`, and if that channel existed it surveyed
  it without any error. The link is now decoded before reading it.
- **A live version, a remix or a remaster took the studio version's ISRC.**
  Before searching Deezer, the app stripped from the title exactly what says
  which version it is: "Song (Live)" became "Song", matched the studio one one
  hundred percent and took its code, with high confidence, even with the live
  version among the results. Now only what comes from YouTube is cleaned, a
  candidate of another version is dropped, and if there is none of the same
  version the code stays blank. The same for covers: a live album no longer gets
  the studio one's cover.
- The "medium" confidence of a code did not look at the length, and a Deezer
  result with no artist counted as the same artist.
- **The validation asked to "fix" an ISRC that was right.** The same
  recording on the single and on the album carries the same ISRC, as it should,
  but the app flagged it as an error and the package stopped being fit. The
  obvious way out was to ask for a new code, which splits the recording's
  history. It is now a warning that says to keep it. It is still an error when
  repeated within one release, and it becomes one on its own when the same code
  shows up on two recordings that do not look like the same one, because it
  almost certainly came from a wrong match.
- **A release could overwrite another one's files when the ZIP was unpacked.**
  Two singles with the same title and year and no UPC, two titles that only
  differ after the sixtieth character, or titles in a non-Latin script, which all
  become "Sin titulo" when turned into ASCII, ended up in the same folder: one's
  cover and spreadsheet replaced the other's. Each release now gets its own
  folder, with `(2)` when needed.
- Paths inside the ZIP could go past the 260 characters Windows allows, and
  "Extract all" failed on the machine of whoever received the delivery. There is
  now a cap for the whole path, taken out of the song title without ever
  touching the track number or the lossy audio mark.
- The UPC went into the folder name as is. Only its digits go in now, and the
  build refuses to write an entry that would land outside the package folder.
- **Three inputs coming from outside could execute something.**
  - yt-dlp read a `yt-dlp.conf` from the folder the app was opened from, which
    for the portable executable is usually Downloads, and a planted `--exec`
    there ran whatever it said. It is now called with `--ignore-config`, in the
    job's own folder, and never looked up in the working folder.
  - A title, label or artist starting with `=` went into the spreadsheets as a
    live formula, and as is into the ingestion sheet. In the spreadsheets it is
    now plain text. In the sheet it gets a leading apostrophe only when it
    really looks like a formula, so a release called "+" or "-Intro-" is left
    alone, and the validation warns every time a value was changed.
  - The cover was downloaded from whatever URL iTunes sent, unchecked: with
    `file:///` a file on disk was read and ended up in the ZIP. It is now only
    downloaded from Apple's CDN, over HTTPS and with a size cap.
- The full variant ships yt-dlp inside, but the download looked for it as a
  separate program: on a machine without yt-dlp installed it said it could fetch
  the reference audio and failed when it tried. It now uses the one it ships.

### Changed
- **Each release's notes start with which one to download**, and then say
  what changed for whoever uses the app. The internal part (tests, CI, types)
  goes in the CHANGELOG's "For developers" section, and in the release it
  stays folded at the end. In 1.1.0 it was a hundred lines about pytest and
  pyright before saying what to download.
- **The README starts with what matters to whoever migrates**: the promise
  in one line (switch distributors without losing the codes), who it is for
  and who it is not for, and a direct download for each system, which used to
  be a line to a page with thirty files. It adds frequently asked questions
  (does it work with my distributor?, do I need to code?, is it legal?) and
  sets off with a rule the part for whoever wants to touch the code.
- The yt-dlp floor goes up to 2024.07.01, which leaves out the versions with
  CVE-2024-38519.
- **The YouTube key travels in a header, not in the URL.** No error message
  showed it today, but any that quoted the URL would have carried it along: now
  it is not there. It was checked against the real API that Google accepts it
  the same way and that a bad key still gives the same warning.
- The config folder and file, where the key the user loads lives, are created
  closed from the start. Before, the permission was closed afterwards, and on a
  machine with several users there was a window in which others could read it.
- **The local server adds four reinforcements, without touching the three
  defenses.** No other page can put the app in an iframe (`frame-ancestors`,
  `X-Frame-Options`, COOP and CORP). A request the browser marks as made by
  another site is refused even with the token. A request body is only
  interpreted after passing Host, token and origin, and one that cannot be read
  whole closes the connection instead of polluting the next request. And a token
  with odd characters or a path on another drive gives 403 and 404, not an
  internal error with the exception's text.
- **The validation stops promising what it does not look at.** "No errors:
  the catalog has nothing that would cause a rejection" read as "ready to
  load", with unfilled fields, lossy audio and doubtful codes inside. It now
  says "no format errors", makes clear it is not a guarantee, and the report
  always lists what it does not check (text and logos on the cover, what your
  current distributor has on record, each one's rules). It adds warnings for
  medium-confidence ISRCs, reference-only audio, grayscale, palette or
  transparent covers, and the fields no public source has. The READ ME and the
  README say "usually reject" instead of "reject".

### For developers
- The "An idea" template set a label the repository does not have, and
  GitHub dropped it without saying so; it now uses `enhancement`, and a test
  checks that each template names only labels that exist.
- **Launch material prepared, not published**: the 1280×640 social image
  (`docs/redes/`, built with `python build/imagen_redes.py` from the app's
  tokens and logo), a GitHub Pages page in `docs/` in both languages, with no
  scripts or outside resources, and in
  [docs/LANZAMIENTO.en.md](docs/LANZAMIENTO.en.md) the proposed description
  and topics, the texts for each channel and what is left to publish it.
- **Out with what said nothing**: `cobertura_metadata` and `topic_sugerido`
  had been constants ever since the survey filters out what is not a release,
  and the interface branch that used them (with its button and four texts)
  never ran; `units` was read by no one and underestimated the cost. The test
  doubles that made those values up no longer carry them.
- **DESIGN.md and the tokens say the same thing**: the header drops the blur
  §9 forbids, seven unused tokens are gone, and the "worst text pair", which
  was written with three different numbers, is a single one (4.7 in dark and
  5.1 in light, a state over its fill) and a test measures it on `colors.css`.
- `pyproject.toml` with a description in both languages, `keywords` and the
  URL keys tools recognize, and without the comments from the old repo (the
  version "in `app/server.py`", an ignore for a file no longer at the root).
- **A written threat model**, in [docs/AMENAZAS.en.md](docs/AMENAZAS.en.md)
  and in Spanish: what the app protects, from whom, with which defense and
  which test covers it, and what is left out on purpose (for instance, that a
  local process of the same user can read the token, just like the key).
- **The interface has tests**, in `tests/js/`, which load the real `app.js`
  without a browser and check, among other things, that a YouTube title with
  HTML inside reaches the screen escaped. It is the only barrier between what
  comes from outside and what gets drawn, and nothing tested it until now. They
  run with `node --test`, and `pytest` launches them by itself if Node is
  installed.
- **Tests against real YouTube Data API responses.** Until now only Deezer
  and iTunes had recorded responses; the full survey, pagination and
  description parsing were not tested against what YouTube really returns, and
  that is where several of the errors this cycle found lived.
  `build/grabar_fixtures.py --youtube` records them with the key in a header and
  refuses to save if it finds the key anywhere. Tests are added for the server
  routes that had none, and the coverage threshold goes up from 58% to 75%,
  with 78% measured.
- `docs/AUDITORIA-2.md` and `docs/MEJORAS-2.md`, the diagnosis of the second
  improvement cycle and the backlog that comes out of it. This time the
  repository was looked at from six separate angles (music industry,
  distribution and metadata, software, interface, security and outreach), each
  on its own, following the rubric in `docs/BRIEF-AUTOMEJORA.md`.
- **SECURITY.md and the server name the three defenses.** They said "two"
  and did not mention the CSP, so someone wanting to report did not know that
  getting around it is in scope.
- **The valid host list no longer carries an entry that never matches** (a
  bare `::1`), and a test checks that each one can be reached.
- **The survey contract got two things wrong**: distributors were declared
  as numbers when one field carries the title of the most viewed track, and
  the code stats as "anything". The test doubles copied that incomplete shape
  and now have the real one.
- "One job at a time" was checked and registered separately, and two
  simultaneous requests (a slow double click, two windows) could both get
  through. Both things now happen together.
- The README screenshots showed version 1.0.1 in the footer while the app was
  already 1.1.0. They were regenerated in both languages, and their sample text
  now comes from the same catalog the app uses: written by hand, it had drifted
  (a message without accents, and a missing UPC shown as an error when the
  validation gives it as a warning).
- `build/capturas.py` sometimes ended with `Fatal Python error` even when the
  screenshots came out fine. A server thread was still writing Chrome's closed
  connection while the program shut down. The app's server now stays quiet about
  client disconnects, which are not its error, and the script waits for its
  threads before exiting.
- **pyright turns on 34 `strict` rules**, the ones the code already meets, so
  that from now on they cannot be broken without CI saying so. Getting there
  meant giving a contract to the functions that returned loose dictionaries
  (the Apple cover, the filter options, the finished package, the result of
  `migrar()`, the Deezer matching stats), and one test per function compares
  what it really returns against its contract. `pyproject.toml` says which
  rules are missing and why.
- **CI grants write permission only to the step that publishes the
  release.** Before, the eight build jobs had it too, and they install
  packages from PyPI: a compromised one would have received a token able to
  write to the repository. And GitHub actions are pinned by commit SHA instead
  of by a tag, which whoever controls the action can move.
- Dependabot proposes pip and action updates, and a new job runs `pip-audit` on
  everything shipped inside the executables. PyInstaller and pyright are
  pinned, every job has a timeout, and the build's tests run without the
  YouTube key in the environment.
- The key check also goes through the whole git history, in CI: a key that went
  into one commit and out in the next is no longer in any file, but it is still
  in every clone.

## [1.1.0] — 2026-09-22

### Changed
- **The test suite runs on pytest.** The ten files were scripts with a `main()`
  and a list of strings, and `pytest -q` collected none of them: it exited
  successfully having run nothing. They are now 267 real tests, with
  `tests/conftest.py`, shared fixtures for the sample catalog, and the language
  pinned in a single place.
- **A single list of tests.** It was written three times, in `build/build.py`,
  in the CI workflow and in the README, so a new test meant remembering three
  places, and one forgotten in `build.py` did not block a release. It now comes
  from `testpaths` in `pyproject.toml`.
- CI runs one test step instead of eleven, and `build/build.py` runs the same
  suite before packaging. If pytest collects nothing, the build aborts.

### Added
- CI runs the tests on Python 3.13 and 3.14. The binary is built with 3.13 and
  the code is written on 3.14, and nothing covered that gap.
- `BLE` in ruff: every `except Exception` has to be justified. There were
  thirty-four and only thirteen had a note, which silenced nothing anyway because
  the rule was off.
- **macOS gets an `.app` and Linux a `.deb`.** Until now both were published as
  a bare executable, which on macOS means four Terminal commands and on Linux
  shows up in no menu at all. The `.app` is dragged to Applications and lands in
  Launchpad; the `.deb` installs with `apt`, lands in the menu with its icon, and
  uninstalls like any package. Both are still unsigned, which is a different
  thing and costs money.
- **The engine is a package, `migrador`, and lives in `src/`.** The ten modules
  were loose in the root and every file set up `sys.path` by hand. Now `app/`
  consumes the package and that arrow points one way, so the core is tested
  without starting a server. The launchers moved to `scripts/`, and
  `pyproject.toml` declares the `[app]`, `[audio]` and `[dev]` extras, which a
  test checks against the `requirements-*.txt` files so they cannot drift apart.
- **Each release's notes come out of the CHANGELOG.** They used to be 125 lines
  written by hand inside the workflow, in two languages, and they did not say
  what had changed: the CHANGELOG existed and nobody read it when publishing.
  They are now built by `build/notas_release.py`, which also aborts if the
  CHANGELOG has no entry for the version being tagged.
- **Contract tests against real Deezer and iTunes responses.** Hand-written
  doubles prove the code is consistent with itself, not that it understands what
  the APIs return. There are now seven recorded responses in `tests/fixtures/`,
  with their URL and date, and the tests run the real client against them. They
  still touch no network.
- `texto.py`, with a single implementation of text normalization and safe file
  names. They were written six times across five modules, nearly identical but
  not quite.
- `CONTRIBUTING` and issue templates, in both languages. The six rules that are
  not up for negotiation (the three defenses, no frameworks, never invent
  metadata, the key stays out of the repository, every string translated and an
  honest README) lived in the maintainer's head and are now written down.
- **The contract between modules is written down, in `contratos.py`.** What
  the survey returns and what products, validation, artwork and packaging consume
  no longer lives in the docstrings. They are TypedDicts, so they do not exist at
  runtime and the program runs the same, but pyright checks them. The
  orchestrator contract test no longer repeats the keys by hand: it reads them
  from there.
- **The linter, the formatter and the type checker run on their own.**
  `pre-commit` runs ruff and an API-key check before every commit, and CI adds
  `ruff format --check` and `pyright`, which today runs at zero errors. The key
  check is a single script, `build/sin_claves.py`, shared between the hook and CI.
- **The CSP has a test.** Of the three local-server defenses it was the only one
  without one, and it is a loose string inside a method, so loosening it broke
  nothing. It now checks that the header is intact, that no directive opens an
  external origin, that inline scripts stay forbidden, and that the page itself
  does not break its own policy.
- **Coverage with a threshold.** `pytest -q --cov` measures the app and fails if
  it drops below the threshold in `pyproject.toml`. The threshold is set where
  we are, not where we would like to be.
- `requirements-dev.txt` with the developer tooling.
- `docs/AUDITORIA.md` and `docs/MEJORAS.md`, the repository diagnosis and the
  backlog that comes out of it.

### Fixed
- The version check in `build/build.py` asked for Python 3.9 while the project
  declares 3.13. Building with 3.9 passed the check and failed afterwards, inside
  the package. The floor is now read from `requires-python`, where it was written
  correctly.
- The YouTube Data API error parser caught any exception at all. It now names the
  four that navigating a JSON can raise, so a bug of our own there stops being
  swallowed.
- Coverage listed the modules by name, so moving one silently dropped it from
  the measurement and the percentage went up without anyone writing a test. It is
  now measured by folder.
- **An artist spelled with an accent did not find the same one spelled without
  it on Tidal.** The normalization the audio module used did not strip accents,
  unlike the other two, and with no exact match the search fell back to whatever
  Tidal returned first.
- A product's folder name could end in a dot when the title was long and the
  truncation landed there. Windows does not accept that name, and the error only
  showed up when unzipping, on somebody else's machine.
- The README had an image with no blank line before it, which split the "How it's
  built" list in two. The English version was fine.
- The docstring in `build/capturas.py` said the README screenshots come out in the
  light theme, while the code has been generating them in dark since that became
  the theme the app opens in.
- When surveying a channel that is not a Topic, the app switches to the
  artist's Topic. If YouTube returned the uploads playlist but not the channel
  title, the switch happened anyway and the whole catalog ended up credited to
  nobody. Both are now required.
- `relevar_core.py` used `urllib.error` without ever importing it. It worked by
  accident, because `urllib.request` imports it internally, but any change to
  that standard-library detail would have broken YouTube error handling with no
  warning. pyright found it.

## [1.0.2] — 2026-09-21

### Added
- **The app is in Spanish and English, all of it**: the interface, the survey
  log, the error messages, and also what gets downloaded (the names of the files
  inside the ZIP, the spreadsheet headers and the validation report). The
  Windows installer asks for the language on its first screen, and it can be
  switched any time from the selector in the header.
- `SECURITY.md` with what is in scope and what is not, and where to report
  privately.
- The linter (`ruff`) runs in CI before the tests, configured in
  `pyproject.toml`.
- CI **runs the executable** it is about to publish, on all four platforms, and
  fails the build if it does not get to serve the app. Binaries used to be
  published without anyone ever having run them.

### Fixed
- **The executable for Intel Macs was missing.** Only one was compiled, on an
  Apple Silicon runner, and it was published under the name "macos": on an Intel
  Mac it does not start. Both are now published, `macos-apple-silicon` and
  `macos-intel`, and there is a [macOS install guide](docs/INSTALAR-MAC.en.md).
- The browser in app mode was not looked up in `~/Applications`, where on a Mac
  it is just as common to have it installed.
- The artwork progress bar froze at 5 % with the app in English: it was being
  inferred from the log text with a Spanish regular expression. Progress now
  travels through a callback and nothing is parsed.
- The step 3 title band overflowed its card by 24 px on each side.
- Numbers were always formatted with the Spanish convention, so English read
  "7.000 plays" where it should say "7,000".
- One translation key was defined twice: Python silently keeps the last one, and
  the English app said "products" where the rest of the interface says
  "releases".

### Changed
- The tests live in `tests/`, and the product and design decisions in `docs/`.
- The interface audit's working material left the repository: it was the
  process, not the product.

## [1.0.1] — 2026-09-15

### Changed
- Full interface redesign: it stopped reading as a stacked document and became
  an application with its four steps in view, on the brand palette (graphite,
  bone and the teal ramp).
- The logotype, in the header and in the executable's icon.
- The distributor classification was removed: it was a list that aged by itself
  and added nothing to a migration.

### Fixed
- Packaging still asked for the old typefaces and failed to build.
- DistroKid's numeric label was being read as the release year.

## [1.0.0] — 2026-09-14

First public version.

- Survey of an artist's catalog from their YouTube channel (Topic, official
  channel or `@handle`).
- **ISRC** and **UPC** through Deezer, no key and no cost.
- Artwork through the iTunes Search API, reporting the resolution Apple returned
  and not the one that was requested.
- **Pre-delivery validation** that separates what the distributor rejects from
  what merely deserves a look.
- **Ingestion sheet** in CSV with the standard columns, and whatever cannot come
  from public sources marked `<<COMPLETAR>>`.
- ZIP with one folder per release.
- **Optional** audio module, off by default: lossless FLAC with the user's own
  paid Tidal account, and lossy reference from YouTube, every file labeled by
  what it actually is.
- Executables for Windows, macOS and Linux compiled in GitHub Actions, with
  SHA256 and a build provenance attestation.

[1.3.5]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.5
[1.3.4]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.4
[1.3.3]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.3
[1.3.2]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.2
[1.3.1]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.1
[1.3.0]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.3.0
[1.2.0]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.2.0
[1.1.0]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.1.0
[1.0.2]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.0.2
[1.0.1]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.0.1
[1.0.0]: https://github.com/joacogoliver-debug/catalog-migrator/releases/tag/v1.0.0
