#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Magic script that assembles the MISFIT-36 tile (1x2): the hardened core with two readers and the calibrator's clock on top, the
XC-19 slot wrapper below it as in MISFIT-04, and reader2c_macro (reader 2 + 7 seats + the two calibration seats). Same geometry as
misfit34/gen_assemble.py, plus six phase lines that continue the comb of seat lines down beside the macro and under it.
  reader 2: six metal-2 stubs from the core's bottom pins straight down to the macro's top pins; the core's VPWR and VGND straps at
            x = 134.89 and 138.19 continue down onto the macro's own straps (same x by construction, see gen_def.py);
            seven seat lines: metal 2 down beside the macro, metal 3 under it, metal 2 up into the SEL pins on its bottom edge.
Usage: gen_assemble.py <tt_block_1x2_pg.def> <core.lef> <reader2c_macro.lef> <out.tcl> [variant] [rows of the core, default 36]
Variants (mutants): noGND2 (the VGND strap is not continued onto the macro), noVDD2 (same for VPWR), selcruz (two seat lines
swapped under the macro), noGND1 (MISFIT-04's S2: the wrapper's GND pad not joined), noEN (reader 2's en stub missing), selabierto (seat line 4 without its via under the macro),
fasecruz (p1 and p2 of calibration seat 1 swapped under the macro), fasecorta (c0_p1b stops short of the macro)."""
import re, sys
import gen_def as G
tdef, clef, mlef, out = sys.argv[1:5]; V = sys.argv[5] if len(sys.argv) > 5 else "ok"; ROWS = int(sys.argv[6]) if len(sys.argv) > 6 else 36
TOP, CORE, CH, MAC = "tt_um_misfit36", "misfit36_core", ROWS * 2.72, "reader2c_macro"
CY = 225.76 - CH; DY = CY - 138.72                      # the MISFIT-04 geometry of slot 0, moved down by DY
OX, OY, Y_STRAP = G.OX, 123.845 + DY, 127.40 + DY
OXM, GAP, MH = G.OXM, 4.0, 64.24; OYM = CY - GAP - MH     # reader2_macro origin
pins = re.findall(r"- (\S+) \+ NET \S+ \+ DIRECTION (\w+).*?PLACED \( (\d+) (\d+) \)", open(tdef).read(), re.S); assert len(pins) == 43
def lefpins(p):
    t = open(p).read(); return {n: [tuple(map(float, m)) for m in re.findall(r"RECT (\S+) (\S+) (\S+) (\S+) ;", b)] for n, b in re.findall(r"PIN (\S+)\n(.*?)END \1", t, re.S)}
cp, mp = lefpins(clef), lefpins(mlef); vp, vg = cp["VPWR"], cp["VGND"]
L = []
def r(layer, x0, y0, x1, y1): L.append(f"box {min(x0,x1):.3f}um {min(y0,y1):.3f}um {max(x0,x1):.3f}um {max(y0,y1):.3f}um ; paint {layer}")
def pin(name, layer, x0, y0, x1, y1, cls, use):
    L.append(f"box {x0:.3f}um {y0:.3f}um {x1:.3f}um {y1:.3f}um ; label {{{name}}} FreeSans 40 0 0 0 c {layer} ; port make ; port class {cls} ; port use {use}")
def v2(x, y): r("via2", x - 0.14, y - 0.14, x + 0.14, y + 0.14); r("metal2", x - 0.19, y - 0.23, x + 0.19, y + 0.23); r("metal3", x - 0.20, y - 0.20, x + 0.20, y + 0.20)
L += ["drc off", "gds readonly true", "gds rescale false", f"gds read {CORE}.gds", f"gds read {MAC}.gds", "gds readonly false", "gds read xc19_slot_w.gds",
      f"cellname create {TOP}", f"load {TOP}", f"box 0um {CY}um 0um {CY}um", f"getcell {CORE}",
      f"box {OX}um {OY}um {OX}um {OY}um", "getcell xc19_slot_w child 0 0", f"box {OXM}um {OYM}um {OXM}um {OYM}um", f"getcell {MAC} child 0 0"]
# ---- supply: as MISFIT-04 for slot 0; two more straps come down for reader 2
gx, px, PX, GX = 60.45, 57.15, 96.02, 99.32; XV2, XG2 = OXM + 26.5, OXM + 29.8
assert any(abs(s[0] - XV2) < 1e-6 for s in vp) and any(abs(s[0] - XG2) < 1e-6 for s in vg), (XV2, XG2, vp, vg)
ms = {n: [s for s in mp[n]] for n in ("VPWR", "VGND")}; YM = OYM + 18.0 + 43.76 - 1.5        # 1.5 um of overlap with the macro's straps (block straps end at local y 43.76, block at macro y 18)
for x0, y0, x1, y1 in vp + vg:
    if abs(x0 - PX) < 1e-6 or abs(x0 - GX) < 1e-6: yb = 5.0                       # full-height pin straps (Tiny Tapeout: supply pins within 10 um of the bottom edge)
    elif abs(x0 - px) < 1e-6 or abs(x0 - gx) < 1e-6 or abs(x0 - 21.58) < 1e-6: yb = Y_STRAP
    elif abs(x0 - XV2) < 1e-6: yb = YM if V != "noVDD2" else CY + y0
    elif abs(x0 - XG2) < 1e-6: yb = YM if V != "noGND2" else CY + y0
    else: yb = CY + y0
    r("metal4", x0, yb, x1, CY + y1)
yv = OY + 4.45
r("metal4", OX + 10.20, yv - 0.30, px + 1.60, yv + 0.30)
if V != "noGND1": r("metal4", 21.58, yv - 0.30, OX + 8.80, yv + 0.30)
r("metal4", 21.58, Y_STRAP, 23.18, yv + 0.30); r("metal4", px, Y_STRAP, px + 1.60, yv + 0.30)
xd = OX + 31.0 + 7.175; yd = OY + 14.0 - 0.15
r("metal3", xd - 0.25, yd - 0.25, xd + 0.25, yd + 0.25); r("via3", xd - 0.16, yd - 0.16, xd + 0.16, yd + 0.16)
# ---- reader 2: slot lines, straight down
for cn, mn in (("s1_en", "en"), ("s1_pre", "pre"), ("s1_src0", "src[0]"), ("s1_src1", "src[1]"), ("s1_xa", "xa"), ("s1_xb", "xb")):
    (a, b, c, d), = cp[cn]; (ma, mb, mc, md), = mp[mn]; x = (a + c) / 2; assert abs(x - (OXM + (ma + mc) / 2)) < 1e-6, (cn, x, OXM + (ma + mc) / 2)
    if V == "noEN" and cn == "s1_en": continue
    r("metal2", x - 0.07, OYM + mb, x + 0.07, CY + 0.5)
# ---- reader 2: seat lines
names = [f"SEL{k}" for k in range(7)]
if V == "selcruz": names[2], names[3] = names[3], names[2]
for k in range(7):
    (a, b, c, d), = cp[f"sel{k}"]; xk = (a + c) / 2; (ma, mb, mc, md), = mp[names[k]]; xs = OXM + (ma + mc) / 2; yk = OYM - 1.5 - 0.92 * k
    r("metal2", xk - 0.07, yk, xk + 0.07, CY + 0.5); v2(xk, yk)
    r("metal3", xk, yk - 0.15, xs, yk + 0.15)
    if not (V == "selabierto" and k == 4): v2(xs, yk)
    r("metal2", xs - 0.14, yk, xs + 0.14, OYM + 0.15)
# ---- reader 2: the calibrator's phase lines, same comb
ph = ["c0_p1", "c0_p1b", "c0_p2", "c1_p1", "c1_p1b", "c1_p2"]; tgt = {"c0_p1": "P1_0", "c0_p1b": "P1B_0", "c0_p2": "P2_0", "c1_p1": "P1_1", "c1_p1b": "P1B_1", "c1_p2": "P2_1"}
if V == "fasecruz": tgt["c1_p1"], tgt["c1_p2"] = tgt["c1_p2"], tgt["c1_p1"]
for j, cn in enumerate(ph):
    (a, b, c, d), = cp[cn]; xk = (a + c) / 2; (ma, mb, mc, md), = mp[tgt[cn]]; xs = OXM + (ma + mc) / 2; yk = OYM - 1.5 - 0.92 * (7 + j)
    r("metal2", xk - 0.07, yk, xk + 0.07, CY + 0.5); v2(xk, yk)
    r("metal3", xk, yk - 0.15, xs if not (V == "fasecorta" and cn == "c0_p1b") else xs - 3.0, yk + 0.15)
    if not (V == "fasecorta" and cn == "c0_p1b"): v2(xs, yk)
    r("metal2", xs - 0.14, yk, xs + 0.14, OYM + 0.15)
# ---- tile pins
for name, d, x, y in pins:
    x, y = int(x) / 1000, int(y) / 1000
    r("metal4", x - 0.15, y - 0.5, x + 0.15, y + 0.5); pin(name, "metal4", x - 0.15, y - 0.5, x + 0.15, y + 0.5, d.lower(), "signal")
pin("VPWR", "metal4", PX, 5.0, PX + 1.60, CY + CH - 2.48, "inout", "power")
pin("VGND", "metal4", GX, 5.0, GX + 1.60, CY + CH - 2.48, "inout", "ground")
L += ["box 0um 0um 161um 225.76um", "property FIXED_BBOX [box values]", f"save {TOP}", f"gds write {TOP}.gds", f"lef write {TOP}.lef -pinonly", "quit -noprompt"]
open(out, "w").write("\n".join(L) + "\n")
print(f"{V}: core at (0, {CY:.2f}); slot wrapper at ({OX}, {OY:.3f}); reader2_macro at ({OXM}, {OYM:.2f}); reader 2 straps x {XV2:.2f} / {XG2:.2f} down to y {YM:.2f}; seat lines y {OYM - 1.5:.2f}..{OYM - 1.5 - 0.92 * 6:.2f}")
