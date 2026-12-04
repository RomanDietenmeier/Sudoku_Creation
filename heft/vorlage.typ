// vorlage.typ – Seitenformat, Schrift und Bausteine des Hefts
#import "sudoku.typ": farben, farbe

#let akzent = farben.eingetragen
#let schrift = ("Ubuntu", "DejaVu Sans")

#let farbe-idee = farbe(rgb("#e07a1f"))
#let farbe-beispiel = akzent
#let farbe-aufgabe = farbe(rgb("#5b4b9a"))
#let farbe-tipp = farbe(rgb("#3a8a3a"))
#let farbe-erinnerung = farbe(rgb("#8a5a2b"))
#let farbe-meilenstein = farbe(rgb("#c0392b"))

#let ANZAHL-TECHNIKEN = 20

// ---------------------------------------------------------------- Seite

#let heft(titel: "", body) = {
  set document(title: titel)
  set page(
    "a5",
    // Innenrand 20 mm: Reserve für die Klebebindung
    margin: (inside: 20mm, outside: 13mm, top: 15mm, bottom: 18mm),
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
  // Überschriften werden in den Köpfen von Kapiteln, Lektionen und Meilensteinen gezeichnet;
  // hier nur Grundstil (das Inhaltsverzeichnis liest sie mit query)
  show heading: it => block(above: 0pt, below: 0pt, spacing: 0pt, it.body)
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
#let erinnerung(body) = kasten("↺", "Zur Erinnerung", farbe-erinnerung, body)

// Überschrift einer Aufgabenseite
#let aufgabe(titel, unterzeile: none) = block(above: 0.4em, below: 0.9em)[
  #abzeichen("✎", farbe-aufgabe) #h(2pt) #text(size: 13pt, weight: "bold", fill: farbe-aufgabe, titel)
  #if unterzeile != none [ \ #text(size: 9.5pt, unterzeile)]
]

// leeres Kästchen für eine Antwort
#let antwort = box(baseline: 25%, width: 7mm, height: 7mm, stroke: 0.8pt + farbe-aufgabe, radius: 2pt)

// Kästchen zum Abhaken
#let haken = box(baseline: 15%, width: 4mm, height: 4mm, stroke: 0.8pt + farbe-aufgabe, radius: 1pt)

// Linie zum Eintragen der Zeit
#let zeitlinie(breite: 28mm) = box(width: breite, stroke: (bottom: 0.6pt + luma(120)), height: 4mm)

// Fortschrittsbalken: "Technik 3 von 20"
#let fortschritt(n) = {
  let feld(voll) = box(width: 2.2mm, height: 2.2mm, radius: 0.5pt, fill: if voll { white } else {
    white.transparentize(65%)
  })
  box(baseline: 10%, stack(dir: ltr, spacing: 0.45mm, ..range(ANZAHL-TECHNIKEN).map(k => feld(k < n))))
  h(2mm)
  text(size: 7.5pt)[Technik #n von #ANZAHL-TECHNIKEN]
}

// Kopf einer Lektion; beginnt immer auf einer linken Seite, damit die Lektion als Doppelseite aufliegt.
// technik: Nummer der Technik (1–20) für den Fortschrittsbalken, none bei Werkzeug-Lektionen
#let lektion(nr, titel, unterzeile, technik: none) = {
  pagebreak(to: "even", weak: true)
  block(width: 100%, fill: akzent, inset: (x: 10pt, y: 9pt), radius: 4pt, below: 1em)[
    #set text(fill: white)
    #set par(leading: 0.45em, spacing: 0pt)
    #grid(
      columns: (auto, 1fr),
      align: (left + horizon, right + horizon),
      text(size: 8.5pt, tracking: 0.5pt)[LEKTION #nr], if technik != none { fortschritt(technik) },
    )
    #v(2.5mm)
    #text(size: 18pt, weight: "bold", heading(level: 2, supplement: [Lektion #nr], titel))
    #v(2mm)
    #text(size: 9.5pt, unterzeile)
  ]
}

// Kopf eines Meilensteins
#let meilenstein-kopf(nr, titel, unterzeile) = {
  pagebreak(to: "even", weak: true)
  block(width: 100%, fill: farbe-meilenstein, inset: (x: 10pt, y: 9pt), radius: 4pt, below: 1em)[
    #set text(fill: white)
    #set par(leading: 0.45em, spacing: 0pt)
    #text(size: 8.5pt, tracking: 0.5pt)[★ MEILENSTEIN #nr]
    #v(2.5mm)
    #text(size: 18pt, weight: "bold", heading(level: 2, supplement: [Meilenstein #nr], titel))
    #v(2mm)
    #text(size: 9.5pt, unterzeile)
  ]
}

// Kapitel-Titelseite (immer rechts)
#let kapitel(nr, titel, unterzeile, inhalt) = {
  pagebreak(to: "odd", weak: true)
  v(28mm)
  text(size: 11pt, weight: "bold", fill: akzent, tracking: 1pt)[KAPITEL #nr]
  v(2mm)
  block({
    set par(leading: 0.3em)
    text(size: 24pt, weight: "bold", fill: akzent, heading(level: 1, supplement: [Kapitel #nr], titel))
  })
  v(3mm)
  text(size: 11pt, unterzeile)
  v(10mm)
  inhalt
  pagebreak()
}

// Überschrift eines Anhangs (Hinweise, Lösungen)
#let anhang(titel) = {
  pagebreak(weak: true)
  text(size: 15pt, weight: "bold", fill: akzent, heading(level: 1, supplement: [Anhang], titel))
  v(3mm)
}

// Inhaltsverzeichnis aus den Überschriften
#let inhaltsverzeichnis() = context {
  let punkte = box(width: 1fr, repeat(text(fill: luma(170))[.#h(1.5pt)]))
  for e in query(heading) {
    let seite = counter(page).at(e.location()).first()
    if e.level == 1 {
      v(2.2mm)
      link(e.location())[#text(weight: "bold", fill: akzent)[#if e.supplement != none [#e.supplement · ]#e.body] #punkte #seite]
      linebreak()
    } else {
      h(4mm)
      link(e.location())[#text(size: 9pt)[#e.supplement · #e.body] #punkte #text(size: 9pt, str(seite))]
      linebreak()
    }
  }
}

// kleine Bildunterschrift unter einem Diagramm
#let unterschrift(body) = align(center, text(size: 8.5pt, fill: luma(90), body))

// Zelle "r3c4" -> "Zeile 3, Spalte 4"
#let zelle-wort(name) = {
  let m = name.match(regex("^r([1-9])c([1-9])$"))
  "Zeile " + m.captures.at(0) + ", Spalte " + m.captures.at(1)
}

// Einheit "b9" -> "Block 9", "r3" -> "Zeile 3", "c4" -> "Spalte 4"
#let einheit-wort(u) = (r: "Zeile ", c: "Spalte ", b: "Block ").at(u.first()) + u.slice(1)

// "Block 5" -> "im gelb hervorgehobenen Block 5", "Zeile 3" -> "in der gelb hervorgehobenen Zeile 3"
#let einheit-im(wort) = if wort.starts-with("Block") { "im gelb hervorgehobenen " + wort } else {
  "in der gelb hervorgehobenen " + wort
}

// Seitenzahl eines Labels, für Rückverweise
#let seite-von(lab) = context counter(page).at(if type(lab) == str { label(lab) } else { lab }).first()
