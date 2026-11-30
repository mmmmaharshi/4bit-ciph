# QUARTET

16-bit block cipher used in this repo as one SPN design with two implementations.

## Language

**QUARTET**:
A 16-bit block, 64-bit key, 16-round **SPN** cipher.
_Avoid_: Quartet, quartet-cipher

**PRESENT S-box**:
The 4-bit bijection from Bogdanov et al. used by **QUARTET** for substitution.
_Avoid_: SBOX table, sbox_bitsliced as synonyms

**SBOX table**:
The `SBOX` list in `python/cipher.py` stating the **PRESENT S-box** mapping.
_Avoid_: S-box concept

**sbox_bitsliced**:
The constant-time bitsliced implementation of the **PRESENT S-box** on packed state.
_Avoid_: S-box concept

**FullMix**:
The 4x4 binary matrix design of the **QUARTET** linear layer with branch number 4 and order 4.
_Avoid_: linear layer as synonym

**linear_layer**:
The `linear_layer()` function implementing **FullMix** in code.
_Avoid_: FullMix as code name

**Single-trail bound**:
A per-path differential upper bound from per-box maximum DP times active boxes.
_Avoid_: hull, characteristic bound

**Wide-trail bound**:
A **Single-trail bound** instance using branch-number lower bounds on active boxes.
_Avoid_: hull bound

**Hull**:
The sum over all trails sharing one input/output difference pair.
_Avoid_: trail, characteristic

**Spectral hull bound**:
An average-case **Hull** quantity of 2^{-n/2} from Fourier vanishing of the DDT. Average over inputs only, not a per-input worst-case bound.
_Avoid_: wide-trail bound, single-trail bound
