# Future Work — Exploratory Directions

**This document describes exploratory research directions that are NOT proven results. They are included to document promising approaches that require further development.**

---

## 1. Tight Hull Bound (RETRACTED as upper bound; trail-count lower bound retained)

The spectral hull formula $2^{-n/2}$ was claimed as a per-input upper bound with < 2× gap to empirical values. That reading is retracted: the R=1 witness (0x0001, DP $2^{-2}$) and cited empirical maxima ($2^{-6.38}$) both exceed the $2^{-8}$ formula value, so no per-input upper bound holds. What stands: the average-case lower-bound note ($E[CP] \ge 2^{-n}$), the machine-checked Fourier-vanishing premise, and the trail-counting lower-bound analysis in `formal/tightness_proof.md` (status note added there). The comparison table below is kept for the record with corrected status:

| Bound | Value | Method | Status |
|-------|-------|--------|--------|
| Single-trail | 2⁻⁶⁴ | Wide-trail | Proven (vacuous at small block sizes) |
| Nilpotent | 2⁻⁶³ | M = I + N, N⁴ = 0 | Proven (weak algebraic confirmation) |
| **Spectral hull** | **2⁻⁸** | **Fourier vanishing** | **RETRACTED as upper bound (formula sits below measured maxima; kept as average-case lower-bound note)** |
| Empirical | 2⁻⁶·³⁸ | Exhaustive enumeration | Measured |

---

## 2. Related-Key Security (Open)

The QUARTET key schedule is designed to resist slide and trivial related-key attacks (non-periodic, full-key-dependent). However:

- No quantitative query-bound exists in a formal related-key model
- Standard lightweight ciphers (GIFT, Piccolo) have had related-key distinctions published; this cipher has none yet
- A rigorous FKDM/FKAM analysis would strengthen the paper's position

**Status:** Design rationale provided; formal model left as future work.

---

## 3. Side-Channel L2 Proof (Requires Hardware)

Level 1 TVLA (`tests/tvla.py`) validates methodology via negative controls. Level 2 hardware traces are required for Q1-side-channel contributions:

| Requirement | Status | Needed For |
|-------------|--------|------------|
| Oscilloscope / ChipWhisperer | NOT acquired | Power trace capture |
| Shunt resistor + wiring | NOT acquired | Power measurement |
| FPGA target board | NOT acquired | Hardware implementation |
| 1M+ power traces | NOT captured | Q1 publication |
| CPA analysis | NOT performed | Key recovery resistance |

---

## 4. Camellia S-box Correction (RESOLVED AS DATA ERROR)

The reported Camellia-s1 non-vanishing (F(6) = 100, 202/255 nonzero coefficients) reproduced exactly — but over a corrupted table revision (247/256 unique). The corrected RFC 3713 SBOX1 (byte-verified 256/256 match) satisfies Fourier vanishing like the other 12 (13/13). The composite-field-breaks-vanishing theory described the typo, not the cipher. Removed: `coq/camellia_negative_case.v`, `formal/camellia_failure_analysis.md`. Python replication: F=100 on the corrupted embedded table (matches the old Coq lemma), F=0 with all 255 chi vanishing on the corrected table.

Genuinely open: whether a non-trivial (second-moment, selective) spectral condition exists — as coded, the vanishing check is trivial for every bijection (each DDT column sums to the table size), so it cannot separate S-box classes. Generalization to non-bijective S-boxes is likewise open.

**Status:** Negative case withdrawn as data error. No structural boundary remains; the open work is a selective spectral condition, if one exists.

---

## 5. Independent Cryptanalysis (Open)

All cryptanalysis so far is author-directed. A third-party attack survey would strengthen submission:

- Expanded MILP hull enumeration (Bai et al., CHES 2014 style) for additional rounds
- Algebraic distinguishing attacks
- Cube attacks on the key schedule
- Impossible-differential search over R ≤ 8 rounds

**Status:** Pending external review. The artifact suite (Coq proofs, Python reference, C reference, KAT vectors) supports independent verification.

---

## 6. Higher-Round Spectral Bounds (Open)

At high round counts (R ≥ 16), the single-trail bound typically dominates the spectral bound for large-block ciphers. Interesting open problem:

- Can the spectral method be combined with MILP single-trail enumeration to produce *both* upper bounds simultaneously?
- Does a hybrid "spectral-MILP" framework improve bounds in intermediate regimes?

**Status:** Conceptual. Would require extensions to both methods.

---

*Document generated 2026-09-03. Items marked "COMPLETED" are verified; remaining items require further development before claiming contribution.*
