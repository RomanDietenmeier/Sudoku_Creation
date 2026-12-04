# Plan: Das vollständige Sudoku-Lernheft (DIN A5, Typst)

Stand: 04.12.2026. Hintergründe, Didaktik und Quellen stehen in [../CLAUDE.md](../CLAUDE.md).

## Phase 0 – erledigt (04.12.2026)
Gewünscht war ein A5-Heft wie die Buchreferenz, aber als sympathisches Aufgabenheft: kurze Erklärungen, sofort ein Quiz, kleine Sudokus mit ausgegrauten Bereichen, alles in Typst. Phase 0 sollte das Fundament und eine Probe-Lektion liefern.

Umgesetzt wurde:
- **Recherche** zu Buchreferenz, Didaktik, Lern-Apps und Typst;
- **Werkzeuge**: typst 0.15.1 in `~/.local/bin`, die VS Code-Erweiterung Tinymist und der Eintrag `heft/build/` in `.gitignore`;
- **Typst-Dateien**:
  - `heft/sudoku.typ`: Diagramm-Funktion mit Hervorheben, Ausgrauen, Ausschnitten, Kandidaten, Buchstaben und Pfeilen;
  - `heft/vorlage.typ`: Seite, Kästen und Lektionskopf;
  - `heft/main.typ`;
- **`book_data.py`**: sucht die Aufgaben aus und prüft sie;
- **Lektion 1 „Die letzte Lücke“** mit Titelseite, Anleitung und Lösungsteil (8 Seiten).

Feedback des Nutzers: „Das Heft wie es gerade ist, ist echt super.“

## Phase 1 – umgesetzt (04.12.2026), wartet auf Feedback
- `heft_logik.py`: `step_trace` und Erklärer für alle Einer; geprüft an rund 37.000 Schritten.
- `book_data.py`: Register (`BUCH`), Bau-Funktionen für L2–L5 und M1–M2, Einfrieren fertiger Dateien, Buchprüfung ohne Duplikate (60 Sudokus), `hinweise.json`.
- `heft/bausteine.typ`: Lektionsseiten, Spickzettel, Meilensteine, Hinweise (Hinweis 2 auf dem Kopf), Lösungen. Eine Seitenprüfung bricht ab, wenn eine Lektionsseite überläuft.
- `vorlage.typ`: Fortschrittsbalken, Kapitel- und Meilenstein-Köpfe, Inhaltsverzeichnis, Innenrand 20 mm.
- `sudoku.typ`: Ringe, ✗, Rahmen um das Antwortfeld, SW-taugliche Farben, Schwarzweiß-Probe mit `--input sw=1`.
- Lektion 1 ins neue Schema übernommen (gleiche Sudokus), dazu L2–L5, M1, M2. Das Buch hat jetzt 44 Seiten.

### Korrekturrunde nach Feedback zu S. 1–17 (04.12.2026)
Der Nutzer war begeistert, hatte aber sechs Anmerkungen:
- **S. 17 zu schwer:** Das alte L3-Sudoku war formal nur mit Block-Einern lösbar, hatte aber 49 Lücken und im Schnitt nur etwa 5 sichtbare Züge, an einer Stelle sogar nur einen.
  - Neu: `heft_logik.mensch_wert`, also sichtbare Züge pro Schritt mit den gelehrten Einern (nach Pelánek).
  - Ganze Sudokus in Lektionen brauchen ab Stufe 2 im Schnitt mindestens 8 sichtbare Züge (`ZIEL_LEKTION`), Meilenstein-Sudokus mindestens 6 (`ZIEL_MEILENSTEIN`). Meilensteine sind danach sortiert.
  - L3, L4 und L5 haben neue ganze Sudokus (`--neues-sudoku`, die Quizze blieben gleich). M1 und M2 wurden neu erzeugt.
- **Klarere Fragen „ohne Hilfe“:** „Welche Zahl gehört in das kräftig gelbe Feld?“ und „Wo steht die Zahl im gelben Block?“; dazu fette Ziffer in „Die **4** in Block 9“ und „im gelb hervorgehobenen Block 5“.
- **Lösungen direkt nach jeder Lektion**, mit kurzem Warum statt „(Zeile 5)“. Eine Lektion hat jetzt 6 Seiten:

  | Seite | Inhalt |
  |---|---|
  | 1 L | Idee, Beispiel |
  | 2 R | Aufwärmen |
  | 3 L | Jetzt Sie! |
  | 4 R | ganzes Sudoku |
  | 5 L | Hinweise und Lösungen (Rückseite des Sudokus) |
  | 6 R | Bonus-Sudoku, die Lösung steht auf dem Kopf |

  Nach jedem Meilenstein folgen eine Hinweis-Seite und eine Lösungsseite. Die Anhänge hinten sind entfallen. Das Heft hat jetzt 51 Seiten.

## Creator fürs Heft (04.12.2026)
- Neu: `creator_heft.ipynb`, `heft_bewertung.py`, `heft_generator.py` und `heft_sudokus.jsonl`. Die alten Notebooks und `.jsonl` bleiben unverändert.
- Ein Rohling der Zielstufe wird mit Lösungsziffern aufgepolstert, bis das Ziel erreicht ist.
  - **Lektion:**
    - Stufen 2–4: im Schnitt ≥ 10 sichtbare Einer;
    - ab Stufe 5: ≥ 8 sichtbare Einer;
    - Durststrecke ≤ 2 (ab Stufe 5 ≤ 3), Streichkette ≤ 3;
    - Technik 2–5× nötig (ab Stufe 8 mindestens 1×), erstmals vor 60 % des Wegs.
  - **Meilenstein:** etwas fordernder.
- `book_data.py`:
  - nimmt die Lektions-Sudokus aus `heft_sudokus.jsonl` in die Auswahl auf;
  - wählt ab Stufe 5 nach dem Wohlfühlwert und verlangt das volle Lektions-Ziel;
  - sperrt auch den Rohling, damit kein Lösungsgitter doppelt vorkommt;
  - Meilensteine können `("heft", stufe, "meilenstein")` als Quelle nutzen.
- **Probelauf** (Stufen 0–8, je 3 + 3): 49 Sudokus in 78 s. Im Bestand erfüllen ab Stufe 4 kaum Sudokus das Lektions-Ziel, die neuen fast alle.
- Für Phase 2 vor dem Bau von L6–L10: den vollen Lauf mit z. B. 20 + 20 pro Stufe 5–8 starten.

## Kontext
Phase 0 ist fertig, und der Nutzer findet das Ergebnis „echt super“. Sie umfasst die Vorlage, die eigene Diagramm-Funktion `sudoku.typ`, den Datenexport `book_data.py` und Lektion 1 „Die letzte Lücke“. Jetzt soll das **vollständige Buch** entstehen.

**Anforderungen des Nutzers:**
- Das Buch bringt **alle Techniken der Reihe nach, von der leichtesten zur schwersten**.
- An **Meilensteinen** gibt es immer wieder Sudokus, die das Gelernte festigen.

**Entscheidungen des Nutzers:**
- die **20 Techniken des Generators** (`sudoku_engine.LADDER`), keine Extras;
- **ein dickes Buch** mit 180–200 A5-Seiten, Klebebindung oder Print-on-Demand;
- **farbig, aber auch in Schwarzweiß klar lesbar**;
- **10 Sudokus pro Meilenstein**.

## Recherche-Ergebnisse, die den Plan prägen
- **Interleaving** (Rohrer u. a.): Aufgaben gemischt so anordnen, dass nie zwei aufeinanderfolgende Aufgaben dieselbe Strategie brauchen. Das schlägt geblockte Übung im Soforttest und im Spättest; bestätigt durch eine Studie mit 54 Klassen.
  → In Meilensteinen braucht das nächste Sudoku möglichst eine andere schwerste Technik als das vorige. Außerdem enthält jede Lektion eine Aufgabe „Zur Erinnerung“ aus einer früheren Technik (verteilte Wiederholung).
- **Spaced Practice**: Ältere Techniken kommen in späteren Meilensteinen wieder vor, etwa 4 von 10 Sudokus.
- **Selbsterklärung**: Lernende erklären von sich aus kaum. Eine kurze Frage im Beispiel („Warum nicht die 3?“) hilft, besonders zusammen mit Fading.
  → Jedes Beispiel bekommt eine Warum-Frage. Fading bleibt: erst mit Hilfe, dann ohne Hilfe.
- **Desirable difficulties** (Bjork): Etwas Anstrengung fördert das Lernen. Stufenweise Hinweise statt sofortiger Lösung halten die Anstrengung produktiv. Lern-Apps wie Sudoku Still sagen erst, *wo* man schauen soll.
  → Direkt nach jeder Lektion und jedem Meilenstein stehen zwei Hinweise pro ganzem Sudoku, danach die Lösungen.
- **Kandidaten-Notation**: Volle Notation ist nötig, um Muster wie Paare zu erkennen. Die Snyder-Notation (nur Zweier im Block) ist eine verbreitete Abkürzung.
  → Eine eigene Lektion „Kandidaten notieren“ mit voller Notation; Snyder kommt nur als Tipp für Fortgeschrittene.
- **Technik-Reihenfolge**: Quellen wie SudokuWiki und HoDoKu bestätigen grob den Weg Einer → Schnittmengen → Paare und Dreier → Fische und Flügel → Färben und Ketten. Das passt zur Reihenfolge von `LADDER`.
  → Die Lehrreihenfolge ist die `LADDER`-Reihenfolge. Damit braucht kein Sudoku eine Technik, die noch nicht gelehrt wurde. Das garantiert `needed_stage ≤ zuletzt gelehrte Stufe`.
- **Druck**:
  - Rückendrahtheftung geht bis etwa 64–80 Seiten, darüber braucht es Klebebindung.
  - Bei KDP ist A5 als Format unklar und muss im Menü geprüft werden. BoD und epubli sind Alternativen.
  - Für die Innenseiten ist kein Anschnitt nötig, wenn nichts bis an den Rand geht.
  - Der Innenrand wird bei Klebebindung breiter gewählt.

## Aufbau des Buchs

| Kapitel | Lektionen (Stufe) | Meilenstein mit je 10 Sudokus, leicht → schwer, gemischt |
|---|---|---|
| **1 Ohne Notizen: die Einer** | L1 Letzte Lücke in Zeile/Spalte (0) ✔ · L2 Letzte Lücke im Block (1) · L3 Versteckter Einer im Block (2) | **M1 „Erste ganze Sudokus“**: Level Beginner |
| | L4 Versteckter Einer in Zeile/Spalte (3) · L5 Nackter Einer (4) | **M2 „Zeitungs-Niveau“**: 6 Easy, 4 Medium |
| **2 Notizen machen** | L6 Kandidaten notieren (keine Stufe) · L7 Pointing (5) · L8 Claiming (6) | **M3**: Hard mit Pointing/Claiming, dazu Wiederholung aus M2 |
| | L9 Nacktes Paar (7) · L10 Verstecktes Paar (8) | **M4**: Hard mit Paaren |
| **3 Dreier und Fische** | L11 Nackter Dreier (9) · L12 X-Wing (10) · L13 Versteckter Dreier (11) | **M5**: Practice-Sudokus der Stufen 9–11 und Hard |
| **4 Flügel** | L14 XY-Wing (12) · L15 XYZ-Wing (13) · L16 W-Wing (14) | **M6**: Expert mit Flügeln |
| **5 Für Profis** | L17 Einfaches Färben (15) · L18 Eindeutiges Rechteck (16) · L19 Swordfish (17) | **M7**: Practice der Stufen 15–17 und Expert |
| **6 Ketten** | L20 X-Kette (18) · L21 XY-Kette (19) | **M8 „Großes Finale“**: Extreme, danach eine Abschluss-Urkunde |

Die Bestände reichen. Jede Stufe hat 100 Intro- und 100 Practice-Sudokus. `level_sudokus.jsonl` enthält je 300 pro Level; davon Beginner 300, Hard mit Pointing/Claiming 213, Hard mit Paaren 87, Expert mit Flügeln 260, Extreme 300. Jedes Sudoku kommt **nur einmal im ganzen Buch** vor.

### Seitenbudget (geschätzt)
| Teil | Seiten |
|---|---|
| Titel, Besitzerseite, Anleitung, Inhaltsverzeichnis | 6 |
| 6 Kapitel-Titelseiten | 6 |
| 21 Lektionen à 6 Seiten (inkl. Hinweise/Lösungen und Bonus-Sudoku) | ~126 |
| M1–M2: Spickzettel + 2 Sudokus pro Seite + Hinweise + Lösungen | 2 × 8 |
| M3–M8: Spickzettel + 1 Sudoku pro Seite + Hinweise + Lösungen | 6 × 14 |
| **Summe** | **~238** (Lösungen stehen direkt nach jeder Lektion bzw. jedem Meilenstein) |

## Lektionstypen (das Muster aus L1, nach Technikfamilie abgewandelt)

**A. Einer (L1–L5), ohne Kandidaten.** Rhythmus wie in L1.
- Versteckter Einer: „Wo steht die 6 in diesem Block?“ Die leeren Felder heißen A, B, C; die Antwort ist ein Buchstabe. Die Hilfe sind Scan-Linien (Pfeile) von den blockierenden Ziffern.
- Nackter Einer: „Welche Zahl passt nur noch?“ Als Hilfe sind Zeile, Spalte und Block der Zelle hell markiert.

**B. Kandidaten notieren (L6).**
- Aufgabe: „Notieren Sie alle Kandidaten in den 4 markierten Feldern.“ Die Antworten stehen als Ziffernlisten im Lösungsteil.
- Tipp zur Snyder-Notation.
- Ein ganzes Sudoku, bei dem man nur mit Notizen weiterkommt (Stufe 4).

**C. Streich-Techniken (L7–L21), mit vorgedruckten Kandidaten.**
- Frage: „Welche Kandidaten dürfen Sie streichen? Streichen Sie sie durch.“
- *Mit Hilfe*: Die Musterzellen sind markiert, die Kandidaten mit `*` hervorgehoben.
- *Ohne Hilfe*: nur der Ausschnitt.
- Lesbarkeit: Kandidaten brauchen mindestens 10 mm pro Zelle. Deshalb gibt es Ausschnitte, also ein Band aus 3 Zeilen oder Block plus Linie, mit 100 mm Breite, 2 pro Seite. Ganze Gitter mit Kandidaten werden 108 mm breit, 1 pro Seite.
- Lösung: ein kleines Diagramm mit roten ✗ (`x` in `candidates`) und ein Satz in Klartext, etwa „In Zeile 3 die 7 aus A und B streichen“.
- Ketten und Färben (L17, L20, L21): Die Kette wird mit `lines` als Pfeilfolge gezeichnet, Farbgruppen mit `light`/`dark`.

**In jeder Lektion:**
- eine Aufgabe „Zur Erinnerung“ aus 2–4 Lektionen vorher;
- eine Warum-Frage im Beispiel;
- ein Fortschrittsbalken „Technik 7 von 20“ im Lektionskopf.

**Meilenstein (M1–M8):**
- 1 Seite **Spickzettel**: alle bisherigen Techniken als Mini-Bild mit einem Satz.
- 10 Sudokus, aufsteigend nach `mensch_wert` (sichtbare Züge), mindestens `ZIEL_MEILENSTEIN`. Etwa 6 brauchen die neuen Techniken, etwa 4 wiederholen ältere. Zwei aufeinanderfolgende Sudokus sollen möglichst nicht dieselbe schwerste Technik brauchen.
- Pro Sudoku ein Kästchen „Geschafft?“, die Zeit und die Technik-Stufe als Sterne. Am Ende „Meilenstein geschafft!“.

**Hinweis-Teil:** Zu jedem ganzen Sudoku gibt es zwei Stufen.
- Hinweis 1: *wo* man schauen soll, etwa „Block 4“.
- Hinweis 2: *was* man dort findet, etwa „ein nacktes Paar 3/7“.

Beides wird automatisch aus dem Lösungsweg (`step_trace`) abgeleitet, und zwar beim ersten Schritt mit der schwersten Technik.

## Technische Umsetzung

### Python
- **`heft_logik.py`** (neu):
  - `step_trace` wandert hierher, aus `book_data.py`.
  - Neu sind **Erklär-Funktionen** pro Technik: `erklaere(state) → {technik, ziffern, muster_zellen, einheiten, pfad, streichungen | platzierung}`.
  - Sie durchsuchen den Zustand in **derselben Reihenfolge** wie die Engine-Funktionen in `sudoku_engine.py` (`pointing`, `naked_subset`, `fish`, `xy_wing`, …). Zusätzlich liefern sie das Muster, denn die Engine meldet nur `True`.
  - Eine **Pflichtprüfung** stellt sicher, dass die Streichungen der Erklärung genau denen der Engine auf demselben `snapshot()` entsprechen. Was im Heft steht, ist dadurch nachweislich das, was der Solver tut.
  - `sudoku_engine.py` bleibt unverändert.
- **`book_data.py`** wird umgebaut:
  - **Lektionsregister** `LEKTIONEN = [(nr, stufe, typ, …)]` und `MEILENSTEINE = [(nr, quellen, stufen)]`.
  - Je eine Bau-Funktion pro Lektionstyp (A, B, C) und für Meilensteine.
  - **Seed pro Lektion** (`SEED + nr`): Neue Lektionen verändern bestehende nicht.
  - Eine **globale Menge `benutzt`**: kein Sudoku doppelt im Buch.
  - Ausgabe: `heft/daten/lektionNN.json` und `meilensteinN.json`.
  - Aufruf auch einzeln möglich: `python book_data.py 7`.
  - **Prüfungen**:
    - Antworten stimmen mit der Lösung überein.
    - Erklärung und Engine stimmen überein.
    - Jedes ganze Sudoku ist eindeutig und hat `needed_stage ≤ gelehrte Stufe`; Intro-Sudokus haben genau ihre Stufe.
    - Keine Duplikate im Buch.
    - Meilensteine sind leicht → schwer sortiert und gemischt.

### Typst
- **`heft/bausteine.typ`** (neu) enthält die Seitenlayouts pro Lektionstyp: `seiten-einer(d, texte)`, `seiten-kandidaten(…)`, `seiten-streichen(…)` sowie `meilenstein(d)`, `spickzettel(bis-stufe)`, `kapitel(nr, titel)` und `hinweise()`.
  - Eine Lektionsdatei `lektionen/NN-name.typ` enthält danach fast nur noch **eigene Texte** (Idee, Warum-Frage, Tipp) und einen Aufruf.
  - L1 wird auf dieses System umgestellt, ohne dass sich ihr Aussehen ändert.
- **`main.typ`**:
  - Inhaltsverzeichnis (`outline`), Kapitel- und Lektionsköpfe als Überschriften;
  - die Reihenfolge der Kapitel, Lektionen und Meilensteine;
  - Hinweise, Lösungen, Urkunde.
- **`sudoku.typ`, SW-tauglich**:
  - Die Farben werden so gewählt, dass sich ihre Graustufen deutlich unterscheiden, mindestens etwa 8 % Helligkeitsabstand.
  - Das Antwortfeld bekommt zusätzlich einen dicken Rahmen.
  - Ausgegraute Ziffern bleiben blass.
  - Geprüft wird mit einer Graustufen-Vorschau.
- **`vorlage.typ`**:
  - Fortschrittsbalken im Lektionskopf;
  - Innenrand 20 mm für die Klebebindung;
  - leere Seiten heißen „Notizen“, damit Lektionen links beginnen.
- **Texte**: alle selbst formuliert, Sie-Form, kurz und sympathisch, mit deutschen Technik-Namen und dem englischen Namen in Klammern. Nichts aus `buch_referenz/`.

## Phasen (nach jeder Phase: PDF bauen, Seiten ansehen und Feedback des Nutzers abwarten)

| Phase | Inhalt |
|---|---|
| **1 – Ausbau + Kapitel 1** | Plan als `heft/PLAN.md` ablegen und in `CLAUDE.md` verlinken · `heft_logik.py` (Einer-Erklärungen) · `book_data.py` mit Register · `bausteine.typ` · Inhaltsverzeichnis, Kapitelseite, Fortschrittsbalken, Hinweis-Teil · SW-taugliche Farben · L2–L5 · M1, M2 |
| **2 – Kapitel 2** | Erklärungen für Pointing, Claiming, Paare · Kandidaten-Layouts und Ausschnitte · L6–L10 · M3, M4 |
| **3 – Kapitel 3 + 4** | Erklärungen für Dreier, X-Wing und die Flügel · L11–L16 · M5, M6 |
| **4 – Kapitel 5 + 6** | Färben, Rechteck, Swordfish und die Ketten (Pfade als Pfeile) · L17–L21 · M7, M8 · Urkunde |
| **5 – Druckfertig** | Seitenzahl gerade machen, „Notizen“-Seiten · Gesamtkorrektur der Texte · Graustufen-Probe · Umschlag `umschlag.typ` (Rückenbreite als Parameter je nach Druckerei) · Probedruck · Druckerei wählen: Copyshop-Klebebindung, BoD/epubli oder KDP, falls dort A5 geht · PDF-Standard prüfen (`typst compile --pdf-standard`) |

## Verifikation (in jeder Phase)
1. `python book_data.py`: Alle Prüfungen laufen durch, Erklärung = Engine und keine Duplikate eingeschlossen.
2. `typst compile heft/main.typ heft/build/heft.pdf` läuft ohne Fehler und Warnungen.
3. Jede neue Seite wird als PNG gerendert und angesehen:
   - Inhalt stimmt;
   - Kandidaten mindestens etwa 6,5 pt;
   - Diagramme sind nicht zu eng;
   - Lektionen beginnen links.
4. Graustufen-Vorschau (PNG nach Graustufen umrechnen): hell, kräftig und grau sind klar unterscheidbar.
5. Stichprobe: ein Quiz pro Lektion selbst lösen und mit dem Lösungsteil vergleichen.
6. Seitenzahl gegen das Budget prüfen.
7. Der Nutzer bekommt das PDF, Freigabe vor der nächsten Phase.

## Quellen (neu in dieser Runde, kommen zusätzlich in `CLAUDE.md`)
- [Rohrer & Hartwig: Spaced and Interleaved Mathematics Practice](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-spaced-and-interleaved-mathematics-practice-rohrer-hartwig.pdf)
- [IES: Interleaved Mathematics Practice](https://ies.ed.gov/use-work/awards/interleaved-mathematics-practice)
- [Rohrer u. a. 2014, Psychonomic Bulletin & Review](https://link.springer.com/article/10.3758/s13423-014-0588-3)
- [Rohrer u. a. 2019 (Studie mit 54 Klassen)](https://Www.Gwern.net/doc/psychology/spaced-repetition/2019-rohrer.pdf)
- [Bjork: Desirable Difficulties](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/DDAndErrorsEnhanceLearning.pdf)
- [Worked Examples in Physik: Selbsterklärung und Fading](https://arxiv.org/pdf/2307.06315)
- [SudokuWiki Strategy Families](https://www.sudokuwiki.org/strategy_families)
- [HoDoKu: Einführung in die Techniken](https://hodoku.sourceforge.net/en/tech_intro.php)
- [Sudopedia: Solving technique](https://sudopedia.sudocue.net/index.php/Solving_technique)
- [Snyder-Notation (SudokuBliss)](https://sudokubliss.com/guides/snyder-notation)
- [Pencil Marks (Puzzlemadness)](https://puzzlemadness.co.uk/howtoplay/sudoku/pencil-marks)
- [KDP: Trim size](https://kdp.amazon.com/help/topic/GVBQ3CMEQW3W2VL6)
- [Saxoprint: Datenblatt Klebebindung](https://api.saxoprint.de/print-templates/datasheets/de/datasheet_perfect-binding.pdf)
- [pdfbook2 (Ubuntu-Handbuch)](https://manpages.ubuntu.com/manpages/noble/man1/pdfbook2.1.html), nur falls doch einmal ein Heft zu Hause gedruckt werden soll
