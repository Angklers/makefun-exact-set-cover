# Exact minimum set cover, fastest: bitmask subsets with dominance
# pruning, a greedy upper bound, then IDA* decision searches from a
# size lower bound upward, branching on the uncovered element covered
# by the fewest subsets, with a failed-state memo.
# Reads /input/<id>.in, writes /output/<id>.out.
import os
from os import listdir, environ
from os.path import join


def solve(u, masks):
    full = (1 << u) - 1
    masks = [m for m in set(masks) if m]
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        if not any(m & ~k == 0 for k in kept):
            kept.append(m)
    masks = tuple(kept)
    if full in masks:
        return 1
    rest = full
    ub = 0
    while rest:
        best = max(masks, key=lambda m: (m & rest).bit_count())
        rest &= ~best
        ub += 1
    by_elem = [[] for _ in range(u)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            by_elem[b.bit_length() - 1].append(m)
            mm ^= b
    by_elem = [tuple(x) for x in by_elem]
    maxsize = masks[0].bit_count()
    sizes = sorted((m.bit_count() for m in masks), reverse=True)
    total = 0
    lb = 0
    for s in sizes:
        total += s
        lb += 1
        if total >= u:
            break
    failed = set()

    def dfs(rest, left):
        if not rest:
            return True
        if left == 0:
            return False
        if (rest.bit_count() + maxsize - 1) // maxsize > left:
            return False
        key = (rest, left)
        if key in failed:
            return False
        pick = None
        mm = rest
        while mm:
            b = mm & -mm
            opts = by_elem[b.bit_length() - 1]
            if pick is None or len(opts) < len(pick):
                pick = opts
                if len(opts) <= 2:
                    break
            mm ^= b
        for m in pick:
            if dfs(rest & ~m, left - 1):
                return True
        failed.add(key)
        return False

    # IDA*: try each cover size from the lower bound up; the first that
    # the decision search can cover is the exact minimum.
    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def main():
    inp = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [n for n in listdir(inp) if n.endswith(".in")][0]
    with open(join(inp, name), "rb") as f:
        data = list(map(int, f.read().split()))
    it = iter(data)
    t = next(it)
    answers = []
    for _ in range(t):
        u = next(it)
        m = next(it)
        masks = []
        for _ in range(m):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        answers.append(str(solve(u, masks)))
    os.makedirs(out, exist_ok=True)
    with open(join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


main()
