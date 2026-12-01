"""S-box table provenance: literals verified against independent sources.

Why this file exists: a 9-entry transcription typo in the Camellia table
once shipped a whole structural theory (since removed). Literals are
untrusted until something independent reproduces them:
- AES regenerates EXACTLY from its FIPS-197 definition (strongest check).
- Every analyzer table must be a permutation (dup-typo tripwire).
- Python PRESENT tables must match the C initializers in c/sbox.h
  (divergence check only: both were transcribed from Bogdanov et al.,
  so this catches drift, not common-mode typos).
- The bitsliced ANF implementation must agree with the table (independent
  representation: boolean circuit vs lookup table).
- DU pinned only where literature and repo agree (PRESENT/AES DU=4);
  other tables pin bijectivity alone, documented per table below.

Mano H. | 2026
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from cipher import INV_SBOX, SBOX, sbox_bitsliced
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
    build_ddt,
)

TABLES = [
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


def _xtime(b):
    b <<= 1
    if b & 0x100:
        b ^= 0x11B
    return b & 0xFF


def _gf_mul(a, b):
    p = 0
    while b:
        if b & 1:
            p ^= a
        a = _xtime(a)
        b >>= 1
    return p


def _gf_inv(a):
    if a == 0:
        return 0
    for b in range(1, 256):
        if _gf_mul(a, b) == 1:
            return b
    raise AssertionError("no inverse for %r" % a)


def _rotl8(v, n):
    return ((v << n) | (v >> (8 - n))) & 0xFF


def fips_aes_sbox():
    """Regenerate the AES S-box from FIPS-197 section 5.1.1 (inverse + affine)."""
    out = []
    for x in range(256):
        inv = _gf_inv(x)
        y = (
            inv
            ^ _rotl8(inv, 1)
            ^ _rotl8(inv, 2)
            ^ _rotl8(inv, 3)
            ^ _rotl8(inv, 4)
            ^ 0x63
        )
        out.append(y)
    return out


def _du(sbox):
    ddt = build_ddt(sbox)
    return max(max(row) for row in ddt[1:])


def _parse_c_init(text, name):
    m = re.search(name + r"\s*\{([^}]*)\}", text)
    assert m, name
    return [int(tok, 16) for tok in re.findall(r"0x[0-9A-Fa-f]+", m.group(1))]


def test_aes_sbox_regenerates_from_fips():
    # FIPS-197 sbox[0..3] == 63 7c 77 7b pins the affine constant endianness.
    assert fips_aes_sbox() == AES_SBOX


def test_all_analyzer_tables_are_permutations():
    # Manifest: exactly the 13 tables the general analyzer surveys.
    assert len(TABLES) == 13
    for name, sbox in TABLES:
        assert len(set(sbox)) == len(sbox), name


def test_python_c_present_tables_agree():
    # Divergence check only (shared transcription source: Bogdanov CHES 2007).
    text = (_REPO_ROOT / "c" / "sbox.h").read_text()
    assert _parse_c_init(text, "QUARTET_SBOX_INIT") == SBOX
    assert _parse_c_init(text, "QUARTET_INV_SBOX_INIT") == INV_SBOX


def test_bitsliced_matches_table():
    # Independent representation: ANF circuit vs lookup table.
    # Exhaustive over all 65536 packed states (mixed nibbles): catches
    # lane swaps or cross-wiring that uniform-nibble inputs would miss.
    for v in range(65536):
        o = sbox_bitsliced(v)
        assert [(o >> s) & 0xF for s in (0, 4, 8, 12)] == \
            [SBOX[(v >> s) & 0xF] for s in (0, 4, 8, 12)]


def test_pinned_du_present_aes():
    # Bogdanov et al. CHES 2007 (PRESENT) and FIPS-197 design criteria (AES).
    assert _du(PRESENT_SBOX) == 4
    assert _du(AES_SBOX) == 4


def main() -> int:
    test_aes_sbox_regenerates_from_fips()
    print("  [OK] AES regenerates from FIPS-197")
    test_all_analyzer_tables_are_permutations()
    print("  [OK] all 13 analyzer tables are permutations")
    test_python_c_present_tables_agree()
    print("  [OK] Python and C PRESENT tables agree")
    test_bitsliced_matches_table()
    print("  [OK] bitsliced ANF matches table")
    test_pinned_du_present_aes()
    print("  [OK] DU pinned for PRESENT and AES")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
