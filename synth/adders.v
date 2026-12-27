// Which cell of the library stands for our full_adder.
module full_adder (input a, input b, input c, output sum, output carry);
  parameter _TECHMAP_CONSTMSK_a_ = 0; parameter _TECHMAP_CONSTVAL_a_ = 0;
  parameter _TECHMAP_CONSTMSK_b_ = 0; parameter _TECHMAP_CONSTVAL_b_ = 0;
  parameter _TECHMAP_CONSTMSK_c_ = 0; parameter _TECHMAP_CONSTVAL_c_ = 0;
  generate                                     // one input is always 0: a half adder is enough
    if (_TECHMAP_CONSTMSK_c_ && !_TECHMAP_CONSTVAL_c_)
      sky130_fd_sc_hd__ha_1 _TECHMAP_REPLACE_ (.A(a), .B(b), .SUM(sum), .COUT(carry));
    else if (_TECHMAP_CONSTMSK_b_ && !_TECHMAP_CONSTVAL_b_)
      sky130_fd_sc_hd__ha_1 _TECHMAP_REPLACE_ (.A(a), .B(c), .SUM(sum), .COUT(carry));
    else if (_TECHMAP_CONSTMSK_a_ && !_TECHMAP_CONSTVAL_a_)
      sky130_fd_sc_hd__ha_1 _TECHMAP_REPLACE_ (.A(b), .B(c), .SUM(sum), .COUT(carry));
    else
      sky130_fd_sc_hd__fa_1 _TECHMAP_REPLACE_ (.A(a), .B(b), .CIN(c), .SUM(sum), .COUT(carry));
  endgenerate
endmodule
