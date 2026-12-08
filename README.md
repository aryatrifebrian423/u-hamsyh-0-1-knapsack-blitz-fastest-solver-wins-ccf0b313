# 0/1 Knapsack Blitz — Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/aryatrifebrian423/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/aryatrifebrian423/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Built for the [make.fun 0/1 Knapsack Blitz bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

One program, `main.py`, solves a batch of exact 0/1 knapsack cases as fast
as Python allows: it reads `/input/<id>.in`, writes the optimal total value
of each case to `/output/<id>.out`, and nothing else. Python 3.13, standard
library only, no network.

## How it works

Every case is guaranteed to meet at least one of four bounds, and the solver
picks the cheapest exact method for each case instead of one method for all
of them — a capacity DP alone would time out on huge-W cases, a value DP
alone on large-value cases.

1. **Filter.** Drop items heavier than the capacity (never usable) and
   zero-value items (never change the maximum).
2. **All-fit shortcut.** If every usable item fits, the answer is their
   total value — O(n), no DP at all.
3. **Dispatch.** Compare the estimated work of each method the case meets
   and run the cheapest:
   - **DP over capacities** when `n × W ≤ 2,000,000`, with a list
     comprehension over a slice (faster than an explicit reversed loop).
     Every usable item reaches the DP — several items may share one weight
     and all be taken, so nothing is de-duplicated away.
   - **DP over values** when `n × total value ≤ 2,000,000`, storing the
     least weight per value.
   - **Meet in the middle** when `n ≤ 30`: enumerate both halves, prune
     dominated pairs, and binary-search the best partner for each subset.
   - A Pareto-frontier pass as a safety net for any case that met none of
     the three bounded methods (the rules say that cannot happen).

## Input and output

Input, read whole at once and parsed with `map(int, data.split())`:

```text
T
N W
weight value
...
```

Output: one line per case, the exact optimal total value, in input order.

Edge cases handled: `N = 0`, `W = 0`, every item too heavy, an item that
fits exactly, value-0 items, equal items, `W = 10^18` with weights up to
`10^12` and values up to `10^9`.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

No dependencies, no build step, no arguments.
