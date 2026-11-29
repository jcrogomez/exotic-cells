// SPDX-License-Identifier: Apache-2.0
// LVS reference of reader2_macro: the reader 2 unit and one seat matrix (xc20w) on its node. x is internal.
module reader2_macro (inout VPWR, inout VGND, input en, input pre, input [1:0] src, output xa, output xb,
                      input SEL0, input SEL1, input SEL2, input SEL3, input SEL4, input SEL5, input SEL6);
    wire x;
    reader2_unit u_r (.VPWR(VPWR), .VGND(VGND), .en(en), .pre(pre), .src(src), .xa(xa), .xb(xb), .x(x));
    xc20w u_m (.X(x), .GND(VGND), .SEL0(SEL0), .SEL1(SEL1), .SEL2(SEL2), .SEL3(SEL3), .SEL4(SEL4), .SEL5(SEL5), .SEL6(SEL6));
endmodule
