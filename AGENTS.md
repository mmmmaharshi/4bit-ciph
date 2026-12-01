# AGENTS.md

Operating guide for AI coding agents working in this repository.

## Must follow

- **[@CODING_STANDARDS.md](./CODING_STANDARDS.md) is binding.** Read it before changing anything. Its rules are not advisory; they are project policy. If a change contradicts a rule, do not make the change.

## Project shape

- One cipher (QUARTET) in two languages, one shared contract.
  - `python/cipher.py` — the cipher, single Python source of truth.
  - `python/cryptanalysis.py` — analyses (DDT/LAT/SAC/diff/linear/stats/benchmark); imports `cipher`.
  - `c/sbox.h` — S-box and inverse, single C source of truth (initializers only).
  - `c/quartet.h` — cipher interface and implementation (header-only).
  - `runners/quartetchiffre.c` — canonical C reference: defines the S-box tables and `SBOX_READ` macros, includes `quartet.h`, runs the self-test.
  - `runners/quartet_runner.c` — thin stdin/stdout adapter over `quartet.h`.
  - `compare.py` — thin 20-vector sanity check (random Python vs C).
  - `cross_check.py` — full-space 65536×4 roundtrip + C self-test.
  - `tests/test_bounds.py` — machine-checked wide-trail bound (diff + linear, S-box DU/LAT, branch number, min active S-boxes per 2/4/8/16 rounds).
  - `python/hull_bound.py` — spectral hull method implementation (Fourier analysis; formula returns 2^{-n/2} assuming Fourier vanishing)
  - `tests/test_hull_bound.py` — tests for the spectral hull bound (8 tests, all passing).
  - `coq/quartet_hull_bound.v` — spectral hull framework (machine-checked Fourier vanishing premise; derivation uses pen-and-paper math)
  - `python/hull_bound_general.py` — general S-box analyzer (checks Fourier vanishing for any S-box).
  - `tests/test_hull_bound_general.py` — tests for general analyzer (17 tests, verified on 13 S-boxes: PRESENT, GIFT, PRINCE, Piccolo, TWINE, LED, SKINNY, Rectangle, LBlock, Serpent, HIGHT, AES, Camellia-s1).
  - `tests/test_constant_time.py` — AST-based static analysis of the cipher core for data-dependent control flow.
  - `tests/test_kats.py` — KAT harness: 262,157 entries (Python + C) from `tests/vectors/quartet_kat.txt`.
  - `tests/generate_kat.py` — regenerates the KAT file.
  - `tests/vectors/quartet_kat.txt` — generated KAT (262,144 full-space + 13 spec vectors).
  - `tests/tvla.py` — Level 1 software TVLA: Welch t-test per counter, Holm-Bonferroni, negative control.
  - `tests/tvla_counters.py` — Windows counter set (psutil + wall clock).
  - `tests/fixtures/leaky_cipher.py` — Python negative-control SUT (key-dependent sleep).
  - `tests/fixtures/leaky_runner.c` — C negative-control SUT (key-dependent nanosleep).
  - `tests/fake_libc/` — minimal libc headers for the AST preprocessor.
  - `c/quartet_core.h` — cipher core: 6 functions (encrypt, decrypt, round, key schedule, FullMix). The AST check scans this file.
  - `hw/quartet_round_asm.s` — one-round AVR assembly reference, cycle count.
  - `SPEC.md` — authoritative spec (cipher parameters, test vectors, files section).

**Do not duplicate the cipher, the S-box, the round function, the key schedule, or the test vectors across files.** If a new file needs the cipher, include `cipher.py` / `quartet.h`. If a new file needs the S-box, use `sbox.h`. The deletion test confirms duplication: deleting any duplicate should either break the build (real duplication, the source of truth is wrong) or be invisible (stale copy, must be removed). Never accept the second case.

## Architectural vocabulary

This project uses the terms from `/codebase-design`: **module, interface, implementation, depth, seam, adapter, leverage, locality.** Use them exactly. Do not substitute "component", "service", "API", "boundary", "layer", or "wrapper".

## Conventions

- **Python:** stdlib only. No new dependencies. The cipher module is fast-import (no module-load computation beyond class/function definitions and tiny lookup tables).
- **C:** portable C11. AVR-friendly: keep `__attribute__((progmem))` placement concerns in the `.c` file that defines the S-box tables, not in `sbox.h` or `quartet.h`. The headers stay portable.
- **Tests:** every test must fail for a distinct, real reason if the code is wrong. Do not assert the implementation against itself.
- **Adapters:** when adding a second implementation (e.g. a new language, a new I/O transport), give it its own thin module that implements the same contract as the existing one. Two adapters justify a seam; one does not.
- **Dead code:** delete it. If you add an interface that has no caller, you have added a speculative API — remove it or wait for a real caller.

## Workflow

1. Read `SPEC.md` and `@CODING_STANDARDS.md` before changing anything.
2. Prefer editing existing files to creating new ones. A new file is justified only when it carries a distinct concept the existing files don't own.
3. Run the full test suite after any change to the cipher, the S-box, the key schedule, the test vectors, or the C/Python harness contract:
   ```
   python tests/test_bounds.py
   python tests/test_hull_bound.py
   python tests/test_constant_time.py
   python tests/test_kats.py
   python tests/tvla.py
   python compare.py
   python cross_check.py
   ```
   All seven must pass. The KAT is regenerated by `python tests/generate_kat.py`; if a cipher change alters the KAT, the diff is the expected impact and must be reviewed. The KAT regeneration should be a byte-identical no-op when the cipher is unchanged. The TVLA (`tests/tvla.py`) takes ~2 minutes; run it before any commit that touches the cipher core, the S-box tables, or the runner C code.
4. If a change contradicts `SPEC.md`, update `SPEC.md` in the same change.
5. If a change contradicts a rule in `CODING_STANDARDS.md`, do not make the change.
6. Prompt the user before committing. Use conventional commit messages.

## Things that will get a change reverted

- Editing the S-box, FullMix, round function, key schedule, or test vectors in more than one place. There is one source of truth per language; keep it that way.
- Adding a `__attribute__((progmem))` placement, a wrapper function, or a configuration flag that exists only to support a hypothetical future use.
- Adding a test that just restates the implementation.
- Adding `if version > 1` style backwards-compat branches.

## File map

| File | Owns | Imports / includes |
|------|------|--------------------|
| `python/cipher.py` | The cipher (S-box, FullMix, round, key schedule, encrypt, decrypt, self-test) | stdlib only |
| `python/cryptanalysis.py` | DDT, LAT, SAC, differential, linear, statistics, benchmark, test vectors | `cipher` |
| `coq/quartet_correct.v` | Machine-checked QUARTET roundtrip correctness (decrypt(encrypt(p,k),k)=p for all p,k) | Coq stdlib |
| `coq/present_wide_trail.v` | Machine-checked PRESENT wide-trail bound (ISO/IEC 29192-2): DU=4, 31-round min 62 active S-boxes, single-trail DP ≤ 2⁻¹²⁴ | Coq stdlib |
| `coq/prp_bound.v` | Machine-checked numeric PRP bounds for QUARTET Mode 1 (Feistel) | Coq stdlib, QArith |
| `tests/test_bounds.py` | Machine-checked wide-trail bound (S-box DU/LAT, branch number, min active S-boxes per 2/4/8/16 rounds, diff + linear) | `cipher` |
| `python/hull_bound.py` | Spectral hull method (Fourier analysis; computes 2⁻ⁿᐟ² assuming vanishing) | `cipher` |
| `tests/test_hull_bound.py` | Tests for spectral hull bound (8 tests) | `hull_bound` |
| `coq/quartet_hull_bound.v` | Spectral hull framework (Fourier vanishing checked in Coq; derivation uses pen-and-paper math) | Coq stdlib |
| `python/hull_bound_general.py` | General S-box analyzer (any S-box) | stdlib only |
| `tests/test_hull_bound_general.py` | Tests for general analyzer (17 tests, 13 ciphers) | `hull_bound_general` |
| `tests/test_constant_time.py` | AST-based static analysis of the cipher core for data-dependent control flow | `cipher`, `pycparser` |
| `tests/test_kats.py` | KAT harness: 262,157 entries (Python + C) from `tests/vectors/quartet_kat.txt` | `cipher`, subprocess |
| `tests/generate_kat.py` | Regenerates the KAT file from the Python reference | `cipher` |
| `tests/vectors/quartet_kat.txt` | Generated KAT (262,144 full-space + 13 spec vectors) | — |
| `tests/tvla.py` | Level 1 software TVLA: Welch t-test per counter, Holm-Bonferroni, negative control | `cipher`, `psutil` |
| `tests/tvla_counters.py` | Windows counter set (psutil + wall clock) | `psutil` |
| `tests/fixtures/leaky_cipher.py` | Python negative-control SUT (key-dependent sleep) | `cipher` |
| `tests/fixtures/leaky_runner.c` | C negative-control SUT (key-dependent nanosleep) | `sbox.h`, `quartet.h` |
| `tests/fake_libc/` | Minimal libc headers for the AST preprocessor | — |
| `c/sbox.h` | PRESENT S-box and inverse initializers | `<stdint.h>` |
| `c/quartet_core.h` | Cipher core: 6 functions (encrypt, decrypt, round, key schedule, FullMix); the AST-checked surface | `sbox.h` is included by the consumer; `quartet_core.h` requires `SBOX_READ` / `INV_SBOX_READ` |
| `c/quartet.h` | Umbrella header: includes `quartet_core.h` plus the `self_test` | `sbox.h` is included by the consumer; `quartet.h` requires `SBOX_READ` / `INV_SBOX_READ` |
| `runners/quartetchiffre.c` | C reference: defines the S-box tables, runs the self-test | `sbox.h`, `quartet.h` |
| `runners/quartet_runner.c` | stdin/stdout adapter for cross-validation | `sbox.h`, `quartet.h` |
| `hw/quartet_round_asm.s` | One-round AVR assembly reference, cycle count | `<avr/io.h>` |
| `compare.py` | Cross-validation harness (Python vs C, 20 random vectors) | `cipher`, subprocess |
| `cross_check.py` | C self-test + full 65536×4 roundtrip | `cipher`, subprocess |
| `formal/hull_bound_proof.md` | Spectral hull bound derivation document (Fourier premise machine-checked; real-analysis steps documented as pen-paper) | — |
| `SPEC.md` | Spec, test vectors, file map | — |
| `CODING_STANDARDS.md` | Project policy, **must follow** | — |
