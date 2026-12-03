"""Shared engine for creator.ipynb and second_human_rate.ipynb.

- technique ladder (20 stages, easiest first) and a solver restricted to the first k stages
- uniqueness check, random full grids, minimal puzzles
- load_human_rate(): the rate_human() of human_rate.ipynb, unchanged
- second_rate(): finer rating (stage + effort to spot each move)

The technique functions are copied from human_rate.ipynb; full_house is split into
full_house_line (last missing in a row/column) and full_house_box (last missing in a box).
"""

import json
import random
from collections import deque
from itertools import combinations

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [
    [(br * 3 + i) * 9 + bc * 3 + j for i in range(3) for j in range(3)]
    for br in range(3)
    for bc in range(3)
]
LINES = ROWS + COLS
UNITS = ROWS + COLS + BOXES

PEERS = [set() for _ in range(81)]
UNITS_OF = [[] for _ in range(81)]  # indices into UNITS
for u, unit in enumerate(UNITS):
    for i in unit:
        PEERS[i] |= set(unit)
        UNITS_OF[i].append(u)
for i in range(81):
    PEERS[i].discard(i)

LEVELS = ["Beginner", "Easy", "Medium", "Hard", "Expert", "Extreme", "Hell"]

# same gates as human_rate.ipynb
BEGINNER_MIN_MOVES = 8
BEGINNER_MIN_CLUES = 30
EASY_MIN_MOVES = 5
EARLY_STEPS = 25


class State:
    def __init__(self, puzzle):
        self.grid = [int(ch) for ch in puzzle]
        self.cand = [set() if v else set(range(1, 10)) for v in self.grid]
        for i, v in enumerate(self.grid):
            if v:
                for p in PEERS[i]:
                    self.cand[p].discard(v)

    def place(self, i, v):
        self.grid[i] = v
        self.cand[i] = set()
        for p in PEERS[i]:
            self.cand[p].discard(v)

    def eliminate(self, cells, digits):
        changed = False
        for i in cells:
            if self.cand[i] & digits:
                self.cand[i] -= digits
                changed = True
        return changed

    def solved(self):
        return all(self.grid)

    def snapshot(self):
        return self.grid[:], [set(c) for c in self.cand]


# ---------------------------------------------------------------- singles


def full_house_in(st, units):
    for unit in units:
        empty = [i for i in unit if not st.grid[i]]
        if len(empty) == 1 and len(st.cand[empty[0]]) == 1:
            st.place(empty[0], next(iter(st.cand[empty[0]])))
            return True
    return False


def full_house_line(st):
    return full_house_in(st, LINES)


def full_house_box(st):
    return full_house_in(st, BOXES)


def hidden_single_in(st, units):
    for unit in units:
        for d in range(1, 10):
            cells = [i for i in unit if d in st.cand[i]]
            if len(cells) == 1:
                st.place(cells[0], d)
                return True
    return False


def hidden_single_box(st):
    return hidden_single_in(st, BOXES)


def hidden_single_line(st):
    return hidden_single_in(st, LINES)


def naked_single(st):
    for i in range(81):
        if len(st.cand[i]) == 1:
            st.place(i, next(iter(st.cand[i])))
            return True
    return False


def moves_available(st):
    # how many different cells can be filled right now with a single (any kind)
    cells = set()
    for unit in UNITS:
        empty = [i for i in unit if not st.grid[i]]
        if len(empty) == 1:
            cells.add(empty[0])
        for d in range(1, 10):
            spots = [i for i in unit if d in st.cand[i]]
            if len(spots) == 1:
                cells.add(spots[0])
    for i in range(81):
        if len(st.cand[i]) == 1:
            cells.add(i)
    return len(cells)


# ---------------------------------------------------------------- eliminations


def pointing(st):
    for box in BOXES:
        for d in range(1, 10):
            cells = [i for i in box if d in st.cand[i]]
            if len(cells) < 2:
                continue
            for line in LINES:
                if all(i in line for i in cells):
                    if st.eliminate([i for i in line if i not in box], {d}):
                        return True
    return False


def claiming(st):
    for line in LINES:
        for d in range(1, 10):
            cells = [i for i in line if d in st.cand[i]]
            if len(cells) < 2:
                continue
            for box in BOXES:
                if all(i in box for i in cells):
                    if st.eliminate([i for i in box if i not in line], {d}):
                        return True
    return False


def naked_subset(st, k):
    for unit in UNITS:
        empty = [i for i in unit if st.cand[i]]
        small = [i for i in empty if 2 <= len(st.cand[i]) <= k]
        for combo in combinations(small, k):
            digits = set().union(*(st.cand[i] for i in combo))
            if len(digits) == k:
                if st.eliminate([i for i in empty if i not in combo], digits):
                    return True
    return False


def hidden_subset(st, k):
    for unit in UNITS:
        empty = [i for i in unit if st.cand[i]]
        present = [d for d in range(1, 10) if any(d in st.cand[i] for i in empty)]
        for ds in combinations(present, k):
            ds = set(ds)
            cells = [i for i in empty if st.cand[i] & ds]
            if len(cells) == k:
                changed = False
                for i in cells:
                    if st.cand[i] - ds:
                        st.cand[i] &= ds
                        changed = True
                if changed:
                    return True
    return False


def fish(st, k):
    for d in range(1, 10):
        for base, cover_of in ((ROWS, lambda i: i % 9), (COLS, lambda i: i // 9)):
            lines = []
            for line in base:
                pos = {cover_of(i) for i in line if d in st.cand[i]}
                if 2 <= len(pos) <= k:
                    lines.append((line, pos))
            for combo in combinations(lines, k):
                covers = set().union(*(pos for _, pos in combo))
                if len(covers) == k:
                    base_cells = set().union(*(set(line) for line, _ in combo))
                    targets = [
                        i
                        for i in range(81)
                        if cover_of(i) in covers and i not in base_cells
                    ]
                    if st.eliminate(targets, {d}):
                        return True
    return False


def xy_wing(st):
    for p in range(81):
        if len(st.cand[p]) != 2:
            continue
        a, b = sorted(st.cand[p])
        bivalue_peers = [q for q in PEERS[p] if len(st.cand[q]) == 2]
        for x, y in ((a, b), (b, a)):
            for q1 in bivalue_peers:
                if x in st.cand[q1] and y not in st.cand[q1]:
                    c = next(iter(st.cand[q1] - {x}))
                    for q2 in bivalue_peers:
                        if st.cand[q2] == {y, c}:
                            targets = (PEERS[q1] & PEERS[q2]) - {p}
                            if st.eliminate(targets, {c}):
                                return True
    return False


def xyz_wing(st):
    for p in range(81):
        if len(st.cand[p]) != 3:
            continue
        pincers = [
            q for q in PEERS[p] if len(st.cand[q]) == 2 and st.cand[q] <= st.cand[p]
        ]
        for q1, q2 in combinations(pincers, 2):
            common = st.cand[q1] & st.cand[q2]
            if st.cand[q1] != st.cand[q2] and len(common) == 1:
                targets = PEERS[p] & PEERS[q1] & PEERS[q2]
                if st.eliminate(targets, common):
                    return True
    return False


def w_wing(st):
    bivalue = [i for i in range(81) if len(st.cand[i]) == 2]
    for i, j in combinations(bivalue, 2):
        if st.cand[i] != st.cand[j] or j in PEERS[i]:
            continue
        a, b = sorted(st.cand[i])
        for x, y in ((a, b), (b, a)):
            for unit in UNITS:
                cells = [c for c in unit if y in st.cand[c]]
                if len(cells) != 2 or i in cells or j in cells:
                    continue
                u1, u2 = cells
                if (u1 in PEERS[i] and u2 in PEERS[j]) or (
                    u1 in PEERS[j] and u2 in PEERS[i]
                ):
                    if st.eliminate(PEERS[i] & PEERS[j], {x}):
                        return True
    return False


def conjugate_pairs(st, d):
    links = {}
    for unit in UNITS:
        cells = [i for i in unit if d in st.cand[i]]
        if len(cells) == 2:
            a, b = cells
            links.setdefault(a, set()).add(b)
            links.setdefault(b, set()).add(a)
    return links


def simple_coloring(st):
    for d in range(1, 10):
        links = conjugate_pairs(st, d)
        seen = set()
        for start in links:
            if start in seen:
                continue
            color = {start: 0}
            queue = deque([start])
            while queue:
                c = queue.popleft()
                for n in links[c]:
                    if n not in color:
                        color[n] = 1 - color[c]
                        queue.append(n)
            seen |= set(color)
            groups = [{c for c in color if color[c] == k} for k in (0, 1)]
            if len(color) < 3:
                continue
            for g in groups:
                if any(PEERS[a] & g for a in g):
                    if st.eliminate(g, {d}):
                        return True
            others = [i for i in range(81) if d in st.cand[i] and i not in color]
            targets = [
                i for i in others if PEERS[i] & groups[0] and PEERS[i] & groups[1]
            ]
            if st.eliminate(targets, {d}):
                return True
    return False


def unique_rectangle(st):
    for r1, r2 in combinations(range(9), 2):
        for c1, c2 in combinations(range(9), 2):
            if (r1 // 3 == r2 // 3) == (c1 // 3 == c2 // 3):
                continue
            corners = [r1 * 9 + c1, r1 * 9 + c2, r2 * 9 + c1, r2 * 9 + c2]
            if any(not st.cand[i] for i in corners):
                continue
            pairs = [i for i in corners if len(st.cand[i]) == 2]
            if len(pairs) != 3:
                continue
            ab = st.cand[pairs[0]]
            if all(st.cand[i] == ab for i in pairs):
                (extra,) = [i for i in corners if i not in pairs]
                if ab <= st.cand[extra] and st.eliminate([extra], ab):
                    return True
    return False


def x_chain(st, max_links=6):
    for d in range(1, 10):
        links = conjugate_pairs(st, d)
        for start in links:
            queue = deque((n, 1, {start, n}) for n in links[start])
            while queue:
                end, n_strong, used = queue.popleft()
                if n_strong >= 2:
                    targets = [
                        i
                        for i in PEERS[start] & PEERS[end]
                        if d in st.cand[i] and i not in used
                    ]
                    if st.eliminate(targets, {d}):
                        return True
                if n_strong == max_links:
                    continue
                for w in PEERS[end]:
                    if d in st.cand[w] and w not in used and w in links:
                        for s in links[w]:
                            if s not in used:
                                queue.append((s, n_strong + 1, used | {w, s}))
    return False


def xy_chain(st, max_cells=8):
    for start in range(81):
        if len(st.cand[start]) != 2:
            continue
        for x in st.cand[start]:
            first_value = next(iter(st.cand[start] - {x}))
            queue = deque([(start, first_value, (start,))])
            while queue:
                cell, value, path = queue.popleft()
                if len(path) == max_cells:
                    continue
                for q in PEERS[cell]:
                    if len(st.cand[q]) != 2 or value not in st.cand[q] or q in path:
                        continue
                    nxt = next(iter(st.cand[q] - {value}))
                    if nxt == x and len(path) >= 2:
                        targets = (PEERS[start] & PEERS[q]) - set(path)
                        if st.eliminate(targets, {x}):
                            return True
                    queue.append((q, nxt, path + (q,)))
    return False


# ---------------------------------------------------------------- the ladder

# (key, function, human_rate level, cost first use, cost repeat)  -- costs as in human_rate
LADDER = [
    ("full_house_line", full_house_line, 0, 50, 50),
    ("full_house_box", full_house_box, 0, 50, 50),
    ("hidden_single_box", hidden_single_box, 0, 80, 80),
    ("hidden_single_line", hidden_single_line, 1, 100, 100),
    ("naked_single", naked_single, 2, 120, 120),
    ("pointing", pointing, 3, 350, 200),
    ("claiming", claiming, 3, 400, 250),
    ("naked_pair", lambda st: naked_subset(st, 2), 3, 750, 500),
    ("hidden_pair", lambda st: hidden_subset(st, 2), 3, 1500, 1200),
    ("naked_triple", lambda st: naked_subset(st, 3), 4, 2000, 1400),
    ("x_wing", lambda st: fish(st, 2), 4, 2800, 1600),
    ("hidden_triple", lambda st: hidden_subset(st, 3), 4, 2400, 1600),
    ("xy_wing", xy_wing, 4, 3000, 2000),
    ("xyz_wing", xyz_wing, 4, 3500, 2200),
    ("w_wing", w_wing, 4, 3500, 2200),
    ("simple_coloring", simple_coloring, 4, 3500, 2200),
    ("unique_rectangle", unique_rectangle, 4, 3500, 2200),
    ("swordfish", lambda st: fish(st, 3), 4, 8000, 6000),
    ("x_chain", x_chain, 5, 4200, 2100),
    ("xy_chain", xy_chain, 5, 4200, 2100),
]
STAGE_NAMES = [step[0] for step in LADDER]
STAGE_OF = {name: k for k, name in enumerate(STAGE_NAMES)}
STAGE_LEVEL = [step[2] for step in LADDER]
GUESS_STAGE = len(LADDER)  # 20: only for rating puzzles that need trial and error
PLACEMENTS = {
    "full_house_line",
    "full_house_box",
    "hidden_single_box",
    "hidden_single_line",
    "naked_single",
}


def solve_with(puzzle, stage):
    """Solve using only ladder stages 0..stage (easiest first).
    Returns (solved, counts) where counts maps technique -> number of uses."""
    st = State(puzzle)
    counts = {}
    steps = LADDER[: stage + 1]
    while not st.solved():
        for key, technique, *_ in steps:
            if technique(st):
                counts[key] = counts.get(key, 0) + 1
                break
        else:
            return False, counts
    return True, counts


def needed_stage(puzzle):
    """Smallest stage k so that stages 0..k solve the puzzle (None if the whole ladder fails)."""
    solved, counts = solve_with(puzzle, GUESS_STAGE - 1)
    if not solved:
        return None
    stage = max(STAGE_OF[key] for key in counts)
    while stage > 0 and solve_with(puzzle, stage - 1)[0]:
        stage -= 1
    return stage


# ---------------------------------------------------------------- uniqueness, grids


def _masks(grid):
    rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
    for i, v in enumerate(grid):
        if v:
            r, c = divmod(i, 9)
            b = (r // 3) * 3 + c // 3
            bit = 1 << v
            if (rows[r] | cols[c] | boxes[b]) & bit:
                return None
            rows[r] |= bit
            cols[c] |= bit
            boxes[b] |= bit
    return rows, cols, boxes


def _search(grid, rows, cols, boxes, limit, shuffle=False):
    """Backtracking with 'fewest options first'. Returns number of solutions found (<= limit)."""
    best, best_mask, best_n = None, 0, 10
    for i in range(81):
        if grid[i]:
            continue
        r, c = divmod(i, 9)
        b = (r // 3) * 3 + c // 3
        mask = ~(rows[r] | cols[c] | boxes[b]) & 0x3FE
        n = bin(mask).count("1")
        if n < best_n:
            best, best_mask, best_n = i, mask, n
            if n == 0:
                return 0
    if best is None:
        return 1
    r, c = divmod(best, 9)
    b = (r // 3) * 3 + c // 3
    digits = [v for v in range(1, 10) if best_mask >> v & 1]
    if shuffle:
        random.shuffle(digits)
    found = 0
    for v in digits:
        bit = 1 << v
        grid[best] = v
        rows[r] |= bit
        cols[c] |= bit
        boxes[b] |= bit
        found += _search(grid, rows, cols, boxes, limit - found, shuffle)
        if found >= limit and shuffle:
            return found  # keep the filled grid for random_full_grid
        grid[best] = 0
        rows[r] &= ~bit
        cols[c] &= ~bit
        boxes[b] &= ~bit
        if found >= limit:
            return found
    return found


def count_solutions(puzzle, limit=2):
    grid = [int(ch) for ch in puzzle]
    masks = _masks(grid)
    if masks is None:
        return 0
    return _search(grid, *masks, limit)


def random_full_grid():
    grid = [0] * 81
    _search(grid, [0] * 9, [0] * 9, [0] * 9, 1, shuffle=True)
    return "".join(map(str, grid))


def make_minimal(solution):
    """Remove clues in random order while the puzzle stays unique (like make_puzzle in algorithm.ipynb)."""
    p = list(solution)
    cells = list(range(81))
    random.shuffle(cells)
    for i in cells:
        old = p[i]
        p[i] = "0"
        if count_solutions("".join(p)) != 1:
            p[i] = old
    return "".join(p)


def clues_of(puzzle):
    return sum(ch != "0" for ch in puzzle)


# ---------------------------------------------------------------- human_rate (unchanged)


def load_human_rate(path="human_rate.ipynb"):
    """Run the definition cells of human_rate.ipynb (up to `def rate_human`) and return rate_human."""
    with open(path) as f:
        nb = json.load(f)
    namespace = {}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        exec(src, namespace)
        if "def rate_human" in src:
            return namespace["rate_human"]
    raise ValueError("rate_human not found in " + path)


# ---------------------------------------------------------------- second rating

# Calibrated in second_human_rate.ipynb (sudokus.jsonl + the three book sets):
# EFFORT_SCALE: 99th percentile of effort is ~1500 -> effort_score = effort / 15 stays within 0..99
# SUBLEVEL_CUTS: effort tertiles per level, taken from the book puzzles of that level when the
# book has >= 9 of them (Beginner, Easy, Hard, Expert, Extreme), otherwise from sudokus.jsonl
EFFORT_SCALE = 15.0
SUBLEVEL_CUTS = {
    "Beginner": (192, 207),
    "Easy": (229, 265),
    "Medium": (390, 431),
    "Hard": (394, 448),
    "Expert": (510, 618),
    "Extreme": (636, 886),
    "Hell": (901, 1140),
}


def _hidden_single_cost(grid, unit, cell, d):
    # other empty cells of the unit must be ruled out: count the blocking units that hold d
    others = [e for e in unit if e != cell and not grid[e]]
    has_d = [any(grid[x] == d for x in UNITS[u]) for u in range(27)]
    unit_index = UNITS.index(unit)
    blockers, unblocked = {}, 0
    for e in others:
        found = False
        for u in UNITS_OF[e]:
            if u != unit_index and has_d[u]:
                blockers.setdefault(u, set()).add(e)
                found = True
        if not found:
            unblocked += 1  # ruled out only by candidate logic
    remaining = set().union(*blockers.values()) if blockers else set()
    n_blocking = 0
    while remaining:
        u = max(blockers, key=lambda k: len(blockers[k] & remaining))
        remaining -= blockers[u]
        n_blocking += 1
    return 1 + n_blocking + 0.5 * len(others) + 2 * unblocked


def _naked_single_cost(grid, cell, v):
    excluded = set(range(1, 10)) - {v}
    present = [{grid[x] for x in UNITS[u] if grid[x]} for u in UNITS_OF[cell]]
    seen = set().union(*present)
    remaining = excluded & seen
    n_units = 0
    while remaining:
        best = max(present, key=lambda s: len(s & remaining))
        remaining -= best
        n_units += 1
    return 4 + n_units + 2 * len(excluded - seen)


def _spot_cost(key, grid, cand, cell, v):
    """Effort to spot a placement, measured on the grid before the move."""
    r, c = divmod(cell, 9)
    if key in ("full_house_line", "full_house_box"):
        return 1.0
    if key == "hidden_single_box":
        return _hidden_single_cost(grid, BOXES[(r // 3) * 3 + c // 3], cell, v)
    if key == "hidden_single_line":
        lines = [
            line
            for line in (ROWS[r], COLS[c])
            if [x for x in line if v in cand[x]] == [cell]
        ]
        return min(_hidden_single_cost(grid, line, cell, v) for line in lines)
    return _naked_single_cost(grid, cell, v)


def second_rate(puzzle, solution, clues=None):
    """Finer rating: stage (hardest ladder technique) + effort to spot every move."""
    if clues is None:
        clues = clues_of(puzzle)
    st = State(puzzle)
    counts = {}
    moves = []
    effort = 0.0
    stage = 0
    while not st.solved():
        available = moves_available(st)
        before_grid, before_cand = st.snapshot()
        for k, (key, technique, _, first, repeat) in enumerate(LADDER):
            if technique(st):
                break
        else:
            # trial and error
            i = min((i for i in range(81) if st.cand[i]), key=lambda i: len(st.cand[i]))
            assert int(solution[i]) in st.cand[i], "solver removed a correct candidate"
            st.place(i, int(solution[i]))
            k, key, first, repeat = GUESS_STAGE, "guess", 10000, 10000
        stage = max(stage, k)
        n_used = counts.get(key, 0)
        counts[key] = n_used + 1
        if key in PLACEMENTS:
            moves.append(available)
            cell = next(i for i in range(81) if st.grid[i] != before_grid[i])
            cost = _spot_cost(key, before_grid, before_cand, cell, st.grid[cell])
            effort += cost * (1 + 4 / max(1, available))
        else:
            if key == "guess":
                moves.append(available)
            effort += (first if n_used == 0 else repeat) / 50

    assert "".join(map(str, st.grid)) == solution, "solver did not reach the saved solution"

    early = moves[:EARLY_STEPS]
    mean_moves = sum(early) / len(early)
    level = 6 if stage == GUESS_STAGE else STAGE_LEVEL[stage]
    if stage <= STAGE_OF["full_house_box"]:
        pass  # only "last missing" moves: Beginner, however few cells are empty
    elif level == 0 and not (mean_moves >= BEGINNER_MIN_MOVES and clues >= BEGINNER_MIN_CLUES):
        level = 1
    if level == 1 and mean_moves < EASY_MIN_MOVES:
        level = 2
    effort_score = min(99, int(effort / EFFORT_SCALE))
    level_name = LEVELS[level]
    cuts = SUBLEVEL_CUTS.get(level_name)
    sublevel = 2 if cuts is None else 1 + (effort > cuts[0]) + (effort > cuts[1])
    technique = "guess" if stage == GUESS_STAGE else STAGE_NAMES[stage]
    return {
        "stage": stage,
        "technique": technique,
        "level_name": level_name,
        "sublevel": sublevel,
        "second_rating": stage * 100 + effort_score,
        "second_label": f"{level_name} {sublevel} – {technique}",
        "effort": round(effort, 1),
        "mean_moves": round(mean_moves, 1),
        "techniques": counts,
    }
