"""
Tests for the general spectral hull bound checker.

Tests that the Fourier vanishing property holds for multiple S-boxes
from the literature.

Mano H. | 2026
"""
import math
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from hull_bound_general import (
    AES_SBOX,
    CAMELLIA_S1,
    GIFT_SBOX,
    HIGHT_SBOX,
    LBLOCK_S0,
    LED_SBOX,
    PICCOLO_SBOX,
    PRESENT_SBOX,
    PRINCE_SBOX,
    RECTANGLE_SBOX,
    SERPENT_S0,
    SKINNY_SBOX,
    TWINE_SBOX,
    analyze_sbox,
    build_ddt,
    check_fourier_vanishing,
    compute_fourier_coefficients,
)


def test_ddt_properties():
    """Test DDT construction for various S-boxes."""
    for name, sbox in [("PRESENT", PRESENT_SBOX), ("GIFT", GIFT_SBOX), ("AES", AES_SBOX)]:
        n = len(sbox)
        ddt = build_ddt(sbox)

        # DDT dimensions
        assert len(ddt) == n, f"{name}: DDT should have {n} rows"
        assert all(len(row) == n for row in ddt), f"{name}: DDT should have {n} columns"

        # Row sums should equal n
        for dx in range(n):
            assert sum(ddt[dx]) == n, f"{name}: Row {dx} should sum to {n}"

        # DDT[0][0] = n (identity)
        assert ddt[0][0] == n, f"{name}: DDT[0][0] should be {n}"

        # DDT[0][dy] = 0 for dy != 0
        for dy in range(1, n):
            assert ddt[0][dy] == 0, f"{name}: DDT[0][{dy}] should be 0"


def test_fourier_vanishing_present():
    """Test Fourier vanishing for PRESENT S-box."""
    result = check_fourier_vanishing(PRESENT_SBOX)

    assert result['applies'], "PRESENT S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_gift():
    """Test Fourier vanishing for GIFT-64 S-box."""
    result = check_fourier_vanishing(GIFT_SBOX)

    assert result['applies'], "GIFT S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_prince():
    """Test Fourier vanishing for PRINCE S-box."""
    result = check_fourier_vanishing(PRINCE_SBOX)

    assert result['applies'], "PRINCE S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_piccolo():
    """Test Fourier vanishing for Piccolo S-box."""
    result = check_fourier_vanishing(PICCOLO_SBOX)

    assert result['applies'], "Piccolo S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_twine():
    """Test Fourier vanishing for TWINE S-box."""
    result = check_fourier_vanishing(TWINE_SBOX)

    assert result['applies'], "TWINE S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_aes():
    """Test Fourier vanishing for AES S-box."""
    result = check_fourier_vanishing(AES_SBOX)

    assert result['applies'], "AES S-box should have vanishing Fourier coefficients"
    assert abs(result['normalization'] - 1.0) < 1e-10, "Normalization should be 1"
    assert result['max_nontrivial'] < 1e-10, "Max non-trivial coefficient should be 0"


def test_fourier_vanishing_led():
    """Test Fourier vanishing for LED S-box."""
    result = check_fourier_vanishing(LED_SBOX)
    assert result['applies'], "LED S-box should have vanishing Fourier coefficients"


def test_fourier_vanishing_skinny():
    """Test Fourier vanishing for SKINNY-64 S-box."""
    result = check_fourier_vanishing(SKINNY_SBOX)
    assert result['applies'], "SKINNY S-box should have vanishing Fourier coefficients"


def test_fourier_vanishing_rectangle():
    """Test Fourier vanishing for Rectangle S-box."""
    result = check_fourier_vanishing(RECTANGLE_SBOX)
    assert result['applies'], "Rectangle S-box should have vanishing Fourier coefficients"


def test_fourier_vanishing_lblock():
    """Test Fourier vanishing for LBlock-S0 S-box."""
    result = check_fourier_vanishing(LBLOCK_S0)
    assert result['applies'], "LBlock S-box should have vanishing Fourier coefficients"


def test_fourier_vanishing_serpent():
    """Test Fourier vanishing for Serpent-S0 S-box."""
    result = check_fourier_vanishing(SERPENT_S0)
    assert result['applies'], "Serpent S-box should have vanishing Fourier coefficients"


def test_fourier_vanishing_hight():
    """Test Fourier vanishing for HIGHT S-box."""
    result = check_fourier_vanishing(HIGHT_SBOX)
    assert result['applies'], "HIGHT S-box should have vanishing Fourier coefficients"


def test_camellia_satisfies_vanishing():
    """Test that Camellia-s1 (RFC 3713 SBOX1) has Fourier vanishing.

    Regression guard for the corrected 256-entry permutation table:
    an earlier revision carried 9 duplicated entries (247/256 unique),
    which broke vanishing. SBOX1[0x3d] == 86 per the RFC 3713 example.
    """
    assert len(set(CAMELLIA_S1)) == 256, "Camellia-s1 must be a permutation"
    assert CAMELLIA_S1[0x3D] == 86, "RFC 3713 example: SBOX1[0x3d] == 86"
    result = check_fourier_vanishing(CAMELLIA_S1)
    assert result["applies"], "Camellia-s1 should have vanishing Fourier coefficients"
    assert result["max_nontrivial"] < 1e-10, "Camellia coefficients should vanish"


def test_all_sboxes_applicable():
    """Test that the covered S-box set is exactly the 13 vanishing ones."""
    sboxes = [
        ("PRESENT", PRESENT_SBOX),
        ("GIFT-64", GIFT_SBOX),
        ("PRINCE", PRINCE_SBOX),
        ("Piccolo", PICCOLO_SBOX),
        ("TWINE", TWINE_SBOX),
        ("LED", LED_SBOX),
        ("SKINNY-64", SKINNY_SBOX),
        ("Rectangle", RECTANGLE_SBOX),
        ("LBlock-S0", LBLOCK_S0),
        ("Serpent-S0", SERPENT_S0),
        ("HIGHT", HIGHT_SBOX),
        ("AES", AES_SBOX),
        ("Camellia-s1", CAMELLIA_S1),
    ]

    applicable = [name for name, sbox in sboxes
                  if check_fourier_vanishing(sbox)['applies']]
    assert len(applicable) == len(sboxes), \
        f"Coverage set changed: {len(applicable)}/{len(sboxes)} apply: {applicable}"


def test_hull_bound_values():
    """Test that hull bound values are correct."""
    # For 4-bit S-boxes: bound = 2^{-4/2} = 2^{-2} per S-box layer
    for name, sbox in [("PRESENT", PRESENT_SBOX), ("GIFT", GIFT_SBOX)]:
        result = analyze_sbox(sbox, name)
        assert result['applies'], f"{name}: Fourier vanishing premise failed"
        assert result['bound'] == 2.0 ** -8, f"{name}: Hull bound should be 2^-8"
        assert result['log2_bound'] == -8.0, f"{name}: log2 bound should be -8.0"

    # AES S-box has 256 entries: bound = 2^{-256/2} = 2^{-128}
    result = analyze_sbox(AES_SBOX, "AES")
    assert result['applies'], "AES: Fourier vanishing premise failed"
    assert result['bound'] == 2.0 ** -128, "AES: Hull bound should be 2^-128"
    assert result['log2_bound'] == -128.0, "AES: log2 bound should be -128.0"


def test_fourier_coefficients_structure():
    """Test the structure of Fourier coefficients."""
    for sbox in [PRESENT_SBOX, GIFT_SBOX]:
        coeffs = compute_fourier_coefficients(sbox)
        n = len(sbox)

        # Should have n coefficients
        assert len(coeffs) == n

        # chi=0 should give 1
        assert abs(coeffs[0] - 1.0) < 1e-10

        # All other coefficients should be 0
        for chi in range(1, n):
            assert abs(coeffs[chi]) < 1e-10, f"chi={chi}: coefficient should be 0"


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
