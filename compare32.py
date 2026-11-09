"""QUARTET-32 thin 20-vector sanity check (random Python vs C)."""
import random, subprocess, sys
from pathlib import Path as _P
_REPO=_P(__file__).resolve().parent
if str(_REPO / "python") not in sys.path:
    sys.path.insert(0, str(_REPO / "python"))
import cipher32

EXE = _REPO / "quartet32_runner.exe"
if not EXE.exists():
    import subprocess as sp
    sp.run(["gcc", "-O2", "-std=c11", "-I", str(_REPO / "c"), "-o", str(EXE), str(_REPO / "runners/quartet32_runner.c")], check=True)

random.seed(12345)
procs = subprocess.Popen([str(EXE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
ok=0
for i in range(20):
    pt = random.getrandbits(32)
    khi = random.getrandbits(64); klo = random.getrandbits(64)
    key = (khi<<64)|klo
    py = cipher32.quartet32_encrypt(pt, key)
    procs.stdin.write(f"{khi:016X}{klo:016X} {pt:08X}\n"); procs.stdin.flush()
    c = int(procs.stdout.readline().strip(),16)
    match="OK" if py==c else "FAIL"
    print(f"{i:2d} {key:032X} {pt:08X} {py:08X} {c:08X} {match}")
    if py==c: ok+=1
    else: sys.exit(1)
procs.stdin.close(); procs.wait()
print(f"\nSUCCESS: {ok}/20 cross-validated (QUARTET-32)" if ok==20 else "FAIL")
sys.exit(0 if ok==20 else 1)
