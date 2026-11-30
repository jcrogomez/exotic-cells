// SPDX-License-Identifier: Apache-2.0
// Reference netlist of the MISFIT-36 tile: the hardened core with two readers and the calibrator's clock, the XC-19 slot wrapper
// and reader2c_macro (reader 2, 7 seats, 2 calibration seats).
// DUMMYB (mirror track of SA2B on side B of the wrapper) is tied to VPWR, as in MISFIT-04.
module tt_um_misfit36 (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n,
    inout  wire       VPWR,
    inout  wire       VGND
);
    wire prea, preb, vbias, c1, duta, dutb, refa, refb, sa0b, sa1b, sa2b, sb0b, sb1b, xa, xb;
    wire r2_en, r2_pre, r2_xa, r2_xb;
    wire [1:0] r2_src;
    wire [6:0] sel;
    wire c0_p1, c0_p1b, c0_p2, c1_p1, c1_p1b, c1_p2;
    misfit36_core u_core (.ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in), .uio_out(uio_out), .uio_oe(uio_oe),
        .ena(ena), .clk(clk), .rst_n(rst_n), .s0_prea(prea), .s0_preb(preb), .s0_vbias(vbias), .s0_c1(c1), .s0_duta(duta),
        .s0_dutb(dutb), .s0_refa(refa), .s0_refb(refb), .s0_sa0b(sa0b), .s0_sa1b(sa1b), .s0_sa2b(sa2b), .s0_sb0b(sb0b),
        .s0_sb1b(sb1b), .s0_xa(xa), .s0_xb(xb), .s1_en(r2_en), .s1_pre(r2_pre), .s1_src0(r2_src[0]), .s1_src1(r2_src[1]),
        .s1_xa(r2_xa), .s1_xb(r2_xb), .sel0(sel[0]), .sel1(sel[1]), .sel2(sel[2]), .sel3(sel[3]), .sel4(sel[4]), .sel5(sel[5]),
        .sel6(sel[6]), .c0_p1(c0_p1), .c0_p1b(c0_p1b), .c0_p2(c0_p2), .c1_p1(c1_p1), .c1_p1b(c1_p1b), .c1_p2(c1_p2), .VPWR(VPWR), .VGND(VGND));
    xc19_slot_w u_slot (.XA_OUT(xa), .SA2B(sa2b), .SA1B(sa1b), .REFA(refa), .SA0B(sa0b), .C1(c1), .VBIAS(vbias), .DUTA(duta),
        .PREA(prea), .DUTB(dutb), .PREB(preb), .SB0B(sb0b), .REFB(refb), .SB1B(sb1b), .XB_OUT(xb), .DUMMYB(VPWR),
        .VDD(VPWR), .GND(VGND));
    reader2c_macro u_r2 (.VPWR(VPWR), .VGND(VGND), .en(r2_en), .pre(r2_pre), .src(r2_src), .xa(r2_xa), .xb(r2_xb),
        .SEL0(sel[0]), .SEL1(sel[1]), .SEL2(sel[2]), .SEL3(sel[3]), .SEL4(sel[4]), .SEL5(sel[5]), .SEL6(sel[6]),
        .P1_0(c0_p1), .P1B_0(c0_p1b), .P2_0(c0_p2), .P1_1(c1_p1), .P1B_1(c1_p1b), .P2_1(c1_p2));
endmodule
