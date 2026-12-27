#!/bin/sh
# Places and wires the cells and checks the result: design rules (Magic, KLayout), layout against netlist (Netgen), antennas, timing at nine corners. A quarter of an hour or more.
set -e
[ -f build/round_cells.v ] || { echo 'first: ./run.sh synth'; exit 1; }
python3 layout/nopads.py
rm -rf layout/runs/last build/result; mkdir -p build/result
# LibreLane ends with an error because the slow corner misses its clock (README.md). Then the layout is there all the same, and the error is shown below. Any other end stops here.
librelane --manual-pdk --pdk-root "$PDK_ROOT" --pdk sky130A --scl sky130_fd_sc_hd --run-tag last layout/config.json > build/layout.log 2>&1 || echo 'LibreLane ended with an error. It is known when it names only setup violations at ss_100C_1v60:'
F=layout/runs/last/final; [ -f $F/metrics.json ] || { tail -40 build/layout.log; exit 1; }
grep -A12 'deferred errors' build/layout.log | grep -v 'LibreLane will' || true
cp $F/metrics.json $F/def/*.def $F/gds/*.gds $F/lef/*.lef $F/nl/*.nl.v $F/render/*.png build/result/
python3 tools/report.py build/result/metrics.json
