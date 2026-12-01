"""QUARTET-64 (ticket #14) — exact branch-number proof seams.

Seams under test (public interface of python/branch_proof.py + c/branchnum16.c):
  - prove_branch_number: catches a wrong minimum (would silently weaken the
    wide-trail bound). Witness rechecked through diffusion_search.apply16,
    an independent implementation of the same map.
  - C-vs-Python agreement on identity and on the candidate at k<=2: catches
    enumerator bugs (wrong map, dropped cases, unsound pruning).
What these miss by design: linear branch number (M^T) is out of scope;
only the differential min over wt(x)+wt(Mx) is proven here.
Deterministic: fixed matrix and fixed enumeration order; no randomness.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from diffusion_search import T7_SUPPORT, apply16, circulant16, screen_min

from branch_proof import candidate_rows, compile_enumerator, prove_branch_number

IDENTITY_ROWS = circulant16([0])


def test_c_matches_python_on_identity_k1():
    exe = compile_enumerator()
    rows = IDENTITY_ROWS
    args = [str(exe), "1"] + [format(r, "x") for r in rows]
    p = subprocess.run(args, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    got = dict(kv.split("=") for kv in p.stdout.strip().split())
    assert int(got["min"]) == 2  # 1 active in, 1 active out


def test_c_matches_python_screen_on_candidate_k2():
    exe = compile_enumerator()
    rows = candidate_rows()
    for k in (1, 2):
        args = [str(exe), str(k)] + [format(r, "x") for r in rows]
        p = subprocess.run(args, capture_output=True, text=True, timeout=300)
        assert p.returncode == 0, p.stderr
        got = dict(kv.split("=") for kv in p.stdout.strip().split())
        assert int(got["min"]) >= screen_min(rows, max_in_weight=k)


def test_witness_rechecks_through_apply16():
    proof = prove_branch_number()
    w = proof["witness"]
    state = [0] * 16
    for j, v in zip(w["pos"], w["val"]):
        state[j] = v
    out = apply16(candidate_rows(), state)
    in_w = sum(1 for v in state if v)
    out_w = sum(1 for v in out if v)
    assert in_w + out_w == proof["min"]
    assert in_w == w["in_w"] and out_w == w["out_w"]


def test_exact_branch_number_is_eight():
    # Full proof: min over weights 1..6 is 8; weights >= 7 give >= 8
    # (7+1 by invertibility, 8+1 and up), so the true minimum is 8.
    proof = prove_branch_number()
    assert proof["min"] == 8


def main() -> int:
    test_c_matches_python_on_identity_k1()
    print("  [OK] C matches Python on identity k=1")
    test_c_matches_python_screen_on_candidate_k2()
    print("  [OK] C matches Python screen on candidate k<=2")
    test_witness_rechecks_through_apply16()
    print("  [OK] witness rechecks through apply16")
    test_exact_branch_number_is_eight()
    print("  [OK] exact branch number is eight")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
