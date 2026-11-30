// SPDX-License-Identifier: Apache-2.0
// MISFIT-33: the digital core with two readers. Slot 0 goes through the E7 decoder to the hand-drawn XC-19 slot macro, as in
// MISFIT-04. Slot 1 goes straight to reader 2 (reader2_macro), which obeys the slot contract itself (en, pre, src, xa, xb).
// Seat selection for reader 2's matrix: register 0x10 (bit 6 = a seat is selected, bits 5:0 = which); one line per seat,
// high only while slot 1 is enabled, so a disarmed or disabled reader has every seat open. Seven seats are brought out.
// Pins: as rtl/tt_um_misfit.v, plus uio[5] = address bit 4 (it was unused; held low, the register map is the old one).
// Slots 2 and 3 are tied off.
`default_nettype none
module misfit33_core (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n,
    output wire       s0_prea, s0_preb, s0_vbias, s0_c1, s0_duta, s0_dutb, s0_refa, s0_refb,
    output wire       s0_sa0b, s0_sa1b, s0_sa2b, s0_sb0b, s0_sb1b,
    input  wire       s0_xa,
    input  wire       s0_xb,
    output wire       s1_en, s1_pre, s1_src0, s1_src1,
    input  wire       s1_xa,
    input  wire       s1_xb,
    output wire       sel0, sel1, sel2, sel3, sel4, sel5, sel6
);
    wire [3:0] slot_en, slot_pre;
    wire [7:0] slot_src;
    wire [6:0] seat;
    wire busy, done;
    misfit_core #(.N(4)) u_core (
        .clk(clk), .rst_n(rst_n),
        .addr({uio_in[5], uio_in[3:0]}), .wr(uio_in[4]), .wdata(ui_in), .rdata(uo_out), .busy(busy), .done(done), .seat(seat),
        .slot_en(slot_en), .slot_pre(slot_pre), .slot_src(slot_src),
        .slot_xa({2'b00, s1_xa, s0_xa}), .slot_xb({2'b00, s1_xb, s0_xb}));
    e7_decoder u_dec (
        .en(slot_en[0]), .pre(slot_pre[0]), .src(slot_src[1:0]),
        .prea(s0_prea), .preb(s0_preb), .vbias(s0_vbias), .c1(s0_c1), .duta(s0_duta), .dutb(s0_dutb),
        .refa(s0_refa), .refb(s0_refb), .sa0b(s0_sa0b), .sa1b(s0_sa1b), .sa2b(s0_sa2b), .sb0b(s0_sb0b), .sb1b(s0_sb1b));
    assign s1_en = slot_en[1];
    assign s1_pre = slot_pre[1];
    assign {s1_src1, s1_src0} = slot_src[3:2];
    wire pick = seat[6] & slot_en[1];
`ifdef MUT33
    wire [5:0] which = seat[5:0] + 6'd1;          // mutant for the test: every seat line answers to its neighbour's number
`else
    wire [5:0] which = seat[5:0];
`endif
    assign sel0 = pick & (which == 6'd0);
    assign sel1 = pick & (which == 6'd1);
    assign sel2 = pick & (which == 6'd2);
    assign sel3 = pick & (which == 6'd3);
    assign sel4 = pick & (which == 6'd4);
    assign sel5 = pick & (which == 6'd5);
    assign sel6 = pick & (which == 6'd6);
    assign uio_out = {busy, done, 6'b0};
    assign uio_oe  = 8'b1100_0000;
    wire _unused = &{ena, uio_in[7:6], slot_en[3:2], slot_pre[3:2], slot_src[7:4], 1'b0};
endmodule
`default_nettype wire
