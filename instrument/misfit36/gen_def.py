#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Pin template of the MISFIT-36 core (two readers and the calibrator), from the Tiny Tapeout 1x2 template: the tile pins on the top edge, and on the bottom edge
(metal 2) the 15 pins of the XC-19 slot wrapper (as in MISFIT-04, wrapper origin x = 20.0) plus reader 2's: six above the top pins
of reader2_macro and seven seat lines to its left, 0.92 um apart, taken down beside the macro. The macro origin x = OXM = 108.39 puts its
VPWR and VGND straps (local x 26.5 and 29.8) exactly under the core straps at x = 134.89 and 138.19.
Usage: gen_def.py <tt_block_1x2_pg.def> <out.def> [rows]     rows = height of the block in standard-cell rows (default 32)"""
import sys
OX, OXM = 20.0, 108.39
PINS = [("s0_xa", "INPUT", OX - 9.225), ("s0_sa2b", "OUTPUT", OX - 7.175), ("s0_sa1b", "OUTPUT", OX - 5.775), ("s0_refa", "OUTPUT", OX - 5.075),
        ("s0_sa0b", "OUTPUT", OX - 4.375), ("s0_c1", "OUTPUT", OX + 3.335), ("s0_vbias", "OUTPUT", OX + 5.735), ("s0_duta", "OUTPUT", OX + 19.16),
        ("s0_prea", "OUTPUT", OX + 20.05), ("s0_dutb", "OUTPUT", OX + 22.16), ("s0_preb", "OUTPUT", OX + 23.05), ("s0_sb0b", "OUTPUT", OX + 35.375),
        ("s0_refb", "OUTPUT", OX + 36.075), ("s0_sb1b", "OUTPUT", OX + 36.775), ("s0_xb", "INPUT", OX + 40.225)]
PINS += [("s1_en", "OUTPUT", OXM + 9.43), ("s1_pre", "OUTPUT", OXM + 12.19), ("s1_src0", "OUTPUT", OXM + 14.95), ("s1_src1", "OUTPUT", OXM + 17.71),
         ("s1_xa", "INPUT", OXM + 30.59), ("s1_xb", "INPUT", OXM + 33.35)]
PINS += [(f"sel{k}", "OUTPUT", OXM - 3.0 - 0.92 * k) for k in range(7)]
# the calibrator's six phase lines continue the same comb to the left; each seat's p1 and p1b are neighbours
PINS += [(n, "OUTPUT", OXM - 3.0 - 0.92 * (7 + j)) for j, n in enumerate(("c0_p1", "c0_p1b", "c0_p2", "c1_p1", "c1_p1b", "c1_p2"))]
if __name__ == "__main__":
    ROWS = int(sys.argv[3]) if len(sys.argv) > 3 else 32; H = ROWS * 2720
    s = open(sys.argv[1]).read()
    s = s.replace("DESIGN tt_um_template ;", "DESIGN misfit36_core ;")
    s = s.replace("DIEAREA ( 0 0 ) ( 161000 225760 ) ;", f"DIEAREA ( 0 0 ) ( 161000 {H} ) ;")
    assert s.count(" 225260 ) N ;") == 43
    s = s.replace(" 225260 ) N ;", f" {H - 500} ) N ;")
    extra = "".join(f"""    - {n} + NET {n} + DIRECTION {d} + USE SIGNAL
      + PORT
        + LAYER met2 ( -70 -500 ) ( 70 500 )
        + PLACED ( {int(round(x * 1000))} 500 ) N ;
""" for n, d, x in PINS)
    s = s.replace("PINS 43 ;\n", f"PINS {43 + len(PINS)} ;\n" + extra)
    s = s.replace("NETS 43 ;\n", f"NETS {43 + len(PINS)} ;\n" + "".join(f"    - {n} ( PIN {n} ) + USE SIGNAL ;\n" for n, _, _ in PINS))
    open(sys.argv[2], "w").write(s)
