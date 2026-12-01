"""QUARTET-64 (ticket #7) — diffusion-matrix search seams.

Seams under test (public interface of python/diffusion_search.py):
  - is_invertible: catches singular candidates (would break decryption).
  - apply16: catches wrong diffusion map (what the cipher would call).
  - screen_min: catches weak candidates (low-weight differential passes
    through with too few active S-boxes).
What these miss by design: full branch-number proof needs weights <= 7
(~1e11 cases) — infeasible in stdlib Python; see module docstring.
Deterministic: fixed literals and seeds only.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from diffusion_search import (
    T7_SUPPORT,
    apply16,
    circulant16,
    invert16,
    is_invertible,
    nibble_weight16,
    random_sparse_matrix,
    screen_min,
    xor_cost,
)

IDENTITY = [1 << i for i in range(16)]


def test_identity_is_invertible():
    assert is_invertible(IDENTITY) is True


def test_duplicate_rows_are_singular():
    bad = list(IDENTITY)
    bad[1] = bad[0]
    assert is_invertible(bad) is False


def test_zero_row_is_singular():
    bad = list(IDENTITY)
    bad[5] = 0
    assert is_invertible(bad) is False


def test_apply_identity_is_passthrough():
    state = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]
    assert apply16(IDENTITY, state) == state


def test_nibble_weight_literal():
    assert nibble_weight16([0] * 16) == 0
    assert nibble_weight16([1] + [0] * 15) == 1
    assert nibble_weight16(list(range(16))) == 15


def test_xor_cost_literal():
    # Identity: no XORs. FullMix-style row weight 3 -> 2 XORs per row.
    assert xor_cost(IDENTITY) == 0
    assert xor_cost([0b0111] * 16) == 32


def test_screen_min_identity_is_two():
    # d = single nibble passes through unchanged: 1 + 1 = 2.
    assert screen_min(IDENTITY, max_in_weight=1) == 2


def test_search_is_deterministic_for_fixed_seed():
    a = random_sparse_matrix(random.Random(7), row_weight=3)
    b = random_sparse_matrix(random.Random(7), row_weight=3)
    assert a == b
    assert all(bin(r).count("1") == 3 for r in a)


def test_circulant_rows_are_rotates_with_uniform_weight():
    m = circulant16([0, 1, 3, 7])
    assert len(m) == 16
    assert all(bin(r).count("1") == 4 for r in m)
    assert m[1] == ((m[0] << 1) | (m[0] >> 15)) & 0xFFFF
    # Every column also has weight 4 (regularity -> w=1 screen is 1+4).
    for j in range(16):
        assert sum(1 for r in m if (r >> j) & 1) == 4


def test_invert16_roundtrips_through_apply():
    import random as _random

    rng = _random.Random(99)
    m = circulant16(sorted(rng.sample(range(16), 7)))
    if not is_invertible(m):
        return  # property holds vacuously for this draw; inversion below asserts
    inv = invert16(m)
    assert is_invertible(inv)
    state = list(range(16))
    assert apply16(inv, apply16(m, state)) == state


def test_ticket7_candidate_screen_min_w3_is_eight():
    # Measured candidate (seed 20261201 search).
    # screen_min == 8 attains the 1 + col-weight cap — necessary, not sufficient.
    m = circulant16(T7_SUPPORT)
    assert is_invertible(m)
    assert xor_cost(m) == 96
    assert screen_min(m, max_in_weight=2) == 8
    assert screen_min(m, max_in_weight=3) == 8


def test_search_finds_invertible_candidate_quickly():
    rng = random.Random(7)
    found = None
    for _ in range(50):
        m = random_sparse_matrix(rng, row_weight=3)
        if is_invertible(m):
            found = m
            break
    assert found is not None


def main() -> int:
    test_identity_is_invertible()
    print("  [OK] identity is invertible")
    test_duplicate_rows_are_singular()
    print("  [OK] duplicate rows are singular")
    test_zero_row_is_singular()
    print("  [OK] zero row is singular")
    test_apply_identity_is_passthrough()
    print("  [OK] apply identity is passthrough")
    test_nibble_weight_literal()
    print("  [OK] nibble weight literal")
    test_xor_cost_literal()
    print("  [OK] xor cost literal")
    test_screen_min_identity_is_two()
    print("  [OK] screen min identity is two")
    test_search_is_deterministic_for_fixed_seed()
    print("  [OK] search deterministic for fixed seed")
    test_circulant_rows_are_rotates_with_uniform_weight()
    print("  [OK] circulant rows are rotates")
    test_invert16_roundtrips_through_apply()
    print("  [OK] invert16 roundtrips")
    test_ticket7_candidate_screen_min_w3_is_eight()
    print("  [OK] candidate screen min w3 is eight")
    test_search_finds_invertible_candidate_quickly()
    print("  [OK] search finds candidate quickly")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
