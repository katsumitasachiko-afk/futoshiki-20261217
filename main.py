"""Futoshiki solver: bitmask domains + constraint propagation + MRV branching.

Protocol: read /input/<id>.in, write /output/<id>.out (same basename).
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the default directories.
Falls back to stdin -> stdout only when no .in file is present.
Pure Python standard library.
"""
import os
import sys


def solve(dom, N, pairs, peers):
    """Propagate bitmask domains to a fixpoint, then branch on the MRV cell.

    Each domain is an int bitmask where bit v (1..N) means value v is still a
    candidate. Returns True with every domain reduced to a singleton on success.
    """
    size = N * N
    while True:
        changed = False
        # Naked singles: a fixed cell clears its value from row/col peers.
        for i in range(size):
            d = dom[i]
            if d and not d & (d - 1):
                for p in peers[i]:
                    od = dom[p]
                    if od & d:
                        od &= ~d
                        if not od:
                            return False
                        dom[p] = od
                        changed = True
        # Inequalities: for a < b, trim a to values below max(dom[b]) and
        # b to values above min(dom[a]).
        for a, b in pairs:
            da = dom[a]
            db = dom[b]
            na = da & ((1 << (db.bit_length() - 1)) - 2)
            if na != da:
                if not na:
                    return False
                dom[a] = na
                da = na
                changed = True
            nb = db & ~((1 << ((da & -da).bit_length())) - 1)
            if nb != db:
                if not nb:
                    return False
                dom[b] = nb
                changed = True
        # Hidden singles: a value with exactly one possible home per row/col.
        for i in range(N):
            base = i * N
            for v in range(1, N + 1):
                bit = 1 << v
                pos = -1
                for j in range(N):
                    if dom[base + j] & bit:
                        if pos >= 0:
                            pos = -2
                            break
                        pos = base + j
                if pos >= 0 and dom[pos] != bit:
                    dom[pos] = bit
                    changed = True
        for j in range(N):
            for v in range(1, N + 1):
                bit = 1 << v
                pos = -1
                for i in range(N):
                    if dom[i * N + j] & bit:
                        if pos >= 0:
                            pos = -2
                            break
                        pos = i * N + j
                if pos >= 0 and dom[pos] != bit:
                    dom[pos] = bit
                    changed = True
        if not changed:
            break
    # MRV: branch on the cell with the fewest remaining candidates.
    pc = getattr(int, 'bit_count', None) or (lambda x: bin(x).count('1'))
    best = -1
    bestn = 99
    for i in range(size):
        d = dom[i]
        if d & (d - 1):
            n = pc(d)
            if n < bestn:
                bestn = n
                best = i
                if n == 2:
                    break
    if best < 0:
        return True  # every cell fixed: solved
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        if solve(nd, N, pairs, peers):
            dom[:] = nd
            return True
    return False


def run(data):
    """Parse T puzzles from data, solve each, return the full output text."""
    toks = iter(data.split())
    out = []
    for _ in range(int(next(toks))):
        N = int(next(toks))
        K = int(next(toks))
        size = N * N
        dom = [(1 << (N + 1)) - 2] * size
        for i in range(N):
            for j in range(N):
                v = int(next(toks))
                if v:
                    dom[i * N + j] = 1 << v
        pairs = []
        for _ in range(K):
            r1 = int(next(toks))
            c1 = int(next(toks))
            r2 = int(next(toks))
            c2 = int(next(toks))
            pairs.append((r1 * N + c1, r2 * N + c2))
        peers = []
        for i in range(N):
            for j in range(N):
                ps = [i * N + c for c in range(N) if c != j]
                ps += [r * N + j for r in range(N) if r != i]
                peers.append(tuple(ps))
        solve(dom, N, pairs, peers)
        for i in range(N):
            out.append(' '.join(str(dom[i * N + j].bit_length() - 1)
                                for j in range(N)))
    return '\n'.join(out) + '\n'


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        names = []
    if names:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        for name in names:
            with open(os.path.join(in_dir, name)) as fh:
                data = fh.read()
            with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as fh:
                fh.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.read()))


if __name__ == '__main__':
    main()
