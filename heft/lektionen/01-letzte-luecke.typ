// Lektion 1 – Die letzte Lücke (Stufe 0: full_house_line)
// Daten: ../daten/lektion01.json, erzeugt mit `python book_data.py`
#import "../vorlage.typ": *
#import "../sudoku.typ": sudoku

#let d = json("../daten/lektion01.json")

#let _eins(schluessel, wert) = {
  let t = (:)
  t.insert(schluessel, wert)
  t
}
#let _zahlen(liste) = liste.map(str).join(", ", last: " und ")
#let _zelle(i) = "r" + str(calc.div-euclid(i, 9) + 1) + "c" + str(calc.rem(i, 9) + 1)
#let _luecken(werte) = range(81).filter(i => werte.at(i) == "0").map(_zelle)

#let lektion-01() = {
  let ex = d.example

  // ---------------------------------------------------------------- linke Seite: Idee und Beispiel
  lektion(1, "Die letzte Lücke", "Eine Zahl fehlt noch – welche?")

  idee[
    Jede Zeile und jede Spalte braucht die Zahlen 1 bis 9 – jede genau einmal.
    Fehlt nur noch *eine*, zählen Sie kurz durch: Welche Zahl ist nicht da? Fertig.
    #v(0.5em)
    #align(center, sudoku(ex.values, size: 81mm, extent: ex.unit, dark: ex.cell, text: _eins(ex.cell, "?")))
  ]

  beispiel[
    Schauen Sie auf #ex.unit_word. Dort stehen schon die #_zahlen(ex.present).
    Es fehlt nur die *#ex.answer* – also gehört sie in die Lücke.
    #v(0.5em)
    #grid(
      columns: (1fr, auto, 1fr),
      align: center + horizon,
      sudoku(ex.values, size: 46mm, light: ex.unit, dark: ex.cell, dim: ex.dim),
      text(size: 16pt, fill: akzent, "→"),
      sudoku(ex.after, size: 46mm, light: ex.unit, dark: ex.cell, dim: ex.dim, placed: ex.cell),
    )
  ]

  tipp[
    Fangen Sie dort an, wo fast alles schon voll ist.
    Spalten funktionieren genauso – einfach von oben nach unten lesen.
  ]

  // ---------------------------------------------------------------- rechte Seite: Aufwärmen
  pagebreak()
  [#aufgabe("Aufwärmen", unterzeile: [Welche Zahl fehlt? Schreiben Sie sie direkt in die Lücke.]) <l01-aufwaermen>]

  let buchstabe(n) = text(weight: "bold", fill: farbe-aufgabe, "abcdef".at(n) + ")")
  let zeilen = d.warmups.filter(w => w.extent.starts-with("r"))
  let spalten = d.warmups.filter(w => w.extent.starts-with("c"))

  grid(
    columns: (auto, auto),
    column-gutter: 4mm,
    row-gutter: 5mm,
    align: horizon,
    ..zeilen.enumerate().map(((n, w)) => (buchstabe(n), sudoku(w.values, size: 81mm, extent: w.extent))).flatten(),
  )
  v(4mm)
  [Und jetzt senkrecht – Spalten lesen Sie von oben nach unten:]
  v(2mm)
  align(center, grid(
    columns: spalten.len(),
    column-gutter: 16mm,
    row-gutter: 2mm,
    align: center,
    ..spalten.enumerate().map(((n, w)) => buchstabe(n + zeilen.len())),
    ..spalten.map(w => sudoku(w.values, size: 72mm, extent: w.extent)),
  ))

  // ---------------------------------------------------------------- linke Seite: Jetzt Sie!
  pagebreak()
  [#aufgabe("Jetzt Sie!", unterzeile: [Welche Zahl gehört in das kräftig gelbe Feld?]) <l01-aufgaben>]

  let karte(n, t) = {
    let hilfe = if t.help { (light: t.light, dim: t.dim) } else { (:) }
    stack(
      spacing: 2mm,
      sudoku(t.values, size: 50mm, dark: t.cell, ..hilfe),
      box(width: 50mm)[
        #text(weight: "bold", fill: farbe-aufgabe, str(n + 1)) #h(1mm)
        #text(size: 8.5pt, if t.help { t.unit_word } else { "ohne Hilfe" })
        #h(1fr) Antwort: #antwort
      ],
    )
  }
  let mit = d.tasks.filter(t => t.help)
  let ohne = d.tasks.filter(t => not t.help)

  align(center, grid(columns: 2, column-gutter: 8mm, ..mit.enumerate().map(((n, t)) => karte(n, t))))
  v(3mm)
  [*Jetzt ohne Hilfe:* Welche Zeile oder Spalte ist schon fast voll?]
  v(2mm)
  align(center, grid(columns: 2, column-gutter: 8mm, ..ohne.enumerate().map(((n, t)) => karte(n + mit.len(), t))))

  // ---------------------------------------------------------------- rechte Seite: ganzes Sudoku
  pagebreak()
  let e = d.exercise
  [#aufgabe("Ihr erstes ganzes Sudoku", unterzeile: [
    #e.gaps Lücken. Nicht jede ist sofort die letzte in ihrer Zeile oder Spalte –
    aber mit jeder Zahl, die Sie eintragen, wird eine andere zur letzten.
  ]) <l01-sudoku>]
  v(3mm)
  align(center, sudoku(e.values, size: 108mm))
  v(1fr)
  tipp[Festgefahren? Irgendwo gibt es immer eine Zeile oder Spalte mit nur einer Lücke – suchen Sie zuerst die vollsten.]
  [Geschafft? #box(baseline: 15%, width: 4mm, height: 4mm, stroke: 0.8pt + farbe-aufgabe, radius: 1pt)
    #h(1fr) Zeit: #box(width: 28mm, stroke: (bottom: 0.6pt + luma(120)), height: 4mm)]
}

#let loesungen-01() = {
  let e = d.exercise
  text(size: 11pt, weight: "bold", fill: akzent)[Lektion 1 · Die letzte Lücke]
  v(1mm)
  let buchstaben = "abcdef"
  let zeilen = d.warmups.filter(w => w.extent.starts-with("r"))
  let spalten = d.warmups.filter(w => w.extent.starts-with("c"))
  let aufwaermen = (zeilen + spalten).enumerate().map(((n, w)) => buchstaben.at(n) + ") " + str(w.answer))
  let aufgaben = d.tasks.enumerate().map(((n, t)) => str(n + 1) + ") " + str(t.answer) + " (" + t.unit_word + ")")
  [*Aufwärmen* (S. #seite-von(<l01-aufwaermen>)): #aufwaermen.join(" · ") \
    *Jetzt Sie!* (S. #seite-von(<l01-aufgaben>)): #aufgaben.join(" · ") \
    *Ganzes Sudoku* (S. #seite-von(<l01-sudoku>)), eingetragene Zahlen farbig:]
  v(1mm)
  sudoku(e.solution, size: 54mm, placed: _luecken(e.values))
}
