// sudoku.typ – Sudoku-Diagramme für das Heft
//
// Zellen werden wie in buch_referenz/book/FORMAT.md angegeben:
//   "r3c4"      eine Zelle (Zeile 3, Spalte 4)
//   "r34c245"   Zeilen 3,4 × Spalten 2,4,5
//   "r3" "c4" "b5"   ganze Zeile / Spalte / Block
// mehrere Angaben als Array oder durch Komma getrennt: "r1, c5, b9"

#let _txt = text

// Schwarzweiß-Vorschau: typst compile --input sw=1 ... wandelt alle Heftfarben in Graustufen um
#let sw = sys.inputs.at("sw", default: "0") == "1"
#let farbe(c) = if sw { luma(c) } else { c }

// Die Flächenfarben sind so gewählt, dass sie auch in Graustufen klar verschieden sind:
// weiß 100 %, grau 96 % (mit blassen Ziffern), hell 88 %, dunkel 77 % (mit dickem Rahmen)
#let farben = (
  linie: black,
  vorgabe: black,
  eingetragen: farbe(rgb("#1f7a8c")), // neu eingetragene Ziffern, Akzent des Hefts
  hell: farbe(rgb("#ffe27a")), // "hier hinschauen"
  dunkel: farbe(rgb("#ffc23d")), // "hier gehört die Antwort hin"
  rahmen: farbe(rgb("#b07800")), // Rahmen des Antwortfelds
  grau-fill: farbe(rgb("#f4f4f4")), // "brauchen Sie gerade nicht"
  grau-ziffer: farbe(rgb("#b8b8b8")),
  kandidat: farbe(rgb("#555555")),
  gestrichen: farbe(rgb("#d1495b")),
  markiert: farbe(rgb("#ffc23d")),
  text: farbe(rgb("#1f7a8c")),
  ring: farbe(rgb("#d1495b")), // Ring um eine blockierende Ziffer
)

#let _ziffern(s) = s.clusters().map(int)

#let _einheit(art, k) = range(9).map(j => if art == "r" { (k, j) } else if art == "c" { (j, k) } else {
  (calc.div-euclid(k, 3) * 3 + calc.div-euclid(j, 3), calc.rem(k, 3) * 3 + calc.rem(j, 3))
})

// Zellangabe -> Array von (zeile, spalte), 0-basiert
#let zellen(angabe) = {
  if angabe == none { return () }
  let teile = if type(angabe) == array { angabe } else { angabe.split(",") }
  let aus = ()
  for teil in teile {
    let t = teil.trim()
    if t == "" { continue }
    let m = t.match(regex("^r([1-9]+)c([1-9]+)$"))
    if m != none {
      for r in _ziffern(m.captures.at(0)) {
        for c in _ziffern(m.captures.at(1)) { aus.push((r - 1, c - 1)) }
      }
    } else {
      let m = t.match(regex("^([rcb])([1-9]+)$"))
      assert(m != none, message: "Unbekannte Zellangabe: " + t)
      for k in _ziffern(m.captures.at(1)) { aus += _einheit(m.captures.at(0), k - 1) }
    }
  }
  aus
}

// Ein Sudoku-Diagramm.
//   values      81 Zeichen, "0" oder "." = leer (Leerzeichen, | und Zeilenumbrüche werden ignoriert)
//   size        Breite eines ganzen 9er-Gitters; eine Zelle ist size / 9 breit
//   placed      Zellen, deren Ziffer als neu eingetragen gilt (Akzentfarbe)
//   light/dark  Hervorhebung hell / kräftig
//   dim         ausgegraute Zellen ("brauchen Sie gerade nicht")
//   extent      nur diesen Ausschnitt zeichnen, z. B. "r3", "c7", "b5"
//   candidates  (r1c2: "12x4*5") kleine Ziffern; x = gestrichen, * = hervorgehoben
//   text        (r2c2: "A") Buchstaben oder Zeichen in Zellen
//   lines       ((path: ("r1c1", "r1c9.R"), arrow: true, width: "thick", color: red, style: "dashed"),)
//   rings       Zellen, deren Ziffer eingekreist wird (z. B. die Ziffer, die ein Feld sperrt)
//   crosses     Zellen mit einem kleinen ✗ (gesperrtes Feld)
#let sudoku(
  values,
  size: 100mm,
  placed: (),
  light: (),
  dark: (),
  dim: (),
  extent: none,
  candidates: (:),
  text: (:),
  lines: (),
  rings: (),
  crosses: (),
) = {
  let z = size / 9
  let w = values.replace(regex("[^0-9.]"), "").clusters().map(ch => if ch == "." { 0 } else { int(ch) })
  assert(w.len() == 81, message: "Ein Sudoku braucht 81 Zeichen, gefunden: " + str(w.len()))

  let idx(angabe) = zellen(angabe).map(((r, c)) => r * 9 + c)
  let set-placed = idx(placed)
  let set-light = idx(light)
  let set-dark = idx(dark)
  let set-dim = idx(dim)

  let bereich = if extent == none { range(81) } else { idx(extent) }
  let zs = bereich.map(i => calc.div-euclid(i, 9))
  let ss = bereich.map(i => calc.rem(i, 9))
  let (r0, r1, c0, c1) = (calc.min(..zs), calc.max(..zs), calc.min(..ss), calc.max(..ss))
  let bw = (c1 - c0 + 1) * z
  let bh = (r1 - r0 + 1) * z
  let drin(r, c) = r0 <= r and r <= r1 and c0 <= c and c <= c1
  let feld(r, c, inhalt) = place(dx: (c - c0) * z, dy: (r - r0) * z, box(width: z, height: z, align(
    center + horizon,
    inhalt,
  )))

  let punkt(p) = {
    let m = p.match(regex("^r([1-9])c([1-9])(?:\.(TL|TR|BL|BR|T|B|L|R))?$"))
    assert(m != none, message: "Unbekannter Punkt: " + p)
    let r = int(m.captures.at(0)) - 1
    let c = int(m.captures.at(1)) - 1
    let kante = m.captures.at(2)
    let fx = 0.5
    let fy = 0.5
    if kante != none {
      if "L" in kante { fx = 0 }
      if "R" in kante { fx = 1 }
      if "T" in kante { fy = 0 }
      if "B" in kante { fy = 1 }
    }
    ((c - c0 + fx) * z, (r - r0 + fy) * z)
  }

  box(width: bw, height: bh, {
    // Hintergründe und Ziffern
    for r in range(r0, r1 + 1) {
      for c in range(c0, c1 + 1) {
        let i = r * 9 + c
        let fill = if i in set-dark { farben.dunkel } else if i in set-light { farben.hell } else if i in set-dim {
          farben.grau-fill
        } else { none }
        if fill != none {
          place(dx: (c - c0) * z, dy: (r - r0) * z, rect(width: z, height: z, fill: fill, stroke: none))
        }
        let v = w.at(i)
        if v != 0 {
          let farbe = if i in set-dim { farben.grau-ziffer } else if i in set-placed { farben.eingetragen } else {
            farben.vorgabe
          }
          feld(r, c, _txt(size: z * 0.62, fill: farbe, weight: if i in set-placed { "bold" } else { "regular" }, str(
            v,
          )))
        }
      }
    }

    // Kandidaten an festen Positionen (1 oben links … 9 unten rechts)
    for (name, spec) in candidates {
      for (r, c) in zellen(name) {
        if not drin(r, c) { continue }
        let marke = none
        for ch in spec.clusters() {
          if ch == "x" or ch == "*" {
            marke = ch
            continue
          }
          let d = int(ch)
          let dx = (c - c0) * z + calc.rem(d - 1, 3) * z / 3
          let dy = (r - r0) * z + calc.div-euclid(d - 1, 3) * z / 3
          if marke == "*" {
            place(dx: dx + z / 6 - z * 0.14, dy: dy + z / 6 - z * 0.14, circle(
              radius: z * 0.14,
              fill: farben.markiert,
              stroke: none,
            ))
          }
          place(dx: dx, dy: dy, box(width: z / 3, height: z / 3, align(center + horizon, _txt(
            size: z * 0.25,
            fill: farben.kandidat,
            str(d),
          ))))
          if marke == "x" {
            let s = (paint: farben.gestrichen, thickness: 0.7pt, cap: "round")
            place(line(start: (dx + z * 0.06, dy + z * 0.06), end: (dx + z * 0.27, dy + z * 0.27), stroke: s))
            place(line(start: (dx + z * 0.27, dy + z * 0.06), end: (dx + z * 0.06, dy + z * 0.27), stroke: s))
          }
          marke = none
        }
      }
    }

    // Text in Zellen
    for (name, inhalt) in text {
      for (r, c) in zellen(name) {
        if drin(r, c) { feld(r, c, _txt(size: z * 0.58, weight: "bold", fill: farben.text, inhalt)) }
      }
    }

    // Ringe um Ziffern und ✗ in gesperrten Feldern
    for (r, c) in zellen(rings) {
      if drin(r, c) {
        place(dx: (c - c0 + 0.5) * z - z * 0.36, dy: (r - r0 + 0.5) * z - z * 0.36, circle(
          radius: z * 0.36,
          stroke: (paint: farben.ring, thickness: 1.1pt),
        ))
      }
    }
    for (r, c) in zellen(crosses) {
      if drin(r, c) {
        let s = (paint: farben.ring, thickness: 1pt, cap: "round")
        let (x, y) = ((c - c0) * z, (r - r0) * z)
        place(line(start: (x + z * 0.3, y + z * 0.3), end: (x + z * 0.7, y + z * 0.7), stroke: s))
        place(line(start: (x + z * 0.7, y + z * 0.3), end: (x + z * 0.3, y + z * 0.7), stroke: s))
      }
    }

    // Gitterlinien: dünn innen, dick an Blockgrenzen und am Rand des Ausschnitts
    let duenn = 0.4pt + farben.linie
    let dick = (paint: farben.linie, thickness: 1.4pt, cap: "square")
    for k in range(r0, r1 + 2) {
      let y = (k - r0) * z
      place(line(start: (0pt, y), end: (bw, y), stroke: if calc.rem(k, 3) == 0 or k == r0 or k == r1 + 1 {
        dick
      } else { duenn }))
    }
    for k in range(c0, c1 + 2) {
      let x = (k - c0) * z
      place(line(start: (x, 0pt), end: (x, bh), stroke: if calc.rem(k, 3) == 0 or k == c0 or k == c1 + 1 {
        dick
      } else { duenn }))
    }

    // Antwortfeld: zusätzlich ein dicker Rahmen (bleibt auch in Schwarzweiß erkennbar)
    for i in set-dark {
      let (r, c) = (calc.div-euclid(i, 9), calc.rem(i, 9))
      if drin(r, c) {
        place(dx: (c - c0) * z + 1.1pt, dy: (r - r0) * z + 1.1pt, rect(
          width: z - 2.2pt,
          height: z - 2.2pt,
          stroke: 1.3pt + farben.rahmen,
        ))
      }
    }

    // Linien und Pfeile
    for l in lines {
      let pts = l.path.map(punkt)
      let farbe = l.at("color", default: farben.eingetragen)
      let st = (
        paint: farbe,
        thickness: if l.at("width", default: "thin") == "thick" { 1.8pt } else { 1pt },
        cap: "round",
        dash: l.at("style", default: none),
      )
      for j in range(pts.len() - 1) { place(line(start: pts.at(j), end: pts.at(j + 1), stroke: st)) }
      if l.at("arrow", default: false) {
        let (a, b) = (pts.at(-2), pts.at(-1))
        let winkel = calc.atan2((b.at(0) - a.at(0)) / 1pt, (b.at(1) - a.at(1)) / 1pt)
        let s = z * 0.3
        let spitze(dw) = (b.at(0) - s * calc.cos(winkel + dw), b.at(1) - s * calc.sin(winkel + dw))
        place(polygon(fill: farbe, stroke: none, b, spitze(25deg), spitze(-25deg)))
      }
    }
  })
}
