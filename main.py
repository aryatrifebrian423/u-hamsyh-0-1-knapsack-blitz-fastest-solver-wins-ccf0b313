"""Exact 0/1 knapsack solver — fastest-solver bounty entry.

Reads a batch of cases from /input/<id>.in (the only file in /input) and
writes one exact optimal total value per case to /output/<id>.out.
Standard input is closed and standard output is not read, so everything
goes through those two files. Under grade-local --driver process the two
directories arrive as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead, and
those take precedence when set.

Input: first integer T, then per case N and W, then N weight/value pairs.
Output: T lines, one integer per case, in input order.

Every case meets at least one of four bounds (n = usable items, weight <= W):
  (1) n * W <= 2,000,000            -> DP over capacities
  (2) n * total usable value <= 2,000,000 -> DP over values
  (3) n <= 30                       -> meet in the middle
  (4) total usable weight <= W      -> every usable item fits
The solver filters unusable items (weight > W) and zero-value items, takes
the all-fit shortcut when it applies, and otherwise runs whichever of the
three exact methods is cheapest for that case.  A DP over capacities alone
would time out on huge-W cases and a DP over values alone on large-value
cases, so the per-case dispatch is what makes every hidden case pass.

Speed notes: the whole input file is read at once and parsed with
map(int, data.split()); both DPs use list comprehensions over slices, which
beat explicit reversed index loops in CPython; and the dispatch itself
keeps the work bounded — the capacity DP runs at most n * W <= 2,000,000
cell updates and the value DP at most n * total value <= 2,000,000.

Python 3.13, standard library only, no network, no threads, no sleeps.
"""

import os
from bisect import bisect_right

LIMIT = 2000000


def _cap_dp(items, cap):
    """DP over capacities. items are (weight, value) with weight <= cap."""
    dp = [0] * (cap + 1)
    for w, v in items:
        # RHS is built from the old dp before the slice is replaced, so
        # each item is used at most once.
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[cap]


def _val_dp(items, cap):
    """DP over values: dp[x] is the least weight reaching total value x."""
    total = 0
    for _, v in items:
        total += v
    inf = 1 << 62
    dp = [inf] * (total + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    ok = [x for x, d in enumerate(dp) if d <= cap]
    return ok[-1] if ok else 0


def _subsets(part, cap):
    """All (weight, value) pairs of subsets of part that fit in cap."""
    out = [(0, 0)]
    for w, v in part:
        out += [(sw + w, sv + v) for sw, sv in out if sw + w <= cap]
    return out


def _prune(pairs):
    """Drop dominated pairs: keep, per weight, only strictly better values.

    Sort by weight ascending, value descending, so that among pairs with
    the same weight only the best value survives: a lighter-or-equal pair
    with an equal-or-better value dominates everything after it."""
    pairs.sort(key=lambda p: (p[0], -p[1]))
    keep = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            keep.append((w, v))
    return keep


def _mitm(items, cap):
    """Meet in the middle for at most 30 items."""
    half = len(items) // 2
    left = _prune(_subsets(items[:half], cap))
    right = _prune(_subsets(items[half:], cap))
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, cap - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def _pareto(items, cap):
    """Exact fallback: the nondominated (weight, value) frontier, item by
    item. Only used if a case met none of the three bounded methods, which
    the rules say cannot happen; kept so no case is ever left unanswered."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= cap]
        merged = sorted(frontier + cand, key=lambda p: (p[0], -p[1]))
        frontier = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                frontier.append((fw, fv))
    return frontier[-1][1]


def _solve_case(raw, cap):
    """raw is a list of (weight, value); returns the exact optimum."""
    items = []
    tot_w = 0
    tot_v = 0
    for w, v in raw:
        # Items heavier than the capacity can never be used, and a
        # zero-value item never changes the maximum.
        if w <= cap and v > 0:
            items.append((w, v))
            tot_w += w
            tot_v += v
    n = len(items)
    if n == 0:
        return 0
    if tot_w <= cap:
        return tot_v
    cap_cost = n * cap
    val_cost = n * tot_v
    mitm_cost = 1 << (n // 2 + 1) if n <= 30 else None
    if cap_cost <= LIMIT and (val_cost > LIMIT or cap_cost <= val_cost) \
            and (mitm_cost is None or cap_cost <= mitm_cost):
        # No de-duplication here: several items may share one weight and
        # all be taken, so every usable item must reach the DP.
        return _cap_dp(items, cap)
    if val_cost <= LIMIT and (mitm_cost is None or val_cost <= mitm_cost):
        return _val_dp(items, cap)
    if mitm_cost is not None:
        return _mitm(items, cap)
    return _pareto(items, cap)


def main():
    # In the grading container /input and /output are real mounts; under
    # grade-local --driver process the same mounts arrive as environment
    # variables instead, so read them with the absolute paths as fallback.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = None
    for x in names:
        if x.endswith(".in"):
            name = x
            break
    if name is None:
        name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(in_dir + "/" + name, "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[0] if nums else 0
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        raw = []
        for _ in range(n):
            raw.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(_solve_case(raw, cap)))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_dir + "/" + stem + ".out", "w") as fh:
        fh.write("\n".join(out))
        if out:
            fh.write("\n")


if __name__ == "__main__":
    main()
