# Notice

## Made here

Copyright 2026 SatSmith.

Everything in `rtl/`, `test/`, `synth/`, `layout/`, `tools/`, the picture `pictures/cells.svg`, and the placing and wiring in `result/` is the work of SatSmith (https://github.com/satsmith).
Licence: CERN Open Hardware Licence Version 2 - Strongly Reciprocal (SPDX: CERN-OHL-S-2.0), full text in `LICENSE`.
Source location: https://github.com/satsmith/open-mining-chip-simple

If you make or pass on something that is based on these files, the licence asks you to keep this notice and to offer your source in the same way.

## From others

**SkyWater SKY130 process design kit**, library `sky130_fd_sc_hd`. Copyright 2020 The SkyWater PDK Authors, https://github.com/google/skywater-pdk, as built by open_pdks, version 18519922fbe66f4bb44388c662ab9bb1daa19f53. Licensed under the Apache License, Version 2.0, full text in `LICENSES/Apache-2.0.txt`.
The shapes of its cells are part of `result/sha256_round.gds.gz` and `pictures/layout.png`; names of its cells and layers stand in the other files of `result/`. The cells were not changed. They were placed and wired around the circuit of this repository. The kit itself is not in this repository: `./run.sh kit` fetches it.

**SHA-256**: Secure Hash Standard, FIPS 180-4, National Institute of Standards and Technology. The two example messages in `test/vectors.py` come from its examples.

**Block 957,382** of the bitcoin chain: public record.

## Tools

They made or checked the files, and nothing of them is in this repository: LibreLane 3.1.0, Yosys 0.72, OpenROAD 26.4, OpenSTA, Magic 8.3, KLayout 0.30, Netgen 1.5, Icarus Verilog 13.0. Thanks to everybody who keeps them open.

## No warranty

The design has never been made. It is provided "as is", without any express or implied warranty; see sections 6.1 and 6.2 of the CERN-OHL-S v2 in `LICENSE`.
