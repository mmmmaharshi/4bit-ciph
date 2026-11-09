"""QUARTET — related-key complementation regression test.

Guards the corrected complementation theorem (commit ee7622c): under the
FKDM model there is NO practical complementation threat, i.e. for generic
keys the round-key delta between K and ~K is NOT uniformly 0xF, so the
block-level identity E_{~K}(~P) == ~E_K(P) does NOT hold in general.

Fails if the key schedule changes in a way that makes complementation
hold for ordinary keys.
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from cipher import _expand_key, quartet_encrypt  # noqa: E402


def _has_uniform_complement_delta(key: int, rounds: int = 16) -> bool:
    """Check whether all round-key deltas between K and ~K equal 0xF."""
    kc = key ^ 0xFFFFFFFFFFFFFFFF
    ek = _expand_key(key, rounds)
    ek_c = _expand_key(kc, rounds)
    return all((a ^ b) == 0xF for a, b in zip(ek, ek_c))


def test_no_generic_complementation() -> None:
    """No sampled generic key exhibits uniform complementation."""
    random.seed(0xC0FFEE)
    uniform = sum(
        _has_uniform_complement_delta(random.getrandbits(64))
        for _ in range(64)
    )
    assert uniform == 0, (
        f"{uniform}/64 sampled keys complement uniformly: "
        "key schedule changed, complementation threat may be real"
    )


def test_complementation_fails_block_level() -> None:
    """Block-level complementation does not hold for a generic key."""
    key = random.Random(0xB10C).getrandbits(64)
    assert not _has_uniform_complement_delta(key)
    kc = key ^ 0xFFFFFFFFFFFFFFFF
    for pt in (0x0000, 0x1234, 0xFFFF):
        assert quartet_encrypt((~pt) & 0xFFFF, kc) != \
            (~quartet_encrypt(pt, key)) & 0xFFFF, \
            "complementation holds for a generic key"


def main() -> int:
    test_no_generic_complementation()
    print("  [OK] no uniform complementation in 64 sampled keys")
    test_complementation_fails_block_level()
    print("  [OK] block-level complementation fails for generic key")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
