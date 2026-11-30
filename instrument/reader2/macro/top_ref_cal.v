// SPDX-License-Identifier: Apache-2.0
// LVS reference of reader2c_macro: the reader 2 unit, one seat matrix (xc20w) and the calibration seats (r2cal) on its node.
module reader2c_macro (inout VPWR, inout VGND, input en, input pre, input [1:0] src, output xa, output xb,
                       input SEL0, input SEL1, input SEL2, input SEL3, input SEL4, input SEL5, input SEL6,
                       input P1_0, input P1B_0, input P2_0, input P1_1, input P1B_1, input P2_1);
    wire x;
    reader2_unit u_r (.VPWR(VPWR), .VGND(VGND), .en(en), .pre(pre), .src(src), .xa(xa), .xb(xb), .x(x));
    xc20w u_m (.X(x), .GND(VGND), .SEL0(SEL0), .SEL1(SEL1), .SEL2(SEL2), .SEL3(SEL3), .SEL4(SEL4), .SEL5(SEL5), .SEL6(SEL6));
    r2cal u_c (.X(x), .VDD(VPWR), .GND(VGND), .P1_0(P1_0), .P1B_0(P1B_0), .P2_0(P2_0), .P1_1(P1_1), .P1B_1(P1B_1), .P2_1(P2_1));
endmodule
