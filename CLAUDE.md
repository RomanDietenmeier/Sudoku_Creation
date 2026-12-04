# Sudoku-Creator und Sudoku-Lernheft

## Projekt in Kürze

| Datei / Ordner | Zweck |
|---|---|
| `sudoku_engine.py` | Gemeinsame Engine. Sie enthält: Technik-Leiter mit 20 Stufen (`LADDER`, leichteste zuerst), `solve_with(puzzle, stage)`, `needed_stage`, `count_solutions`, `second_rate` (feine Bewertung) und `load_human_rate()`. |
| `creator.ipynb` | Erzeugt pro Technikstufe Intro- und Practice-Sudokus in `curriculum_sudokus.jsonl` und pro Level (Beginner bis Extreme) Sudokus in `level_sudokus.jsonl`. Hängt neue an (`APPEND = True`). |
| `book_data.py` | Exportiert die Aufgaben für das Heft als JSON nach `heft/daten/`, mit festem `SEED` und eingebauten Prüfungen. |
| `heft/` | Das DIN-A5-Lernheft in Typst (siehe unten). |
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

## Aufbau einer Lektion

| Baustein | Inhalt |
|---|---|
| **Die Idee** (orange, „!“) | 2–3 Sätze und ein Mini-Bild |
| **So geht's** (Akzentfarbe, „▸“) | Beispiel vorher → nachher, kurze Begründung |
| **Aufwärmen** (lila, „✎“) | Ausschnitte (Zeilen- und Spaltenstreifen); Antwort direkt in die Lücke schreiben |
| **Jetzt Sie!** | 2 Diagramme mit Hilfe, dann 2 ohne Hilfe, jeweils mit Antwort-Kästchen |
| **Ganzes Sudoku** | ein Sudoku aus dem Curriculum, groß genug zum Schreiben; „Geschafft? ☐“ und „Zeit: ___“ |
| **Tipp** (grün, „★“) | ein Praxis-Kniff |
| **Lösungen** | gesammelt hinten im Heft, mit Seitenverweis (`seite-von(<label>)`) |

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
  python book_data.py
  typst compile heft/main.typ heft/build/heft.pdf
  typst compile --format png --ppi 110 heft/main.typ "heft/build/seite-{p}.png"   # Vorschau-Bilder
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

| Phase | Inhalt | Stand |
|---|---|---|
| 0 | Vorlage, `sudoku.typ`, Datenexport, Lektion 1 „Die letzte Lücke“ | erledigt am 04.12.2026, vom Nutzer für gut befunden |
| 1 | Lektionen für die Stufen 0–4 (letzte Lücke in Zeile/Spalte und im Block, versteckter Einer im Block und in Zeile/Spalte, nackter Einer) und Mischrunde 1 | offen |
| 2 | Kandidatenschreibweise sowie die Stufen 5–8 (Pointing, Claiming, nacktes und verstecktes Paar) | offen |
| 3 | Stufen 9–19 (Dreier, X-Wing, Flügel, Färben, Rechteck, Swordfish, Ketten) | offen |
| 4 | Schwierigkeitsteil mit `level_sudokus.jsonl`, Umschlag, Druck (A5-Seiten als Broschüre auf A4) | offen |

## Quellen

### Didaktik
- [Worked-example effect (Wikipedia)](https://en.wikipedia.org/wiki/Worked-example_effect): Beispiele vor Aufgaben, kognitive Belastung, Expertise-Reversal.
- [UCF Faculty Center: Handout zu Worked und Faded Examples](https://fctl.ucf.edu/wp-content/uploads/sites/15/2022/09/2022-09-20_Main_Handout.pdf): Lösungsschritte schrittweise weglassen.
- [Universität Utrecht: Testing-Effekt und Beispiel-Aufgabe-Paare](https://dspace.library.uu.nl/bitstream/handle/1874/327549/Testing.pdf?sequence=1): Beispiel-Aufgabe-Paare bieten Abrufübung.
- [Andy Matuschak: Worked example effect](https://notes.andymatuschak.org/zD8D8PPRBDEFk3JeM2vaWrn).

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
