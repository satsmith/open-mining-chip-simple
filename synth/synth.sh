#!/bin/sh
# From our Verilog to cells of SKY130 (high density). Each part of the round is turned
# into cells on its own, so that every cell can be traced to its line.
set -e
LIB=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
mkdir -p build
cat > build/synth.ys <<Y
read_liberty -lib $LIB
read_verilog rtl/parts.v rtl/sha256_round.v
hierarchy -check -top sha256_round
blackbox full_adder
uniquify
proc
opt_hier
opt -full
techmap
opt -fast
dfflibmap -liberty $LIB
abc -D 4000 -script "+strash;&get,-n;&nf;&put;buffer;upsize,-D,4000;dnsize,-D,4000" -liberty $LIB -dont_use *lpflow* -dont_use *__probe* -dont_use *_0
opt_clean -purge
rename -enumerate -pattern g%
flatten
opt_clean -purge
techmap -map synth/adders.v
hilomap -singleton -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
splitnets
opt_clean -purge
tee -o build/cells.txt stat -liberty $LIB
check
write_verilog -noattr -noexpr -nohex build/round_cells.v
Y
yosys -q -l build/synth.log build/synth.ys
