"""MISFIT-32: que le pide el calibrador a sus fases, y un generador de fases hecho con celdas de libreria (en esquema).
Circuito: macro extraido de MISFIT-29 + r2cal extraido de MISFIT-31; conmuta el puesto COARSE (1), el FINE (0) esta parado. Rango bajo.
Fases ideales con tres perillas: dt (del inicio de la bajada de una fase al inicio de la subida de la otra; 1 ns en MISFIT-30/31),
e (tiempo de flanco; 0,1 ns alli) y sk (retraso de p1b respecto a p1). dt = 0: p2 es el complemento de p1, flancos a la vez.
Modo "gen": las fases salen de celdas sc_hd (SPICE de libreria, sin parasitos): and2_1 (reloj y permiso), inv_1, dos nor2_1 cruzadas
con un dlygate4sd3_1 en cada realimentacion, inv_1 para p1b; 5 fF de carga en cada fase. Reloj ideal de flancos de 0,2 ns.
Grupos: dt (9), ed (2), sk (2), gen (6). Uso: gen32.py -> carpetas con lec.sp"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "misfit31"))
import gen31 as g31
g9 = g31.g9; G = g31.G; F0 = g31.F0; QNOM = g31.QNOM[1]; CELL = "0 0 vdd vdd"


def fases(f, dt=1e-9, e=1e-10, sk=0.0):
    tc = 1 / f
    if dt == 0: w = tc / 2 - e; return [f"Vp1_1 p1_1 0 pulse(0 1.8 1e-9 {e} {e} {w:.6e} {tc:.6e})", f"Vp1b_1 p1b_1 0 pulse(1.8 0 1e-9 {e} {e} {w:.6e} {tc:.6e})", f"Vp2_1 p2_1 0 pulse(1.8 0 1e-9 {e} {e} {w:.6e} {tc:.6e})"]
    w1 = tc / 2 - dt - e
    return [f"Vp1_1 p1_1 0 pulse(0 1.8 {dt:.4e} {e} {e} {w1:.6e} {tc:.6e})", f"Vp1b_1 p1b_1 0 pulse(1.8 0 {dt + sk:.4e} {e} {e} {w1:.6e} {tc:.6e})",
            f"Vp2_1 p2_1 0 pulse(0 1.8 {tc/2 + dt:.6e} {e} {e} {tc/2 - dt - 2*e:.6e} {tc:.6e})"]


def celdas(f):
    tc = 1 / f; p = "sky130_fd_sc_hd__"
    return [f"Vck ck 0 pulse(0 1.8 1e-9 2e-10 2e-10 {tc/2 - 2e-10:.6e} {tc:.6e})", "Vcen cen 0 1.8",
            f"Xg_and ck cen {CELL} g_ckg {p}and2_1", f"Xg_inv g_ckg {CELL} g_ckb {p}inv_1",
            f"Xg_n1 g_ckb g_p2d {CELL} p1_1 {p}nor2_1", f"Xg_n2 g_ckg g_p1d {CELL} p2_1 {p}nor2_1",
            f"Xg_d1 p1_1 {CELL} g_p1d {p}dlygate4sd3_1", f"Xg_d2 p2_1 {CELL} g_p2d {p}dlygate4sd3_1", f"Xg_i1 p1_1 {CELL} p1b_1 {p}inv_1",
            "Cg1 p1_1 0 5f", "Cg2 p2_1 0 5f", "Cg3 p1b_1 0 5f"]
MEDG = ["meas tran g1f when v(p1_1)=0.9 fall=3", "meas tran g2r when v(p2_1)=0.9 rise=3", "meas tran g2f when v(p2_1)=0.9 fall=3", "meas tran g1r when v(p1_1)=0.9 rise=3",
        "meas tran gbr when v(p1b_1)=0.9 rise=3", "print g1f", "print g2r", "print g2f", "print g1r", "print gbr"]


def deck(c, t, k, modo="ideal", **kw):
    f = F0 / 2 ** k; ph = celdas(f) if modo == "gen" else fases(f, **kw)
    extra = tuple(g31.cuerpo() + g31.fases(0) + ph); s = g9.deck(c, t, "bajo", "cal", f * QNOM, extra=extra).splitlines()
    n0 = len(s); s = [l for l in s if not l.startswith("Io o_x 0 ")]; assert n0 - len(s) == 1
    assert sum(1 for l in s if l.startswith(("Vp1", "Vp2"))) == (3 if modo == "gen" else 6), [l for l in s if l.startswith("Vp")]
    j = next(j for j, l in enumerate(s) if l.startswith("tran ")); x = s[j].split(); mx = min(float(x[4]), 1 / f / 10)
    s[j] = f"tran {min(float(x[1]), mx):.3e} {x[2]} 0 {mx:.3e}"
    if modo == "gen":
        s[j + 1:j + 1] = ["set numdgt=12"] + MEDG; i = next(i for i, l in enumerate(s) if l.startswith("save ")); s[i] += " v(p1_1) v(p2_1) v(p1b_1)"
    s[0] = f"* MISFIT-32: macro + r2cal extraidos, conmuta COARSE, k = {k}, f = {f:.6e} Hz, {c} {t} C, fases " + ("de celdas sc_hd" if modo == "gen" else f"ideales {kw}")
    return "\n".join(s) + "\n"


def lista():
    L = [("dt", "tt", "27", 4, {"dt": d}) for d in (0.0, 2e-10, 5e-10, 2e-9, 4e-9)]
    L += [("dt", c, t, 4, {"dt": d}) for c, t in (("ff", "-40"), ("ss", "85")) for d in (2e-10, 4e-9)]
    L += [("ed", "tt", "27", 4, {"e": e}) for e in (3e-10, 1e-9)]
    L += [("sk", "tt", "27", 4, {"sk": s}) for s in (2e-10, -2e-10)]
    L += [("gen", c, t, 4, {"modo": "gen"}) for c, t in G.CORN] + [("gen", c, t, 0, {"modo": "gen"}) for c, t in (("tt", "27"), ("ss", "85"))]
    return L


def nombre(grp, c, t, k, kw):
    suf = "".join(f"_{a}{v:.1e}" for a, v in sorted(kw.items()) if a != "modo")
    return os.path.join(H, grp, f"bajo_{c}{t}_k{k}{suf}")


if __name__ == "__main__":
    n = {}
    for grp, c, t, k, kw in lista():
        d = nombre(grp, c, t, k, kw); os.makedirs(d, exist_ok=True); open(os.path.join(d, "lec.sp"), "w").write(deck(c, t, k, **kw)); n[grp] = n.get(grp, 0) + 1
    print("decks:", n, sum(n.values()))
