# One round of SHA-256, drawn in the open

**What this is:** one round of SHA-256, the step that a bitcoin mining chip repeats all day, from the Verilog to the finished layout. 113 lines of Verilog became 3,813 cells and 95 millimetres of wire on 184 × 195 micrometres, in the open 130 nanometre process SKY130, drawn with open tools.

**What this is not:** a mining chip. It is a first piece of one. It has never been made in silicon, nothing here was measured, and there is no product to buy. It is also not the inside of the BM1370 or of any other chip on the market; it is a drawing of its own.

![The layout as a map: each cell in the colour of the part of the round that it calculates](pictures/cells.svg)

## Look first, install nothing

```sh
./run.sh check
```

This needs Python 3.9 or newer and takes a few seconds. It calculates the finished circuit gate by gate and compares it with 2,194 known rounds. 128 of them are the two blocks of the first hash of the head of bitcoin block 957,382, and 64 are its second hash; 2,000 are random, and 2 are the corners, all zeros and all ones. The known values come from a model of their own ([`test/vectors.py`](test/vectors.py)), which is itself compared with Python's `hashlib`.

To look at the layout: open `result/sha256_round.gds.gz` in [KLayout](https://www.klayout.de/).

## The results, as they are

| What | Result |
|---|---|
| Verilog of the round, 2,194 rounds | 0 wrong |
| 64 rounds in a row, 50 blocks of 64 bytes: the two examples of FIPS 180-4, the head of block 957,382, 20 random messages | 0 wrong |
| netlist after synthesis, and netlist of the finished layout, the same 2,194 rounds | 0 wrong |
| design rules, checked by two programs (Magic, KLayout) | 0 errors |
| layout against netlist (Netgen) | 0 differences |
| antennas | 0 violations |
| clock of 15 ns, typical corner (25 °C, 1.80 V) | met, 5.54 ns to spare |
| clock of 15 ns, fast corner (−40 °C, 1.95 V) | met, 8.02 ns to spare |
| clock of 15 ns, slow corner (100 °C, 1.60 V) | **not met**, 0.87 ns too late; 14 signals rise too slowly |
| hold times, at all corners | met |

So it is **not** clean at every corner: when hot and at low voltage this round needs a clock of about 15.9 ns. If you can mend that, please show me: open an issue. The times are the worst of three estimates of the wires. All of it stands in [`result/metrics.json`](result/metrics.json); `python3 tools/report.py` puts it into words. The simulation of the cells knows their logic and not their delays.

## Do it all again

Every step runs in the public container of [LibreLane](https://github.com/librelane/librelane) 3.1.0. You need Docker, about 8 GB of disk and 6 GB of memory. On Windows, use WSL.

| Step | What it does | Time |
|---|---|---|
| `./run.sh kit` | fetches the open process kit SKY130 into `kit/` | depends on your line |
| `./run.sh rtl` | tests the Verilog; `rtl quick` tests single rounds only | minutes; seconds |
| `./run.sh synth` | turns the Verilog into cells (Yosys) | seconds |
| `./run.sh gates` | tests the cells (Icarus Verilog) | seconds |
| `./run.sh layout` | places and wires them, checks rules, netlist, antennas and timing, tests the finished circuit | a quarter of an hour on four processor cores |
| `./run.sh compare` | compares your layout with the one in `result/` | a second |
| `./run.sh values` | writes down every wire during the last hash of block 957,382, for [GTKWave](https://gtkwave.sourceforge.net/); a finished one is `result/values.vcd.gz` | seconds |

`./run.sh all` does one after the other. Near the end of `layout` LibreLane reports an error: that is the slow corner of the table above, and it is expected. On an ARM64 computer the places of the cells, the wires and the netlist came out the same as in `result/`, letter by letter. The GDS file carries the time of its making, so its bytes differ.

## What is in the folders

| Folder | What |
|---|---|
| [`rtl/`](rtl) | the Verilog. `parts.v`: adders, sigma, choose, majority, 68 lines. `sha256_round.v`: the round, 45 lines. `sha256_unrolled.v`: 64 rounds in a row with the words of the message, only for the test |
| [`test/`](test) | known values and tests |
| [`synth/`](synth) | from Verilog to cells |
| [`layout/`](layout) | the settings of the layout, and the order of the pins |
| [`result/`](result) | the finished layout: GDS, DEF, LEF, netlist, all measures, the value of every wire |
| [`tools/`](tools) | the check in plain Python, the report, the comparison, the map |

## How the round is built

Six carry-save adders turn all the numbers that have to be added into two at a time, and only then two final adders let the carries travel. Rotations cost nothing: they are wires that lead elsewhere. There is no multiplier, because SHA-256 has none. 256 flip-flops hold the state for the next round.

One bit is one cell where one would hope for it: 32 `xor3` for each big sigma, 32 `mux2` for *choose*, 32 `maj3` for *majority*. Synthesis gives 967 cells. The layout tool adds the rest: 3 more cells for fixed zeros, 34 for the clock, 642 buffers and antenna diodes, and 2,167 taps, capacitors and fillers that tie the wells, calm the supply and close the rows.

What a chip needs beside this: 64 rounds in a row, twice, the words of the message, a counter, a comparison, control, and a way in and out.

## Help to draw the rest

Faster adders, a better slow corner, cells that work at a low voltage, a layout of all 64 rounds, a test on a shared wafer run: open an issue, or [pull up a chair](https://satsmith.pages.dev/chip/). Please bring only what may be open.

## Licence

Copyright 2026 SatSmith. My files are under the [CERN Open Hardware Licence Version 2, Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0): use them, change them, make them, sell what you make, and pass your changes on under the same licence. The cells inside the layout come from the SKY130 kit and stay under the [Apache License 2.0](LICENSES/Apache-2.0.txt). [NOTICE.md](NOTICE.md) says which is which. Everything comes as it is, without any warranty.

Made by [SatSmith](https://github.com/satsmith).
