// bausteine.typ – wiederkehrende Seiten des Hefts: Lektion, Meilenstein, Spickzettel, Hinweise, Lösungen
//
// Eine Lektion besteht aus Daten (heft/daten/lektionNN.json, von book_data.py) und Texten
// (heft/lektionen/NN-name.typ). Die Texte stehen in einem Dictionary:
//   titel, unterzeile, merksatz          Kopf der Lektion und Spickzettel
//   idee: d => [...]                     Kasten "Die Idee" (d = ganze Lektionsdaten)
//   beispiel: b => [...]                 Kasten "So geht's" (b = beispiel.daten)
//   warum: b => [...]                    Warum-Frage unter dem Beispiel (optional)
//   tipp                                 Tipp auf der ersten Seite
//   aufwaermen, senkrecht (nur Streifen) Unterzeilen der Aufwärm-Seite
//   jetzt-sie, ohne-hilfe                Texte der Aufgaben-Seite
//   sudoku-titel, sudoku-text: s => [...], sudoku-tipp
#import "vorlage.typ": *
#import "sudoku.typ": sudoku, farben

// ---------------------------------------------------------------- Diagramme

// Diagramm-Dictionary aus den JSON-Daten zeichnen; groesse überschreibt die Größe aus den Daten
#let diagramm(dg, groesse: auto) = {
  let args = dg
  let values = args.remove("values")
  let g = args.remove("groesse", default: 50)
  sudoku(values, size: if groesse == auto { g * 1mm } else { groesse }, ..args)
}

#let _luecken(werte) = range(81).filter(i => werte.at(i) == "0").map(i => (
  "r" + str(calc.div-euclid(i, 9) + 1) + "c" + str(calc.rem(i, 9) + 1)
))

#let lname(nr, teil) = "l" + (if nr < 10 { "0" } else { "" }) + str(nr) + "-" + teil

#let buchstabe(n) = text(weight: "bold", fill: farbe-aufgabe, "abcdefghij".at(n) + ")")

// Leiste 1–9 zum Durchstreichen der Zahlen, die man schon sieht
#let ziffernleiste = box(grid(
  columns: 9,
  ..range(1, 10).map(k => box(width: 5mm, height: 5mm, stroke: 0.4pt + luma(160), align(
    center + horizon,
    text(size: 8pt, fill: luma(90), str(k)),
  ))),
))

// Kurze Frage unter einer Aufgabenkarte: beim versteckten Einer "Die *4* in Block 9",
// sonst der Text aus den Daten; ohne Hilfe steht keine Frage darunter (sie steht über den Karten)
#let _kartenfrage(t) = {
  let p = t.at("pruef", default: none)
  if t.at("frage", default: "ohne Hilfe") == "ohne Hilfe" { none } else if p != none and p.art == "versteckt" [
    Die #text(weight: "bold", size: 10pt, str(p.digit)) in #einheit-wort(p.unit)
  ] else { t.frage }
}

// Aufgabenkarte: Diagramm, darunter Nummer, kurze Frage und Antwortkästchen
#let karte(marke, t) = {
  let breite = t.diagram.groesse * 1mm
  stack(
    spacing: 2mm,
    diagramm(t.diagram),
    box(width: breite)[#marke #h(1mm) #text(size: 8.5pt, _kartenfrage(t)) #h(1fr) Antwort: #antwort],
    ..if t.at("ziffernleiste", default: false) { (ziffernleiste,) } else { () },
  )
}

#let kartenpaar(marken, tasks) = align(center, grid(
  columns: tasks.len(),
  column-gutter: 8mm,
  ..tasks.zip(marken).map(((t, m)) => karte(m, t)),
))

// ---------------------------------------------------------------- Hinweise und Lösungen

// Kopf der Lösungsseiten (nach jeder Lektion und jedem Meilenstein)
#let loesungs-kopf(titel) = block(above: 0.4em, below: 0.9em)[
  #abzeichen("✓", farbe-tipp) #h(2pt) #text(size: 13pt, weight: "bold", fill: farbe-tipp, titel)
]

// Zwei Hinweise zu einem ganzen Sudoku: erst wo, dann was (auf dem Kopf)
#let hinweis-kasten(hw, titel: "Festgefahren beim ganzen Sudoku?") = kasten("?", titel, farbe-idee)[
  Lesen Sie zuerst nur *Hinweis 1*. Hilft das nicht, drehen Sie das Heft.
  #v(1mm)
  *Hinweis 1:* #hw.ort
  #v(1mm)
  #rotate(180deg, reflow: true, text(fill: luma(60))[*Hinweis 2:* #hw.was])
]

// Einheitsart des Feldes, ohne Nummer: Man muss nichts abzählen
#let _einheit-art(u) = (r: "in der Zeile", c: "in der Spalte", b: "im Block").at(u.first())

// Antwort in Klartext: fett die Antwort, dahinter kurz das Warum
#let antwort-satz(w) = {
  let p = w.pruef
  let a = text(weight: "bold", fill: farbe-aufgabe, str(w.antwort))
  if p.art == "streifen" [#a – nur sie fehlte noch.] else if p.art == "letzte_luecke" [
    #a – #_einheit-art(p.unit) des gelben Feldes fehlte nur noch die #p.digit.
  ] else if p.art == "versteckt" [
    #a – nur dort hat die #p.digit #_einheit-art(p.unit) noch Platz.
  ] else if p.art == "nackt" [
    #a – nur sie passt noch ins Feld.
  ]
}

#let _antwortliste(titel, lab, items, marke) = block(breakable: false, below: 3mm)[
  #text(weight: "bold", fill: farbe-aufgabe, titel)
  #if lab != none { text(size: 8.5pt, fill: luma(110))[(Seite #seite-von(lab))] }
  #v(0.5mm)
  #grid(
    columns: (5mm, 1fr),
    row-gutter: 1.8mm,
    ..items.enumerate().map(((n, w)) => (marke(n), text(size: 9pt, antwort-satz(w)))).flatten(),
  )
]

#let loesungen-lektion(d) = {
  let nr = d.nr
  let klein(n) = text(weight: "bold", fill: farbe-aufgabe, "abcdefghij".at(n) + ")")
  let zahl(n) = text(weight: "bold", fill: farbe-aufgabe, str(n + 1) + ")")
  _antwortliste("Aufwärmen", lname(nr, "aufwaermen"), d.aufwaermen.items, klein)
  _antwortliste("Jetzt Sie!", lname(nr, "aufgaben"), d.aufgaben, zahl)
  if d.at("erinnerung", default: none) != none {
    _antwortliste("Zur Erinnerung", lname(nr, "aufwaermen"), (d.erinnerung,), n => text(fill: farbe-erinnerung, "↺"))
  }
  v(1fr)
  align(center, stack(
    spacing: 1.5mm,
    text(weight: "bold", fill: farbe-aufgabe)[Lösung des ganzen Sudokus von Seite #seite-von(d.sudoku.label)],
    text(size: 8.5pt, fill: luma(110))[Farbig: die Zahlen, die Sie eingetragen haben.],
    sudoku(d.sudoku.solution, size: 58mm, placed: _luecken(d.sudoku.values)),
  ))
}

// ---------------------------------------------------------------- Lektion

#let _aufwaermen(a, t) = {
  if a.art == "streifen" {
    let zeilen = a.items.filter(w => w.diagram.extent.starts-with("r"))
    let spalten = a.items.filter(w => w.diagram.extent.starts-with("c"))
    grid(
      columns: (auto, auto),
      column-gutter: 4mm,
      row-gutter: 5mm,
      align: horizon,
      ..zeilen.enumerate().map(((n, w)) => (buchstabe(n), diagramm(w.diagram))).flatten(),
    )
    v(4mm)
    t.at("senkrecht", default: [])
    v(2mm)
    align(center, grid(
      columns: spalten.len(),
      column-gutter: 16mm,
      row-gutter: 2mm,
      align: center,
      ..spalten.enumerate().map(((n, w)) => buchstabe(n + zeilen.len())),
      ..spalten.map(w => diagramm(w.diagram)),
    ))
  } else if a.art == "bloecke" {
    align(center, grid(
      columns: 3,
      column-gutter: 10mm,
      row-gutter: 6mm,
      ..a.items.enumerate().map(((n, w)) => stack(spacing: 1.5mm, align(left, buchstabe(n)), diagramm(w.diagram))),
    ))
  } else if a.art == "karten" {
    kartenpaar(range(a.items.len()).map(buchstabe), a.items)
  }
}

#let _erinnerung(e) = erinnerung[
  #grid(
    columns: (auto, 1fr),
    column-gutter: 4mm,
    align: horizon,
    diagramm(e.diagram, groesse: 44mm),
    [
      #text(size: 8.5pt, fill: luma(80))[Aus Lektion #e.lektion] \
      #e.frage_lang
      #v(2mm)
      Antwort: #antwort
    ],
  )
]

// Bricht ab, wenn eine Seite einer Lektion übergelaufen ist und der Rhythmus links/rechts nicht mehr stimmt
#let _seite-pruefen(nr, teil, rechts) = context {
  let seite = here().page()
  assert(
    calc.odd(seite) == rechts,
    message: "Lektion " + str(nr) + ": '" + teil + "' steht auf Seite " + str(seite) + " – die Seite davor ist übergelaufen",
  )
}

#let lektion-seiten(d, t) = {
  let nr = d.nr

  // ---- linke Seite: Idee, Beispiel, Tipp
  lektion(nr, t.titel, t.unterzeile, technik: d.stage + 1)
  let bild = d.at("idee", default: none)
  idee(if bild != none and bild.at("extent", default: "").starts-with("b") {
    // ein Block passt neben den Text
    grid(columns: (1fr, auto), column-gutter: 5mm, align: horizon, (t.idee)(d), diagramm(bild, groesse: 72mm))
  } else [
    #(t.idee)(d)
    #if bild != none {
      v(0.5em)
      align(center, diagramm(bild))
    }
  ])
  let b = d.beispiel
  beispiel[
    #(t.beispiel)(b.daten)
    #v(0.5em)
    #grid(
      columns: (1fr, auto, 1fr),
      align: center + horizon,
      diagramm(b.vorher), text(size: 16pt, fill: akzent, "→"), diagramm(b.nachher),
    )
    #if "warum" in t {
      v(0.3em)
      (t.warum)(b.daten)
    }
  ]
  tipp(t.tipp)

  // ---- rechte Seite: Aufwärmen und Erinnerung
  pagebreak()
  _seite-pruefen(nr, "Aufwärmen", true)
  [#aufgabe("Aufwärmen", unterzeile: t.aufwaermen) #label(lname(nr, "aufwaermen"))]
  _aufwaermen(d.aufwaermen, t)
  if d.at("erinnerung", default: none) != none {
    v(1fr)
    _erinnerung(d.erinnerung)
  }

  // ---- linke Seite: Jetzt Sie! (mit Hilfe, dann ohne)
  pagebreak()
  _seite-pruefen(nr, "Jetzt Sie!", false)
  [#aufgabe("Jetzt Sie!", unterzeile: t.jetzt-sie) #label(lname(nr, "aufgaben"))]
  let mit = d.aufgaben.slice(0, 2)
  let ohne = d.aufgaben.slice(2)
  let marke(n) = text(weight: "bold", fill: farbe-aufgabe, str(n))
  kartenpaar((marke(1), marke(2)), mit)
  v(3mm)
  t.ohne-hilfe
  v(2mm)
  kartenpaar((marke(3), marke(4)), ohne)

  // ---- rechte Seite: ganzes Sudoku
  pagebreak()
  let s = d.sudoku
  _seite-pruefen(nr, "ganzes Sudoku", true)
  [#aufgabe(t.sudoku-titel, unterzeile: (t.sudoku-text)(s)) #label(s.label)]
  v(3mm)
  align(center, sudoku(s.values, size: 108mm))
  v(1fr)
  tipp[#t.sudoku-tipp Zwei Hinweise und die Lösung stehen auf der Rückseite.]
  [Geschafft? #haken #h(1fr) Zeit: #zeitlinie()]

  // ---- linke Seite (Rückseite des Sudokus): Hinweise und Lösungen
  pagebreak()
  _seite-pruefen(nr, "Lösungen", false)
  [#loesungs-kopf[Hinweise und Lösungen] #label(lname(nr, "loesungen"))]
  hinweis-kasten(s.hinweis)
  loesungen-lektion(d)

  // ---- rechte Seite: Bonus-Sudoku, Lösung auf dem Kopf
  pagebreak()
  let b = d.bonus
  _seite-pruefen(nr, "Bonus-Sudoku", true)
  [#aufgabe("Noch eins?", unterzeile: [Ein Bonus-Sudoku zum Festigen. Die Lösung steht unten – auf dem Kopf.]) #label(b.label)]
  align(center, sudoku(b.values, size: 100mm))
  v(2mm)
  [Geschafft? #haken #h(1fr) Zeit: #zeitlinie()]
  v(1fr)
  align(center, rotate(180deg, reflow: true, stack(
    spacing: 1.5mm,
    text(size: 7.5pt, fill: luma(110))[Lösung des Bonus-Sudokus],
    sudoku(b.solution, size: 34mm, placed: _luecken(b.values)),
  )))
}

// ---------------------------------------------------------------- Spickzettel und Meilenstein

// eintraege: Array von (lektionsdaten, texte)
#let spickzettel(eintraege) = {
  text(weight: "bold", fill: farbe-meilenstein)[Ihr Spickzettel – das können Sie schon:]
  v(2mm)
  grid(
    columns: (1fr, 1fr),
    column-gutter: 5mm,
    row-gutter: 4mm,
    ..eintraege.map(((d, t)) => grid(
      columns: (auto, 1fr),
      column-gutter: 2.5mm,
      diagramm(d.beispiel.vorher, groesse: 26mm),
      [#text(size: 8.5pt, weight: "bold")[#d.nr · #t.titel] \ #text(size: 8pt, t.merksatz)],
    )),
  )
}

#let sterne(n) = text(fill: farbe-meilenstein, "★" * n) + text(fill: luma(200), "★" * (6 - n))

#let _kachel(k, s, groesse) = {
  [#block(below: 2mm, width: 100%, grid(
      columns: (auto, 1fr, auto),
      align: horizon,
      [#text(weight: "bold", fill: farbe-meilenstein)[Sudoku #k] #h(2mm) #sterne(s.sterne)],
      [#h(1mm) #text(size: 8pt)[#s.level#if s.wiederholung [ · Wiederholung]]],
      text(size: 8.5pt)[Geschafft? #haken #h(2mm) Zeit: #zeitlinie(breite: 14mm)],
    )) #label(s.label)]
  align(center, sudoku(s.values, size: groesse))
}

// Hinweise und Lösungen direkt nach einem Meilenstein: links die Hinweise, rechts die Lösungen
#let loesungen-meilenstein(m) = {
  [#loesungs-kopf[Hinweise zu Meilenstein #m.nr] #label("m" + str(m.nr) + "-loesungen")]
  [Lesen Sie zuerst nur *Hinweis 1*. Hilft das nicht, drehen Sie das Heft: *Hinweis 2* steht auf dem Kopf.]
  v(2mm)
  for (k, s) in m.sudokus.enumerate() {
    block(breakable: false, below: 2.6mm)[
      #text(weight: "bold", fill: farbe-meilenstein)[Sudoku #(k + 1)]
      #text(size: 8pt, fill: luma(110))[(Seite #seite-von(s.label))] \
      #text(size: 9pt)[*1.* #s.hinweis.ort] \
      #rotate(180deg, reflow: true, text(size: 9pt, fill: luma(60))[*2.* #s.hinweis.was])
    ]
  }
  pagebreak(weak: true)
  loesungs-kopf[Lösungen zu Meilenstein #m.nr]
  grid(
    columns: 3,
    column-gutter: 4mm,
    row-gutter: 4mm,
    ..m.sudokus.enumerate().map(((k, s)) => block(breakable: false, stack(
      spacing: 1mm,
      text(size: 8pt)[Sudoku #(k + 1) (S. #seite-von(s.label))],
      sudoku(s.solution, size: 35mm, placed: _luecken(s.values)),
    ))),
  )
}

#let meilenstein-seiten(m, t, spick) = {
  meilenstein-kopf(m.nr, t.titel, t.unterzeile)
  t.einleitung
  v(3mm)
  spickzettel(spick)
  v(1fr)
  tipp[Die Sudokus werden nach hinten schwerer. Zwischendurch kommt immer wieder ein leichteres zur Wiederholung. Hinweise und Lösungen: ab Seite #seite-von("m" + str(m.nr) + "-loesungen").]
  let pro-seite = if m.bis_stufe <= 4 { 2 } else { 1 }
  let groesse = if pro-seite == 2 { 72mm } else { 108mm }
  for (k, s) in m.sudokus.enumerate() {
    if calc.rem(k, pro-seite) == 0 { pagebreak() } else { v(1fr) }
    _kachel(k + 1, s, groesse)
  }
  v(1fr)
  align(center, block(
    fill: farbe-meilenstein.lighten(88%),
    inset: 8pt,
    radius: 4pt,
    text(weight: "bold", fill: farbe-meilenstein)[★ Meilenstein #m.nr geschafft! ★ #h(3mm) #haken],
  ))
  pagebreak()
  loesungen-meilenstein(m)
}
