// SPDX-License-Identifier: Apache-2.0
// MISFIT-36: the calibrator's phase generator of MISFIT-32, written cell by cell so the flow places exactly these cells.
// Two NOR gates, each fed back from the other through a delay cell: a phase can rise only after the other, delayed, has fallen.
// en low: p1 = 0, p1b = 1, p2 = 1 (the seat's island is held at ground and cut from the node).
`default_nettype none
module phasegen (input wire ck, input wire en, output wire p1, output wire p1b, output wire p2);
    wire ckg, ckb, p1d, p2d;
    sky130_fd_sc_hd__and2_1        u_and (.A(ck), .B(en), .X(ckg));
    sky130_fd_sc_hd__inv_1         u_inv (.A(ckg), .Y(ckb));
    sky130_fd_sc_hd__nor2_1        u_n1  (.A(ckb), .B(p2d), .Y(p1));
    sky130_fd_sc_hd__nor2_1        u_n2  (.A(ckg), .B(p1d), .Y(p2));
    sky130_fd_sc_hd__dlygate4sd3_1 u_d1  (.A(p1), .X(p1d));
    sky130_fd_sc_hd__dlygate4sd3_1 u_d2  (.A(p2), .X(p2d));
    sky130_fd_sc_hd__inv_1         u_i1  (.A(p1), .Y(p1b));
endmodule
`default_nettype wire
