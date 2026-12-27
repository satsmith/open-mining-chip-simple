#!/bin/sh
# The same test of the round on a netlist of real cells: sh test/gates.sh <netlist>. The cells behave as the library describes them, without delays.
set -e
N=$(realpath "$1"); V=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog
python3 test/vectors.py; cd build/vectors
iverilog -g2005 -DFUNCTIONAL -DUNIT_DELAY='#0.1' -I. -o gates.vvp ../../test/round_tb.v "$N" "$V/primitives.v" "$V/sky130_fd_sc_hd.v"
vvp gates.vvp | tee gates.txt; grep -q ' 0 wrong' gates.txt
