"""QUARTET-64 (ticket #7) — heuristic diffusion-matrix search.

Distinct concept the repo lacks: no generator, invertibility test, or
branch search exists (all matrices are hard-coded literals). This module
owns candidate generation plus bounded screening for 16-nibble BINARY
diffusion matrices (XOR-only, AVR-cheap, same style as FullMix).

Scope choice: binary 16-wide target B ~= 8. The 2x8 GF(2^4) MDS shape
(B = 9) is deferred: it needs nibble-multiplier logic plus AVR costing
and no such code exists in the tree.

Honest limit: screen_min over input weights <= 3 is a NECESSARY filter,
not a proof. Full B = 8 proof must rule out weights <= 6 (~1e11 cases);
that needs C/MITM or proof structure, not stdlib Python. Runtimes below
are measured, not estimated.
"""

from __future__ import annotations

import itertools
import random
import time

N = 16  # nibbles in a 64-bit state

# T7 candidate: weight-7 circulant first-row support (seed 20261201 search).
# Single source of truth for the support literal (tests/wrappers import this).
T7_SUPPORT = [1, 2, 4, 9, 10, 13, 14]


def random_sparse_matrix(
    rng: random.Random, n: int = N, row_weight: int = 3
) -> list[int]:
    """n row-masks of exactly row_weight bits (each output nibble XORs that many inputs)."""
    rows = []
    for _ in range(n):
        cols = rng.sample(range(n), row_weight)
        mask = 0
        for c in cols:
            mask |= 1 << c
        rows.append(mask)
    return rows


def circulant16(support: list[int]) -> list[int]:
    """16x16 circulant: row i is the first row rotated left by i.

    Regular by construction (row weight == column weight == len(support)),
    so the weight-1 branch bound 1 + min-col-weight is fixed at best.
    Circulants are also AVR-cheap (rotated indexing, no stored table)."""
    base = 0
    for c in support:
        base |= 1 << c
    rows = []
    for i in range(16):
        rows.append(((base << i) | (base >> (16 - i))) & 0xFFFF if i else base)
    return rows


def is_invertible(rows: list[int]) -> bool:
    """GF(2) rank check by elimination on row-masks (microseconds at n=16)."""
    n = len(rows)
    a = list(rows)
    rank = 0
    for col in range(n):
        piv = -1
        for r in range(rank, n):
            if (a[r] >> col) & 1:
                piv = r
                break
        if piv < 0:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        for r in range(n):
            if r != rank and ((a[r] >> col) & 1):
                a[r] ^= a[rank]
        rank += 1
    return rank == n


def invert16(rows: list[int]) -> list[int]:
    """Explicit GF(2) inverse as row-masks (AssertionError if singular)."""
    n = len(rows)
    a = list(rows)
    inv = [1 << i for i in range(n)]
    for col in range(n):
        piv = -1
        for r in range(col, n):
            if (a[r] >> col) & 1:
                piv = r
                break
        assert piv >= 0, "singular matrix has no inverse"
        a[col], a[piv] = a[piv], a[col]
        inv[col], inv[piv] = inv[piv], inv[col]
        for r in range(n):
            if r != col and ((a[r] >> col) & 1):
                a[r] ^= a[col]
                inv[r] ^= inv[col]
    return inv


def _col_lists(rows: list[int]) -> list[list[int]]:
    n = len(rows)
    cols: list[list[int]] = [[] for _ in range(n)]
    for i, mask in enumerate(rows):
        for j in range(n):
            if (mask >> j) & 1:
                cols[j].append(i)
    return cols


def apply16(rows: list[int], state: list[int]) -> list[int]:
    """y[i] = XOR of state[j] over set bits of rows[i] (nibble-wise GF(2) map)."""
    n = len(rows)
    cols = _col_lists(rows)
    out = [0] * n
    for j, v in enumerate(state):
        if v:
            for i in cols[j]:
                out[i] ^= v
    return out


def nibble_weight16(state: list[int]) -> int:
    """Number of non-zero nibbles (= active S-boxes)."""
    return sum(1 for v in state if v != 0)


def screen_min(rows: list[int], max_in_weight: int = 3, abort_below: int = 0) -> int:
    """Partial minimum of w(d) + w(M*d) over 0 < w(d) <= max_in_weight.

    w=1: 240, w=2: 27k, w=3: ~1.9M evals. abort_below returns early once
    the minimum drops below it (candidate already rejected).
    """
    n = len(rows)
    cols = _col_lists(rows)
    out = [0] * n
    best = 2 * n + 1

    def eval_active(active: list[tuple[int, int]]) -> int:
        for k in range(n):
            out[k] = 0
        for j, v in active:
            for i in cols[j]:
                out[i] ^= v
        return len(active) + sum(1 for k in range(n) if out[k])

    for j in range(n):
        for v in range(1, 16):
            b = eval_active([(j, v)])
            if b < best:
                best = b
                if best < abort_below:
                    return best
    if max_in_weight >= 2:
        for j1, j2 in itertools.combinations(range(n), 2):
            for v1 in range(1, 16):
                for v2 in range(1, 16):
                    b = eval_active([(j1, v1), (j2, v2)])
                    if b < best:
                        best = b
                        if best < abort_below:
                            return best
    if max_in_weight >= 3:
        for j1, j2, j3 in itertools.combinations(range(n), 3):
            for v1 in range(1, 16):
                for v2 in range(1, 16):
                    for v3 in range(1, 16):
                        b = eval_active([(j1, v1), (j2, v2), (j3, v3)])
                        if b < best:
                            best = b
                            if best < abort_below:
                                return best
    return best


def xor_cost(rows: list[int]) -> int:
    """Two-input XOR count ~= sum(row_weight - 1) (AVR cost proxy)."""
    return sum(bin(r).count("1") - 1 for r in rows)


def _sample_min(
    rows: list[int], rng: random.Random, in_weight: int, trials: int
) -> int:
    n = len(rows)
    best = 2 * n + 1
    for _ in range(trials):
        active = [(j, rng.randint(1, 15)) for j in rng.sample(range(n), in_weight)]
        state = [0] * n
        for j, v in active:
            state[j] = v
        b = in_weight + nibble_weight16(apply16(rows, state))
        if b < best:
            best = b
    return best


def main() -> None:
    t0 = time.perf_counter()
    rng = random.Random(20261201)
    tried = inv = w2pass = 0
    winner = None
    # Circulant first-rows of weight 7 (C(16,7) = 11440; B <= 1 + 7 = 8).
    # Stage 1: invertible + w<=2 screen >= 7 (~0.06 s each, aborts early).
    # Stage 2: full w<=3 screen (~4.5 s) on survivors only.
    for _ in range(600):
        tried += 1
        support = sorted(rng.sample(range(16), 7))
        m = circulant16(support)
        if not is_invertible(m):
            continue
        inv += 1
        if screen_min(m, max_in_weight=2, abort_below=7) < 7:
            continue
        w2pass += 1
        s3 = screen_min(m, max_in_weight=3)
        if winner is None or s3 > winner[1]:
            winner = (m, s3, support)
            if s3 >= 8:
                break
    t1 = time.perf_counter()
    if winner is None:
        print(
            f"no survivor: tried={tried} invertible={inv} w2pass={w2pass}"
            f" stage1_s={t1 - t0:.1f}"
        )
        return
    m, s3, support = winner
    samp = {w: _sample_min(m, rng, w, 20000) for w in (4, 5, 6)}
    t2 = time.perf_counter()
    print(f"tried={tried} invertible={inv} w2pass={w2pass}")
    print(f"stage1_s={t1 - t0:.1f} stage2_plus_sample_s={t2 - t1:.1f}")
    print(f"support={support}")
    print(f"rows={[hex(r) for r in m]}")
    print(f"xor_cost={xor_cost(m)} screen_min_w3={s3} sample_min_w456={samp}")


if __name__ == "__main__":
    main()
