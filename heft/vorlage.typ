// vorlage.typ – Seitenformat, Schrift und Bausteine des Hefts
#import "sudoku.typ": farben

#let akzent = farben.eingetragen
#let schrift = ("Ubuntu", "DejaVu Sans")

#let farbe-idee = rgb("#e07a1f")
#let farbe-beispiel = akzent
#let farbe-aufgabe = rgb("#5b4b9a")
#let farbe-tipp = rgb("#3a8a3a")

// ---------------------------------------------------------------- Seite

#let heft(titel: "", body) = {
  set document(title: titel)
  set page(
    "a5",
    margin: (inside: 18mm, outside: 13mm, top: 15mm, bottom: 18mm),
    footer: context {
      let n = counter(page).get().first()
      if n > 2 {
        // Seitenzahl außen: rechte Seiten (ungerade) rechts, linke Seiten links
        align(if calc.odd(n) { right } else { left }, text(size: 8pt, fill: luma(130), str(n)))
      }
    },
  )
  set text(font: schrift, size: 10pt, lang: "de", region: "DE")
  set par(leading: 0.62em, spacing: 0.9em)
  set list(marker: text(fill: akzent)[•])
  body
}

// ---------------------------------------------------------------- Bausteine

// runder Anstecker mit Symbol
#let abzeichen(symbol, farbe) = box(baseline: 20%, circle(
  radius: 6pt,
  fill: farbe,
  stroke: none,
  align(center + horizon, text(size: 7.5pt, weight: "bold", fill: white, symbol)),
))

#let kasten(symbol, titel, farbe, body) = block(
  width: 100%,
  inset: (left: 9pt, right: 8pt, y: 7pt),
  fill: farbe.lighten(90%),
  stroke: (left: 2.5pt + farbe),
  radius: (right: 3pt),
  breakable: false,
  above: 1.1em,
  below: 1.1em,
)[
  #block(below: 0.6em)[#abzeichen(symbol, farbe) #h(2pt) #text(weight: "bold", fill: farbe.darken(10%), titel)]
  #body
]

#let idee(body) = kasten("!", "Die Idee", farbe-idee, body)
#let beispiel(body) = kasten("▸", "So geht's", farbe-beispiel, body)
#let tipp(body) = kasten("★", "Tipp", farbe-tipp, body)

// Überschrift einer Aufgabenseite
#let aufgabe(titel, unterzeile: none) = block(above: 0.4em, below: 0.9em)[
  #abzeichen("✎", farbe-aufgabe) #h(2pt) #text(size: 13pt, weight: "bold", fill: farbe-aufgabe, titel)
  #if unterzeile != none [ \ #text(size: 9.5pt, unterzeile)]
]

// leeres Kästchen für eine Antwort
#let antwort = box(baseline: 25%, width: 7mm, height: 7mm, stroke: 0.8pt + farbe-aufgabe, radius: 2pt)

// Kopf einer Lektion; beginnt immer auf einer linken Seite, damit die Lektion als Doppelseite aufliegt
#let lektion(nr, titel, unterzeile) = {
  pagebreak(to: "even", weak: true)
  block(width: 100%, fill: akzent, inset: (x: 10pt, y: 9pt), radius: 4pt, below: 1em)[
    #set text(fill: white)
    #text(size: 8.5pt, tracking: 0.5pt)[LEKTION #nr] \
    #text(size: 18pt, weight: "bold", titel) \
    #text(size: 9.5pt, unterzeile)
  ]
}

// kleine Bildunterschrift unter einem Diagramm
#let unterschrift(body) = align(center, text(size: 8.5pt, fill: luma(90), body))

// Zelle "r3c4" -> "Zeile 3, Spalte 4"
#let zelle-wort(name) = {
  let m = name.match(regex("^r([1-9])c([1-9])$"))
  "Zeile " + m.captures.at(0) + ", Spalte " + m.captures.at(1)
}

// Seitenzahl eines Labels, für Rückverweise im Lösungsteil
#let seite-von(lab) = context counter(page).at(lab).first()
