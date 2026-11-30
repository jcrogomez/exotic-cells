// SPDX-License-Identifier: Apache-2.0
// Gate-level test top of MISFIT-35: the placed block (gate netlist of misfit33_core from the MISFIT-34 run) with reader 2's wrapper and the behavioural loop on
// slot 1. Slot 0's macro is absent: its two outputs are held low and its 13 gate lines are only watched. Simulation only.
`timescale 1ns/1ps
`default_nettype none
module tb_misfit33 (   // same name as the RTL test top so test_reader2.py runs unchanged
  input  wire [7:0] ui_in,
  output wire [7:0] uo_out,
  input  wire [7:0] uio_in,
  output wire [7:0] uio_out,
  output wire [7:0] uio_oe,
  input  wire       ena,
  input  wire       clk,
  input  wire       rst_n
);
  wire [12:0] s0;
  wire s1_en, s1_pre, s1_src0, s1_src1, s1_xa, s1_xb, prenh, prenl;
  wire [6:0] sel;
  misfit33_core u_core (.ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in), .uio_out(uio_out), .uio_oe(uio_oe), .ena(ena), .clk(clk),
    .rst_n(rst_n), .s0_prea(s0[0]), .s0_preb(s0[1]), .s0_vbias(s0[2]), .s0_c1(s0[3]), .s0_duta(s0[4]), .s0_dutb(s0[5]),
    .s0_refa(s0[6]), .s0_refb(s0[7]), .s0_sa0b(s0[8]), .s0_sa1b(s0[9]), .s0_sa2b(s0[10]), .s0_sb0b(s0[11]), .s0_sb1b(s0[12]),
    .s0_xa(1'b0), .s0_xb(1'b0), .s1_en(s1_en), .s1_pre(s1_pre), .s1_src0(s1_src0), .s1_src1(s1_src1), .s1_xa(s1_xa), .s1_xb(s1_xb),
`ifdef MUTGL
    .sel0(sel[1]), .sel1(sel[0]),          // mutant for the test: two seat lines swapped outside the block
`else
    .sel0(sel[0]), .sel1(sel[1]),
`endif
    .sel2(sel[2]), .sel3(sel[3]), .sel4(sel[4]), .sel5(sel[5]), .sel6(sel[6]));
  reader2_slot u_r2 (.en(s1_en), .pre(s1_pre), .src({s1_src1, s1_src0}), .xa(s1_xa), .xb(s1_xb), .x(1'b0), .prenh(prenh), .prenl(prenl));
endmodule
`default_nettype wire
