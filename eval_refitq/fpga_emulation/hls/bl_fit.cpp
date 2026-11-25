#include "bl_fit.h"

kcode_t K_ROM[NSETS][NP][NC];

void bl_fit_top(const xcode_t x[NC], ap_uint<13> set_index, bool neg_eta, dcode_t d[NP]) {
#pragma HLS PIPELINE II = 1
#pragma HLS ARRAY_PARTITION variable = x complete
#pragma HLS ARRAY_PARTITION variable = d complete
#pragma HLS ARRAY_PARTITION variable = K_ROM complete dim = 2
#pragma HLS ARRAY_PARTITION variable = K_ROM complete dim = 3
  // mirror for eta < 0: the V (z) residual of the barrel surfaces changes sign before the products
  xcode_t xf[NC];
#pragma HLS ARRAY_PARTITION variable = xf complete
Mirror:
  for (int c = 0; c < NC; c++) {
#pragma HLS UNROLL
    const bool flip = neg_eta && (c % 2 == 1) && (c < 8);
    xf[c] = flip ? xcode_t(-x[c]) : x[c];
  }
Outputs:
  for (int j = 0; j < NP; j++) {
#pragma HLS UNROLL
    acc_t acc = 0;
  Products:
    for (int c = 0; c < NC; c++) {
#pragma HLS UNROLL
      const prod_t p = xf[c] * K_ROM[set_index][j][c];  // 18 x 18 bits: one DSP
      acc_t t = p;
      if (SH[j][c] >= 0)
        t = t << SH[j][c];  // constant shift: wiring
      else
        t = t >> (-SH[j][c]);  // arithmetic shift: floor
      acc += t;
    }
    // round half up to the output grid, saturate symmetric, then the output mirror for z0 and tan lambda
    acc_t r = (acc + (acc_t(1) << (GUARD - 1))) >> GUARD;
    const acc_t lim = (acc_t(1) << (FOUT[j] + IOUT[j] - 1)) - 1;
    if (r > lim) r = lim;
    if (r < -lim) r = -lim;
    if (neg_eta && (j == 1 || j == 4)) r = -r;
    d[j] = dcode_t(r);
  }
}
