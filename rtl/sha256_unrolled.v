// All 64 rounds in a row, as in a mining chip: a new block of 64 bytes can
// enter with every clock, its result leaves 65 clocks later.
// Used to test the round on real messages; only the round has a layout.
module sha256_unrolled (
  input              clk,
  input      [255:0] h_in,                     // state before this block
  input      [511:0] block,                    // 16 words, first word on top
  output reg [255:0] h_out                     // state after this block
);
  wire [2047:0] K = {
    256'h428a2f98_71374491_b5c0fbcf_e9b5dba5_3956c25b_59f111f1_923f82a4_ab1c5ed5,
    256'hd807aa98_12835b01_243185be_550c7dc3_72be5d74_80deb1fe_9bdc06a7_c19bf174,
    256'he49b69c1_efbe4786_0fc19dc6_240ca1cc_2de92c6f_4a7484aa_5cb0a9dc_76f988da,
    256'h983e5152_a831c66d_b00327c8_bf597fc7_c6e00bf3_d5a79147_06ca6351_14292967,
    256'h27b70a85_2e1b2138_4d2c6dfc_53380d13_650a7354_766a0abb_81c2c92e_92722c85,
    256'ha2bfe8a1_a81a664b_c24b8b70_c76c51a3_d192e819_d6990624_f40e3585_106aa070,
    256'h19a4c116_1e376c08_2748774c_34b0bcb5_391c0cb3_4ed8aa4a_5b9cca4f_682e6ff3,
    256'h748f82ee_78a5636f_84c87814_8cc70208_90befffa_a4506ceb_bef9a3f7_c67178f2 };

  wire [255:0] state [0:64];
  wire [511:0] words [0:64];                   // the next 16 words of the message
  wire [255:0] start [0:64];                   // h_in travels along
  assign state[0] = h_in;
  assign words[0] = block;
  assign start[0] = h_in;

  genvar r;
  generate
    for (r = 0; r < 64; r = r + 1) begin : rounds
      wire [31:0] w0  = words[r][511:480], w1  = words[r][479:448];
      wire [31:0] w9  = words[r][223:192], w14 = words[r][63:32];
      wire [31:0] t0, t1, x1, y1, x2, y2, w_new;
      small_sigma0 u_t0 (w1, t0);
      small_sigma1 u_t1 (w14, t1);
      carry_save   u_c1 (w0, t0, w9, x1, y1);
      carry_save   u_c2 (x1, y1, t1, x2, y2);
      final_adder  u_w  (x2, y2, w_new);
      reg [511:0] words_q;
      reg [255:0] start_q;
      always @(posedge clk) begin
        words_q <= {words[r][479:0], w_new};
        start_q <= start[r];
      end
      assign words[r+1] = words_q;
      assign start[r+1] = start_q;
      wire [31:0] a, b, c, d, e, f, g, h;
      assign {a, b, c, d, e, f, g, h} = state[r];
      sha256_round u_round (.clk(clk),
        .a(a), .b(b), .c(c), .d(d), .e(e), .f(f), .g(g), .h(h),
        .k(K[2047 - 32*r -: 32]), .w(w0),
        .a_next(state[r+1][255:224]), .b_next(state[r+1][223:192]),
        .c_next(state[r+1][191:160]), .d_next(state[r+1][159:128]),
        .e_next(state[r+1][127:96]),  .f_next(state[r+1][95:64]),
        .g_next(state[r+1][63:32]),   .h_next(state[r+1][31:0]));
    end
  endgenerate

  // the state from before is added to the state after the last round
  genvar i;
  generate
    for (i = 0; i < 8; i = i + 1) begin : last
      wire [31:0] s;
      final_adder u_add (state[64][32*i +: 32], start[64][32*i +: 32], s);
      always @(posedge clk) h_out[32*i +: 32] <= s;
    end
  endgenerate
endmodule
