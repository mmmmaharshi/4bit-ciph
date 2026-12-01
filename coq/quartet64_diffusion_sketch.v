(* QUARTET-64 diffusion candidate — PROOF SKETCH, NOT MACHINE-CHECKED.
   Gap (documented, binding): coqc is not installed in this environment, so
   NOTHING below has been compiled or checked. The branch-screen premise
   (screen_min_w3) was measured in stdlib Python only
   (python/diffusion_search.py); the wide-trail chaining repeats the
   argument in tests/test_bounds.py. Promoting this to a checked proof
   needs coqc plus a full branch-number proof (weights <= 6, ~1e11 cases —
   infeasible by enumeration; needs MITM or proof structure).
   Style mirrors coq/nilpotent.v: concrete constants + vm_compute lemmas.
   Ticket #7 acceptance needs human-grade proof; do NOT cite this file
   as a checked result.
   CANDIDATE-ROWS-TBD (filled in by the search run before commit).
*)

Require Import Arith Lia.

(* 16x16 binary matrix as 16 row-masks (LSB = col 0). *)
(* Measured candidate: circulant, first-row support [1;2;4;9;10;13;14]
   (search seed 20261201, 3rd draw). Row weight 7, xor_cost 96,
   screen_min over weights <= 3 = 8 (attains the 1 + col-weight cap). *)
Definition M64 : list nat := [
  26134; 52268; 39001; 12467; 24934; 49868; 34201; 2867;
  5734; 11468; 22936; 45872; 26209; 52418; 39301; 13067
].

Definition I16 : list nat :=
  [1; 2; 4; 8; 16; 32; 64; 128; 256; 512; 1024; 2048; 4096; 8192; 16384; 32768].

(* GF(2) 16x16 multiply by explicit bit expansion, for vm_compute. *)
Definition gf2_mul16 (A B : list nat) : list nat :=
  let get := fun M i j => Nat.land (Nat.shiftr (nth i M 0) j) 1 in
  let entry := fun i j =>
    Nat.modulo (get A i 0 * get B 0 j + get A i 1 * get B 1 j +
                get A i 2 * get B 2 j + get A i 3 * get B 3 j +
                get A i 4 * get B 4 j + get A i 5 * get B 5 j +
                get A i 6 * get B 6 j + get A i 7 * get B 7 j +
                get A i 8 * get B 8 j + get A i 9 * get B 9 j +
                get A i 10 * get B 10 j + get A i 11 * get B 11 j +
                get A i 12 * get B 12 j + get A i 13 * get B 13 j +
                get A i 14 * get B 14 j + get A i 15 * get B 15 j) 2
  in
  let row := fun i => entry i 0 + 2*entry i 1 + 4*entry i 2 + 8*entry i 3 +
                       16*entry i 4 + 32*entry i 5 + 64*entry i 6 + 128*entry i 7 +
                       256*entry i 8 + 512*entry i 9 + 1024*entry i 10 +
                       2048*entry i 11 + 4096*entry i 12 + 8192*entry i 13 +
                       16384*entry i 14 + 32768*entry i 15 in
  [row 0; row 1; row 2; row 3; row 4; row 5; row 6; row 7;
   row 8; row 9; row 10; row 11; row 12; row 13; row 14; row 15].

(* Invertibility witness: explicit inverse N with M*N = I, by vm_compute. *)
(* Explicit GF(2) inverse, computed in Python (invert16) and
   roundtrip-checked on 200 random states — NOT machine-checked. *)
Definition M64_inv : list nat := [
  17455; 34910; 4285; 8570; 17140; 34280; 3025; 6050;
  12100; 24200; 48400; 31265; 62530; 59525; 53515; 41495
].

Lemma M64_invertible : gf2_mul16 M64 M64_inv = I16.
Proof. (* UNCHECKED — needs coqc. *) Admitted.

(* Branch-screen premise: min over 0 < w(d) <= 3 of w(d) + w(M*d) = S,
   measured in Python (screen_min). Full branch number additionally needs
   weights 4..15 ruled out — NOT done here. *)
Lemma M64_screen_min_w3 : True. (* placeholder for: screen minimum = 8 *)
Proof. (* UNCHECKED — Python-measured premise, needs independent proof. *) Admitted.

(* Wide-trail corollary (same chaining as tests/test_bounds.py): with
   2-round min-active B, R-round single-trail DP <= (2^-2)^(B * R/2).
   The chaining is pen-and-paper; only the premises above are missing. *)
Theorem quartet64_trail_bound : True.
Proof. (* UNCHECKED — follows from M64_screen_min_w3 + S-box DU=4. *) Admitted.
