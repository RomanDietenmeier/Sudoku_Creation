# Sudoku-Creator und Sudoku-Lernheft

## Projekt in Kürze

| Datei / Ordner | Zweck |
|---|---|
| `sudoku_engine.py` | Gemeinsame Engine. Sie enthält: Technik-Leiter mit 20 Stufen (`LADDER`, leichteste zuerst), `solve_with(puzzle, stage)`, `needed_stage`, `count_solutions`, `second_rate` (feine Bewertung) und `load_human_rate()`. |
| `creator.ipynb` | Erzeugt pro Technikstufe Intro- und Practice-Sudokus in `curriculum_sudokus.jsonl` und pro Level (Beginner bis Extreme) Sudokus in `level_sudokus.jsonl`. Hängt neue an (`APPEND = True`). |
| `creator_heft.ipynb` | Erzeugt Sudokus **gezielt menschenfreundlich** für das Heft (Rohling der Zielstufe, dann aufpolstern, bis das Ziel für `lektion` oder `meilenstein` erreicht ist) und hängt sie an `heft_sudokus.jsonl` an. Übersicht gegen den Bestand, Prüfungen, Abgleich mit echten Lösezeiten aus `heft/zeiten.csv`. |
| `heft_bewertung.py` | Messwerte „Wie fühlt es sich an?“, bezogen auf die bis dahin gelehrten Techniken: `bewerte(puzzle, stufe)` und `wohlfuehl`. |
| `heft_generator.py` | Erzeugung für `creator_heft.ipynb` (`ziel`, `erfuellt`, `aufpolstern`, `erzeuge`), parallel mit `multiprocessing`. |
| `heft_logik.py` | Protokolliert Lösungswege (`step_trace`) und erklärt jeden Schritt zeichenbar (Zelle, Einheit, sperrende Ziffern …). Pflichtprüfung: Die Erklärung stimmt mit der Engine überein. |
| `book_data.py` | Exportiert Lektionen, Meilensteine und Hinweise als JSON nach `heft/daten/`. Bereits erzeugte Dateien bleiben eingefroren (neu nur mit `python book_data.py L3`). Prüft alles und lässt kein Sudoku doppelt zu. |
| `heft/` | Das DIN-A5-Lernheft in Typst (siehe unten). `bausteine.typ` enthält die Seiten für Lektion, Meilenstein, Hinweise und Lösungen; `lektionen/NN-*.typ` enthalten nur noch die Texte (`daten`, `texte`); `meilensteine.typ` die Meilenstein-Texte. |
| `algorithm.ipynb`, `human_rate.ipynb`, `exploration.ipynb`, `second_human_rate.ipynb`, `easiest_sudokus.ipynb` und die zugehörigen `*.jsonl` | Ältere Generatoren und Bewertungen. **Nicht verändern.** |
| `buch_referenz/` | Private Abschrift eines gekauften Sudoku-Strategiebuchs. Git-ignoriert und **urheberrechtlich geschützt**. |

## Das Heft: Ziel und Ton

- Ein DIN-A5-**Aufgabenheft wie in der Schule** – kein Theoriebuch.
- Zielgruppe sind Gelegenheits- und Zeitungsrätsler.
- Anrede: **„Sie“**, dabei sympathisch, kurz und knackig.
  - Beispiel: „Fehlt nur noch *eine*, zählen Sie kurz durch: Welche Zahl ist nicht da? Fertig.“
- Prinzip: Nach jeder Idee kommt **sofort ein Quiz**, statt erst viel Theorie und danach alles auf einmal anwenden zu müssen. Die Techniken sollen beim Durcharbeiten intuitiv werden: durch kurze Lösungen, perfekte Beispiele und danach gute Sudokus als Aufgaben.

## Didaktische Gedankengänge

1. **Durchgerechnete Beispiele vor freiem Probieren (Worked-Example-Effekt).** Anfänger lernen schneller, wenn sie zuerst eine vollständig gezeigte Lösung sehen. Deshalb hat jede Lektion den Kasten „So geht's“ mit einem Vorher-nachher-Bild.
2. **Hilfen ausblenden (Fading).** Zuerst gibt es Aufgaben *mit* Hilfe: Die relevante Zeile oder Spalte ist gelb, alles andere grau. Danach kommen dieselben Aufgaben *ohne* Hilfe. So wächst die Selbstständigkeit Schritt für Schritt.
3. **Beispiel-Aufgabe-Paare.** Direkt nach dem Beispiel kommt eine passende Aufgabe. Das ist Abrufübung, die reines Lesen nicht bietet.
4. **Expertise-Reversal.** Mit wachsender Erfahrung helfen ausführliche Beispiele weniger. Deshalb werden die Erklärungen später kürzer, und nach jedem Kapitel gibt es **Mischrunden**, in denen alle bisherigen Techniken durcheinander vorkommen.
5. **Nach Technik sortieren, nicht nach grobem Schwierigkeitsgrad.** Lern-Apps wie How To Sudoku, Hintoku und Sudoku Still ordnen ihre Rätsel nach der benötigten Technik. Genau das liefert `creator.ipynb`: Jede Stufe enthält Sudokus, die genau diese Technik brauchen (`needed_stage`).
6. **Abgrenzung zur Buchreferenz.** Dort steht viel Fließtext pro Technik, lange Beispieldurchgänge folgen am Kapitelende und 3 × 50 Rätsel ganz hinten. Die Übung kommt also gebündelt am Schluss. Unser Heft dreht das um und übt kleinteilig sofort.
7. **Was ein Sudoku für Menschen leicht macht** (Erkenntnis aus der Bewertungsarbeit):
   - Entscheidend ist, *wie viele Züge gerade möglich sind* und *welche Technik* gebraucht wird. Die Zahl der Vorgaben allein sagt wenig.
   - Einsteiger-Aufgaben brauchen deshalb viele Vorgaben und viele gleichzeitig mögliche Züge.
   - Zuerst kommt der leichteste Einer (letzte Lücke, versteckter Einer im Block), erst später Zeile/Spalte und der nackte Einer.
   - Messwerte in `heft_bewertung.bewerte`:
     - sichtbare Einer im Schnitt der ersten 25 Schritte;
     - Engpässe mit nur einem sichtbaren Zug;
     - **Durststrecke**: die längste Folge mit nur 1–2 sichtbaren Einern;
     - **Streichkette**: wie oft man hintereinander streichen muss, bevor wieder ein Einer kommt;
     - wie oft und wie früh die neue Technik nötig ist;
     - **Fundstellen** und **Freischaltung** für Streich-Techniken.

     Daraus entsteht der **Wohlfühlwert**. `creator_heft.ipynb` erzeugt damit gezielt Sudokus; die Ziele stehen in `heft_generator.ziel()`.
   - Deshalb wählt `book_data.py` ganze Sudokus nach `heft_logik.mensch_wert` aus: wie viele Züge mit den *bisher gelehrten* Einern im Schnitt sofort sichtbar sind (Lektion ≥ 8, Meilenstein ≥ 6). „Formal lösbar“ (`needed_stage`) reicht nicht. Das alte L3-Sudoku war formal lösbar, aber für den Nutzer zu zäh.

## Aufbau einer Lektion

| Baustein | Inhalt |
|---|---|
| **Die Idee** (orange, „!“) | 2–3 Sätze und ein Mini-Bild |
| **So geht's** (Akzentfarbe, „▸“) | Beispiel vorher → nachher, kurze Begründung |
| **Aufwärmen** (lila, „✎“) | Ausschnitte (Zeilen- und Spaltenstreifen); Antwort direkt in die Lücke schreiben |
| **Jetzt Sie!** | 2 Diagramme mit Hilfe, dann 2 ohne Hilfe, jeweils mit Antwort-Kästchen |
| **Ganzes Sudoku** | ein Sudoku aus dem Curriculum, groß genug zum Schreiben; „Geschafft? ☐“ und „Zeit: ___“ |
| **Tipp** (grün, „★“) | ein Praxis-Kniff |
| **Hinweise und Lösungen** | direkt auf der Rückseite des ganzen Sudokus: 2 Hinweise (wo, dann was – auf dem Kopf), Antworten mit kurzem Warum, Lösungsgitter |
| **Bonus-Sudoku** | „Noch eins?“ – ein weiteres leichtes Sudoku derselben Stufe, Lösung klein auf dem Kopf |

- Eine Lektion hat **6 Seiten**: Idee und Beispiel · Aufwärmen · Jetzt Sie! · ganzes Sudoku · Hinweise und Lösungen · Bonus. Nach einem Meilenstein folgen eine Hinweis-Seite und eine Lösungsseite.
- Jede Lektion beginnt auf einer **linken Seite** (`pagebreak(to: "even")`), damit sie aufgeschlagen als Doppelseite vor einem liegt.
- **Maße:**
  - Seite: A5.
  - Ränder: innen 18 mm, außen 13 mm, oben 15 mm, unten 18 mm. Seitenzahl außen.
  - Diagramme: ganzes Sudoku 108 mm (12 mm pro Zelle), Mini-Diagramme 46–50 mm, Streifen 72–81 mm.
- **Farbsprache** (erklärt auf der Anleitungsseite des Hefts):
  - hellgelb = hier hinschauen;
  - kräftig gelb = hier gehört die Antwort hin;
  - grau = brauchen Sie gerade nicht;
  - Akzentfarbe, fett = neu eingetragen.

## Technische Entscheidungen

- **Eigene Diagramm-Funktion `heft/sudoku.typ` statt des Pakets `sudokyst`.** `sudokyst` 0.1.0 kann Hervorhebungen und Kandidaten, aber keine gestrichenen Kandidaten, keine Buchstaben in Zellen, keine Linien oder Pfeile und keine Ausschnitte. Unsere Funktion `sudoku(values, size, placed, light, dark, dim, extent, candidates, text, lines)` kann all das, ohne Fremdpakete.
- **Zell-Notation** wie in `buch_referenz/book/FORMAT.md` und in Foren üblich: `"r3c4"`, `"r34c245"`, ganze Einheiten `"r3"`, `"c4"`, `"b5"`. Kandidaten als `"12x4*5"`: `x` = gestrichen, `*` = hervorgehoben.
- **Datenfluss:** `curriculum_sudokus.jsonl` → `book_data.py` → `heft/daten/lektionNN.json` → Typst liest sie mit `json()`.
  - `SEED` ist fest, damit das Heft bei jedem Lauf gleich bleibt.
  - `step_trace()` protokolliert den Lösungsweg. Die Technik-Funktionen melden nur `True`, deshalb wird der Schritt per Vorher-nachher-Vergleich von `State.snapshot()` ermittelt, und die begründende Einheit wird neu berechnet.
- **Prüfungen vor dem Schreiben** (`check_lessonNN`):
  - Jede Antwort stimmt mit der Lösung überein.
  - Jede Quiz-Lücke ist wirklich die einzige ihrer Einheit.
  - Ganze Sudokus sind eindeutig (`count_solutions == 1`) und brauchen genau ihre Stufe (`needed_stage`).
- **Schrift:** Ubuntu, Ersatz DejaVu Sans (`schrift` in `heft/vorlage.typ`).
- **Bauen:**
  ```
  # bei Bedarf zuerst creator_heft.ipynb ausführen (neue Sudokus -> heft_sudokus.jsonl)
  python book_data.py
  typst compile heft/main.typ heft/build/heft.pdf
  typst compile --format png --ppi 110 heft/main.typ "heft/build/seite-{p}.png"   # Vorschau-Bilder
  typst compile --input sw=1 heft/main.typ heft/build/heft-sw.pdf                  # Schwarzweiß-Probe
  ```
  - typst liegt in `~/.local/bin`.
  - Live-Vorschau in VS Code mit der Erweiterung Tinymist.
  - `heft/build/` ist git-ignoriert.

## Regeln für die Weiterarbeit

- **Niemals Text oder Rätsel aus `buch_referenz/` übernehmen.** Die Abschrift ist urheberrechtlich geschützt und nur für den privaten Gebrauch bestimmt. Sie dient nur als Ideengeber für den Aufbau. Texte formulieren wir selbst, Sudokus kommen nur aus dem eigenen Generator.
- Alte Notebooks und Datendateien nicht verändern; neue Arbeit kommt in neue Dateien.
- Nach jeder Phase das PDF bauen, die Seiten als PNG ansehen und auf Feedback des Nutzers warten, bevor es weitergeht.
- Lektionsdateien heißen `heft/lektionen/NN-name.typ` und exportieren `lektion-NN()` und `loesungen-NN()`.

## Fahrplan

Der ausführliche Plan für das ganze Buch steht in **[heft/PLAN.md](heft/PLAN.md)**: Kapitel, Lektionstypen, Meilensteine, Technik und Phasen.

Entscheidungen des Nutzers:
- die 20 Generator-Techniken, keine Extras;
- ein dickes Buch mit etwa 200 A5-Seiten, Klebebindung oder Print-on-Demand;
- farbig, aber auch in Schwarzweiß lesbar;
- 10 Sudokus pro Meilenstein.

| Phase | Inhalt | Stand |
|---|---|---|
| 0 | Vorlage, `sudoku.typ`, Datenexport, Lektion 1 „Die letzte Lücke“ | erledigt am 04.12.2026, vom Nutzer für gut befunden |
| 1 | Ausbau (Erklär-Logik, Lektionsregister, Bausteine, Inhaltsverzeichnis, Hinweise, SW-Farben) und Kapitel 1: L2–L5, Meilensteine M1–M2 | umgesetzt am 04.12.2026; Korrekturrunde nach Feedback zu S. 1–17 (leichtere Sudokus, klarere Fragen, Lösungen nach jeder Lektion, Bonus-Sudoku; 51 Seiten), wartet auf Feedback |
| 1b | `creator_heft.ipynb`, `heft_bewertung.py`, `heft_generator.py`, `heft_sudokus.jsonl` (Probelauf: 49 Sudokus, Stufen 0–8) | umgesetzt am 04.12.2026 |
| 2 | Kapitel 2 „Notizen machen“: L6–L10, M3–M4, mit Sudokus aus `heft_sudokus.jsonl` | offen |
| 3 | Kapitel 3 und 4 „Dreier und Fische“, „Flügel“: L11–L16, M5–M6 | offen |
| 4 | Kapitel 5 und 6 „Für Profis“, „Ketten“: L17–L21, M7–M8, Urkunde | offen |
| 5 | Druckfertig: Umschlag, Korrektur, Probedruck, Druckerei | offen |

**Wichtige Gedankengänge aus der Recherche:**
- **Interleaving:** In Meilensteinen braucht das nächste Sudoku möglichst eine andere schwerste Technik als das vorige.
- **Verteilte Wiederholung:** Jede Lektion hat eine Aufgabe „Zur Erinnerung“, und in den Meilensteinen wiederholen etwa 4 von 10 Sudokus ältere Techniken.
- **Selbsterklärung:** Jedes Beispiel stellt eine Warum-Frage.
- **Desirable difficulties:** Die Hinweise nach jeder Lektion geben zuerst nur an, *wo* man schauen soll, dann *was* man dort findet. Erst danach kommt die Lösung.
- **Lehrreihenfolge = `LADDER`-Reihenfolge**, damit kein Sudoku eine noch nicht gelehrte Technik braucht.

## Quellen

### Didaktik
- [Worked-example effect (Wikipedia)](https://en.wikipedia.org/wiki/Worked-example_effect): Beispiele vor Aufgaben, kognitive Belastung, Expertise-Reversal.
- [UCF Faculty Center: Handout zu Worked und Faded Examples](https://fctl.ucf.edu/wp-content/uploads/sites/15/2022/09/2022-09-20_Main_Handout.pdf): Lösungsschritte schrittweise weglassen.
- [Universität Utrecht: Testing-Effekt und Beispiel-Aufgabe-Paare](https://dspace.library.uu.nl/bitstream/handle/1874/327549/Testing.pdf?sequence=1): Beispiel-Aufgabe-Paare bieten Abrufübung.
- [Andy Matuschak: Worked example effect](https://notes.andymatuschak.org/zD8D8PPRBDEFk3JeM2vaWrn).
- [Rohrer & Hartwig: Spaced and Interleaved Mathematics Practice](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-spaced-and-interleaved-mathematics-practice-rohrer-hartwig.pdf): gemischte statt geblockter Übung.
- [IES: Interleaved Mathematics Practice](https://ies.ed.gov/use-work/awards/interleaved-mathematics-practice)
- [Rohrer u. a. 2014, Psychonomic Bulletin & Review](https://link.springer.com/article/10.3758/s13423-014-0588-3)
- [Rohrer u. a. 2019, Studie mit 54 Klassen](https://Www.Gwern.net/doc/psychology/spaced-repetition/2019-rohrer.pdf)
- [Bjork: Desirable Difficulties](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/DDAndErrorsEnhanceLearning.pdf): produktive Anstrengung; Grundlage für die gestuften Hinweise.
- [Worked Examples, Selbsterklärung und Fading (arXiv 2307.06315)](https://arxiv.org/pdf/2307.06315)

### Kandidaten-Notation
- [Snyder-Notation (SudokuBliss)](https://sudokubliss.com/guides/snyder-notation)
- [Pencil Marks (Puzzlemadness)](https://puzzlemadness.co.uk/howtoplay/sudoku/pencil-marks)

### Technik-Reihenfolge
- [SudokuWiki: Strategy Families](https://www.sudokuwiki.org/strategy_families)
- [HoDoKu: Einführung in die Techniken](https://hodoku.sourceforge.net/en/tech_intro.php)
- [Sudopedia: Solving technique](https://sudopedia.sudocue.net/index.php/Solving_technique)

### Druck
- [KDP: Trim size](https://kdp.amazon.com/help/topic/GVBQ3CMEQW3W2VL6): Mindestens 24 Seiten. Ob A5 möglich ist, muss im KDP-Menü geprüft werden.
- [Saxoprint: Datenblatt Klebebindung](https://api.saxoprint.de/print-templates/datasheets/de/datasheet_perfect-binding.pdf)
- [pdfbook2 (Ubuntu-Handbuch)](https://manpages.ubuntu.com/manpages/noble/man1/pdfbook2.1.html): Ausschießen als Broschüre, falls doch einmal ein Heft zu Hause gedruckt werden soll.

### Lern-Apps (Vorbild für die Sortierung nach Technik)
- [How To Sudoku](https://apps.apple.com/app/id6755764818)
- [Hintoku: Your Sudoku Coach](https://apps.apple.com/app/6744828400)
- [Sudoku Still: Learn Sudoku](https://apps.apple.com/app/id6792647620)
- [Sudoku Tutor](https://apps.apple.com/us/app/sudoku-tutor/id1536443796)
- [Sudoku 101](https://apps.apple.com/kg/app/sudoku-101-free/id293537451)

### Typst
- [Typst Page-Setup-Guide](https://typst.app/docs/guides/page-setup/): A5 sowie `inside`- und `outside`-Ränder.
- [Typst-Forum: abwechselnde Ränder für Druck und Bindung](https://forum.typst.app/t/how-to-alternate-page-margins-for-printing-and-binding-as-a-book/1901)
- [sudokyst (Typst Universe)](https://typst.app/universe/package/sudokyst): geprüft und nicht verwendet (siehe oben).
- [bookletic (Typst Universe)](https://typst.app/universe/package/bookletic): Kandidat für das Ausschießen als Broschüre in Phase 4.
- [typearea (Typst Universe)](https://typst.app/universe/package/typearea): Bindekorrektur.

### Schwierigkeitsbewertung (frühere Recherche für `human_rate` und `second_rate`)
- [Pelánek: Difficulty Rating of Sudoku Puzzles, arXiv 1403.7373](https://arxiv.org/abs/1403.7373): Wie viele Züge gerade möglich sind, beeinflusst die Lösungszeit stark.
- [arXiv 2005.14098](https://arxiv.org/abs/2005.14098): Vorgaben und Lösbarkeit mit Strategien.
- [HoDoKu](https://hodoku.sourceforge.net/): Technik-Namen und Lernmodus.
- [SudokuWiki](https://www.sudokuwiki.org/): Technik-Namen und Bewertung.
- [Eureka-Notation (Forum)](http://forum.enjoysudoku.com/eureka-notation-t3995.html): Schreibweise für Ketten.
