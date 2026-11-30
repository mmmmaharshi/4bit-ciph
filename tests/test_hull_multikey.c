/*
 * QUARTET - multi-key full-codebook hull sweep with random-permutation control.
 *
 * For each 64-bit key in KEYS_FILE: encrypt all 65536 plaintexts (R=16),
 * then for each non-zero input difference count output differences over the
 * full codebook. Writes one CSV row per key:
 *   key_hex,dpmax_count,best_din,best_dout,h1,h2_3,h4_7,h8_15,h16_31,h32_63,h64_127,h128p
 * Control mode: the same counting runs over N random permutations
 * (Fisher-Yates with xorshift64; modulo bias is negligible for a null
 * control and is documented here); control rows carry key_hex=CTRLxxxx.
 *
 * Compile: gcc -O2 -I c -o hull_multikey tests/test_hull_multikey.c -lm
 * Run:     hull_multikey tests/hull_keys_k64.txt out.csv 64 64 0xC7A5
 *          (keys_file out_csv max_keys control_trials seed_hex;
 *           use keys_file "-" for control-only)
 *
 * Key continuity: hull_keys_k64.txt line 1 is 0123456789ABCDEF, the same key
 * as tests/test_hull_empirical.c, so row 1 must read 788/0xA0A0/0x7070.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define QUARTET_BITSLICED
#include "sbox.h"
#include "quartet.h"

#define BLOCK_SIZE 65536
#define MAX_KEYS 4096

static uint64_t rng_state = 0x9E3779B97F4A7C15ULL;

static uint64_t xrand(void) {
    uint64_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    rng_state = x;
    return x;
}

static void rand_perm(uint16_t *a) {
    uint32_t i, j;
    uint16_t t;
    for (i = 0; i < BLOCK_SIZE; i++) a[i] = (uint16_t)i;
    for (i = BLOCK_SIZE - 1; i > 0; i--) {
        j = (uint32_t)(xrand() % (i + 1));
        t = a[i]; a[i] = a[j]; a[j] = t;
    }
}

/* One full-codebook sweep over the table enc[65536]. Emits a CSV row. */
static void sweep(const uint16_t *enc, const char *label, FILE *csv,
                  uint32_t *hist) {
    uint32_t *count;
    uint32_t global_max = 0;
    uint16_t best_din = 0, best_dout = 0;
    uint32_t h[8] = {0, 0, 0, 0, 0, 0, 0, 0};
    int din, p;

    count = (uint32_t *)calloc(BLOCK_SIZE, sizeof(uint32_t));
    if (!count) { fprintf(stderr, "FAIL: malloc count\n"); exit(1); }

    for (din = 1; din < BLOCK_SIZE; din++) {
        uint32_t local_max = 0;
        uint16_t local_best = 0;
        memset(count, 0, BLOCK_SIZE * sizeof(uint32_t));
        for (p = 0; p < BLOCK_SIZE; p++) {
            uint16_t dout = (uint16_t)(enc[p] ^ enc[p ^ din]);
            uint32_t c = ++count[dout];
            if (c > local_max) { local_max = c; local_best = dout; }
        }
        if (local_max == 1) h[0]++;
        else if (local_max <= 3) h[1]++;
        else if (local_max <= 7) h[2]++;
        else if (local_max <= 15) h[3]++;
        else if (local_max <= 31) h[4]++;
        else if (local_max <= 63) h[5]++;
        else if (local_max <= 127) h[6]++;
        else h[7]++;
        if (local_max > global_max) {
            global_max = local_max;
            best_din = (uint16_t)din;
            best_dout = local_best;
        }
    }
    free(count);
    fprintf(csv, "%s,%u,0x%04X,0x%04X,%u,%u,%u,%u,%u,%u,%u,%u\n",
            label, global_max, best_din, best_dout,
            h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7]);
    if (hist) memcpy(hist, h, sizeof(h));
    printf("  %s: max=%u best=(0x%04X,0x%04X) h128+=%u\n",
           label, global_max, best_din, best_dout, h[7]);
    fflush(stdout);
}

int main(int argc, char **argv) {
    FILE *kf = NULL, *csv = NULL;
    uint16_t *enc;
    char line[256];
    int max_keys, ctrl_n, nkeys = 0, nctrl = 0;
    unsigned long long seed;

    if (argc != 6) {
        fprintf(stderr,
            "usage: %s keys_file out_csv max_keys control_trials seed_hex\n",
            argv[0]);
        return 2;
    }
    max_keys = atoi(argv[3]);
    ctrl_n = atoi(argv[4]);
    seed = strtoull(argv[5], NULL, 16);
    if (max_keys < 0 || max_keys > MAX_KEYS || ctrl_n < 0) {
        fprintf(stderr, "FAIL: bad counts\n");
        return 2;
    }

    csv = fopen(argv[2], "w");
    if (!csv) { fprintf(stderr, "FAIL: cannot open %s\n", argv[2]); return 1; }
    fprintf(csv, "key_hex,dpmax_count,best_din,best_dout,"
                 "h1,h2_3,h4_7,h8_15,h16_31,h32_63,h64_127,h128p\n");

    enc = (uint16_t *)malloc(BLOCK_SIZE * sizeof(uint16_t));
    if (!enc) { fprintf(stderr, "FAIL: malloc enc\n"); return 1; }

    /* Cipher keys. */
    if (strcmp(argv[1], "-") != 0) {
        kf = fopen(argv[1], "r");
        if (!kf) { fprintf(stderr, "FAIL: cannot open %s\n", argv[1]); return 1; }
        while (nkeys < max_keys && fgets(line, sizeof(line), kf)) {
            uint64_t key;
            int p;
            if (line[0] == '#' || line[0] == '\n') continue;
            key = strtoull(line, NULL, 16);
            for (p = 0; p < BLOCK_SIZE; p++)
                enc[p] = quartet_encrypt((uint16_t)p, key);
            {
                char label[32];
                snprintf(label, sizeof(label), "%016llX",
                         (unsigned long long)key);
                sweep(enc, label, csv, NULL);
                nkeys++;
            }
        }
        fclose(kf);
    }

    /* Random-permutation control. */
    rng_state = seed ? seed : 0x9E3779B97F4A7C15ULL;
    while (nctrl < ctrl_n) {
        char label[32];
        rand_perm(enc);
        snprintf(label, sizeof(label), "CTRL%04d", nctrl);
        sweep(enc, label, csv, NULL);
        nctrl++;
    }

    free(enc);
    fclose(csv);
    printf("DONE: keys=%d control=%d rows -> %s\n", nkeys, nctrl, argv[2]);
    return 0;
}
