"""Erklär-Logik für das Sudoku-Lernheft.

- step_trace(): löst ein Sudoku mit den Stufen 0..stage (leichteste Technik zuerst, wie
  sudoku_engine.solve_with) und protokolliert jeden Schritt samt Zustand davor.
- erklaere(): beschreibt einen Schritt so, dass er sich im Heft zeichnen lässt (Zelle, Ziffer,
  Einheit, blockierende Ziffern, ...).

Die Engine-Funktionen melden nur True/False. Die Erklärer hier durchsuchen den Zustand in
derselben Reihenfolge wie die Engine. step_trace prüft bei jedem Schritt, dass Erklärung und
Engine dasselbe Ergebnis liefern. Was im Heft steht, ist so nachweislich das, was der Solver tut.

sudoku_engine.py bleibt unverändert.
"""

import sudoku_engine as E

UNIT_WORD = {"r": "Zeile", "c": "Spalte", "b": "Block"}


# ---------------------------------------------------------------- Namen (Notation wie buch_referenz/book/FORMAT.md)


def cell_name(i):
    return f"r{i // 9 + 1}c{i % 9 + 1}"


def idx(name):
    r, c = name[1:].split("c")
    return (int(r) - 1) * 9 + int(c) - 1


def unit_name(u):
    """Index in E.UNITS -> "r3" / "c5" / "b7"."""
    return f"{'rcb'[u // 9]}{u % 9 + 1}"


def unit_cells(name):
    return E.UNITS["rcb".index(name[0]) * 9 + int(name[1:]) - 1]


def unit_of(unit):
    return unit_name(E.UNITS.index(unit))


def unit_word(name):
    return f"{UNIT_WORD[name[0]]} {name[1:]}"


def names(cells):
    return [cell_name(i) for i in cells]


def grid_str(grid):
    return "".join(map(str, grid))


# ---------------------------------------------------------------- Erklärer für die Einer


def _full_house(units, grid, cand):
    for unit in units:
        empty = [i for i in unit if not grid[i]]
        if len(empty) == 1 and len(cand[empty[0]]) == 1:
            cell = empty[0]
            return {"cell": cell, "digit": next(iter(cand[cell])), "unit": unit_of(unit)}
    return None


def _blockers(grid, digit, excluded):
    """Möglichst wenige Ziffern `digit`, die alle Zellen in `excluded` sperren (gierige Abdeckung).
    Liefert {blockierende Zelle: [gesperrte Zellen]}."""
    sources = [k for k in range(81) if grid[k] == digit]
    todo, chosen = set(excluded), {}
    while todo:
        best = max(sources, key=lambda k: (len(E.PEERS[k] & todo), -k))
        covered = sorted(E.PEERS[best] & todo)
        assert covered, "Zelle ohne Sperre – darf bei einem versteckten Einer nicht vorkommen"
        chosen[best] = covered
        todo -= set(covered)
    return chosen


def _hidden_single(units, grid, cand):
    for unit in units:
        for d in range(1, 10):
            cells = [i for i in unit if d in cand[i]]
            if len(cells) == 1:
                cell = cells[0]
                empty = [i for i in unit if not grid[i]]
                excluded = [i for i in empty if i != cell]
                return {
                    "cell": cell,
                    "digit": d,
                    "unit": unit_of(unit),
                    "empty": empty,
                    "blockers": _blockers(grid, d, excluded),
                }
    return None


def _naked_single(grid, cand):
    for i in range(81):
        if len(cand[i]) == 1:
            seen = {grid[p] for p in E.PEERS[i] if grid[p]}
            return {"cell": i, "digit": next(iter(cand[i])), "seen": sorted(seen)}
    return None


ERKLAERER = {
    "full_house_line": lambda g, c: _full_house(E.LINES, g, c),
    "full_house_box": lambda g, c: _full_house(E.BOXES, g, c),
    "hidden_single_box": lambda g, c: _hidden_single(E.BOXES, g, c),
    "hidden_single_line": lambda g, c: _hidden_single(E.LINES, g, c),
    "naked_single": _naked_single,
}


def erklaere(key, grid, cand):
    """Erklärung des Schritts, den die Engine-Technik `key` im Zustand (grid, cand) macht."""
    fn = ERKLAERER.get(key)
    return fn(grid, cand) if fn else None


# ---------------------------------------------------------------- Lösungsweg


def step_trace(puzzle, stage):
    """Löst mit den Stufen 0..stage und protokolliert jeden Schritt.

    Jeder Schritt enthält: technique, grid (Zustand davor als String), placed (cell, digit) oder
    None, eliminated [(cell, [digits])], erklaerung (oder None, falls noch kein Erklärer existiert).
    Rückgabe: (steps, solved)."""
    st = E.State(puzzle)
    steps = []
    while not st.solved():
        grid, cand = st.snapshot()
        for key, technique, *_ in E.LADDER[: stage + 1]:
            if technique(st):
                placed = [(i, st.grid[i]) for i in range(81) if st.grid[i] != grid[i]]
                eliminated = [
                    (i, sorted(cand[i] - st.cand[i]))
                    for i in range(81)
                    if not st.grid[i] and cand[i] != st.cand[i]
                ]
                expl = erklaere(key, grid, cand)
                if expl is not None and placed:
                    # Pflichtprüfung: Erklärung und Engine machen denselben Schritt
                    assert [(expl["cell"], expl["digit"])] == placed, (key, expl, placed)
                steps.append(
                    {
                        "technique": key,
                        "grid": grid_str(grid),
                        "cand": cand,
                        "placed": placed[0] if placed else None,
                        "eliminated": eliminated,
                        "erklaerung": expl,
                    }
                )
                break
        else:
            break
    return steps, st.solved()


def hardest_first_step(puzzle, stage):
    """Erster Schritt mit der schwersten benötigten Technik (für die Hinweise)."""
    steps, solved = step_trace(puzzle, stage)
    assert solved, "Sudoku mit dieser Stufe nicht lösbar"
    hardest = max(E.STAGE_OF[s["technique"]] for s in steps)
    return next(s for s in steps if E.STAGE_OF[s["technique"]] == hardest)


# ---------------------------------------------------------------- Wie leicht fühlt es sich an?

# Einer-Techniken (Stufen 0–4), mit denen ein Mensch ohne Notizen ein Feld füllt
_EINER = ("full_house_line", "full_house_box", "hidden_single_box", "hidden_single_line", "naked_single")


def _fuellbare_felder(grid, cand, keys):
    """Felder, die mit den Einer-Techniken `keys` gerade sofort gefüllt werden können."""
    felder = set()
    for key, units in (("full_house_line", E.LINES), ("full_house_box", E.BOXES)):
        if key in keys:
            for u in units:
                leer = [i for i in u if not grid[i]]
                if len(leer) == 1:
                    felder.add(leer[0])
    for key, units in (("hidden_single_box", E.BOXES), ("hidden_single_line", E.LINES)):
        if key in keys:
            for u in units:
                for d in range(1, 10):
                    platz = [i for i in u if d in cand[i]]
                    if len(platz) == 1:
                        felder.add(platz[0])
    if "naked_single" in keys:
        felder.update(i for i in range(81) if not grid[i] and len(cand[i]) == 1)
    return felder


def sichtbare_zuege(puzzle, stage):
    """Für jeden Lösungsschritt: wie viele Felder sind mit den bis `stage` gelehrten Einern sofort füllbar?

    Nach Pelánek (arXiv 1403.7373) bestimmt vor allem diese Zahl, wie leicht sich ein Sudoku anfühlt:
    Viele gleichzeitig sichtbare Züge = man findet schnell den nächsten. None, falls nicht lösbar."""
    keys = {k for k, *_ in E.LADDER[: stage + 1]} & set(_EINER)
    st = E.State(puzzle)
    zuege = []
    while not st.solved():
        grid, cand = st.snapshot()
        zuege.append(len(_fuellbare_felder(grid, cand, keys)))
        if not any(technique(st) for _, technique, *_ in E.LADDER[: stage + 1]):
            return None
    return zuege


def mensch_wert(puzzle, stage):
    """(Schnitt sichtbarer Züge in den ersten 25 Schritten, Engpässe, Lücken) – oder None.

    Engpass = ein Schritt vor dem Schlussspurt (letzte 5 Schritte), bei dem nur ein einziger Zug sichtbar ist."""
    zuege = sichtbare_zuege(puzzle, stage)
    if zuege is None:
        return None
    anfang = zuege[:25]
    engpaesse = sum(z <= 1 for z in zuege[:-5])
    return round(sum(anfang) / len(anfang), 2), engpaesse, puzzle.count("0")
