[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/katsumitasachiko-afk/futoshiki-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/katsumitasachiko-afk/futoshiki-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz — fastest inequality grid

Make Fun bounty entry `u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989` by katsumitasachiko-afk. A compact, pure-standard-library Python solver for Futoshiki puzzles (Latin-square grids with less-than inequalities), tuned for the fastest-CPU criterion while producing exact byte-for-byte output on every puzzle.

## What it does

Reads a batch of Futoshiki puzzles and writes the unique solved grid for each one. Each puzzle is an N×N grid (4 ≤ N ≤ 8) where every row and every column must be a permutation of 1..N, plus K inequality edges `r1 c1 r2 c2` meaning `grid[r1][c1] < grid[r2][c2]` (0-based indices). Empty cells are given as `0`.

## I/O protocol

- Reads `/input/<id>.in` and writes `/output/<id>.out` with the same basename.
- `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment variables override the default `/input` and `/output` directories.
- Falls back to stdin → stdout only when no `.in` file is present in the input directory.
- Input format: first line `T` (1..32); each puzzle is `N K`, then N rows of N ints, then K lines `r1 c1 r2 c2`.
- Output format: N lines of N space-separated ints per puzzle, no blank separators between puzzles.

## Algorithm

The algorithm is bitmask propagation with MRV branching:

1. Each cell holds a candidate set as an integer bitmask (bit v = value v possible), so row/column/inequality checks are single bitwise ops.
2. Fixpoint propagation: naked singles clear fixed values from row/column peers; each inequality `a < b` trims `a` to values below `max(dom[b])` and `b` to values above `min(dom[a])`; hidden singles assign values that have exactly one possible home in a row or column.
3. When propagation stalls, the search branches on the cell with the fewest remaining candidates (MRV), copying the domain list per branch; wrong branches die almost immediately under propagation, and on real puzzles propagation alone usually finishes the grid.

## Measured timings

Measured locally (Python 3.12, `timeout 10` wrapper, pure stdlib):

- Bounty 4×4 sample: rc=0, ~31 ms end-to-end wall, byte-exact vs expected output.
- Generated 8×8 puzzle with 40 blanks and horizontal inequalities: ~32 ms end-to-end wall (5 runs: 32.1–35.4 ms); ~28 ms of that is interpreter startup, so net solve time is ~1–4 ms per puzzle — comfortably under the 1 s/puzzle budget.
- stdin fallback path verified byte-identical; real QC input reproduced the expected 4-line answer in ~37 ms.

## License

MIT — see [LICENSE](LICENSE).
