#!/bin/sh
# One round of SHA-256, from the Verilog to the layout. Each step can be run on its own.
#
#   ./run.sh check      no tools needed but Python 3.9: the finished circuit, gate by gate, against known values, and the sums of the files
#
# The other steps run in the public container of LibreLane 3.1.0 and need Docker, about 8 GB of disk and 6 GB of memory:
#   ./run.sh kit        fetches the open process kit SKY130 into kit/ (once)
#   ./run.sh rtl        tests the Verilog: single rounds, then 64 in a row on real messages; "rtl quick" leaves out the second
#   ./run.sh synth      turns the Verilog into cells
#   ./run.sh gates      tests the cells
#   ./run.sh layout     places and wires them, checks rules, netlist, antennas and timing, then tests the finished circuit
#   ./run.sh compare    compares your layout with the one in result/
#   ./run.sh values     every wire of the finished circuit during the last hash of block 957,382, for GTKWave
#   ./run.sh all        everything, one after the other
set -e
cd "$(dirname "$0")"; mkdir -p build
IMAGE=${IMAGE:-ghcr.io/librelane/librelane:3.1.0}
KIT=${KIT:-$PWD/kit}                                               # a folder, or the name of a Docker volume
VERSION=18519922fbe66f4bb44388c662ab9bb1daa19f53                   # open_pdks; the version that LibreLane 3.1.0 was run with here
in_box() { docker run --rm -v "$PWD":/work -v "$KIT":/kit -w /work -e PDK_ROOT=/kit "$IMAGE" "$@"; }
FINAL=result/sha256_round.nl.v.gz
case $1 in
  check) python3 tools/sums.py; python3 test/vectors.py; python3 tools/netlist.py; python3 tools/report.py ;;
  kit) in_box ciel enable --pdk-root /kit --pdk-family sky130 -l sky130_fd_sc_hd $VERSION ;;
  rtl) in_box sh test/rtl.sh "$2" ;;
  synth) in_box sh synth/synth.sh; grep -A3 'Number of cells\|cells$' build/cells.txt | head -4 ;;
  gates) in_box sh test/gates.sh build/round_cells.v ;;
  layout) in_box sh layout/layout.sh; in_box sh test/gates.sh build/result/sha256_round.nl.v ;;
  compare) python3 tools/compare.py ;;
  values) gunzip -c $FINAL > build/final.nl.v; in_box sh test/values.sh build/final.nl.v ;;
  all) for s in check kit rtl synth gates layout compare; do echo "== $s"; "./$(basename "$0")" $s; done ;;
  *) sed -n '2,/^set -e/p' "$0" | sed '$d;s/^# \{0,1\}//'; exit 1 ;;
esac
