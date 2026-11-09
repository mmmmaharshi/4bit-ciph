/*
 * QUARTET-32 — runner adapter. Reuses sbox.h/quartet.h/quartet32.h.
 * Reads "<128-bit key hex (32 hex)> <32-bit pt hex>" stdin, writes 32-bit ct.
 */
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include "sbox.h"
static const uint8_t sbox[16] = QUARTET_SBOX_INIT;
static const uint8_t inv_sbox[16] = QUARTET_INV_SBOX_INIT;
#define SBOX_READ(i) (sbox[(i)])
#define INV_SBOX_READ(i) (inv_sbox[(i)])
#include "quartet.h"
#include "quartet32.h"
int main(void){
    setbuf(stdout,NULL);
    unsigned long long khi, klo;
    unsigned int pt_tmp;
    uint32_t pt;
    int rc;
    // key as 32 hex chars -> two 64-bit halves; pt as 8 hex
    while ((rc = scanf("%16llX%16llX %8X", &khi, &klo, &pt_tmp))==3){
        uint64_t kh=(uint64_t)khi, kl=(uint64_t)klo;
        pt = (uint32_t)pt_tmp;
        uint32_t ct=quartet32_encrypt(pt, kh, kl);
        printf("%08X\n", ct);
    }
    if (rc != EOF) {
        fprintf(stderr, "runner32: malformed input line\n");
        return 1;
    }
    return 0;
}
