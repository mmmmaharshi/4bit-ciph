/* branchnum16.c — exact branch-number enumerator for a 16-nibble binary
 * diffusion matrix (QUARTET-64 ticket #14).
 *
 * Usage: branchnum16 <k> <16 hex row masks>
 * Prints: k=.. evals=.. min=.. minout=.. pos=.. val=.. ms=..
 * (min = min over wt(x)=k of k+wt(Mx); pos/val = attaining input.)
 *
 * The matrix comes from argv, never hard-coded here: the single source of
 * truth is python/diffusion_search.py, via python/branch_proof.py.
 *
 * Two reductions, both sound (skipping only inputs whose sum is already
 * known, not inputs that could lower the minimum):
 *   - POS[0] fixed to 0: sound for rotation-invariant (circulant) matrices:
 *     rotating the input rotates the output, preserving both weights, and
 *     every nonzero input has a rotation with position 0 active. Enforced:
 *     argv rows must satisfy ROWS[i] == rotl16(ROWS[0], i), else exit 2.
 *   - VAL[0] fixed to 1: sound for every GF(2)-linear M: a simultaneous
 *     GF(2)-linear bijection on nibble values commutes with M (M only XORs
 *     nibbles) and preserves zero/nonzero, and GL(4,2) is transitive on
 *     nonzero values, so each orbit has a member with VAL[0] == 1.
 * Branch-and-bound (stop counting outputs once cnt >= BEST-K) is exact: a
 * stopped eval already sums to >= BEST, so it cannot improve the minimum.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint16_t ROWS[16];
static int K;
static int POS[6];
static uint8_t VAL[6];
static uint8_t ROWSUB[16]; /* per-row k-bit submask of active positions */
static unsigned long long EVALS;
static int BEST; /* best k + outwt so far */
static int BEST_OUT;
static int WPOS[6];
static uint8_t WVAL[6];

static uint16_t rotl16(uint16_t v, int n) {
    return (uint16_t)((v << n) | (v >> (16 - n)));
}

static void eval_one(void) {
    int cnt = 0;
    EVALS++;
    for (int i = 0; i < 16; i++) {
        uint8_t acc = 0;
        uint8_t s = ROWSUB[i];
        for (int t = 0; t < K; t++)
            if (s & (uint8_t)(1u << t))
                acc ^= VAL[t];
        if (acc) {
            cnt++;
            if (cnt + K >= BEST)
                return; /* exact: cannot beat BEST */
        }
    }
    if (cnt + K < BEST) {
        BEST = cnt + K;
        BEST_OUT = cnt;
        memcpy(WPOS, POS, sizeof(POS));
        memcpy(WVAL, VAL, sizeof(VAL));
    }
}

static void eval_values(int t) {
    if (t >= K) {
        eval_one();
        return;
    }
    for (VAL[t] = 1; VAL[t] <= 15; VAL[t]++)
        eval_values(t + 1);
}

static void build_rowsub(void) {
    for (int i = 0; i < 16; i++) {
        uint8_t s = 0;
        for (int t = 0; t < K; t++)
            if ((ROWS[i] >> POS[t]) & 1u)
                s |= (uint8_t)(1u << t);
        ROWSUB[i] = s;
    }
}

static void eval_positions(int start, int depth) {
    if (depth >= K) {
        build_rowsub();
        VAL[0] = 1;
        eval_values(1);
        return;
    }
    for (int j = start; j <= 15; j++) {
        POS[depth] = j;
        eval_positions(j + 1, depth + 1);
    }
}

int main(int argc, char **argv) {
    if (argc != 18) {
        fprintf(stderr, "usage: %s <k 1..6> <16 hex row masks>\n", argv[0]);
        return 2;
    }
    K = atoi(argv[1]);
    if (K < 1 || K > 6) {
        fprintf(stderr, "k must be 1..6\n");
        return 2;
    }
    for (int i = 0; i < 16; i++)
        ROWS[i] = (uint16_t)strtoul(argv[2 + i], NULL, 16);
    for (int i = 1; i < 16; i++) {
        if (ROWS[i] != rotl16(ROWS[0], i)) {
            fprintf(stderr, "not circulant: row %d != rotl(row0, %d)\n", i, i);
            return 2;
        }
    }
    BEST = 33;
    BEST_OUT = -1;
    clock_t t0 = clock();
    POS[0] = 0;
    eval_positions(1, 1);
    clock_t t1 = clock();
    long ms = (long)((t1 - t0) * 1000.0 / CLOCKS_PER_SEC);
    printf("k=%d evals=%llu min=%d minout=%d pos=", K, EVALS, BEST, BEST_OUT);
    for (int t = 0; t < K; t++)
        printf("%s%d", t ? "," : "", WPOS[t]);
    printf(" val=");
    for (int t = 0; t < K; t++)
        printf("%s%x", t ? "," : "", WVAL[t]);
    printf(" ms=%ld\n", ms);
    return 0;
}
