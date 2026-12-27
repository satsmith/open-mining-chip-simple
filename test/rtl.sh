#!/bin/sh
# The Verilog against known values: one round (a second), then all 64 in a row on real messages (some minutes; "quick" leaves it out).
set -e
python3 test/vectors.py; cd build/vectors
iverilog -g2005 -I. -o round.vvp ../../test/round_tb.v ../../rtl/parts.v ../../rtl/sha256_round.v; vvp round.vvp | tee round.txt; grep -q ' 0 wrong' round.txt
[ "$1" = quick ] || { iverilog -g2005 -I. -o all.vvp ../../test/unrolled_tb.v ../../rtl/parts.v ../../rtl/sha256_round.v ../../rtl/sha256_unrolled.v; vvp all.vvp | tee all.txt; grep -q ' 0 wrong' all.txt; }
