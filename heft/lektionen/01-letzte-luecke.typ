// Lektion 1 – Die letzte Lücke in Zeile und Spalte (Stufe 0: full_house_line)
// Daten: ../daten/lektion01.json, erzeugt mit `python book_data.py`
#import "../vorlage.typ": *

#let daten = json("../daten/lektion01.json")
#let _zahlen(liste) = liste.map(str).join(", ", last: " und ")

#let texte = (
  titel: "Die letzte Lücke",
  unterzeile: "Eine Zahl fehlt noch – welche?",
  merksatz: [Fehlt in einer Zeile oder Spalte nur eine Zahl: durchzählen, eintragen.],
  idee: d => [
    Jede Zeile und jede Spalte braucht die Zahlen 1 bis 9 – jede genau einmal.
    Fehlt nur noch *eine*, zählen Sie kurz durch: Welche Zahl ist nicht da? Fertig.
  ],
  beispiel: b => [
    Schauen Sie auf #b.unit_word. Dort stehen schon die #_zahlen(b.present).
    Es fehlt nur die *#b.answer* – also gehört sie in die Lücke.
  ],
  warum: b => [
    *Kurz nachgedacht:* Warum kann in die Lücke keine #b.present.first() kommen?
    #text(size: 8.5pt, fill: luma(110))[(Die #b.present.first() steht schon in der Zeile.)]
  ],
  tipp: [
    Fangen Sie dort an, wo fast alles schon voll ist.
    Spalten funktionieren genauso – einfach von oben nach unten lesen.
  ],
  aufwaermen: [Welche Zahl fehlt? Schreiben Sie sie direkt in die Lücke.],
  senkrecht: [Und jetzt senkrecht – Spalten lesen Sie von oben nach unten:],
  jetzt-sie: [Welche Zahl gehört in das kräftig gelbe Feld?],
  ohne-hilfe: [*Jetzt ohne Hilfe:* Welche Zahl gehört in das kräftig gelbe Feld?],
  sudoku-titel: "Ihr erstes ganzes Sudoku",
  sudoku-text: s => [
    #s.gaps Lücken. Nicht jede ist sofort die letzte in ihrer Zeile oder Spalte –
    aber mit jeder Zahl, die Sie eintragen, wird eine andere zur letzten.
  ],
  sudoku-tipp: [
    Festgefahren? Irgendwo gibt es immer eine Zeile oder Spalte mit nur einer Lücke –
    suchen Sie zuerst die vollsten.
  ],
)
