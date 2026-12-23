#!/usr/bin/env python3
"""Turn a Doppelstern solution JSON from the Rätselwerkstatt into a web puzzle.

    python3 tools/doppelstern_export.py <..._loesung.json> --id doppelstern_002 \
        --title "Doppelstern #002" --level medium

Checks the solution, proves by complete search that it is the only one, writes the
step-by-step hints and adds the puzzle to doppelstern/puzzles/index.json.
Needs only the standard library. Stops if the hint techniques (up to Medium) do not
solve the puzzle completely.
"""
import argparse
import json
from itertools import combinations
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "doppelstern" / "puzzles"
LEVELS = ("easy", "medium", "hard", "very_hard")


def touch(a, b):
    return a != b and abs(a[0] - b[0]) < 2 and abs(a[1] - b[1]) < 2


def patterns_of(cells, k):
    return [p for p in combinations(cells, k) if not any(touch(a, b) for a, b in combinations(p, 2))]


def all_solutions(regions, k, limit=2):
    """Independent row-by-row search; shares nothing with the hint solver but patterns_of."""
    n = len(regions)
    rows = [patterns_of([(r, c) for c in range(n)], k) for r in range(n)]
    found = []

    def go(r, previous, cols, regs, chosen):
        if len(found) >= limit:
            return
        if r == n:
            if set(cols) == set(regs) == {k}:
                found.append(chosen)
            return
        for p in rows[r]:
            if any(touch(a, b) for a in p for b in previous):
                continue
            c2, g2 = cols[:], regs[:]
            for y, x in p:
                c2[x] += 1
                g2[regions[y][x]] += 1
            if max(c2) > k or max(g2) > k or any(k - v > (n - r) // 2 for v in c2):
                continue
            go(r + 1, p, c2, g2, chosen | set(p))

    go(0, (), [0] * n, [0] * n, frozenset())
    return found


def cell_name(cell):
    return f"R{cell[0] + 1}C{cell[1] + 1}"


def cell_list(cells):
    names = [cell_name(c) for c in sorted(cells)]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def build_hints(regions, k):
    n = len(regions)
    every = [(r, c) for r in range(n) for c in range(n)]
    units = [("region", i, [x for x in every if regions[x[0]][x[1]] == i]) for i in range(n)]
    units += [("row", i, [(i, c) for c in range(n)]) for i in range(n)]
    units += [("col", i, [(r, i) for r in range(n)]) for i in range(n)]
    catalog = {(a, i): patterns_of(cells, k) for a, i, cells in units}
    state, hints = {}, []
    number = {1: "1 star", 2: "2 stars", 3: "3 stars"}[k]

    def title(axis, i):
        return {"region": "Highlighted region", "row": f"Row {i + 1}", "col": f"Column {i + 1}"}[axis]

    def name(axis, i):
        return "the highlighted region" if axis == "region" else title(axis, i).lower()

    def needs(have):
        rest = k - len(have)
        return f"still needs {rest} more star{'s' if rest > 1 else ''}" if have else f"needs {number}"

    def add(headline, axis, i, bullets, cells, value):
        cells = sorted(x for x in cells if x not in state)
        for x in cells:
            state[x] = value
        hints.append({"headline": headline, "focus": {"axis": axis, "index": i} if axis else None,
                      "bullets": bullets, "actions": [{"r": r, "c": c, "value": value} for r, c in cells]})
        return True

    def step():
        stars = [x for x in every if state.get(x) == 1]
        for s in stars:
            near = [x for x in every if touch(s, x) and x not in state]
            if near:
                return add("Around a star", None, None,
                           [f"Stars never touch, not even diagonally. {cell_name(s)} is a star, so every cell around it is empty."], near, 0)
        info = []
        for axis, i, cells in units:
            have = [x for x in cells if state.get(x) == 1]
            free = [x for x in cells if x not in state]
            if not free:
                continue
            if len(have) == k:
                return add(f"{title(axis, i)} is complete", axis, i,
                           [f"{name(axis, i).capitalize()} already has {number}. The rest is empty."], free, 0)
            if len(have) + len(free) == k:
                return add(f"Last places · {title(axis, i)}", axis, i,
                           [f"{name(axis, i).capitalize()} {needs(have)}, and only {cell_list(free)} "
                            f"{'is' if len(free) == 1 else 'are'} left."], free, 1)
            ways = [p for p in catalog[axis, i]
                    if set(have) <= set(p) and all(x in have or x in free for x in p)]
            if not ways:
                raise ValueError("Contradiction in the hint solver.")
            info.append((len(ways), axis, i, have, free, ways))
        info.sort(key=lambda t: t[0])
        for count, axis, i, have, free, ways in info:
            sure = set.intersection(*map(set, ways)) - set(have)
            if sure:
                return add(f"{'A sure star' if len(sure) == 1 else 'Sure stars'} · {title(axis, i)}", axis, i,
                           [f"{name(axis, i).capitalize()} {needs(have)}, and stars never touch.",
                            (f"Only one arrangement is possible: {cell_list(sure)}." if count == 1 else
                             f"Every possible arrangement uses {cell_list(sure)}.")], sure, 1)
        for count, axis, i, have, free, ways in info:
            never = set(free) - set().union(*map(set, ways))
            if never:
                return add(f"No room for the other star · {title(axis, i)}" if k == 2 else f"Not enough room · {title(axis, i)}",
                           axis, i, [f"A star in {'this cell' if len(never) == 1 else 'any of the marked cells'} would leave "
                                     f"{name(axis, i)} without enough room for its {number}.",
                                     "So nothing goes there."], never, 0)
        for count, axis, i, have, free, ways in info:
            inside = set(have) | set(free)
            blocked = {x for x in every if x not in state and x not in inside
                       and all(any(touch(x, y) for y in p) for p in ways)}
            if blocked:
                one = len(blocked) == 1
                return add(f"Too close · {title(axis, i)}", axis, i,
                           [f"A star in {'this cell' if one else 'any of the marked cells'} would touch cells of {name(axis, i)}. "
                            f"Then {name(axis, i)} could no longer get its {number}.", "So nothing goes there."], blocked, 0)
        for axis, i, cells in units:  # all stars of one unit lie inside another one
            open_cells = {x for x in cells if state.get(x) != 0}
            for axis2, i2, cells2 in units:
                if axis2 == axis or not open_cells <= set(cells2):
                    continue
                rest = [x for x in cells2 if x not in state and x not in cells]
                if rest:
                    where = "one single region" if axis2 == "region" else name(axis2, i2)
                    third = "That region" if axis2 == "region" else title(axis2, i2)
                    return add(f"Shared stars · {title(axis, i)}", axis, i,
                               [f"All cells still possible in {name(axis, i)} belong to {where}.",
                                f"{third} gets its {number} there, so its other cells are empty."], rest, 0)
        return False

    while len(state) < n * n and step():
        pass
    if len(state) < n * n:
        raise ValueError("The hint techniques do not solve this puzzle completely (harder than Medium).")
    return hints, {x for x in every if state[x] == 1}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--id", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--level", required=True, choices=LEVELS)
    ap.add_argument("--default", action="store_true", help="open this puzzle when the link names none")
    args = ap.parse_args()
    if not args.id.replace("_", "").isalnum():
        ap.error("--id may only contain letters, digits and _")

    data = json.loads(args.file.read_text(encoding="utf-8"))
    regions, k = data["regions"], data["stars_per_row_column_region"]
    stars = {(r, c) for r, row in enumerate(data["solution"]) for c, v in enumerate(row) if v}
    found = all_solutions(regions, k)
    if len(found) != 1 or set(found[0]) != stars:
        raise SystemExit(f"Not accepted: {len(found)} solution(s) found, or a different one than in the file.")
    hints, by_logic = build_hints(regions, k)
    if by_logic != stars:
        raise SystemExit("Not accepted: the hints lead to a different solution.")

    target = OUT / f"{args.id}.json"
    if target.exists():
        raise SystemExit(f"{target} already exists.")
    OUT.mkdir(parents=True, exist_ok=True)
    doc = {"version": 1, "id": args.id, "title": args.title, "family": "doppelstern", "level": args.level,
           "signature": "#Jochen V.", "size": len(regions), "stars": k, "regions": regions,
           "solution": data["solution"], "hints": hints}
    target.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    index = OUT / "index.json"
    catalog = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {"default": args.id, "puzzles": []}
    catalog["puzzles"].append({"id": args.id, "title": args.title, "file": f"puzzles/{args.id}.json"})
    if args.default:
        catalog["default"] = args.id
    index.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{target.name}: one solution, {len(hints)} hints")


if __name__ == "__main__":
    main()
