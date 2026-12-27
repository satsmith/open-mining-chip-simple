// One round of SHA-256. A hash of 64 bytes takes 64 of them;
// a block header is hashed twice.
module sha256_round (
  input             clk,
  input      [31:0] a, b, c, d, e, f, g, h,    // the state
  input      [31:0] k,                         // the constant of this round
  input      [31:0] w,                         // the word of the message
  output reg [31:0] a_next, b_next, c_next, d_next,
  output reg [31:0] e_next, f_next, g_next, h_next
);
  wire [31:0] sig0, sig1, ch, maj;
  big_sigma1 u_sigma1 (e, sig1);
  choose     u_choose (e, f, g, ch);
  big_sigma0 u_sigma0 (a, sig0);
  majority   u_major  (a, b, c, maj);

  // h + sig1 + ch + k + w: five numbers become two
  wire [31:0] s1, c1, s2, c2, s3, c3;
  carry_save u_csa1 (h,  sig1, ch, s1, c1);
  carry_save u_csa2 (s1, c1,   k,  s2, c2);
  carry_save u_csa3 (s2, c2,   w,  s3, c3);

  // plus d: the new e
  wire [31:0] s4, c4, new_e;
  carry_save  u_csa4  (s3, c3, d, s4, c4);
  final_adder u_add_e (s4, c4, new_e);

  // plus sig0 and maj: the new a
  wire [31:0] s5, c5, s6, c6, new_a;
  carry_save  u_csa5  (s3, c3, sig0, s5, c5);
  carry_save  u_csa6  (s5, c5, maj,  s6, c6);
  final_adder u_add_a (s6, c6, new_a);

  // 256 flip-flops hold the state for the next round
  always @(posedge clk) begin
    a_next <= new_a;
    b_next <= a;
    c_next <= b;
    d_next <= c;
    e_next <= new_e;
    f_next <= e;
    g_next <= f;
    h_next <= g;
  end
endmodule
