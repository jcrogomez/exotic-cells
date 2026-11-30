"""MISFIT-31: los dos puestos de calibracion DIBUJADOS (generator/tables/r2cal.json, extraidos con Magic) colgados del macro
extraido de MISFIT-29 por el nombre del nodo. Fases ideales como en MISFIT-30 (flancos de 100 ps, 1 ns de tiempo muerto).
Puesto 0 = FINE (sin placa), puesto 1 = COARSE (placa de 3,2 um). En cada deck conmuta un puesto y el otro esta parado
(p1 = 0, p1b = 1,8, p2 = 1,8). f = 50 MHz / 2^k. La ventana se fija con f * QNOM del puesto.
Grupos: c (12, COARSE), fn (12, FINE), idle (4, los dos parados y 3,16 nA por el puesto 0 de la matriz). Uso: gen31.py -> lec.sp (necesita r2cal/r2cal.pex.spice, de corre_fisico.sh)"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "misfit30")); sys.path.insert(0, os.path.join(H, "..", "misfit29"))
import gen30 as g30
g9 = g30.g9; G = g30.G; F0 = g30.F0; PEX = os.path.join(H, "r2cal", "r2cal.pex.spice"); QNOM = {0: 1.1e-15, 1: 3.3e-15}; KS = (8, 4, 0); IIDLE = g30.IIDLE
PORT = {"X": "o_x", "VDD": "vdd", "GND": "0"}; PORT.update({f"{p}_{k}": f"{p.lower()}_{k}" for p in ("P1", "P1B", "P2") for k in (0, 1)})
san = lambda n: PORT[n] if n in PORT else "c_" + re.sub(r"[^A-Za-z0-9_]", "_", n)


def cuerpo(pex=None):
    txt = open(pex or PEX).read().replace("\n+", " ").splitlines(); i = next(k for k, l in enumerate(txt) if l.startswith(".subckt r2cal ")); out = []
    assert sorted(txt[i].split()[2:]) == sorted(PORT), txt[i]
    for l in txt[i + 1:]:
        f = l.split()
        if not f: continue
        if f[0] == ".ends": break
        if f[0][0] == "X":
            k = next(j for j, x in enumerate(f) if x.startswith("sky130_")); out.append("Xc" + f[0][1:] + " " + " ".join(san(x) for x in f[1:k]) + " " + " ".join(f[k:]))
        elif f[0][0] == "C": out.append("Cc" + f[0][1:] + f" {san(f[1])} {san(f[2])} {f[3]}")
        else: raise ValueError(l)
    assert sum(1 for l in out if l[:2] == "Xc") == 6, out
    return out


def fases(k, f=None):
    """puesto k: parado si f es None; si no, las tres fases de MISFIT-30"""
    if f is None: return [f"Vp1_{k} p1_{k} 0 0", f"Vp1b_{k} p1b_{k} 0 1.8", f"Vp2_{k} p2_{k} 0 1.8"]
    tc = 1 / f; e = 1e-10; w1 = tc / 2 - 1e-9 - e
    return [f"Vp1_{k} p1_{k} 0 pulse(0 1.8 1e-9 {e} {e} {w1:.6e} {tc:.6e})", f"Vp1b_{k} p1b_{k} 0 pulse(1.8 0 1e-9 {e} {e} {w1:.6e} {tc:.6e})",
            f"Vp2_{k} p2_{k} 0 pulse(0 1.8 {tc/2 + 1e-9:.6e} {e} {e} {tc/2 - 1e-9 - 2*e:.6e} {tc:.6e})"]


def deck(c, t, puesto, k, pex=None):
    """puesto: 0, 1 o None (los dos parados, corriente ideal por el puesto 0 de la matriz)"""
    f = None if puesto is None else F0 / 2 ** k
    extra = tuple(cuerpo(pex) + fases(0, f if puesto == 0 else None) + fases(1, f if puesto == 1 else None))
    if puesto is None: s = g9.deck(c, t, "bajo", "oos", IIDLE, extra=extra).splitlines()
    else:
        s = g9.deck(c, t, "bajo", "cal", f * QNOM[puesto], extra=extra).splitlines(); n0 = len(s); s = [l for l in s if not l.startswith("Io o_x 0 ")]; assert n0 - len(s) == 1
    assert sum(1 for l in s if l.startswith("Vp")) == 7, [l for l in s if l.startswith("Vp")]          # Vpre + 6 fases
    j = next(j for j, l in enumerate(s) if l.startswith("tran ")); x = s[j].split(); mx = float(x[4])
    if f: mx = min(mx, 1 / f / 10)
    s[j] = f"tran {min(float(x[1]), mx):.3e} {x[2]} 0 {mx:.3e}"
    s[0] = "* MISFIT-31: macro extraido + r2cal extraido, " + ("los dos puestos de calibracion parados, " + f"I = {IIDLE:.4e} A por el puesto 0" if puesto is None else f"conmuta el puesto {puesto}, k = {k}, f = {f:.6e} Hz") + f", {c} {t} C"
    return "\n".join(s) + "\n"


def lista():
    L = []
    for c, t in G.CORN:
        L += [("c", c, t, 1, k) for k in KS] + [("fn", c, t, 0, k) for k in KS] + [("idle", c, t, None, 0)]
    return L


def nombre(grp, c, t, puesto, k): return os.path.join(H, grp, f"bajo_{c}{t}_k{k}")


if __name__ == "__main__":
    n = {}
    for x in lista():
        d = nombre(*x); os.makedirs(d, exist_ok=True); open(os.path.join(d, "lec.sp"), "w").write(deck(*x[1:])); n[x[0]] = n.get(x[0], 0) + 1
    print("decks:", n, sum(n.values()))
