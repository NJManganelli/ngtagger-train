// Stand-alone C++ testbench for a conifer HLS (xilinxhls backend, unrolled) project of the clean-track trees.
// It calls the HLS top function itself (the function Vitis HLS would synthesise), on integer input codes, and writes
// the score as an integer code on the score grid. Compiled with clang++ against the open-source ap_fixed headers
// (the copy shipped with hls4ml); pragmas are ignored by the compiler, the arithmetic is the ap_fixed arithmetic.
//
//   build:  clang++ -std=c++14 -O2 -DTOP=clean_prompt -I<ap_types> -I<conifer>/external/hls -I<project> \
//             clean_tb.cpp <project>/firmware/BDT.cpp <project>/firmware/clean_prompt.cpp -o clean_tb_prompt
//   run:    ./clean_tb_prompt test_codes_prompt.i32 out_score_codes_prompt.i64
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "firmware/BDT.h"
#include "firmware/parameters.h"

void TOP(input_arr_t x, score_arr_t score);  // defined in firmware/<project>.cpp

int main(int argc, char **argv) {
  if (argc != 3) {
    std::fprintf(stderr, "usage: %s codes.i32 out.i64\n", argv[0]);
    return 2;
  }
  std::FILE *fin = std::fopen(argv[1], "rb");
  if (!fin) return 3;
  std::fseek(fin, 0, SEEK_END);
  const long nbytes = std::ftell(fin);
  std::fseek(fin, 0, SEEK_SET);
  const long n = nbytes / (4L * n_features);
  if (n * 4L * n_features != nbytes) return 4;
  std::vector<int32_t> codes(n * n_features);
  if (std::fread(codes.data(), 4, codes.size(), fin) != codes.size()) return 5;
  std::fclose(fin);

  const int score_frac = score_t::width - score_t::iwidth;
  const double scale = std::ldexp(1.0, score_frac);
  std::vector<int64_t> out(n);
  long n_out_of_range = 0;
  for (long t = 0; t < n; t++) {
    input_arr_t x;
    for (int i = 0; i < n_features; i++) {
      const int32_t c = codes[t * n_features + i];
      x[i] = c;  // an integer in the signed input range converts exactly to ap_fixed<W,W>
      if (x[i].to_double() != (double)c) n_out_of_range++;
    }
    score_arr_t score;
    TOP(x, score);
    out[t] = (int64_t)std::llround(score[0].to_double() * scale);
  }
  std::FILE *fout = std::fopen(argv[2], "wb");
  if (!fout) return 6;
  std::fwrite(out.data(), 8, out.size(), fout);
  std::fclose(fout);
  std::printf("tracks %ld, input codes out of range %ld, score type %d bits (%d integer)\n", n, n_out_of_range,
              (int)score_t::width, (int)score_t::iwidth);
  return n_out_of_range ? 7 : 0;
}
