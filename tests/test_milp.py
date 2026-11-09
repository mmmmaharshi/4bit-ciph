"""QUARTET — MILP-lite optimal diff trail (stdlib, exhaustive)."""
from __future__ import annotations
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from cipher import SBOX, linear_layer, _pack, _unpack

def _sbox_du() -> int:
    """Max DDT entry over non-zero input differences, from the cipher S-box."""
    best = 0
    for dx in range(1, 16):
        counts = [0] * 16
        for x in range(16):
            counts[SBOX[x] ^ SBOX[x ^ dx]] += 1
        best = max(best, max(counts))
    return best

def best_diff_trail(rounds: int) -> float:
    cur = {d: 0.0 for d in range(1, 65536)}
    best = 0.0
    du = _sbox_du()
    for _ in range(rounds):
        nxt: dict[int,float] = {}
        for d, lp in cur.items():
            nibs = _unpack(d)
            act = sum(1 for b in nibs if b)
            if act == 0: continue
            prob = act * math.log2(du/16)
            nd = _pack(linear_layer(nibs))
            if nd not in nxt or lp + prob > nxt[nd]:
                nxt[nd] = lp + prob
        cur = nxt
        if not cur: break
        best = max(cur.values())
    return best

def main() -> int:
    print("="*70)
    print("QUARTET — MILP-lite optimal diff trail")
    print("="*70)
    assert _sbox_du() == 4, "PRESENT S-box must have DU=4 (optimal)"
    for r, want in [(2, -8.0), (3, -10.0), (4, -16.0), (8, -32.0), (16, -64.0)]:
        bp = best_diff_trail(r)
        print(f"  R={r:2d}: best log2 DP = {bp:.1f}  (random -16)")
        assert bp == want, f"R={r}: expected {want}, got {bp}"
    print("\nPASS")
    return 0

if __name__=="__main__":
    sys.exit(main())
