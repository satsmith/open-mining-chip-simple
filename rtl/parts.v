// The small parts of SHA-256 (FIPS 180-4). There is no multiplier in it:
// only rotations, exclusive-or, choose, majority and addition.

// One full adder: three bits of the same weight become a sum and a carry.
module full_adder (input a, input b, input c, output sum, output carry);
  assign sum   = a ^ b ^ c;
  assign carry = (a & b) | (a & c) | (b & c);
endmodule

// Carry-save adder: three numbers become two, and no carry travels.
module carry_save (input [31:0] x, input [31:0] y, input [31:0] z,
                   output [31:0] sum, output [31:0] carry);
  wire [31:0] c;
  full_adder fa [31:0] (.a(x), .b(y), .c(z), .sum(sum), .carry(c));
  assign carry = {c[30:0], 1'b0};              // a carry weighs twice as much
endmodule

// The last addition: two numbers become one. All carries are known after
// five steps (parallel prefix adder of Sklansky).
module final_adder (input [31:0] x, input [31:0] y, output [31:0] sum);
  wire [31:0] g [0:5];                         // a carry is born in this span
  wire [31:0] p [0:5];                         // a carry passes this span
  assign g[0] = x & y;
  assign p[0] = x ^ y;
  genvar step, i;
  generate
    for (step = 0; step < 5; step = step + 1) begin : prefix
      for (i = 0; i < 32; i = i + 1) begin : bits
        if ((i >> step) & 1) begin : join_spans
          localparam LOW = ((i >> step) << step) - 1;
          assign g[step+1][i] = g[step][i] | (p[step][i] & g[step][LOW]);
          assign p[step+1][i] = p[step][i] & p[step][LOW];
        end else begin : keep_span
          assign g[step+1][i] = g[step][i];
          assign p[step+1][i] = p[step][i];
        end
      end
    end
  endgenerate
  assign sum = p[0] ^ {g[5][30:0], 1'b0};
endmodule

// Rotations cost nothing in a chip: they are wires that lead elsewhere.
module big_sigma0 (input [31:0] x, output [31:0] y);
  assign y = {x[1:0], x[31:2]} ^ {x[12:0], x[31:13]} ^ {x[21:0], x[31:22]};
endmodule

module big_sigma1 (input [31:0] x, output [31:0] y);
  assign y = {x[5:0], x[31:6]} ^ {x[10:0], x[31:11]} ^ {x[24:0], x[31:25]};
endmodule

module small_sigma0 (input [31:0] x, output [31:0] y);
  assign y = {x[6:0], x[31:7]} ^ {x[17:0], x[31:18]} ^ (x >> 3);
endmodule

module small_sigma1 (input [31:0] x, output [31:0] y);
  assign y = {x[16:0], x[31:17]} ^ {x[18:0], x[31:19]} ^ (x >> 10);
endmodule

// Choose: each bit of x picks the bit of y or the bit of z.
module choose (input [31:0] x, input [31:0] y, input [31:0] z, output [31:0] out);
  assign out = (x & y) | (~x & z);
endmodule

// Majority: at least two of the three bits are one.
module majority (input [31:0] x, input [31:0] y, input [31:0] z, output [31:0] out);
  assign out = (x & y) | (x & z) | (y & z);
endmodule
