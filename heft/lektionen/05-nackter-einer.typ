// Lektion 5 – Nackter Einer (Stufe 4: naked_single)
#import "../vorlage.typ": *

#let daten = json("../daten/lektion05.json")
#let _zahlen(liste) = liste.map(str).join(", ", last: " und ")

#let texte = (
  titel: "Nur eine Zahl passt",
  unterzeile: "Der nackte Einer (englisch: Naked Single)",
  merksatz: [Welche Zahl passt ins Feld? Sind 8 verschiedene Zahlen in Zeile, Spalte und Block zu sehen, bleibt eine.],
  idee: d => [
    Jetzt drehen wir die Frage noch einmal um: nicht „Wo kann die Zahl hin?“,
    sondern *„Welche Zahl passt in dieses Feld?“* Sammeln Sie alle Zahlen, die in Zeile,
    Spalte und Block des Feldes schon stehen. Sind es acht verschiedene, bleibt genau eine übrig.
  ],
  beispiel: b => [
    Das Feld in #b.zelle sieht in seiner Zeile, seiner Spalte und seinem Block schon die
    #_zahlen(b.seen). Übrig bleibt nur die *#b.answer*.
  ],
  warum: b => [
    *Kurz nachgedacht:* Warum reicht die Zeile allein nicht?
    #text(size: 8.5pt, fill: luma(110))[(Erst Zeile, Spalte und Block zusammen schließen acht Zahlen aus.)]
  ],
  tipp: [Die Ziffernleiste hilft: Streichen Sie jede Zahl, die Sie sehen. Was übrig bleibt, gehört ins Feld.],
  aufwaermen: [Welche Zahl passt ins kräftig gelbe Feld? Streichen Sie in der Leiste jede Zahl, die in der gelben Zeile, Spalte oder im Block steht.],
  jetzt-sie: [Welche Zahl passt nur noch in das kräftig gelbe Feld?],
  ohne-hilfe: [*Jetzt ohne Hilfe:* Welche Zahl passt nur noch in das kräftig gelbe Feld? Zeile, Spalte und Block suchen Sie selbst.],
  sudoku-titel: "Ein Sudoku der Stufe „Mittel“",
  sudoku-text: s => [
    #s.gaps Lücken. Irgendwann brauchen Sie hier den nackten Einer – ein Feld, in das nur noch eine Zahl passt.
  ],
  sudoku-tipp: [Gute Kandidaten für einen nackten Einer sind Felder, deren Zeile, Spalte und Block schon gut gefüllt sind.],
)
