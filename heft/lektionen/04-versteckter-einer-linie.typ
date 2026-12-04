// Lektion 4 – Versteckter Einer in Zeile und Spalte (Stufe 3: hidden_single_line)
#import "../vorlage.typ": *

#let daten = json("../daten/lektion04.json")

#let _warum(b) = [
  *Kurz nachgedacht:* Warum darf die #b.digit nicht in das Feld in #b.warum_zelle?
  #text(size: 8.5pt, fill: luma(110))[(#if b.warum_wie == "Block" [Im selben Block] else [In derselben #b.warum_wie] steht schon eine #b.digit.)]
]

#let texte = (
  titel: "Wo in Zeile und Spalte?",
  unterzeile: "Der versteckte Einer in Zeile und Spalte",
  merksatz: [Wo kann die Zahl in der Zeile oder Spalte hin? Bleibt ein Feld, steht sie dort.],
  idee: d => [
    Was im Block klappt, klappt auch in einer Zeile oder Spalte:
    *„Wo kann die 3 in Zeile 8 hin?“* Gesperrt ist jedes Feld, in dessen Spalte
    oder Block schon eine 3 steht.
  ],
  beispiel: b => [
    Wohin mit der #b.digit #einheit-im(b.unit_word)? Die eingekreisten Zahlen sperren
    #b.gesperrt der #b.frei freien Felder (✗). Nur ein Feld bleibt übrig.
  ],
  warum: _warum,
  tipp: [
    Zeilen und Spalten sind länger als Blöcke, deshalb fallen diese Einer weniger auf.
    Wenn in den Blöcken nichts mehr geht: Zeilen und Spalten mit wenigen Lücken absuchen.
  ],
  aufwaermen: [Wo steht die gesuchte Zahl in der gelben Zeile oder Spalte? Ringe und Pfeile zeigen, was sperrt.],
  jetzt-sie: [Wo steht die Zahl in der gelben Zeile oder Spalte?],
  ohne-hilfe: [*Jetzt ohne Hilfe:* Wo steht die Zahl in der gelben Zeile oder Spalte?],
  sudoku-titel: "Ein Sudoku der Stufe „Leicht“",
  sudoku-text: s => [
    #s.gaps Lücken. Sie brauchen alles, was Sie bisher kennen – auch den Blick auf ganze Zeilen und Spalten.
  ],
  sudoku-tipp: [Festgefahren? Nehmen Sie eine Zeile mit wenigen Lücken und fragen Sie: Wo kann die 1 hin? Die 2? …],
)
