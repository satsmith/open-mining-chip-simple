// All 64 rounds against known values: a new block with every clock.
`timescale 1ns/1ps
`include "sizes.vh"
module unrolled_tb;
  reg [1023:0] v [0:`BLOCKS-1];
  reg clk = 0; always #10 clk = ~clk;
  reg [255:0] h; reg [511:0] m; wire [255:0] n;
  sha256_unrolled dut (clk, h, m, n);
  integer i, bad = 0;
  initial begin
    $readmemh("blocks.hex", v);
    for (i = 0; i < `BLOCKS + 65; i = i + 1) begin
      @(negedge clk);
      if (i >= 65 && n !== v[i-65][255:0]) bad = bad + 1;
      if (i < `BLOCKS) {h, m} = v[i][1023:256];
      if (i == 65 + 5) $display("block 957,382, last byte of the hash first: %h", n);
    end
    $display("%0d blocks of 64 bytes, %0d wrong", `BLOCKS, bad); $finish(0);
  end
endmodule
