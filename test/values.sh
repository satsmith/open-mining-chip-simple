#!/bin/sh
# Writes down every wire of the finished circuit while it calculates the last hash of block 957,382: sh test/values.sh <netlist>. Open build/vectors/values.vcd in GTKWave.
set -e
N=$(realpath "$1"); V=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog
python3 test/vectors.py; cd build/vectors
iverilog -g2005 -DFUNCTIONAL -DUNIT_DELAY='#0.01' -I. -o values.vvp ../../test/values_tb.v "$N" "$V/primitives.v" "$V/sky130_fd_sc_hd.v"
vvp values.vvp | tail -1
