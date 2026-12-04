// Lektion 2 – Die letzte Lücke im Block (Stufe 1: full_house_box)
#import "../vorlage.typ": *

#let daten = json("../daten/lektion02.json")
#let _zahlen(liste) = liste.map(str).join(", ", last: " und ")

#let texte = (
  titel: "Die letzte Lücke im Block",
  unterzeile: "Auch der 3×3-Block will vollständig sein.",
  merksatz: [Fehlt im 3×3-Block nur eine Zahl: durchzählen, eintragen.],
  idee: d => [
    Nicht nur Zeilen und Spalten – auch jeder 3×3-Block braucht die Zahlen 1 bis 9.
    Fehlt im Block nur noch *eine*, ist sie schnell gefunden.
  ],
  beispiel: b => [
    In #b.unit_word stehen schon die #_zahlen(b.present).
    Es fehlt die *#b.answer* – sie kommt in die Lücke.
  ],
  warum: b => [
    *Kurz nachgedacht:* Warum hilft hier die Zeile allein nicht weiter?
    #text(size: 8.5pt, fill: luma(110))[(In der Zeile fehlen noch mehrere Zahlen – erst der Block verrät die Antwort.)]
  ],
  tipp: [Gehen Sie die Blöcke der Reihe nach durch – wie beim Lesen.],
  aufwaermen: [Welche Zahl fehlt im Block? Schreiben Sie sie direkt in die Lücke.],
  jetzt-sie: [Welche Zahl gehört in das kräftig gelbe Feld? Schauen Sie auf den Block.],
  ohne-hilfe: [*Jetzt ohne Hilfe:* Welche Zahl gehört in das kräftig gelbe Feld?],
  sudoku-titel: "Zeilen, Spalten und Blöcke",
  sudoku-text: s => [
    #s.gaps Lücken. Jetzt gilt alles zusammen: die letzte Lücke in einer Zeile, einer Spalte *oder* einem Block.
  ],
  sudoku-tipp: [Wechseln Sie ab: erst die Blöcke, dann die Zeilen, dann die Spalten – und wieder von vorn.],
)
