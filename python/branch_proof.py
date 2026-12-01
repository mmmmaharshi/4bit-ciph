"""QUARTET-64 (ticket #14) — exact branch-number proof driver.

Distinct concept diffusion_search.py lacks: proving (not screening) the
minimum of wt(x) + wt(Mx). This module owns only the harness: it imports
the candidate matrix from diffusion_search (single source of truth),
compiles c/branchnum16.c (self-contained, matrix via argv), runs weight
classes 1..6, and rechecks the witness through apply16.

Completeness argument: weights >= 7 need no enumeration — wt(x) = 7 gives
>= 7 + 1 (Mx != 0 by invertibility) and wt(x) >= 8 gives >= 8 + 1.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "python"))

from diffusion_search import (  # noqa: E402
    T7_SUPPORT,
    apply16,
    circulant16,
    is_invertible,
    nibble_weight16,
)

C_FILE = _REPO_ROOT / "c" / "branchnum16.c"
EXE = _REPO_ROOT / "branchnum16.exe"


def candidate_rows() -> list[int]:
    """T7 candidate matrix; support literal lives in diffusion_search."""
    return circulant16(T7_SUPPORT)


def compile_enumerator() -> Path:
    """Build branchnum16.exe from c/branchnum16.c (same gcc pattern as cross_check)."""
    if EXE.exists():
        EXE.unlink()
    result = subprocess.run(
        ["gcc", "-O2", "-std=c11", "-o", str(EXE), str(C_FILE)],
        capture_output=True,
        text=True,
        cwd=str(_REPO_ROOT),
    )
    if result.returncode != 0:
        raise RuntimeError(f"gcc error: {result.stderr}")
    return EXE


def run_class(exe: Path, rows: list[int], k: int, timeout: int = 3600) -> dict:
    """Run one weight class; return parsed result (min, witness, evals, ms)."""
    args = [str(exe), str(k)] + [format(r, "x") for r in rows]
    t0 = time.perf_counter()
    p = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    wall_ms = (time.perf_counter() - t0) * 1000
    if p.returncode != 0:
        raise RuntimeError(f"k={k} failed: {p.stderr.strip()}")
    got = dict(kv.split("=") for kv in p.stdout.strip().split())
    return {
        "k": k,
        "min": int(got["min"]),
        "minout": int(got["minout"]),
        "pos": [int(v) for v in got["pos"].split(",")],
        "val": [int(v, 16) for v in got["val"].split(",")],
        "evals": int(got["evals"]),
        "ms": int(got["ms"]),
        "wall_ms": wall_ms,
    }


def prove_branch_number() -> dict:
    """Exact min of wt(x)+wt(Mx) over weights 1..6 (weights >= 7 give >= 8)."""
    rows = candidate_rows()
    if not is_invertible(rows):
        raise ValueError("candidate matrix is singular")
    exe = compile_enumerator()
    per_k = [run_class(exe, rows, k) for k in (1, 2, 3, 4, 5, 6)]
    best = min(per_k, key=lambda r: r["min"])
    # Witness recheck through the independent Python map.
    state = [0] * 16
    for j, v in zip(best["pos"], best["val"]):
        state[j] = v
    out = apply16(rows, state)
    in_w = nibble_weight16(state)
    out_w = nibble_weight16(out)
    if in_w + out_w != best["min"]:
        raise RuntimeError("witness does not attain claimed minimum")
    return {
        "min": best["min"],
        "per_k": [(r["k"], r["min"], r["evals"], r["ms"]) for r in per_k],
        "total_ms": sum(r["ms"] for r in per_k),
        "witness": {
            "pos": best["pos"],
            "val": best["val"],
            "in_w": in_w,
            "out_w": out_w,
        },
    }


def main() -> int:
    proof = prove_branch_number()
    for k, m, evals, ms in proof["per_k"]:
        print(f"  k={k} min={m} evals={evals} c_ms={ms}")
    w = proof["witness"]
    print(
        f"min={proof['min']} witness pos={w['pos']} val={w['val']} "
        f"in_w={w['in_w']} out_w={w['out_w']} total_c_ms={proof['total_ms']}"
    )
    if proof["min"] == 8:
        print("PASS: exact branch number is 8 (weights >= 7 give >= 8)")
        return 0
    print(f"RESULT: true minimum is {proof['min']} (< 8 needs a new search)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
