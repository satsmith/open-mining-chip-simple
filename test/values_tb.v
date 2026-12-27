// Writes down every wire of the circuit in the 64 rounds of the last hash of block 957,382.
`timescale 1ns/1ps
`include "sizes.vh"
module values_tb;
  reg [575:0] v [0:`ROUNDS-1];
  reg clk = 0; always #10 clk = ~clk;
  reg [255:0] s; reg [31:0] k, w; wire [255:0] n;
  sha256_round dut (.clk(clk),
    .a(s[255:224]), .b(s[223:192]), .c(s[191:160]), .d(s[159:128]),
    .e(s[127:96]),  .f(s[95:64]),   .g(s[63:32]),   .h(s[31:0]), .k(k), .w(w),
    .a_next(n[255:224]), .b_next(n[223:192]), .c_next(n[191:160]), .d_next(n[159:128]),
    .e_next(n[127:96]),  .f_next(n[95:64]),   .g_next(n[63:32]),   .h_next(n[31:0]));
  integer i;
  initial begin
    $readmemh("rounds.hex", v); $dumpfile("values.vcd"); $dumpvars(1, dut);
    for (i = 128; i < 192; i = i + 1) begin
      @(negedge clk) {s, k, w} = v[i][575:256];
      @(posedge clk) #5 if (n !== v[i][255:0]) $display("wrong in round %0d", i);
    end
    $display("last state %h", n); $finish(0);
  end
endmodule
