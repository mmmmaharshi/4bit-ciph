"""Regenerate tests/hull_keys_k64.txt deterministically (stdlib only).

Line 1 is the classic single-key 0123456789ABCDEF (continuity with
tests/test_hull_empirical.c). Lines 2-64 come from random.Random(0x5150).

Usage: python tests/generate_hull_keys.py
Checks: reprints SHA-256 of the file so drift is visible.
"""

from __future__ import annotations

import hashlib
import random
import sys
from pathlib import Path

SEED = 0x5150
N_KEYS = 64
CLASSIC = "0123456789ABCDEF"
OUT = Path(__file__).resolve().parent / "hull_keys_k64.txt"


def main() -> int:
    rng = random.Random(SEED)
    keys = [CLASSIC]
    while len(keys) < N_KEYS:
        keys.append("%016X" % rng.getrandbits(64))
    assert len(set(keys)) == N_KEYS, "keys must be distinct"
    OUT.write_text(
        "# QUARTET hull sweep keys: line 1 = classic single-key (continuity "
        "with tests/test_hull_empirical.c);\n"
        "# lines 2-64 from Python random.Random(0x5150). Regenerate with:\n"
        "#   python tests/generate_hull_keys.py\n" + "\n".join(keys) + "\n"
    )
    print("wrote %s" % OUT)
    print("sha256 %s" % hashlib.sha256(OUT.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
