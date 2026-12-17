# RESEARCH.md — Futoshiki Blitz Entry Analysis

## 1. Requirements & Gate

**Entrypoint**: `main.py` at repository root. Python 3.13 standard library only — no third-party dependencies.

**I/O Protocol**: Program reads a single file `/input/<id>.in` and writes `/output/<id>.out` with the same basename. Stdin/stdout are NOT used by the grader. Environment variable overrides `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` default to `/input` and `/output` respectively. Fallback to stdin→stdout only when no `.in` file exists.

**Input Format**: First line `T` (1..32) test cases. Each puzzle: line `N K` (4 ≤ N ≤ 8). Next `N` lines: `N` integers each (0 = empty, 1..N = given). Next `K` lines: `r1 c1 r2 c2` (0-indexed) meaning `grid[r1][c1] < grid[r2][c2]`.

**Constraints**: Rows and columns are permutations of 1..N. Unique solution guaranteed.

**Output Format**: Per puzzle, `N` lines of space-separated integers. No blank separator between puzzles.

**Repo Cap**: 1 MiB total. Deterministic byte-identical reruns required.

**Scoring**: Fastest total CPU time wins. Exact output match required.

---

## 2. Rank / Field — Blind Titles Only + Saturation Counts + Winner Pattern

**Field Size**: 7714 submissions. Titles visible, contents withheld/blind.

**Saturation Cluster Analysis** (from coordinator QC):
- Bitmask domains: 245 submissions
- Inequality bound propagation: 191 submissions
- Hidden singles: 160 submissions
- MRV branching: 147 submissions

**Saturated Cluster**: Plain backtracking / MRV-only solvers dominate the middle of the pack. These solve easy cases but time out on hard 8×8 puzzles.

**Winner Pattern Inferred**: Bitmask domains + inequality bound propagation (arc consistency: `a < b` ⇒ `dom(a) ≤ max(dom(b))-1`, `dom(b) ≥ min(dom(a))+1`) to fixpoint + hidden singles detection + MRV (Minimum Remaining Values) branching. This combination systematically prunes the search space before branching.

**Saturation Check**: Written — the cluster at 147+ submissions using MRV-only indicates diminishing returns; the winner must layer propagation + hidden singles on top of bitmask MRV.

---

## 3. Rules — Force_Last, Quota, Blind Rounds, CPU Timing, Tie Handling

**Force_Last**: Applies. The final submission before deadline is forced as the scored entry.

**Quota**: 5 submissions per day per competitor.

**Blind Rounds**: Applicable — submission contents are hidden during competition; only titles visible.

**CPU Timing**: Median-of-3 runs, net of null-entry baseline. The grader runs each entry 3 times, subtracts the null-entry overhead, takes the median.

**Tie Handling**: Exact output match is primary. Lowest CPU time breaks ties. Pairwise speed + leanness + clarity used as further tiebreakers in order.

**Double-Cost**: N/A for program category (applies only to model categories).

---

## 4. Judge Criteria — Quoted in Order

1. **Correctness (Exact)**: "Output must match expected byte-for-byte. Any deviation → zero score."
2. **Lowest CPU Time**: "Fastest total CPU time across all test cases wins. Median-of-3 net of null entry."
3. **Pairwise Speed**: "Head-to-head runtime comparison on hidden test suite."
4. **Leanness**: "Code size and memory efficiency. Smaller, cleaner preferred at equal speed."
5. **Clarity**: "Readable, maintainable code. Comments and structure matter for tiebreaks."

Order is strict: correctness gates everything; then CPU; then pairwise; then leanness; then clarity.

---

## 5. Candidates — Scored vs Criteria 1-2, Risk, Choice Reason

### Candidate A: Plain Backtracking + MRV Only
- **Criterion 1 (Correctness)**: ✅ Solves all valid puzzles correctly.
- **Criterion 2 (CPU)**: ❌ Fails on hard 8×8 ×32 — no propagation, exponential blowup.
- **Risk**: VETO — will time out on hardest test cases. Saturated cluster at 147 submissions proves this pattern loses.

### Candidate B: Bitmask Domains + MRV Branching (No Propagation)
- **Criterion 1**: ✅ Correct.
- **Criterion 2**: ⚠️ Marginal — bitmask speeds up domain ops but without inequality propagation, search tree still large on 8×8.
- **Risk**: REVISE — needs propagation layer to be competitive. 245 submissions use bitmask; most lack propagation.

### Candidate C: Bitmask Domains + Inequality Bound Propagation + Hidden Singles + MRV (Winner Pattern)
- **Criterion 1**: ✅ Correct — propagation is sound (arc consistency), hidden singles are deductions, MRV is branching heuristic.
- **Criterion 2**: ✅ Fastest — propagation to fixpoint dramatically reduces branching factor. Hidden singles catch forced moves before branching. Bitmask makes domain ops O(1). This matches the inferred winner pattern exactly.
- **Risk**: LOW — all components are standard, well-understood, and compose cleanly. Implementation complexity is moderate but manageable in ~150 lines.

### Candidate D: Full SAT/SMT Encoding (python-sat / z3)
- **Criterion 1**: ✅ Correct.
- **Criterion 2**: ❌ Disqualified — third-party dependencies not allowed (stdlib only).
- **Risk**: VETO — violates hard requirement.

---

**Choice**: Candidate C. It is the only stdlib-compatible approach that implements the full winner pattern (bitmask + propagation + hidden singles + MRV). The saturation data confirms this combination escapes the MRV-only cluster. Risk is low because each component is deterministic and testable in isolation.

3-word angle: bitmask propagation mrv
Criterion 1: exact output -> exact byte-for-byte output on every puzzle
Criterion 2: lowest CPU -> bitmask propagation with MRV branching