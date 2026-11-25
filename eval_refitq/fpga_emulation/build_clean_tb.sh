#!/bin/bash
# Build and run the stand-alone C++ testbench of the conifer HLS projects of the clean-track trees, one window at a time.
#   bash build_clean_tb.sh /Volumes/WDMac/smartpixels_scratch/fpga_emulation/clean_thr_W18_Fs12 prompt [OPT]
# OPT is the optimisation of the trees' translation unit (BDT.cpp). Measured peak memory of that one compile:
#   -O0  0.77 GB, 4.5 s   (runs about 23 s per 1,000 tracks)   <- default: inside the 1.4 GB machine rule
#   -O1  1.27 GB (prompt) / 1.51 GB (displaced), 17-18 s (2.1 s per 1,000 tracks)  <- the displaced compile exceeds 1.4 GB
#   -O2  1.82 GB for the whole testbench in one command (prompt)                  <- exceeds 1.4 GB
# -O0 and -O1 give identical outputs (checked on the first 1,000 prompt test tracks).
set -euo pipefail
DIR=$1; WIN=$2; OPT=${3:--O0}
ENV=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/lib/python3.12/site-packages
AP=$ENV/hls4ml/templates/vivado/ap_types
HS=$ENV/conifer/external/hls
HERE=$(cd "$(dirname "$0")" && pwd)
df -m / | tail -1
P=$DIR/conifer_$WIN
OBJ=$DIR/obj_$WIN
mkdir -p "$OBJ"
/usr/bin/time -l clang++ -std=c++14 $OPT -c -I"$AP" -I"$HS" -I"$P" "$P/firmware/BDT.cpp" -o "$OBJ/BDT$OPT.o" 2>&1 | grep -E "error|real|maximum resident" || true
clang++ -std=c++14 -O0 -c -DTOP=clean_$WIN -I"$AP" -I"$HS" -I"$P" "$P/firmware/clean_$WIN.cpp" -o "$OBJ/clean_$WIN.o"
clang++ -std=c++14 -O0 -c -DTOP=clean_$WIN -I"$AP" -I"$HS" -I"$P" "$HERE/clean_tb.cpp" -o "$OBJ/clean_tb_$WIN.o"
clang++ "$OBJ/BDT$OPT.o" "$OBJ/clean_$WIN.o" "$OBJ/clean_tb_$WIN.o" -o "$DIR/clean_tb_$WIN"
/usr/bin/time -l "$DIR/clean_tb_$WIN" "$DIR/test_codes_$WIN.i32" "$DIR/cpp_score_codes_$WIN.i64" 2>&1 | grep -E "tracks|real|maximum resident"
