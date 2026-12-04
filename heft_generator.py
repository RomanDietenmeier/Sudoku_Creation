"""Sudokus gezielt menschenfreundlich erzeugen (für creator_heft.ipynb).

Zwei Schritte pro Sudoku:
1. Rohling, der genau die Zielstufe braucht (Ideen von dig/fill_up aus creator.ipynb, hier kopiert –
   das alte Notebook bleibt unverändert):
   - Stufen 0–4: von einem vollen Gitter Vorgaben wegnehmen, solange die Stufe es noch löst.
   - ab Stufe 5: ein minimales Sudoku, das die Technik nutzt, mit Lösungsziffern auffüllen, bis die
     Stufe es löst und die Stufe davor noch nicht.
2. Aufpolstern: immer wieder unter K zufälligen leeren Feldern dasjenige mit der Lösungsziffer füllen,
   das den Wohlfühlwert (heft_bewertung) am stärksten hebt – solange die Zieltechnik nötig bleibt.
   Fertig, sobald das Ziel des Zwecks (Lektion / Meilenstein) erreicht ist.

Jeder Auftrag hat seinen eigenen Zufall (seed) – derselbe seed ergibt dasselbe Sudoku.
"""

import datetime
import json
import random
import time
from multiprocessing import Pool

import sudoku_engine as E
from heft_bewertung import bewerte, ohne_profil

# höchstens so viele Vorgaben (sonst wird das Sudoku zum Ausmalbild)
# ab Stufe 5 dürfen es mehr sein: weniger Lücken heißt auch weniger Kandidaten zu notieren
MAX_VORGABEN = {0: 64, 1: 60, 2: 40, 3: 38, 4: 36} | {k: 45 for k in range(5, 20)}
MAX_VERSUCHE = 80  # neue Rohlinge pro Auftrag, bevor er aufgibt
GEDULD = 2  # Runden ohne gültiges Feld (die zweite prüft alle Felder), bevor ein Rohling verworfen wird


def ziel(stufe, zweck):
    """Was ein Sudoku für diesen Zweck erfüllen muss."""
    einfach = stufe <= 1  # nur letzte Lücken: wenige Lücken, da sind nie viele Züge gleichzeitig sichtbar
    if zweck == "lektion":
        return {
            "schnitt25": 5 if einfach else (10 if stufe < 5 else 8),
            "durststrecke": 2 if stufe < 5 else 3,
            "streichkette": 3,
            # mehrmals üben – seltene Muster (ab verstecktem Paar) kommen aber kaum doppelt vor
            "nutzungen_min": 2 if stufe < 8 else 1,
            "nutzungen_max": 5 if stufe >= 5 else None,  # schwere Techniken nicht zu oft hintereinander
            "erste_nutzung": 0.6,  # die neue Technik kommt früh, nicht erst ganz am Ende
        }
    if zweck == "meilenstein":
        return {
            "schnitt25": 4 if einfach else 6,
            "durststrecke": 4 if stufe < 5 else 5,
            "streichkette": 4,
            "nutzungen_min": 1,
            "nutzungen_max": None,
            "erste_nutzung": 1.0,
        }
    raise ValueError(zweck)


def erfuellt(b, z):
    return (
        b["schnitt25"] >= z["schnitt25"]
        and b["durststrecke"] <= z["durststrecke"]
        and b["streichkette"] <= z["streichkette"]
        and b["nutzungen"] >= z["nutzungen_min"]
        and (z["nutzungen_max"] is None or b["nutzungen"] <= z["nutzungen_max"])
        and b["erste_nutzung"] <= z["erste_nutzung"]
    )


def _punkte(b, z):
    """Wohlfühlwert, mit Abzug für Verstöße gegen Nutzungs-Grenzen, die das Ziel verlangt."""
    p = b["wohlfuehl"]
    p -= 10 * max(0.0, b["erste_nutzung"] - z["erste_nutzung"])
    if z["nutzungen_max"] is not None:
        p -= 2 * max(0, b["nutzungen"] - z["nutzungen_max"])
    return p


# ---------------------------------------------------------------- Rohlinge


def _nur_diese_stufe(puzzle, stufe):
    return E.solve_with(puzzle, stufe)[0] and (stufe == 0 or not E.solve_with(puzzle, stufe - 1)[0])


def rohling_graben(stufe, rng):
    """Stufen 0–4: Vorgaben in zufälliger Reihenfolge wegnehmen, solange die Stufe es löst."""
    loesung = E.random_full_grid()
    p = list(loesung)
    felder = list(range(81))
    rng.shuffle(felder)
    for i in felder:
        alt, p[i] = p[i], "0"
        if not E.solve_with("".join(p), stufe)[0]:
            p[i] = alt
    puzzle = "".join(p)
    return (puzzle, loesung) if _nur_diese_stufe(puzzle, stufe) else None


def rohling_auffuellen(seed_puzzle, loesung, stufe, rng):
    """Ab Stufe 5: Lösungsziffern ergänzen, bis die Stufe löst und die Stufe davor noch nicht."""
    if E.solve_with(seed_puzzle, stufe - 1)[0]:
        return None
    p = list(seed_puzzle)
    leer = [i for i in range(81) if p[i] == "0"]
    rng.shuffle(leer)
    for i in leer:
        if E.solve_with("".join(p), stufe)[0]:
            break
        p[i] = loesung[i]
        if E.solve_with("".join(p), stufe - 1)[0]:
            p[i] = "0"  # diese Ziffer macht die Technik überflüssig
    puzzle = "".join(p)
    return (puzzle, loesung) if _nur_diese_stufe(puzzle, stufe) else None


def _jsonl(pfad):
    with open(pfad) as f:
        return [json.loads(z) for z in f if z.strip()]


def lade_rohlinge(minimal="sudokus.jsonl", fertig=("curriculum_sudokus.jsonl", "level_sudokus.jsonl")):
    """Rohlinge pro Stufe (alle Dateien werden nur gelesen):
    ("fertig", puzzle, loesung)   braucht schon genau diese Stufe (curriculum: stage, level: hardest)
    ("minimal", puzzle, loesung)  minimales Sudoku aus sudokus.jsonl, dessen Lösungsweg die Technik nutzt
    """
    rohe = {k: [] for k in range(len(E.LADDER))}
    for pfad in fertig:
        for s in _jsonl(pfad):
            stufe = s["stage"] if "stage" in s else E.STAGE_OF.get(s.get("hardest"))
            if stufe is not None:
                rohe[stufe].append(("fertig", s["puzzle"], s["solution"]))
    for s in _jsonl(minimal):
        _, counts = E.solve_with(s["puzzle"], len(E.LADDER) - 1)
        for name in counts:
            rohe[E.STAGE_OF[name]].append(("minimal", s["puzzle"], s["solution"]))
    return rohe


def _neuer_minimaler(stufe, rng):
    """Wenn die Rohlinge ausgehen: neue minimale Sudokus, bis eines die Technik nutzt."""
    while True:
        loesung = E.random_full_grid()
        puzzle = E.make_minimal(loesung)
        if E.STAGE_NAMES[stufe] in E.solve_with(puzzle, len(E.LADDER) - 1)[1]:
            return puzzle, loesung


# ---------------------------------------------------------------- Aufpolstern


def aufpolstern(puzzle, loesung, stufe, zweck, rng, k=8):
    """Gierig Lösungsziffern zurückgeben, bis das Ziel erreicht ist. Rückgabe (puzzle, bewertung) oder None."""
    z = ziel(stufe, zweck)
    b = bewerte(puzzle, stufe)
    if b is None:
        return None
    vergeblich = 0
    while not erfuellt(b, z):
        if 81 - b["luecken"] >= MAX_VORGABEN[stufe] or vergeblich >= GEDULD:
            return None
        leer = [i for i in range(81) if puzzle[i] == "0"]
        # erst eine Stichprobe; findet sie kein gültiges Feld, alle leeren Felder prüfen
        auswahl = rng.sample(leer, min(k, len(leer))) if vergeblich == 0 else leer
        bester = None
        for i in auswahl:
            q = puzzle[:i] + loesung[i] + puzzle[i + 1 :]
            if stufe > 0 and E.solve_with(q, stufe - 1)[0]:
                continue  # dann wäre die Technik nicht mehr nötig
            bq = bewerte(q, stufe)
            if bq is None or bq["nutzungen"] < z["nutzungen_min"]:
                continue
            if bester is None or _punkte(bq, z) > _punkte(bester[1], z):
                bester = (q, bq)
        if bester is None:
            vergeblich += 1
            continue
        vergeblich = 0
        puzzle, b = bester
    return puzzle, b


# ---------------------------------------------------------------- ein Auftrag


_rate_human = None


def _eintrag(puzzle, loesung, stufe, zweck, b):
    global _rate_human
    if _rate_human is None:
        _rate_human = E.load_human_rate()
    h = _rate_human(puzzle, loesung)
    s = E.second_rate(puzzle, loesung)
    return {
        "puzzle": puzzle,
        "solution": loesung,
        "stage": stufe,
        "technique": E.STAGE_NAMES[stufe],
        "zweck": zweck,
        "clues": E.clues_of(puzzle),
        "bewertung": ohne_profil(b),
        "second_rating": s["second_rating"],
        "second_label": s["second_label"],
        "human_level": h["level_name"],
        "human_rating": h["human_rating"],
        "erzeugt": datetime.date.today().isoformat(),
    }


def erzeuge_eins(auftrag):
    """auftrag = (stufe, zweck, seed, k, rohlinge). Rückgabe: dict mit 'sudoku' (oder None) und Statistik."""
    stufe, zweck, seed, k, rohlinge = auftrag
    random.seed(seed)  # random_full_grid / make_minimal nutzen den globalen Zufall
    rng = random.Random(seed)
    start = time.time()
    rohlinge = list(rohlinge)
    for versuch in range(1, MAX_VERSUCHE + 1):
        if stufe <= 4:
            roh = rohling_graben(stufe, rng)
        else:
            art, seed_puzzle, loesung = rohlinge.pop() if rohlinge else ("minimal", *_neuer_minimaler(stufe, rng))
            if art == "fertig":
                roh = (seed_puzzle, loesung) if _nur_diese_stufe(seed_puzzle, stufe) else None
            else:
                roh = rohling_auffuellen(seed_puzzle, loesung, stufe, rng)
        if roh is None:
            continue
        fertig = aufpolstern(*roh, stufe, zweck, rng, k)
        if fertig is None:
            continue
        puzzle, b = fertig
        if E.count_solutions(puzzle) != 1 or E.needed_stage(puzzle) != stufe:
            continue
        return {"stufe": stufe, "zweck": zweck, "seed": seed, "versuche": versuch,
                "sekunden": round(time.time() - start, 1),
                "sudoku": _eintrag(puzzle, roh[1], stufe, zweck, b) | {"rohling": roh[0]}}
    return {"stufe": stufe, "zweck": zweck, "seed": seed, "versuche": MAX_VERSUCHE,
            "sekunden": round(time.time() - start, 1), "sudoku": None}


def erzeuge(auftraege, prozesse=None):
    """Aufträge parallel abarbeiten; liefert die Ergebnisse, sobald sie fertig sind."""
    with Pool(prozesse) as pool:
        yield from pool.imap_unordered(erzeuge_eins, auftraege)
