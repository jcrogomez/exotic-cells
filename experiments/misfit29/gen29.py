"""MISFIT-29: el MACRO (unidad del lector 2 + matriz xc20w, ensamblados) extraido plano de su GDS.
Parte del deck de MISFIT-28 (gen28.deck): le quita la unidad y la matriz extraidas por separado (lineas Xb, Cb, Xm, Cm, Dm) y pone
el macro. Reglas de MISFIT-17 para lo que Magic no extrae bien: area de los diodos de isla reescrita (1,4 um2, 4,8 um) y diodo
pozo-sustrato a mano (linea Dwell, que se conserva). q y qb se localizan por los alias del .ext; la isla de cada puesto, por el
interruptor cuya puerta es SEL<k>. Paso maximo: rango bajo <= 0,1 us (regla de MISFIT-28).
Grupos: a (48), p6 (8), ais (4), fino (4), tw (2). Uso: gen29.py -> carpetas con lec.sp"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "misfit28"))
import gen28 as g
G = g.G; PEX = os.path.join(H, "ext", "r2mflat.pex.spice"); EXT = os.path.join(H, "ext", "r2mflat.ext"); P0 = "reader2_unit_0.reader2_slot_0."
PORT = {"VGND": "0", "VPWR": "vdd", "en": "en", "pre": "pre", "src[0]": "s0", "src[1]": "s1", "xa": "xa", "xb": "xb", "reader2_unit_0.x": "o_x"}
PORT.update({f"SEL{k}": f"sel{k}" for k in range(7)})
san = lambda n: PORT[n] if n in PORT else "k_" + re.sub(r"[^A-Za-z0-9_]", "_", n)


def macro():
    """(lineas del cuerpo, {k: isla del puesto k})"""
    txt = open(PEX).read().replace("\n+", " ").splitlines(); i = next(k for k, l in enumerate(txt) if l.startswith(".subckt r2mflat ")); out = []; isla = {}; nd = 0
    assert txt[i].split()[2:] == ["VGND", "VPWR", "en", "pre", "src[0]", "src[1]", "xa", "xb"] + [f"SEL{k}" for k in range(7)], txt[i]
    for l in txt[i + 1:]:
        f = l.split()
        if not f: continue
        if f[0] == ".ends": break
        if f[0][0] == "X" and "diode_pd2nw" in l:
            assert f[2] == "reader2_unit_0.x" and "perim=4.8e+06" in l and "area=1.4e+12" in l, l; nd += 1
            out.append(f"Dk{f[0][1:]} {san(f[1])} o_x sky130_fd_pr__diode_pd2nw_05v5 area=1.4 pj=4.8")
        elif f[0][0] == "X":
            k = next(j for j, x in enumerate(f) if x.startswith("sky130_")); out.append("Xk" + f[0][1:] + " " + " ".join(san(x) for x in f[1:k]) + " " + " ".join(f[k:]))
            m = re.fullmatch(r"SEL(\d)", f[2])
            if m: assert f[1] == "VGND" and f[4] == "VGND" and int(m.group(1)) not in isla, l; isla[int(m.group(1))] = san(f[3])
        elif f[0][0] == "C": out.append("Ck" + f[0][1:] + f" {san(f[1])} {san(f[2])} {f[3]}")
        else: raise ValueError(l)
    assert nd == 7 and sorted(isla) == list(range(7)) and len(set(isla.values())) == 7, (nd, isla)
    return out, isla


def deck(c, t, rng, caso, i, puesto=0, sel=True, extra=(), paso=None):
    s = g.deck(g.PEX, g.EXT, c, t, rng, caso, i).splitlines(); body, isla = macro(); can = g.alias(EXT)
    q28, qb28 = (g.san(g.alias(g.EXT)(g.P0 + n)) for n in ("u_loop.u_q.Y", "u_loop.u_qb.Y")); q, qb = (san(can(P0 + n)) for n in ("u_loop.u_q.Y", "u_loop.u_qb.Y"))
    nodes = {x for l in body for x in l.split()[1:5]}; assert q in nodes and qb in nodes and q != qb and "o_x" in nodes, (q, qb)
    n0 = len(s); s = [l for l in s if l[:2] not in ("Xb", "Cb", "Xm", "Cm", "Dm")]; assert n0 - len(s) > 5000, n0 - len(s)
    j = s.index("Vd vdd 0 1.8"); s[j + 1:j + 1] = body + list(extra)
    s = [l.replace(q28, q).replace(qb28, qb) for l in s]
    if caso == "oos":                                    # la corriente pasa por el puesto; en "cal" es una fuente ideal al nodo, sin puesto
        for k in range(7):
            j = next(j for j, l in enumerate(s) if l.startswith(f"Vsel{k} ")); s[j] = f"Vsel{k} sel{k} 0 {1.8 if (sel and k == puesto) else 0}"
        j = next(j for j, l in enumerate(s) if l.startswith("Ij ")); f = s[j].split(); assert f[1] == "o_x", s[j]; s[j] = f"Ij o_x {isla[puesto]} {f[3]}"
    else: assert puesto == 0 and sel and sum(1 for l in s if l.startswith("Io o_x 0 ")) == 1 and not any(l.startswith("Ij ") for l in s)
    assert sum(1 for l in s if l.startswith("Dwell ")) == 1
    j = next(j for j, l in enumerate(s) if l.startswith("tran ")); f = s[j].split(); mx = float(f[4])
    if rng == "bajo": mx = min(mx, 1e-7)
    if paso: mx = mx * paso
    s[j] = f"tran {min(float(f[1]), mx):.3e} {f[2]} 0 {mx:.3e}"
    s[0] = f"* MISFIT-29: macro (lector 2 + matriz xc20w) extraido, rango {rng}, caso {caso}, I = {i:.4e} A, {c} {t} C, puesto {puesto}{'' if sel else ' sin seleccionar'}"
    return "\n".join(s) + "\n"


IP6 = {"bajo": 3.1623e-10, "alto": 1e-6}; IAIS = 3.1623e-9


def lista():
    L = []
    for c, t in G.CORN:
        for rng in G.LP: L += [("a", c, t, rng, k, i, {}) for k, i in g.CAL(rng)]                              # 48
        L += [("p6", c, t, rng, "oos", IP6[rng], {"puesto": 6}) for rng in G.LP]                               # 8
        L += [("ais", c, t, "bajo", "oos", IAIS, {"puesto": 1, "sel": False})]                                 # 4
        L += [("fino", c, t, "alto", "oos", 1e-6, {"paso": 1 / 3})]                                            # 4
    L += [("tw", c, t, "alto", "oos", 1e-6, {"extra": ("Ctw o_x 0 2f",)}) for c, t in (("tt", "27"), ("ss", "85"))]   # 2
    return L


def nombre(grp, c, t, rng, k, i, kw): return os.path.join(H, grp, f"{rng}_{c}{t}_{k}_{i:.4e}")


if __name__ == "__main__":
    n = {}
    for grp, c, t, rng, k, i, kw in lista():
        d = nombre(grp, c, t, rng, k, i, kw); os.makedirs(d, exist_ok=True); open(os.path.join(d, "lec.sp"), "w").write(deck(c, t, rng, k, i, **kw)); n[grp] = n.get(grp, 0) + 1
    print("decks:", n, sum(n.values()))
