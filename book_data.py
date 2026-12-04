"""Daten für das Sudoku-Lernheft (heft/) als JSON exportieren.

Phase 0: Lektion 1 "Die letzte Lücke" (Stufe 0, full_house_line).

    python book_data.py        ->  heft/daten/lektion01.json

Die Sudokus kommen aus curriculum_sudokus.jsonl (creator.ipynb). Die Auswahl ist mit
SEED fest, damit das Heft bei jedem Lauf gleich bleibt.
"""

import json
import random
from pathlib import Path

import sudoku_engine as E

HERE = Path(__file__).resolve().parent
CURRICULUM = HERE / "curriculum_sudokus.jsonl"
OUT_DIR = HERE / "heft" / "daten"
SEED = 1

UNIT_WORD = {"r": "Zeile", "c": "Spalte", "b": "Block"}


# ---------------------------------------------------------------- Namen (Notation wie buch_referenz/book/FORMAT.md)


def cell_name(i):
    return f"r{i // 9 + 1}c{i % 9 + 1}"


def unit_name(u):
    """Index in E.UNITS -> "r3" / "c5" / "b7"."""
    kind = "rcb"[u // 9]
    return f"{kind}{u % 9 + 1}"


def unit_word(name):
    return f"{UNIT_WORD[name[0]]} {name[1:]}"


def cells_outside(unit):
    inside = set(unit)
    return [cell_name(i) for i in range(81) if i not in inside]


def with_digit(puzzle, i, d):
    return puzzle[:i] + str(d) + puzzle[i + 1 :]


def with_gap(grid, i):
    return grid[:i] + "0" + grid[i + 1 :]


# ---------------------------------------------------------------- Lösungsweg protokollieren


def _reason(key, grid, cand, cell, digit):
    """Einheit, die den Schritt begründet (nur für die Einer-Techniken)."""
    if key in ("full_house_line", "full_house_box"):
        units = E.LINES if key == "full_house_line" else E.BOXES
        for unit in units:
            empty = [i for i in unit if not grid[i]]
            if empty == [cell]:
                return unit_name(E.UNITS.index(unit))
    if key in ("hidden_single_box", "hidden_single_line"):
        units = E.BOXES if key == "hidden_single_box" else E.LINES
        for unit in units:
            if cell in unit and [i for i in unit if digit in cand[i]] == [cell]:
                return unit_name(E.UNITS.index(unit))
    return None


def step_trace(puzzle, stage):
    """Löst mit den Stufen 0..stage und protokolliert jeden Schritt.

    Die Technik-Funktionen melden nur True/False, deshalb wird der Schritt aus dem
    Vergleich vorher/nachher (State.snapshot) abgelesen."""
    st = E.State(puzzle)
    steps = []
    while not st.solved():
        grid, cand = st.snapshot()
        for key, technique, *_ in E.LADDER[: stage + 1]:
            if technique(st):
                placed = [(i, st.grid[i]) for i in range(81) if st.grid[i] != grid[i]]
                eliminated = [
                    (cell_name(i), sorted(cand[i] - st.cand[i]))
                    for i in range(81)
                    if not st.grid[i] and cand[i] != st.cand[i]
                ]
                step = {"technique": key, "eliminated": eliminated}
                if placed:
                    (cell, digit), = placed
                    step.update(
                        cell=cell,
                        digit=digit,
                        unit=_reason(key, grid, cand, cell, digit),
                    )
                steps.append(step)
                break
        else:
            break
    return steps, st.solved()


def full_house_moves(puzzle):
    """Alle Zellen, die gerade die letzte Lücke einer Zeile oder Spalte sind."""
    moves = []
    for u, unit in enumerate(E.LINES):
        empty = [i for i in unit if puzzle[i] == "0"]
        if len(empty) == 1:
            moves.append((empty[0], unit_name(u), unit))
    return moves


# ---------------------------------------------------------------- Lektion 1


def load_stage(stage):
    with open(CURRICULUM) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    rows = [s for s in rows if s["stage"] == stage]
    rows.sort(key=lambda s: s["puzzle"])  # feste Reihenfolge unabhängig von der Datei
    return [s for s in rows if s["variant"] == "intro"], [s for s in rows if s["variant"] == "practice"]


def lesson01():
    rng = random.Random(SEED)
    intro, practice = load_stage(0)
    intro = rng.sample(intro, len(intro))

    # So geht's: ein Intro-Puzzle, dessen erster Schritt eine Zeile füllt (Lücke nicht am Rand)
    for s in intro:
        steps, _ = step_trace(s["puzzle"], 0)
        first = steps[0]
        unit = first["unit"]
        if unit.startswith("r") and 2 <= first["cell"] % 9 <= 6:
            example_src = s
            break
    cell, digit = first["cell"], first["digit"]
    row = E.ROWS[int(unit[1:]) - 1]
    present = sorted(int(s["puzzle"][i]) for i in row if s["puzzle"][i] != "0")
    example = {
        "values": example_src["puzzle"],
        "after": with_digit(example_src["puzzle"], cell, digit),
        "cell": cell_name(cell),
        "unit": unit,
        "unit_word": unit_word(unit),
        "dim": cells_outside(row),
        "present": present,
        "answer": digit,
    }

    # Aufwärmen: 3 Zeilen und 3 Spalten aus Lösungsgittern, jede mit genau einer Lücke
    # (verschiedene Antworten und verschiedene Lückenpositionen, damit es nicht eintönig wird)
    warmups, used_answers, used_spots = [], set(), set()
    sources = iter(rng.sample(practice, len(practice)))
    for kind in "rrrccc":
        while True:
            sol = next(sources)["solution"]
            k = rng.randrange(9)
            unit = E.ROWS[k] if kind == "r" else E.COLS[k]
            spot = rng.randrange(9)
            i = unit[spot]
            if int(sol[i]) not in used_answers and spot not in used_spots:
                break
        used_answers.add(int(sol[i]))
        used_spots.add(spot)
        warmups.append(
            {
                "values": with_gap(sol, i),
                "extent": f"{kind}{k + 1}",
                "cell": cell_name(i),
                "answer": int(sol[i]),
            }
        )

    # Jetzt Sie!: 4 Aufgaben aus anderen Intro-Puzzles (2 Zeilen, 2 Spalten),
    # die ersten beiden mit Hilfe (Einheit markiert, Rest grau), die letzten beiden ohne
    tasks = []
    wanted = ["r", "c", "c", "r"]
    for s in intro:
        if s is example_src or len(tasks) == 4:
            continue
        kind = wanted[len(tasks)]
        moves = [m for m in full_house_moves(s["puzzle"]) if m[1][0] == kind]
        if not moves:
            continue
        i, name, unit = rng.choice(moves)
        help_ = len(tasks) < 2
        tasks.append(
            {
                "values": s["puzzle"],
                "cell": cell_name(i),
                "unit": name,
                "unit_word": unit_word(name),
                "help": help_,
                "light": [cell_name(j) for j in unit if j != i] if help_ else [],
                "dim": cells_outside(unit) if help_ else [],
                "answer": int(s["solution"][i]),
                "solution": s["solution"],
            }
        )

    # Übungs-Sudoku: das Practice-Puzzle mit den meisten Lücken (bei Gleichstand zufällig)
    pool = rng.sample(practice, len(practice))
    exercise = min(pool, key=lambda s: s["clues"])
    exercise = {
        "values": exercise["puzzle"],
        "solution": exercise["solution"],
        "gaps": 81 - exercise["clues"],
        "second_label": exercise["second_label"],
    }

    return {
        "lektion": 1,
        "stage": 0,
        "technique": "full_house_line",
        "example": example,
        "warmups": warmups,
        "tasks": tasks,
        "exercise": exercise,
    }


# ---------------------------------------------------------------- Prüfung


def check_lesson01(data):
    def idx(name):
        r, c = name[1:].split("c")
        return (int(r) - 1) * 9 + int(c) - 1

    ex = data["example"]
    i = idx(ex["cell"])
    assert ex["values"][i] == "0" and ex["after"][i] == str(ex["answer"])
    assert len(ex["present"]) == 8 and ex["answer"] not in ex["present"]

    for w in data["warmups"]:
        kind, k = w["extent"][0], int(w["extent"][1:]) - 1
        unit = E.ROWS[k] if kind == "r" else E.COLS[k]
        gaps = [j for j in unit if w["values"][j] == "0"]
        assert gaps == [idx(w["cell"])], w
        assert {int(w["values"][j]) for j in unit if j not in gaps} | {w["answer"]} == set(range(1, 10))

    for t in data["tasks"]:
        i = idx(t["cell"])
        assert t["values"][i] == "0" and int(t["solution"][i]) == t["answer"]
        unit = E.UNITS[["r", "c", "b"].index(t["unit"][0]) * 9 + int(t["unit"][1:]) - 1]
        assert [j for j in unit if t["values"][j] == "0"] == [i], t
        assert E.count_solutions(t["values"]) == 1

    exercise = data["exercise"]
    assert E.count_solutions(exercise["values"]) == 1
    assert E.needed_stage(exercise["values"]) == 0
    steps, solved = step_trace(exercise["values"], 0)
    assert solved and all(s["technique"] == "full_house_line" for s in steps)
    assert len(data["warmups"]) == 6 and len(data["tasks"]) == 4


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = lesson01()
    check_lesson01(data)
    path = OUT_DIR / "lektion01.json"
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {path.relative_to(HERE)}  (alle Prüfungen bestanden)")


if __name__ == "__main__":
    main()
