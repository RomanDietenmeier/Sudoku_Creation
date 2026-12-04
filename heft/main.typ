// Sudoku-Lernheft (DIN A5)
//   Daten erzeugen:   python book_data.py
//   PDF bauen:        typst compile heft/main.typ heft/build/heft.pdf
//   Schwarzweiß-Probe: typst compile --input sw=1 heft/main.typ heft/build/heft-sw.pdf
//   Live-Vorschau:    in VS Code mit Tinymist: "Typst Preview" öffnen
// Der Plan für das ganze Buch steht in heft/PLAN.md.
#import "vorlage.typ": *
#import "bausteine.typ": *
#import "sudoku.typ": sudoku, farben
#import "meilensteine.typ": meilenstein-texte
#import "lektionen/01-letzte-luecke.typ" as l01
#import "lektionen/02-letzte-luecke-block.typ" as l02
#import "lektionen/03-versteckter-einer-block.typ" as l03
#import "lektionen/04-versteckter-einer-linie.typ" as l04
#import "lektionen/05-nackter-einer.typ" as l05

#let titel = "Sudoku Schritt für Schritt"
#let lektionen = (l01, l02, l03, l04, l05)
#let ms(nr) = json("daten/meilenstein" + str(nr) + ".json")

#show: heft.with(titel: titel)

// ---------------------------------------------------------------- Seite 1: Titel
#{
  let i = l01.daten.idee
  v(14mm)
  align(center)[
    #text(size: 26pt, weight: "bold", fill: akzent, titel) \
    #v(2mm)
    #text(size: 12pt)[Das Übungsheft: kurz erklärt, sofort geübt.]
    #v(14mm)
    #sudoku(l01.daten.beispiel.vorher.values, size: 78mm, light: i.extent, dark: i.dark, text: i.text)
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
  row-gutter: 2.6mm,
  align: (center + horizon, left + horizon),
  ..zeile("!", farbe-idee, "Die Idee", [die Technik in zwei, drei Sätzen.]),
  ..zeile("▸", farbe-beispiel, "So geht's", [ein Beispiel, vorher und nachher.]),
  ..zeile("✎", farbe-aufgabe, "Aufgaben", [erst mit Hilfe, dann ohne, dann ein ganzes Sudoku.]),
  ..zeile("↺", farbe-erinnerung, "Zur Erinnerung", [eine Aufgabe aus einer früheren Lektion.]),
  ..zeile("★", farbe-tipp, "Tipp", [ein Kniff aus der Praxis.]),
  ..zeile("★", farbe-meilenstein, "Meilenstein", [zehn gemischte Sudokus zum Festigen.]),
)

#v(2mm)
*Die Farben in den Rätseln*
#let farbfeld(fill, inhalt: none, farbe: black, rahmen: none) = box(
  baseline: 25%,
  width: 6mm,
  height: 6mm,
  fill: fill,
  stroke: 0.6pt,
  inset: 0pt,
  {
    if rahmen != none { place(dx: 1pt, dy: 1pt, rect(width: 6mm - 2pt, height: 6mm - 2pt, stroke: 1.2pt + rahmen)) }
    align(center + horizon, text(fill: farbe, weight: "bold", inhalt))
  },
)
#grid(
  columns: (auto, 1fr),
  column-gutter: 3mm,
  row-gutter: 2.2mm,
  align: (center + horizon, left + horizon),
  farbfeld(farben.hell), [Hier hinschauen.],
  farbfeld(farben.dunkel, rahmen: farben.rahmen), [Hier gehört die Antwort hin.],
  farbfeld(farben.grau-fill, inhalt: "7", farbe: farben.grau-ziffer), [Brauchen Sie gerade nicht.],
  farbfeld(none, inhalt: "4", farbe: farben.eingetragen), [Neu eingetragen.],
)

#v(2mm)
*Festgefahren?* Hinten im Heft gibt es zu jedem ganzen Sudoku zwei *Hinweise* – erst wo, dann was.
Danach kommen die *Lösungen*. Nicht spicken – erst nach dem Versuch!

#tipp[Ein weicher Bleistift und ein Radiergummi sind die besten Freunde jedes Sudoku-Fans.]

// ---------------------------------------------------------------- Inhalt
#pagebreak()
#text(size: 15pt, weight: "bold", fill: akzent)[Inhalt]
#v(2mm)
#inhaltsverzeichnis()

// ---------------------------------------------------------------- Kapitel 1
#kapitel(1, "Ohne Notizen: die Einer", [Fünf Techniken, für die Sie nichts notieren müssen.])[
  #set text(size: 10pt)
  #for l in (l01, l02, l03) [- Lektion #l.daten.nr: #l.texte.titel \ ]
  - *Meilenstein 1:* #meilenstein-texte.at("1").titel
  #for l in (l04, l05) [- Lektion #l.daten.nr: #l.texte.titel \ ]
  - *Meilenstein 2:* #meilenstein-texte.at("2").titel
]

#lektion-seiten(l01.daten, l01.texte)
#lektion-seiten(l02.daten, l02.texte)
#lektion-seiten(l03.daten, l03.texte)
#meilenstein-seiten(ms(1), meilenstein-texte.at("1"), (l01, l02, l03).map(l => (l.daten, l.texte)))
#lektion-seiten(l04.daten, l04.texte)
#lektion-seiten(l05.daten, l05.texte)
#meilenstein-seiten(ms(2), meilenstein-texte.at("2"), lektionen.map(l => (l.daten, l.texte)))

// ---------------------------------------------------------------- Hinweise und Lösungen
#hinweise-seiten(json("daten/hinweise.json"))

#anhang("Lösungen")
#loesungen-lektion(l01.daten, l01.texte)
#loesungen-lektion(l02.daten, l02.texte)
#loesungen-lektion(l03.daten, l03.texte)
#loesungen-meilenstein(ms(1))
#loesungen-lektion(l04.daten, l04.texte)
#loesungen-lektion(l05.daten, l05.texte)
#loesungen-meilenstein(ms(2))
