#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Magic script that assembles reader2c_macro: reader2_macro (gen_macro.py, same geometry) plus the calibration seats r2cal to the right
of the matrix, on the same rails. r2cal's X and GND rails are bridged on metal 1 to the matrix's; its VDD rail (the n-well of its
pass gates) goes up on metal 3 to the front end's VDD stack. Its six phase pins stay on the bottom edge. The macro is 1.8 um wider at
the bottom than the unit (MISFIT-36).
Base text of gen_macro.py follows: reader2_unit on top and one generated seat matrix (xc20w, 7 seats) below it.
The reader node x goes down on metal 2 from the front end's X pad to the matrix's X rail (metal 1); the matrix's GND rail goes up
a via stack to the unit's VGND metal-4 strap. The select lines stay as metal-2 pins on the bottom edge.
Usage: gen_macro_cal.py <reader2_slot.lef> <xc20w.tcl> <r2cal.tcl> <out.tcl> [variant]
variants (mutants): noXcal, noGNDcal, noVDDcal (one of r2cal's three connections missing), fasecruz (two phase pins swapped)"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "unit"))
import plano as P
lef, mtcl, ctcl, out = sys.argv[1:5]; V = sys.argv[5] if len(sys.argv) > 5 else "ok"; TOP = "reader2c_macro"
MX, MY, UY = 9.66, 3.20, 8.00           # matrix origin; unit origin (0, UY). The matrix's select pins end on y = 0
UH = P.YB + P.H                         # unit height
t = open(lef).read()
def straps(name): return [tuple(map(float, m)) for m in re.findall(r"RECT (\S+) (\S+) (\S+) (\S+) ;", re.search(rf"PIN {name}\b(.*?)END {name}", t, re.S).group(1))]
mp = {m[0]: tuple(map(float, m[2:])) for m in re.findall(r"^pin (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$", open(mtcl).read(), re.M)}   # matrix pins, local
SEL = sorted((k for k in mp if k.startswith("SEL")), key=lambda k: int(k[3:])); assert len(SEL) == 7 and "X" in mp and "GND" in mp, mp
rail = lambda k: (re.search(rf"^r metal1 {mp[k][0]:.3f} {mp[k][1]:.3f} (\S+) {mp[k][3]:.3f}$", open(mtcl).read(), re.M))
XR = (MX, MY + mp["X"][1], MX + float(rail("X").group(1)), MY + mp["X"][3]); GR = (MX, MY + mp["GND"][1], MX + float(rail("GND").group(1)), MY + mp["GND"][3])
L = []
def r(layer, x0, y0, x1, y1): L.append(f"box {min(x0,x1):.3f}um {min(y0,y1):.3f}um {max(x0,x1):.3f}um {max(y0,y1):.3f}um ; paint {layer}")
def sq(layer, x, y, h): r(layer, x - h, y - h, x + h, y + h)
def pin(name, layer, x0, y0, x1, y1, cls, use): r(layer, x0, y0, x1, y1); L.append(f"box {x0:.3f}um {y0:.3f}um {x1:.3f}um {y1:.3f}um ; label {{{name}}} FreeSans 40 0 0 0 c {layer} ; port make ; port class {cls} ; port use {use}")
def v1(x, y): sq("via1", x, y, 0.13); sq("metal1", x, y, 0.18); r("metal2", x - 0.18, y - 0.23, x + 0.18, y + 0.23)
def v2(x, y): sq("via2", x, y, 0.14); r("metal3", x - 0.18, y - 0.35, x + 0.18, y + 0.35)
def v3(x, y): sq("via3", x, y, 0.16); sq("metal3", x, y, 0.25)
L += ["drc off", "gds readonly true", "gds rescale false", "gds read reader2_unit.gds", "gds read xc20w.gds", "gds read r2cal.gds",
      f"cellname create {TOP}", f"load {TOP}", f"box 0um {UY}um 0um {UY}um", "getcell reader2_unit child 0 0",
      f"box {MX:.3f}um {MY:.3f}um {MX:.3f}um {MY:.3f}um", "getcell xc20w child 0 0"]
# x: from the front end's X pad (unit coordinates) down to the matrix's X rail
x = P.S["x"]; ypad = UY + P.FEO[1] + (P.FE["X"][1] + P.FE["X"][3]) / 2; yr = (XR[1] + XR[3]) / 2; assert XR[0] + 0.3 < x < XR[2] - 0.3, (x, XR)
r("metal2", x - 0.14, yr - 0.23, x + 0.14, ypad)
if V != "noX": v1(x, yr)
else: r("metal2", x - 0.18, yr - 0.23, x + 0.18, yr + 0.23)
# GND: the same VGND strap the unit uses for the front end, continued down to the matrix's GND rail
ox = P.FEO[0]; vg = sorted(s for s in straps("VGND") if s[0] > ox + 8.88 + 0.5); gx0, gy0, gx1, gy1 = vg[0]; xs = (gx0 + gx1) / 2; yg = (GR[1] + GR[3]) / 2
ytop = UY + P.FEO[1] + (P.FE["GND"][1] + P.FE["GND"][3]) / 2 + 0.65; assert GR[0] + 0.5 < xs < GR[2] - 0.5, (xs, GR)
v1(xs, yg); v2(xs, yg)
if V != "noGND": v3(xs, yg)
else: sq("metal3", xs, yg, 0.25)
pin("VGND", "metal4", gx0, yg - 0.35, gx1, ytop, "inout", "ground")
# VPWR: the unit's strap piece, named at this level
xv = 27.25; vp = [s for s in straps("VPWR") if s[0] <= xv - 0.16 and xv + 0.16 <= s[2]]; sx0 = vp[0][0]; xm = min(vp[0][2], x - 0.28)
yv = UY + P.FEO[1] + (P.FE["VDD"][1] + P.FE["VDD"][3]) / 2; pin("VPWR", "metal4", sx0, yv - 0.35, xm, yv + 0.65, "inout", "power")
for n, xx in P.N.items(): pin(n, "metal2", xx - 0.14, UY + UH - 0.28, xx + 0.14, UY + UH, P.DIR[n].lower(), "signal")
# ---- calibration seats: r2cal at the matrix's own y, right of it, 1.27 um between the two n-wells (matrix well on x, r2cal's on VDD)
ct = open(ctcl).read(); cpin = {m[0]: tuple(map(float, m[2:])) for m in re.findall(r"^pin (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$", ct, re.M)}
crail = lambda k: float(re.search(rf"^r metal1 {cpin[k][0]:.3f} {cpin[k][1]:.3f} (\S+) {cpin[k][3]:.3f}$", ct, re.M).group(1))
assert abs(cpin["X"][1] - mp["X"][1]) < 1e-6 and abs(cpin["GND"][1] - mp["GND"][1]) < 1e-6, "r2cal and the matrix must share rail heights"
CX = round((XR[2] + 0.18 + 1.27 + 0.18) / 0.005) * 0.005; CW = crail("X")
L += [f"box {CX:.3f}um {MY:.3f}um {CX:.3f}um {MY:.3f}um", "getcell r2cal child 0 0"]
if V != "noXcal": r("metal1", XR[2] - 0.2, XR[1], CX + 0.4, XR[3])
if V != "noGNDcal": r("metal1", GR[2] - 0.2, GR[1], CX + 0.4, GR[3])
xr = CX + CW - 1.2; yc = MY + (cpin["VDD"][1] + cpin["VDD"][3]) / 2; xvs = 27.25           # the front end's VDD stack is at x = 27.25 (unit/gen_assemble.py)
if V != "noVDDcal":
    sq("via1", xr, yc, 0.13); r("metal1", xr - 0.2, yc - 0.175, xr + 0.2, yc + 0.175); r("metal2", xr - 0.18, yc - 0.23, xr + 0.18, yc + 0.23); sq("via2", xr, yc, 0.14)
    r("metal3", xr - 0.2, yc - 0.35, xr + 0.2, yv + 0.15); r("metal3", xvs - 0.25, yv - 0.15, xr + 0.2, yv + 0.15)
cn = sorted(k for k in cpin if k.startswith("P")); cnames = list(cn)
if V == "fasecruz": i, j = cnames.index("P1_1"), cnames.index("P2_1"); cnames[i], cnames[j] = cnames[j], cnames[i]
for k, n in zip(cn, cnames):
    a, b, c, d = cpin[k]; pin(n, "metal2", CX + a, MY + b, CX + c, MY + d, "input", "signal")
WT = max(P.W, CX + CW + 0.2)
names = list(SEL)
if V == "selcruz": names[2], names[3] = names[3], names[2]          # two identical seats with their select names crossed
for k, n in zip(SEL, names):
    a, b, c, d = mp[k]; pin(n, "metal2", MX + a, MY + b, MX + c, MY + d, "input", "signal")
L += [f"box 0um 0um {WT:.3f}um {UY + UH}um", "property FIXED_BBOX [box values]", f"save {TOP}", f"gds write {TOP}.gds", f"lef write {TOP}.lef -pinonly", "quit -noprompt"]
open(out, "w").write("\n".join(L) + "\n")
print(f"{V}: unit at (0, {UY}); matrix at ({MX}, {MY}); x drop at x {x} from y {yr:.3f} to {ypad:.3f} ({ypad - yr:.3f} um added); GND stack at ({xs:.3f}, {yg:.3f}); r2cal at ({CX:.3f}, {MY}); macro {WT:.3f} x {UY + UH:.2f}")
