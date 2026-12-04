// Lektion 3 – Versteckter Einer im Block (Stufe 2: hidden_single_box)
#import "../vorlage.typ": *

#let daten = json("../daten/lektion03.json")

#let _warum(b) = [
  *Kurz nachgedacht:* Warum darf die #b.digit nicht in das Feld in #b.warum_zelle?
  #text(size: 8.5pt, fill: luma(110))[(#if b.warum_wie == "Block" [Im selben Block] else [In derselben #b.warum_wie] steht schon eine #b.digit.)]
]

#let texte = (
  titel: "Wo kann die Zahl hin?",
  unterzeile: "Der versteckte Einer im Block (englisch: Hidden Single)",
  merksatz: [Wo kann die Zahl im Block hin? Gesperrte Zeilen und Spalten streichen – bleibt ein Feld, steht sie dort.],
  idee: d => [
    Jede Zahl muss in jeden Block. Fragen Sie deshalb einmal andersherum:
    *„Wo kann die 7 in diesem Block hin?“* Steht schon eine 7 in einer Zeile oder Spalte,
    die durch den Block läuft, ist diese Linie für die 7 gesperrt.
    Bleibt nur ein Feld übrig – dort steht sie.
  ],
  beispiel: b => [
    Wohin mit der #b.digit #einheit-im(b.unit_word)? Die eingekreisten Zahlen sperren mit ihren Pfeilen
    #b.gesperrt der #b.frei freien Felder (✗). Übrig bleibt nur das Feld mit dem Fragezeichen.
  ],
  warum: _warum,
  tipp: [
    Nehmen Sie sich eine Zahl vor und gehen Sie mit ihr alle neun Blöcke durch. Dann die nächste Zahl.
    So übersehen Sie nichts.
  ],
  aufwaermen: [Wo steht die gesuchte Zahl im gelben Block? Die Pfeile zeigen, wo sie nicht hin kann. Antworten Sie mit dem Buchstaben.],
  jetzt-sie: [Wo steht die Zahl im gelben Block? Grau: brauchen Sie gerade nicht.],
  ohne-hilfe: [*Jetzt ohne Hilfe:* Wo steht die Zahl im gelben Block?],
  sudoku-titel: "Ein echtes Einsteiger-Sudoku",
  sudoku-text: s => [
    #s.gaps Lücken. Wechseln Sie zwischen „Welche Zahl fehlt?“ und „Wo kann die Zahl hin?“.
  ],
  sudoku-tipp: [Zahlen, die schon oft im Sudoku stehen, lassen sich am leichtesten platzieren. Fangen Sie mit ihnen an.],
)
