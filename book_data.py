"""Daten für das Sudoku-Lernheft (heft/) als JSON exportieren.

    python book_data.py              fehlende Lektionen/Meilensteine erzeugen, alles prüfen, Hinweise neu schreiben
    python book_data.py L3 M1        diese neu erzeugen (überschreibt die vorhandenen Dateien!)
    python book_data.py --pruefen    nur prüfen und Hinweise neu schreiben
    python book_data.py --neues-sudoku L3 L4
                                     nur das ganze Sudoku und das Bonus-Sudoku dieser Lektionen neu wählen
                                     (Quizze bleiben, wie sie sind)

Ganze Sudokus werden danach ausgewählt, wie leicht sie sich anfühlen: möglichst viele Züge, die mit den
bisher gelehrten Techniken sofort sichtbar sind (heft_logik.mensch_wert), nicht nach second_rating.

Bereits erzeugte Dateien in heft/daten/ bleiben unverändert (eingefroren), auch wenn creator.ipynb
neue Sudokus anhängt – so ändert sich ein fertiges Kapitel nicht von selbst.

Die Sudokus kommen aus curriculum_sudokus.jsonl und level_sudokus.jsonl (creator.ipynb).
Jedes Sudoku wird im ganzen Buch nur einmal verwendet. Der Plan steht in heft/PLAN.md.
"""

import json
import random
import sys
from pathlib import Path

import heft_bewertung as B
import heft_generator as G
import heft_logik as H
import sudoku_engine as E
from heft_logik import cell_name, names, unit_cells, unit_word

HERE = Path(__file__).resolve().parent
CURRICULUM = HERE / "curriculum_sudokus.jsonl"
LEVELS_FILE = HERE / "level_sudokus.jsonl"
HEFT_FILE = HERE / "heft_sudokus.jsonl"  # gezielt erzeugt von creator_heft.ipynb
DATEN = HERE / "heft" / "daten"

LETTERS = "ABCDEFGHI"
LEVEL_DE = {
    "Beginner": "Einsteiger",
    "Easy": "Leicht",
    "Medium": "Mittel",
    "Hard": "Schwer",
    "Expert": "Experte",
    "Extreme": "Extrem",
}
LEVEL_ORDER = list(LEVEL_DE)

# Reihenfolge im Buch (für Hinweise und Prüfungen)
BUCH = ["L1", "L2", "L3", "M1", "L4", "L5", "M2"]


# ---------------------------------------------------------------- Quellen laden


def _read_jsonl(path):
    rows = []
    with open(path) as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # z. B. halb geschriebene letzte Zeile, während creator.ipynb läuft
    return rows


_cache = {}


def curriculum(stage, variant):
    if "cur" not in _cache:
        _cache["cur"] = _read_jsonl(CURRICULUM)
    rows = [s for s in _cache["cur"] if s["stage"] == stage and s["variant"] == variant]
    return sorted(rows, key=lambda s: s["puzzle"])  # feste Reihenfolge unabhängig von der Datei


def levels(level, hardest=None):
    if "lev" not in _cache:
        _cache["lev"] = _read_jsonl(LEVELS_FILE)
    rows = [
        s
        for s in _cache["lev"]
        if s["target_level"] == level and (hardest is None or s["hardest"] == hardest)
    ]
    return sorted(rows, key=lambda s: s["puzzle"])


def heft_sudokus(stage, zweck=None):
    """Sudokus aus heft_sudokus.jsonl (creator_heft.ipynb) – fehlt die Datei, eben keine."""
    if "heft" not in _cache:
        _cache["heft"] = _read_jsonl(HEFT_FILE) if HEFT_FILE.exists() else []
    rows = [s for s in _cache["heft"] if s["stage"] == stage and (zweck is None or s["zweck"] == zweck)]
    return sorted(rows, key=lambda s: s["puzzle"])


def level_of(s):
    return s["second_label"].split(" ")[0]


# ---------------------------------------------------------------- kleine Helfer


def dg(values, groesse, **kw):
    """Diagramm für heft/sudoku.typ (groesse in mm = Breite eines ganzen 9er-Gitters)."""
    d = {"values": values, "groesse": groesse}
    d.update({k: v for k, v in kw.items() if v})
    return d


def outside(cells):
    inside = set(cells)
    return [cell_name(i) for i in range(81) if i not in inside]


def with_digit(grid, i, d):
    return grid[:i] + str(d) + grid[i + 1 :]


def with_gap(grid, i):
    return grid[:i] + "0" + grid[i + 1 :]


def zelle_wort(i):
    return f"Zeile {i // 9 + 1}, Spalte {i % 9 + 1}"


def frei(pool, used):
    return [s for s in pool if s["puzzle"] not in used]


def positionen(pool, stage, technique, used):
    """Alle Schritte mit `technique` aus den Lösungswegen der (noch unbenutzten) Puzzles."""
    out = []
    for s in frei(pool, used):
        steps, ok = H.step_trace(s["puzzle"], stage)
        assert ok
        out += [{"src": s, "step": st} for st in steps if st["technique"] == technique]
    return out


def nimm(positions, rng, n, passt=lambda p: True, quellen=None):
    """n Positionen aus verschiedenen Puzzles, die `passt` erfüllen."""
    quellen = set() if quellen is None else quellen
    out = []
    for p in rng.sample(positions, len(positions)):
        if len(out) == n:
            break
        if p["src"]["puzzle"] in quellen or not passt(p):
            continue
        quellen.add(p["src"]["puzzle"])
        out.append(p)
    assert len(out) == n, f"nur {len(out)} passende Positionen gefunden"
    return out


# Ganze Sudokus in Lektionen: im Schnitt so viele sofort sichtbare Züge (ab Stufe 2, siehe H.mensch_wert).
# Stufe 0/1 haben ohnehin nur ~20 Lücken. Meilensteine dürfen enger sein, aber nicht zäh.
ZIEL_LEKTION = 8
ZIEL_MEILENSTEIN = 6

_wert_cache = {}


def wert(puzzle, stage):
    if (puzzle, stage) not in _wert_cache:
        _wert_cache[puzzle, stage] = H.mensch_wert(puzzle, stage)
    return _wert_cache[puzzle, stage]


_bewertung_cache = {}


def bewertung(puzzle, stage):
    if (puzzle, stage) not in _bewertung_cache:
        _bewertung_cache[puzzle, stage] = B.bewerte(puzzle, stage)
    return _bewertung_cache[puzzle, stage]


def leichtigkeit(puzzle, stage):
    """Sortierschlüssel: kleiner = fühlt sich leichter an.
    Stufen 0–4: viele sichtbare Züge, wenig Engpässe, wenig Lücken (so wurde Kapitel 1 ausgewählt).
    Ab Stufe 5: Wohlfühlwert aus heft_bewertung (berücksichtigt auch Streichketten und Fundstellen)."""
    if stage >= 5:
        b = bewertung(puzzle, stage)
        return (-b["wohlfuehl"], b["luecken"], puzzle)
    schnitt, engpaesse, luecken = wert(puzzle, stage)
    return (-schnitt, engpaesse, luecken, puzzle)


def leicht_pool(stage):
    """Alle Sudokus, deren schwerste Technik genau `stage` ist: Curriculum (Intro, Practice), Levels und
    die gezielt erzeugten Lektions-Sudokus aus heft_sudokus.jsonl."""
    technique = E.LADDER[stage][0]
    pool = {s["puzzle"]: s for v in ("intro", "practice") for s in curriculum(stage, v)}
    for level in ("Beginner", "Easy", "Medium"):
        for s in levels(level, technique):
            pool.setdefault(s["puzzle"], s)
    for s in heft_sudokus(stage, "lektion"):
        pool.setdefault(s["puzzle"], s)
    return [pool[p] for p in sorted(pool)]


def waehle_leichte_sudokus(stage, used, n=1):
    """Die n Sudokus der Stufe, die sich am leichtesten anfühlen (deterministisch, ohne Zufall)."""
    out = []
    for s in sorted(frei(leicht_pool(stage), used), key=lambda s: leichtigkeit(s["puzzle"], stage)):
        if len(out) == n:
            break
        if s.get("rohling") in used or any(s.get("rohling") == o["puzzle"] or o.get("rohling") == s["puzzle"] for o in out):
            continue  # aufgepolstert aus einem schon benutzten Sudoku: gleiches Lösungsgitter
        if stage >= 5 and not G.erfuellt(bewertung(s["puzzle"], stage), G.ziel(stage, "lektion")):
            continue  # ab Kapitel 2 zählt das ganze Lektions-Ziel, nicht nur der Wohlfühlwert
        if E.needed_stage(s["puzzle"]) == stage and E.count_solutions(s["puzzle"]) == 1:
            out.append(s)
    assert len(out) == n, f"Stufe {stage}: nur {len(out)} leichte Sudokus frei"
    return out


def sudoku_eintrag(s, label, stage):
    return {
        "values": s["puzzle"],
        "solution": s["solution"],
        "gaps": s["puzzle"].count("0"),
        "label": label,
        "stufe": stage,
        "level": LEVEL_DE[level_of(s)],
    }


def ganze_sudokus(nr, stage, used):
    """Ganzes Sudoku und Bonus-Sudoku einer Lektion: die zwei, die sich am leichtesten anfühlen."""
    sudoku, bonus = waehle_leichte_sudokus(stage, used, 2)
    # auch den Rohling eines aufgepolsterten Sudokus sperren, damit sein Lösungsgitter nicht noch einmal vorkommt
    rohlinge = {s["rohling"] for s in (sudoku, bonus) if s.get("rohling")}
    return (
        sudoku_eintrag(sudoku, f"l{nr:02d}-sudoku", stage),
        sudoku_eintrag(bonus, f"l{nr:02d}-bonus", stage),
        {sudoku["puzzle"], bonus["puzzle"]} | rohlinge,
    )


# ---------------------------------------------------------------- Aufgaben (Einer)


def aufgabe_letzte_luecke(p, hilfe, groesse=50):
    st, e = p["step"], p["step"]["erklaerung"]
    cell, unit = e["cell"], unit_cells(e["unit"])
    kw = {"dark": [cell_name(cell)]}
    if hilfe:
        kw.update(light=names(j for j in unit if j != cell), dim=outside(unit))
    return {
        "diagram": dg(st["grid"], groesse, **kw),
        "frage": unit_word(e["unit"]) if hilfe else "ohne Hilfe",
        "frage_lang": "Welche Zahl gehört in das kräftig gelbe Feld?",
        "antwort": str(e["digit"]),
        "loesung": f"{e['digit']} ({unit_word(e['unit'])})",
        "pruef": {"art": "letzte_luecke", "cell": cell_name(cell), "digit": e["digit"], "unit": e["unit"]},
        "solution": p["src"]["solution"],
        "quelle": p["src"]["puzzle"],
    }


def _scan_linien(e, bis_rand=False):
    """Pfeile von den blockierenden Ziffern entlang ihrer Zeile/Spalte über die gesperrten Felder.
    bis_rand: der Pfeil endet am Rand der Einheit (zeigt hinein), statt über die Felder zu laufen."""
    lines = []
    unit = set(unit_cells(e["unit"]))
    for k, covered in e["blockers"].items():
        for same, vor, nach in (
            (lambda a, b: a // 9 == b // 9, ".R", ".L"),  # gleiche Zeile: Pfeil waagerecht
            (lambda a, b: a % 9 == b % 9, ".B", ".T"),  # gleiche Spalte: Pfeil senkrecht
        ):
            hits = [c for c in covered if same(c, k)]
            if not hits:
                continue
            if not bis_rand:
                far = max(hits, key=lambda c: abs(c - k))
                lines.append({"path": [cell_name(k), cell_name(far)], "arrow": True})
                continue
            # Rand der Einheit, der zur blockierenden Ziffer zeigt
            line = [c for c in range(81) if same(c, k) and c in unit]
            near = min(line, key=lambda c: abs(c - k))
            if k in unit:
                continue
            kante = vor if near < k else nach
            lines.append({"path": [cell_name(k), cell_name(near) + kante], "arrow": True})
    return lines


def aufgabe_versteckt(p, hilfe, groesse=50):
    """Versteckter Einer: "Wo steht die 7 in Block 5?" – Antwort ist ein Buchstabe.
    hilfe 2: Einheit hell, Rest grau, blockierende Ziffern eingekreist, Scan-Pfeile
    hilfe 1: Einheit hell, Unwichtiges grau
    hilfe 0: nur die Einheit hell"""
    st, e = p["step"], p["step"]["erklaerung"]
    d, unit, empty = e["digit"], unit_cells(e["unit"]), e["empty"]
    letters = {cell_name(c): LETTERS[k] for k, c in enumerate(empty)}
    relevant = set(unit) | set(empty)
    for c in empty:
        relevant |= E.PEERS[c]
    kw = {"light": names(unit), "text": letters}
    if hilfe >= 1:
        kw["dim"] = outside(relevant)
    if hilfe >= 2:
        kw["rings"] = names(e["blockers"])
        kw["lines"] = _scan_linien(e, bis_rand=True)
    antwort = letters[cell_name(e["cell"])]
    return {
        "diagram": dg(st["grid"], groesse, **kw),
        "frage": f"Die {d} in {unit_word(e['unit'])}",
        "frage_lang": f"Wo steht die {d} in {unit_word(e['unit'])}? Antworten Sie mit dem Buchstaben.",
        "antwort": antwort,
        "loesung": f"{antwort} (die {d})",
        "pruef": {"art": "versteckt", "cell": cell_name(e["cell"]), "digit": d, "unit": e["unit"], "letters": letters},
        "solution": p["src"]["solution"],
        "quelle": p["src"]["puzzle"],
    }


def aufgabe_nackt(p, hilfe, groesse=50, leiste=False):
    """Nackter Einer: Welche Zahl passt nur noch ins Feld?
    hilfe 2: Zeile, Spalte, Block hell, Rest grau; hilfe 1: nur hell; hilfe 0: nur das Feld"""
    st, e = p["step"], p["step"]["erklaerung"]
    cell = e["cell"]
    kreuz = sorted(E.PEERS[cell] | {cell})
    kw = {"dark": [cell_name(cell)]}
    if hilfe >= 1:
        kw["light"] = names(j for j in kreuz if j != cell)
    if hilfe >= 2:
        kw["dim"] = outside(kreuz)
    return {
        "diagram": dg(st["grid"], groesse, **kw),
        "frage": zelle_wort(cell) if hilfe else "ohne Hilfe",
        "frage_lang": "Welche Zahl passt nur noch in das kräftig gelbe Feld?",
        "antwort": str(e["digit"]),
        "loesung": f"{e['digit']}",
        "ziffernleiste": leiste,
        "pruef": {"art": "nackt", "cell": cell_name(cell), "digit": e["digit"]},
        "solution": p["src"]["solution"],
        "quelle": p["src"]["puzzle"],
    }


# ---------------------------------------------------------------- Beispiele (So geht's)


def beispiel_letzte_luecke(p):
    st, e = p["step"], p["step"]["erklaerung"]
    cell, d, unit = e["cell"], e["digit"], unit_cells(e["unit"])
    kw = {"light": names(j for j in unit if j != cell), "dark": [cell_name(cell)], "dim": outside(unit)}
    after = with_digit(st["grid"], cell, d)
    return {
        "vorher": dg(st["grid"], 46, text={cell_name(cell): "?"}, **kw),
        "nachher": dg(after, 46, placed=[cell_name(cell)], **kw),
        "daten": {
            "unit_word": unit_word(e["unit"]),
            "present": sorted(int(st["grid"][j]) for j in unit if st["grid"][j] != "0"),
            "answer": d,
        },
    }


def beispiel_versteckt(p):
    st, e = p["step"], p["step"]["erklaerung"]
    cell, d, unit = e["cell"], e["digit"], unit_cells(e["unit"])
    relevant = set(unit)
    for c in e["empty"]:
        relevant |= E.PEERS[c]
    excluded = [c for c in e["empty"] if c != cell]
    kw = {
        "light": names(j for j in unit if j != cell),
        "dark": [cell_name(cell)],
        "dim": outside(relevant),
        "rings": names(e["blockers"]),
    }
    # Warum-Frage: ein gesperrtes Feld und woher die Sperre kommt
    k, covered = next(iter(e["blockers"].items()))
    c = covered[0]
    wie = "Zeile" if c // 9 == k // 9 else "Spalte" if c % 9 == k % 9 else "Block"
    return {
        "vorher": dg(st["grid"], 46, crosses=names(excluded), lines=_scan_linien(e), text={cell_name(cell): "?"}, **kw),
        "nachher": dg(with_digit(st["grid"], cell, d), 46, placed=[cell_name(cell)], **kw),
        "daten": {
            "digit": d,
            "unit_word": unit_word(e["unit"]),
            "frei": len(e["empty"]),
            "gesperrt": len(excluded),
            "warum_zelle": zelle_wort(c),
            "warum_wie": wie,
        },
    }


def beispiel_nackt(p):
    st, e = p["step"], p["step"]["erklaerung"]
    cell, d = e["cell"], e["digit"]
    kreuz = sorted(E.PEERS[cell] | {cell})
    kw = {"light": names(j for j in kreuz if j != cell), "dark": [cell_name(cell)], "dim": outside(kreuz)}
    return {
        "vorher": dg(st["grid"], 46, text={cell_name(cell): "?"}, **kw),
        "nachher": dg(with_digit(st["grid"], cell, d), 46, placed=[cell_name(cell)], **kw),
        "daten": {"seen": e["seen"], "answer": d, "zelle": zelle_wort(cell)},
    }


# ---------------------------------------------------------------- Lektion 1 (aus Phase 0, unverändert übernommen)


def lektion01_aus_altformat(old):
    """Wandelt die Phase-0-Datei von Lektion 1 ins neue Schema um, mit denselben Sudokus."""
    ex = old["example"]
    unit = unit_cells(ex["unit"])
    i = H.idx(ex["cell"])
    kw = {"light": names(unit), "dark": [ex["cell"]], "dim": ex["dim"]}
    streifen = [
        {
            "diagram": dg(w["values"], 81 if w["extent"][0] == "r" else 72, extent=w["extent"]),
            "antwort": str(w["answer"]),
            "loesung": str(w["answer"]),
            "pruef": {"art": "streifen", "cell": w["cell"], "digit": w["answer"], "unit": w["extent"]},
        }
        for w in old["warmups"]
    ]
    aufgaben = []
    for t in old["tasks"]:
        kw_t = {"dark": [t["cell"]]}
        if t["help"]:
            kw_t.update(light=t["light"], dim=t["dim"])
        aufgaben.append(
            {
                "diagram": dg(t["values"], 50, **kw_t),
                "frage": t["unit_word"] if t["help"] else "ohne Hilfe",
                "frage_lang": "Welche Zahl gehört in das kräftig gelbe Feld?",
                "antwort": str(t["answer"]),
                "loesung": f"{t['answer']} ({t['unit_word']})",
                "pruef": {"art": "letzte_luecke", "cell": t["cell"], "digit": t["answer"], "unit": t["unit"]},
                "solution": t["solution"],
                "quelle": t["values"],
            }
        )
    exc = old["exercise"]
    return {
        "nr": 1,
        "stage": 0,
        "technique": "full_house_line",
        "idee": dg(ex["values"], 81, extent=ex["unit"], dark=[ex["cell"]], text={ex["cell"]: "?"}),
        "beispiel": {
            "vorher": dg(ex["values"], 46, **kw),
            "nachher": dg(with_digit(ex["values"], i, ex["answer"]), 46, placed=[ex["cell"]], **kw),
            "daten": {"unit_word": ex["unit_word"], "present": ex["present"], "answer": ex["answer"]},
        },
        "aufwaermen": {"art": "streifen", "items": streifen},
        "aufgaben": aufgaben,
        "erinnerung": None,
        "sudoku": {
            "values": exc["values"],
            "solution": exc["solution"],
            "gaps": exc["gaps"],
            "label": "l01-sudoku",
            "stufe": 0,
            "level": LEVEL_DE[exc["second_label"].split(" ")[0]],
        },
        "quellen": [ex["values"]] + [t["values"] for t in old["tasks"]] + [exc["values"]],
    }


# ---------------------------------------------------------------- Lektionen 2–5 (Einer)


def lektion02(rng, used):
    """Die letzte Lücke im Block (Stufe 1)."""
    pos = positionen(curriculum(1, "intro"), 1, "full_house_box", used)

    def nur_block(p):  # Zeile und Spalte der Lücke haben noch weitere Lücken: Man muss den Block sehen
        g, cell = p["step"]["grid"], p["step"]["erklaerung"]["cell"]
        row = [j for j in E.ROWS[cell // 9] if g[j] == "0"]
        col = [j for j in E.COLS[cell % 9] if g[j] == "0"]
        return len(row) >= 2 and len(col) >= 2

    quellen = set()
    (ex,) = nimm(pos, rng, 1, nur_block, quellen)
    tasks = nimm(pos, rng, 4, nur_block, quellen)
    erinnerung_pos = positionen(curriculum(1, "intro"), 1, "full_house_line", used)
    (er,) = nimm(erinnerung_pos, rng, 1, lambda p: True, quellen)

    # Aufwärmen: 6 Blöcke aus Lösungsgittern, jeder mit genau einer Lücke an verschiedenen Stellen
    practice = frei(curriculum(1, "practice"), used)
    sources = iter(rng.sample(practice, len(practice)))
    bloecke, antworten, stellen = [], set(), set()
    while len(bloecke) < 6:
        s = next(sources)
        b = rng.randrange(9)
        spot = rng.randrange(9)
        i = E.BOXES[b][spot]
        if int(s["solution"][i]) in antworten or spot in stellen:
            continue
        antworten.add(int(s["solution"][i]))
        stellen.add(spot)
        bloecke.append(
            {
                "diagram": dg(with_gap(s["solution"], i), 99, extent=f"b{b + 1}"),
                "antwort": s["solution"][i],
                "loesung": s["solution"][i],
                "pruef": {"art": "streifen", "cell": cell_name(i), "digit": int(s["solution"][i]), "unit": f"b{b + 1}"},
            }
        )

    sudoku, bonus, ganze = ganze_sudokus(2, 1, used | quellen)
    quellen |= ganze
    e = ex["step"]["erklaerung"]
    return {
        "nr": 2,
        "stage": 1,
        "technique": "full_house_box",
        "idee": dg(ex["step"]["grid"], 99, extent=e["unit"], dark=[cell_name(e["cell"])], text={cell_name(e["cell"]): "?"}),
        "beispiel": beispiel_letzte_luecke(ex),
        "aufwaermen": {"art": "bloecke", "items": bloecke},
        "aufgaben": [aufgabe_letzte_luecke(p, hilfe=k < 2) for k, p in enumerate(tasks)],
        "erinnerung": dict(aufgabe_letzte_luecke(er, hilfe=False), lektion=1),
        "sudoku": sudoku,
        "bonus": bonus,
        "quellen": sorted(quellen),
    }


def _lektion_versteckt(nr, stage, technique, unit_kind, er_technique, er_builder, er_lektion, rng, used):
    pos = positionen(curriculum(stage, "intro"), stage, technique, used)

    def gut(p):  # mindestens 3 freie Felder in der Einheit, sonst ist es (fast) eine letzte Lücke
        e = p["step"]["erklaerung"]
        return len(e["empty"]) >= 3 and e["unit"][0] in unit_kind

    quellen = set()
    (ex,) = nimm(pos, rng, 1, gut, quellen)
    warm = nimm(pos, rng, 2, gut, quellen)
    tasks = nimm(pos, rng, 4, gut, quellen)
    er_pos = positionen(curriculum(stage, "intro"), stage, er_technique, used)
    (er,) = nimm(er_pos, rng, 1, lambda p: True, quellen)
    sudoku, bonus, ganze = ganze_sudokus(nr, stage, used | quellen)
    quellen |= ganze
    return {
        "nr": nr,
        "stage": stage,
        "technique": technique,
        "idee": None,
        "beispiel": beispiel_versteckt(ex),
        "aufwaermen": {"art": "karten", "items": [aufgabe_versteckt(p, hilfe=2) for p in warm]},
        "aufgaben": [aufgabe_versteckt(p, hilfe=1 if k < 2 else 0) for k, p in enumerate(tasks)],
        "erinnerung": dict(er_builder(er), lektion=er_lektion),
        "sudoku": sudoku,
        "bonus": bonus,
        "quellen": sorted(quellen),
    }


def lektion03(rng, used):
    """Versteckter Einer im Block (Stufe 2)."""
    return _lektion_versteckt(
        3, 2, "hidden_single_box", "b", "full_house_box",
        lambda p: aufgabe_letzte_luecke(p, hilfe=False), 2, rng, used,
    )


def lektion04(rng, used):
    """Versteckter Einer in Zeile und Spalte (Stufe 3)."""
    return _lektion_versteckt(
        4, 3, "hidden_single_line", "rc", "hidden_single_box",
        lambda p: aufgabe_versteckt(p, hilfe=0), 3, rng, used,
    )


def lektion05(rng, used):
    """Nackter Einer (Stufe 4)."""
    pos = positionen(curriculum(4, "intro"), 4, "naked_single", used)
    quellen = set()
    (ex,) = nimm(pos, rng, 1, lambda p: True, quellen)
    warm = nimm(pos, rng, 2, lambda p: True, quellen)
    tasks = nimm(pos, rng, 4, lambda p: True, quellen)
    er_pos = positionen(curriculum(4, "intro"), 4, "hidden_single_line", used)
    (er,) = nimm(er_pos, rng, 1, lambda p: len(p["step"]["erklaerung"]["empty"]) >= 3, quellen)
    sudoku, bonus, ganze = ganze_sudokus(5, 4, used | quellen)
    quellen |= ganze
    return {
        "nr": 5,
        "stage": 4,
        "technique": "naked_single",
        "idee": None,
        "beispiel": beispiel_nackt(ex),
        "aufwaermen": {"art": "karten", "items": [aufgabe_nackt(p, hilfe=2, leiste=True) for p in warm]},
        "aufgaben": [aufgabe_nackt(p, hilfe=1 if k < 2 else 0) for k, p in enumerate(tasks)],
        "erinnerung": dict(aufgabe_versteckt(er, hilfe=0), lektion=4),
        "sudoku": sudoku,
        "bonus": bonus,
        "quellen": sorted(quellen),
    }


LEKTIONEN = {2: lektion02, 3: lektion03, 4: lektion04, 5: lektion05}


# ---------------------------------------------------------------- Meilensteine


def _quelle(spec):
    kind, *args = spec
    if kind == "level":
        level, hardest = args
        return [dict(s, technique=s["hardest"]) for s in levels(level, hardest)]
    if kind == "heft":  # ("heft", stufe, zweck): gezielt erzeugt von creator_heft.ipynb
        stage, zweck = args
        return heft_sudokus(stage, zweck)
    stage, variant = args
    return curriculum(stage, variant)


# neu: Sudokus mit den Techniken seit dem letzten Meilenstein; wdh: Wiederholung älterer Techniken
MEILENSTEINE = {
    1: {
        "bis_stufe": 2,
        "neu": [(("level", "Beginner", "hidden_single_box"), 6)],
        "wdh": [(("curr", 0, "practice"), 2), (("curr", 1, "practice"), 2)],
    },
    2: {
        "bis_stufe": 4,
        "neu": [(("level", "Easy", "hidden_single_line"), 3), (("level", "Medium", "naked_single"), 3)],
        "wdh": [(("level", "Beginner", "hidden_single_box"), 2), (("level", "Easy", "hidden_single_box"), 2)],
    },
}


def _verteilt(pool, n, rng, bis_stufe):
    """n Sudokus, über die Schwierigkeit des Pools verteilt (leicht bis schwer).

    Schwierigkeit = wie zäh es sich anfühlt (H.mensch_wert mit allen bis dahin gelehrten Einern);
    zu zähe Sudokus (Schnitt sichtbarer Züge < ZIEL_MEILENSTEIN) kommen gar nicht erst in Frage."""
    pool = [s for s in pool if wert(s["puzzle"], bis_stufe) and wert(s["puzzle"], bis_stufe)[0] >= ZIEL_MEILENSTEIN]
    pool = sorted(pool, key=lambda s: leichtigkeit(s["puzzle"], bis_stufe))
    out = []
    for k in range(n):
        lo = len(pool) * k // n
        hi = max(lo + 1, len(pool) * (k + 1) // n)
        out.append(pool[rng.randrange(lo, hi)])
    return out


def meilenstein(nr, rng, used):
    spec = MEILENSTEINE[nr]
    taken = set(used)

    def ziehen(specs):
        out = []
        for quelle, n in specs:
            pool = frei(_quelle(quelle), taken)
            chosen = []
            for s in _verteilt(pool, n * 3, rng, spec["bis_stufe"]):  # Reserve, falls eines nicht passt
                if len(chosen) == n:
                    break
                if s["puzzle"] in taken or E.needed_stage(s["puzzle"]) != E.STAGE_OF[s["technique"]]:
                    continue
                chosen.append(s)
                taken.add(s["puzzle"])
            assert len(chosen) == n, (quelle, len(chosen))
            out += chosen
        return sorted(out, key=lambda s: leichtigkeit(s["puzzle"], spec["bis_stufe"]))

    neu, wdh = ziehen(spec["neu"]), ziehen(spec["wdh"])
    # Wiederholungen gleichmäßig zwischen die neuen Sudokus streuen (Interleaving);
    # die erste Wiederholung kommt zum Aufwärmen an den Anfang
    n = len(neu) + len(wdh)
    slots = {k * n // len(wdh) for k in range(len(wdh))}
    reihe, ni, wi = [], iter(neu), iter(wdh)
    for k in range(n):
        reihe.append(next(wi) if k in slots else next(ni))

    sudokus = []
    for k, s in enumerate(reihe):
        sudokus.append(
            dict(
                sudoku_eintrag(s, f"m{nr}-s{k + 1}", E.STAGE_OF[s["technique"]]),
                technique=s["technique"],
                sterne=LEVEL_ORDER.index(level_of(s)) + 1,
                wiederholung=s in wdh,
            )
        )
    return {"nr": nr, "bis_stufe": spec["bis_stufe"], "sudokus": sudokus, "quellen": sorted(s["puzzle"] for s in reihe)}


# ---------------------------------------------------------------- Prüfungen


def _kandidaten(values):
    return E.State(values).cand


def pruefe_aufgabe(t):
    p = t["pruef"]
    values = t["diagram"]["values"]
    i, d = H.idx(p["cell"]), p["digit"]
    sol = t.get("solution")
    if sol:
        assert int(sol[i]) == d, ("Antwort passt nicht zur Lösung", p)
        assert all(v == "0" or v == sol[j] for j, v in enumerate(values)), "Diagramm widerspricht der Lösung"
    assert values[i] == "0", ("Zielfeld nicht leer", p)
    if p["art"] in ("letzte_luecke", "streifen"):
        unit = unit_cells(p["unit"])
        assert [j for j in unit if values[j] == "0"] == [i], ("nicht die letzte Lücke", p)
        present = {int(values[j]) for j in unit if values[j] != "0"}
        assert present | {d} == set(range(1, 10))
    elif p["art"] == "versteckt":
        cand = _kandidaten(values)
        unit = unit_cells(p["unit"])
        assert [j for j in unit if d in cand[j]] == [i], ("kein versteckter Einer", p)
        assert p["letters"][p["cell"]] == t["antwort"]
    elif p["art"] == "nackt":
        assert _kandidaten(values)[i] == {d}, ("kein nackter Einer", p)
    else:
        raise ValueError(p["art"])


def pruefe_sudoku(s, stage_genau=None, stage_max=None):
    assert E.count_solutions(s["values"]) == 1, ("nicht eindeutig", s["label"])
    assert all(v == "0" or v == s["solution"][j] for j, v in enumerate(s["values"]))
    need = E.needed_stage(s["values"])
    if stage_genau is not None:
        assert need == stage_genau, (s["label"], need, stage_genau)
    if stage_max is not None:
        assert need <= stage_max, (s["label"], need, stage_max)


def pruefe_lektion(d):
    for t in d["aufwaermen"]["items"] + d["aufgaben"] + ([d["erinnerung"]] if d["erinnerung"] else []):
        pruefe_aufgabe(t)
    assert len(d["aufgaben"]) == 4
    for s in (d["sudoku"], d["bonus"]):
        pruefe_sudoku(s, stage_genau=d["stage"])
        if d["stage"] >= 5:  # ab Kapitel 2: das Lektions-Ziel aus heft_generator (inkl. Streichkette)
            assert G.erfuellt(bewertung(s["values"], d["stage"]), G.ziel(d["stage"], "lektion")), (s["label"], "zu zäh")
        elif d["stage"] >= 2:  # nicht nur formal lösbar, sondern auch menschlich gut zu finden
            schnitt = wert(s["values"], d["stage"])[0]
            assert schnitt >= ZIEL_LEKTION, (s["label"], "zu wenig sichtbare Züge", schnitt)


def pruefe_meilenstein(m):
    assert len(m["sudokus"]) == 10
    for s in m["sudokus"]:
        pruefe_sudoku(s, stage_genau=s["stufe"], stage_max=m["bis_stufe"])


# ---------------------------------------------------------------- Hinweise


def _hinweis(values, stage):
    step = H.hardest_first_step(values, stage)
    e, key = step["erklaerung"], step["technique"]
    if key in ("full_house_line", "full_house_box"):
        return f"Schauen Sie auf {unit_word(e['unit'])}.", f"Dort fehlt nur noch eine Zahl: die {e['digit']}."
    if key in ("hidden_single_box", "hidden_single_line"):
        return (
            f"Schauen Sie auf {unit_word(e['unit'])} und die {e['digit']}.",
            f"Die {e['digit']} hat dort nur noch einen Platz: {zelle_wort(e['cell'])}.",
        )
    if key == "naked_single":
        return (
            f"Schauen Sie auf das Feld in {zelle_wort(e['cell'])}.",
            f"Zeile, Spalte und Block lassen dort nur noch die {e['digit']} übrig.",
        )
    raise NotImplementedError(key)


def ergaenze_hinweise(key, d):
    """Hinweise direkt an die ganzen Sudokus hängen (Lektion: das ganze Sudoku; Meilenstein: alle zehn).
    Rückgabe: ob sich etwas geändert hat."""
    if key.startswith("L"):
        paare = [(d["sudoku"], d["stage"])]
    else:
        paare = [(s, d["bis_stufe"]) for s in d["sudokus"]]
    geaendert = False
    for s, stage in paare:
        ort, was = _hinweis(s["values"], stage)
        if s.get("hinweis") != {"ort": ort, "was": was}:
            s["hinweis"] = {"ort": ort, "was": was}
            geaendert = True
    return geaendert


# ---------------------------------------------------------------- Dateien


def pfad(key):
    return DATEN / (f"lektion{int(key[1:]):02d}.json" if key.startswith("L") else f"meilenstein{key[1:]}.json")


def lade(key):
    with open(pfad(key)) as f:
        return json.load(f)


def speichere(key, data):
    with open(pfad(key), "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def quellen_von(d):
    return set(d.get("quellen", []))


def main(argv):
    DATEN.mkdir(parents=True, exist_ok=True)
    neu = {a.upper() for a in argv if not a.startswith("--")}
    nur_pruefen = "--pruefen" in argv
    tausch = set()
    if "--neues-sudoku" in argv:  # nur das ganze Sudoku (und den Bonus) dieser Lektionen austauschen
        tausch, neu = neu, set()
        assert all(k.startswith("L") for k in tausch), "--neues-sudoku gilt nur für Lektionen"

    # Lektion 1 aus Phase 0 ins neue Schema übernehmen (gleiche Sudokus)
    if pfad("L1").exists() and "nr" not in lade("L1"):
        speichere("L1", lektion01_aus_altformat(lade("L1")))
        print("Lektion 1 ins neue Format übernommen")

    vorhanden = {k: lade(k) for k in BUCH if pfad(k).exists() and k not in neu}
    for key in BUCH:
        if key in vorhanden or nur_pruefen:
            continue
        used = set().union(*(quellen_von(d) for k, d in vorhanden.items() if k != key))
        nr = int(key[1:])
        if key.startswith("L"):
            data = LEKTIONEN[nr](random.Random(nr), used)
        else:
            data = meilenstein(nr, random.Random(1000 + nr), used)
        speichere(key, data)
        vorhanden[key] = data
        print(f"{key} erzeugt")

    # Ganze Sudokus austauschen (--neues-sudoku) und fehlende Bonus-Sudokus ergänzen; die Quizze bleiben
    for key in BUCH:
        if not key.startswith("L") or key not in vorhanden or nur_pruefen:
            continue
        d = vorhanden[key]
        if key not in tausch and "bonus" in d:
            continue
        quellen = quellen_von(d)
        if key in tausch:
            quellen.discard(d["sudoku"]["values"])
            if "bonus" in d:
                quellen.discard(d["bonus"]["values"])
        used = quellen.union(*(quellen_von(x) for k, x in vorhanden.items() if k != key))
        if key in tausch:
            d["sudoku"], d["bonus"], ganze = ganze_sudokus(d["nr"], d["stage"], used)
        else:
            (b,) = waehle_leichte_sudokus(d["stage"], used, 1)
            d["bonus"], ganze = sudoku_eintrag(b, f"l{d['nr']:02d}-bonus", d["stage"]), {b["puzzle"]}
        d["quellen"] = sorted(quellen | ganze)
        speichere(key, d)
        print(f"{key}: " + ("neues ganzes Sudoku und Bonus" if key in tausch else "Bonus-Sudoku ergänzt"))

    # Prüfungen für alles, was da ist
    alle = []
    for key in BUCH:
        if key not in vorhanden:
            continue
        d = vorhanden[key]
        (pruefe_lektion if key.startswith("L") else pruefe_meilenstein)(d)
        alle.append((key, d))
    seen = {}
    for key, d in alle:
        for q in quellen_von(d):
            assert q not in seen, f"Sudoku doppelt im Buch: {seen[q]} und {key}"
            seen[q] = key

    for key, d in alle:
        if ergaenze_hinweise(key, d):
            speichere(key, d)
    (DATEN / "hinweise.json").unlink(missing_ok=True)  # früher: alle Hinweise hinten im Heft
    print(f"geprüft: {', '.join(k for k, _ in alle)}  ({len(seen)} verschiedene Sudokus, alle Prüfungen bestanden)")


if __name__ == "__main__":
    main(sys.argv[1:])
