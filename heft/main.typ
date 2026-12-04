// Sudoku-Lernheft (DIN A5)
//   Daten erzeugen:   python book_data.py
//   PDF bauen:        typst compile heft/main.typ heft/build/heft.pdf
//   Live-Vorschau:    in VS Code mit Tinymist: "Typst Preview" öffnen
#import "vorlage.typ": *
#import "sudoku.typ": sudoku, farben
#import "lektionen/01-letzte-luecke.typ": lektion-01, loesungen-01

#let titel = "Sudoku Schritt für Schritt"

#show: heft.with(titel: titel)

// ---------------------------------------------------------------- Seite 1: Titel
#{
  let d = json("daten/lektion01.json")
  v(14mm)
  align(center)[
    #text(size: 26pt, weight: "bold", fill: akzent, titel) \
    #v(2mm)
    #text(size: 12pt)[Das Übungsheft: kurz erklärt, sofort geübt.]
    #v(14mm)
    #let ex = d.example
    #let fragezeichen = (:)
    #fragezeichen.insert(ex.cell, "?")
    #sudoku(ex.values, size: 78mm, light: ex.unit, dark: ex.cell, text: fragezeichen)
    #v(1fr)
  ]
}
#v(1fr)
#align(center, text(size: 9pt, fill: luma(110))[Vom ersten Kästchen bis zur XY-Kette – eine Technik nach der anderen.])

// ---------------------------------------------------------------- Seite 2: Besitzer
#pagebreak()
#v(1fr)
#align(center)[
  Dieses Heft gehört:
  #v(8mm)
  #line(length: 70mm, stroke: 0.6pt + luma(120))
]
#v(1fr)

// ---------------------------------------------------------------- Seite 3: Anleitung
#pagebreak()
#text(size: 15pt, weight: "bold", fill: akzent)[So arbeiten Sie mit diesem Heft]

Jede Lektion zeigt *eine* neue Technik – und zwar so kurz wie möglich.
Danach sind sofort Sie dran. Theorie zum Auswendiglernen gibt es nicht.

#let zeile(sym, farbe, titel, text-inhalt) = (abzeichen(sym, farbe), [*#titel* – #text-inhalt])
#grid(
  columns: (auto, 1fr),
  column-gutter: 3mm,
  row-gutter: 3mm,
  align: (center + horizon, left + horizon),
  ..zeile("!", farbe-idee, "Die Idee", [die Technik in zwei, drei Sätzen.]),
  ..zeile("▸", farbe-beispiel, "So geht's", [ein Beispiel, vorher und nachher.]),
  ..zeile("✎", farbe-aufgabe, "Aufgaben", [erst kleine Ausschnitte, dann ganze Sudokus.]),
  ..zeile("★", farbe-tipp, "Tipp", [ein Kniff aus der Praxis.]),
)

#v(3mm)
*Die Farben in den Rätseln*
#let farbfeld(fill, inhalt: none, farbe: black) = box(
  baseline: 25%,
  width: 6mm,
  height: 6mm,
  fill: fill,
  stroke: 0.6pt,
  align(center + horizon, text(fill: farbe, weight: "bold", inhalt)),
)
#grid(
  columns: (auto, 1fr),
  column-gutter: 3mm,
  row-gutter: 2.5mm,
  align: (center + horizon, left + horizon),
  farbfeld(farben.hell), [Hier hinschauen.],
  farbfeld(farben.dunkel), [Hier gehört die Antwort hin.],
  farbfeld(farben.grau-fill, inhalt: "7", farbe: farben.grau-ziffer), [Brauchen Sie gerade nicht.],
  farbfeld(none, inhalt: "4", farbe: farben.eingetragen), [Neu eingetragen.],
)

#v(3mm)
*Die Lösungen* stehen ganz hinten. Nicht spicken – erst nach dem Versuch!

#tipp[Ein weicher Bleistift und ein Radiergummi sind die besten Freunde jedes Sudoku-Fans.]

// ---------------------------------------------------------------- Lektionen
#lektion-01()

// ---------------------------------------------------------------- Lösungen
#pagebreak()
#text(size: 15pt, weight: "bold", fill: akzent)[Lösungen]
#v(2mm)
#loesungen-01()
