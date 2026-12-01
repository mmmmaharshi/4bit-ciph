"""QUARTET - hull scope blocking test (average-case only).

The spectral formula 2^{-n/2} (2^-8 for n=16) is an average-case quantity:
it sums over all input differences dx. It is NOT a worst-case bound that
holds for each fixed non-zero input difference.

Blocking witness (R=1, exact, no sampling): input a=0x0001 with S-box
DDT[1][9]=4 gives full-block DP = 4/16 = 2^-2 = 0.25, which exceeds 2^-8
(0.0039) by 64x. Any worst-case restatement of the formula is refuted by
this witness. See formal/hull_bound_proof.md (Scope note).

Mano H. | 2026
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from cipher import SBOX, _unpack
from hull_bound import (
    build_ddt,
    compute_sbox_fourier_coefficients,
    theoretical_hull_bound_formula,
    verify_fourier_vanishing,
)
from hull_bound_general import CAMELLIA_S1


def _r1_max_dp(ddt: list[list[int]], a: int) -> float:
    """Exact R=1 hull DP for fixed input a via per-nibble DDT product.

    S-box layer acts per nibble, FullMix is a bijection, so the best output
    picks each nibble's best DDT entry independently.
    """
    p = 1.0
    for nib in _unpack(a):
        best = max(ddt[nib][dy] for dy in range(16)) / 16.0
        p *= best
    return p


def test_fourier_premise_holds() -> None:
    """Average-case premise is true: 15 Fourier zeros, hat(0)=1."""
    ddt = build_ddt()
    coeffs = compute_sbox_fourier_coefficients(ddt)
    assert abs(coeffs[0] - 1.0) < 1e-10
    assert verify_fourier_vanishing(coeffs)


def test_r1_blocking_witness_is_2_neg2() -> None:
    """R=1 witness a=0x0001 reaches DP 2^-2 (literal 0.25)."""
    ddt = build_ddt()
    assert ddt[1][9] == 4  # worked example: PRESENT DDT row 1, col 9
    assert _r1_max_dp(ddt, 0x0001) == 0.25


def test_worst_case_scope_blocked() -> None:
    """Worst-case reading of the formula is refuted by the R=1 witness."""
    ddt = build_ddt()
    worst_formula = theoretical_hull_bound_formula(16)  # 2^-8
    assert worst_formula == 2.0**-8
    r1_max = max(_r1_max_dp(ddt, a) for a in range(1, 1 << 16))
    assert r1_max == 0.25
    assert r1_max > worst_formula  # 64x violation blocks worst-case scope


def test_ddt_column_sums_are_16() -> None:
    """Bijectivity triviality guard: every DDT column sums to 16."""
    ddt = build_ddt()
    for dy in range(16):
        assert sum(ddt[dx][dy] for dx in range(16)) == 16


def test_camellia_s1_permutation_guard() -> None:
    """Camellia-s1 table guard: 256/256 unique, RFC 3713 spot-check."""
    assert len(set(CAMELLIA_S1)) == 256
    assert CAMELLIA_S1[0x3D] == 86


def test_full_space_weight_table() -> None:
    """All 65535 non-zero inputs classified; per-weight maxima exact."""
    ddt = build_ddt()
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    maxima = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}
    for a in range(1, 1 << 16):
        w = sum(1 for nib in _unpack(a) if nib != 0)
        counts[w] += 1
        p = _r1_max_dp(ddt, a)
        if p > maxima[w]:
            maxima[w] = p
    assert counts == {1: 60, 2: 1350, 3: 13500, 4: 50625}
    assert sum(counts.values()) == 65535
    assert maxima[1] == 0.25  # (4/16)^1
    assert math.isclose(maxima[2], (4 / 16) ** 2)
    assert math.isclose(maxima[3], (4 / 16) ** 3)
    assert math.isclose(maxima[4], (4 / 16) ** 4)


def main() -> int:
    test_fourier_premise_holds()
    print("  [OK] Fourier premise holds")
    test_r1_blocking_witness_is_2_neg2()
    print("  [OK] R=1 witness DP is 2^-2")
    test_worst_case_scope_blocked()
    print("  [OK] worst-case scope blocked")
    test_ddt_column_sums_are_16()
    print("  [OK] DDT column sums are 16")
    test_camellia_s1_permutation_guard()
    print("  [OK] Camellia-s1 permutation guard")
    test_full_space_weight_table()
    print("  [OK] full-space weight table")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
