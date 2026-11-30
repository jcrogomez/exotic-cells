#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Ground and supply continuity through metal, for a tile whose macros carry their own substrate taps.
Magic merges every net that touches the substrate, so a ground strap that is not joined still gives an LVS match (MISFIT-04 S2,
MISFIT-29). Two flat extractions of the same layout are compared: the normal one, and one with every substrate contact erased.
Every device terminal (bulk excluded) that sits on VGND in the first must still sit on VGND in the second; one that does not was
reaching ground only through the substrate. Terminals that are the substrate itself (they land on the net of the nfet bulks) are
counted apart. Usage: masa.py <normal.spice> <no_taps.spice>   -> prints the count and a sample"""
import re, sys
def devs(p):
    t = open(p).read().replace("\n+", " "); out = []
    for l in t.splitlines():
        f = l.split()
        if not f or f[0][0] != "X": continue
        k = next(j for j, x in enumerate(f) if x.startswith("sky130_")); m = f[k]; nodes = f[1:k]
        bulk = None
        if "fet" in m: assert len(nodes) == 4, l; bulk = nodes[3]; nodes = nodes[:3]            # d g s (b)
        out.append((m, " ".join(x for x in f[k + 1:] if x.split("=")[0] in ("w", "l", "area")), nodes, bulk))
    return out
a, b = devs(sys.argv[1]), devs(sys.argv[2])
assert len(a) == len(b) and all(x[0] == y[0] and x[1] == y[1] for x, y in zip(a, b)), "the two extractions do not list the same devices in the same order"
import collections
SUB = collections.Counter(y[3] for y in b if "nfet" in y[0]).most_common(1)[0][0]      # the substrate itself, once nothing is tied to it
allv = [(i, x[0], j, y[2][j]) for i, (x, y) in enumerate(zip(a, b)) for j, n in enumerate(x[2]) if n == "VGND" and y[2][j] != "VGND"]
lost = [l for l in allv if l[3] != SUB]; onsub = len(allv) - len(lost)                  # a terminal that IS substrate (the anode of an antenna diode) is not a cut
tot = sum(1 for x in a for n in x[2] if n == "VGND")
print(f"devices {len(a)}; terminals on VGND {tot}; terminals that are the substrate itself: {onsub}; terminals that reach VGND only through the substrate: {len(lost)}" + (f"; nets they fall on: {sorted(set(l[3] for l in lost))[:6]}" if lost else ""))
