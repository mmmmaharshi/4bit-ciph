"""Mutation harness: corruptions must trip exactly the right checker.

Why this file exists: the repo requires every test to fail for a distinct,
real reason if the code is wrong, but nothing enforces it. Each test below
pins both directions on a fixed in-memory corruption (deterministic, no
file edits, stdlib only): the checker stays silent on the clean input
(no false positive) and fires on the mutated one (detection). A test
that passes on both is vacuous and fails here by construction.

Mano H. | 2026
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

import cryptanalysis as CA
from cipher import SBOX
from hull_bound_general import (
    AES_SBOX,
    PRESENT_SBOX,
    analyze_sbox,
    check_fourier_vanishing,
)


def test_dup_entry_breaks_vanishing():
    # Clean premise holds (checked where? tests/test_hull_bound.py); mutated must not.
    assert check_fourier_vanishing(PRESENT_SBOX)["applies"] is True
    mutated = list(PRESENT_SBOX)
    mutated[1] = mutated[0]
    assert check_fourier_vanishing(mutated)["applies"] is False


def test_dup_entry_breaks_aes_bound():
    # 8-bit DDT path: a dup entry must void the bound (bound -> None).
    assert analyze_sbox(AES_SBOX, "AES")["applies"] is True
    mutated = list(AES_SBOX)
    mutated[5] = mutated[4]
    result = analyze_sbox(mutated, "AES-mut")
    assert result["applies"] is False
    assert result["bound"] is None


def test_fixed_point_swap_is_noticed():
    # Swap positions 0 and 5 (SBOX[5] == 0): creates exactly one fixed
    # point at 0 while preserving bijectivity, isolating this failure
    # reason from the permutation tripwire above. Only SBOX is patched:
    # the asserts below never read INV_SBOX.
    assert CA.analyze_sbox()["fixed_points"] == []
    mutated = list(SBOX)
    mutated[0], mutated[5] = mutated[5], mutated[0]
    old = CA.SBOX
    CA.SBOX = mutated
    try:
        result = CA.analyze_sbox()
    finally:
        CA.SBOX = old
    assert result["fixed_points"] == [0]
    assert result["bijective"] is True


def test_fullmix_bitflip_is_noticed():
    # Single-bit fault: flip output-nibble-0 LSB for every input. The map
    # stays bijective (xor-with-1 is a permutation), so only the branch
    # checker can catch it: 4 -> 3, measured, all four nibble positions.
    clean = CA.analyze_linear_layer()
    assert clean["branch"] == 4 and clean["bijective"] is True
    original = CA.linear_layer

    def faulty(state, _orig=original):
        out = _orig(state)[:]
        out[0] ^= 1
        return out

    CA.linear_layer = faulty
    try:
        result = CA.analyze_linear_layer()
    finally:
        CA.linear_layer = original
    assert result["branch"] == 3
    assert result["bijective"] is True


def main() -> int:
    test_dup_entry_breaks_vanishing()
    print("  [OK] dup entry breaks vanishing")
    test_dup_entry_breaks_aes_bound()
    print("  [OK] dup entry breaks AES bound")
    test_fixed_point_swap_is_noticed()
    print("  [OK] fixed-point swap is noticed")
    test_fullmix_bitflip_is_noticed()
    print("  [OK] FullMix bit-flip is noticed")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
