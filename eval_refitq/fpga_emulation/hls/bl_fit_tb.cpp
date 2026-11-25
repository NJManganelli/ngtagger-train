// Testbench of bl_fit_top: reads the integer codes written by fit_fixed.py export, fills the coefficient ROM, runs
// every track, writes the output codes (int64, 5 per track).
//   bl_fit_tb <dir>      (reads x_codes.i32, set_index.i32, neg_eta.u8, k_rom.i32; writes cpp_d_codes.i64)
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "bl_fit.h"

template <class T>
static std::vector<T> read_all(const std::string &path) {
  std::vector<T> v;
  std::FILE *f = std::fopen(path.c_str(), "rb");
  if (!f) return v;
  std::fseek(f, 0, SEEK_END);
  long n = std::ftell(f) / (long)sizeof(T);
  std::fseek(f, 0, SEEK_SET);
  v.resize(n);
  if (std::fread(v.data(), sizeof(T), n, f) != (size_t)n) v.clear();
  std::fclose(f);
  return v;
}

int main(int argc, char **argv) {
  if (argc != 2) return 2;
  const std::string dir = argv[1];
  auto x = read_all<int32_t>(dir + "/x_codes.i32");
  auto si = read_all<int32_t>(dir + "/set_index.i32");
  auto ng = read_all<uint8_t>(dir + "/neg_eta.u8");
  auto rom = read_all<int32_t>(dir + "/k_rom.i32");
  const long n = (long)si.size();
  if ((long)x.size() != n * NC || (long)ng.size() != n || (long)rom.size() != (long)NSETS * NP * NC) {
    std::fprintf(stderr, "size mismatch\n");
    return 3;
  }
  for (int s = 0; s < NSETS; s++)
    for (int j = 0; j < NP; j++)
      for (int c = 0; c < NC; c++) K_ROM[s][j][c] = rom[((long)s * NP + j) * NC + c];
  std::vector<int64_t> out((size_t)n * NP);
  for (long t = 0; t < n; t++) {
    xcode_t xi[NC];
    for (int c = 0; c < NC; c++) xi[c] = x[t * NC + c];
    dcode_t d[NP];
    bl_fit_top(xi, ap_uint<13>(si[t]), ng[t] != 0, d);
    for (int j = 0; j < NP; j++) out[t * NP + j] = d[j].to_int64();
  }
  std::FILE *f = std::fopen((dir + "/cpp_d_codes.i64").c_str(), "wb");
  std::fwrite(out.data(), 8, out.size(), f);
  std::fclose(f);
  std::printf("tracks %ld, sets %d\n", n, NSETS);
  return 0;
}
