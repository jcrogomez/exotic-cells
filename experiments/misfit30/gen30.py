"""MISFIT-30: calibrador de condensador conmutado en un puesto del lector 2 (esquema), sobre el macro extraido de MISFIT-29.
El calibrador: condensador CC (ideal) de la isla `cz` a masa; puerta de paso (nfet + pfet 0,42/0,15) entre el nodo `o_x` y `cz`,
mandada por p1 / p1b; nfet 0,42/0,15 de `cz` a masa, mandado por p2. Fases ideales (flancos de 100 ps, 1 ns de tiempo muerto):
p1 alto [1 ns, Tc/2], p2 alto [Tc/2 + 1 ns, Tc]. Un paquete por ciclo de reloj: corriente equivalente = f * q.
f = F0 / 2^k, F0 = 50 MHz. La ventana del deck se fija con una corriente nominal f * QNOM (QNOM elegido antes de ver nada).
Grupos: f (24), idle (4), wit (2), mut (1), nd (2), fino (4), h (8). Uso: gen30.py -> carpetas con lec.sp"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "misfit29"))
import gen29 as g9
G = g9.G; F0 = 50e6; CC = 2e-15; QNOM = {"bajo": 2.5e-15, "alto": 3.5e-15}; KBAJO = (10, 8, 6, 4, 2, 0); KCAL = (10, 6, 2); KOOS = (8, 4, 0); KALTO = (1, 0); IIDLE = 3.1623e-9
FET = "ad=0.126 pd=1.44 as=0.126 ps=1.44 w=0.42 l=0.15"


def cal(f=None, cc=CC, modo="normal"):
    """lineas del calibrador. modo: normal | idle (p1 = 0, p2 = 1,8) | sinreset (p2 = 0) | sinmuerto (p2 = complemento de p1, flancos a la vez)"""
    L = [f"Ccal cz 0 {cc:.4e}", f"Xcn o_x p1 cz 0 sky130_fd_pr__nfet_01v8 {FET}", f"Xcp o_x p1b cz vdd sky130_fd_pr__pfet_01v8 {FET}", f"Xcr cz p2 0 0 sky130_fd_pr__nfet_01v8 {FET}"]
    if modo == "idle": return L + ["Vp1 p1 0 0", "Vp1b p1b 0 1.8", "Vp2 p2 0 1.8"]
    tc = 1 / f; e = 1e-10; w1 = tc / 2 - 1e-9 - e                      # p1 sube en 1 ns, baja en Tc/2
    L += [f"Vp1 p1 0 pulse(0 1.8 1e-9 {e} {e} {w1:.6e} {tc:.6e})", f"Vp1b p1b 0 pulse(1.8 0 1e-9 {e} {e} {w1:.6e} {tc:.6e})"]
    if modo == "normal": L.append(f"Vp2 p2 0 pulse(0 1.8 {tc/2 + 1e-9:.6e} {e} {e} {tc/2 - 1e-9 - 2*e:.6e} {tc:.6e})")
    elif modo == "sinreset": L.append("Vp2 p2 0 0")
    elif modo == "sinmuerto": L.append(f"Vp2 p2 0 pulse(1.8 0 1e-9 {e} {e} {w1:.6e} {tc:.6e})")
    else: raise ValueError(modo)
    return L


def deck(c, t, rng, k, modo="normal", cc=CC, paso=1.0):
    if modo == "idle":
        s = g9.deck(c, t, rng, "oos", IIDLE, extra=tuple(cal(modo="idle"))).splitlines(); f = None
    else:
        f = F0 / 2 ** k; s = g9.deck(c, t, rng, "cal", f * QNOM[rng], extra=tuple(cal(f, cc, modo))).splitlines()
        n0 = len(s); s = [l for l in s if not l.startswith("Io o_x 0 ")]; assert n0 - len(s) == 1
    assert sum(1 for l in s if l.startswith("Ccal ")) == 1 and sum(1 for l in s if l.startswith("Vp")) == 4, [l for l in s if l.startswith("Vp")]   # Vpre + 3 fases
    j = next(j for j, l in enumerate(s) if l.startswith("tran ")); x = s[j].split(); mx = float(x[4])
    if f: mx = min(mx, 1 / f / 10)
    mx *= paso; s[j] = f"tran {min(float(x[1]), mx):.3e} {x[2]} 0 {mx:.3e}"
    s[0] = f"* MISFIT-30: macro extraido + calibrador conmutado ({modo}, CC = {cc:.3e} F), rango {rng}, " + (f"k = {k}, f = {f:.6e} Hz" if f else f"I = {IIDLE:.4e} A por el puesto 0") + f", {c} {t} C"
    return "\n".join(s) + "\n"


def lista():
    L = []
    for c, t in G.CORN:
        L += [("f", c, t, "bajo", k, {}) for k in KBAJO]                                        # 24
        L += [("idle", c, t, "bajo", 0, {"modo": "idle"})]                                      # 4
        L += [("fino", c, t, "bajo", 4, {"paso": 1 / 3})]                                       # 4
        L += [("h", c, t, "alto", k, {}) for k in KALTO]                                        # 8
    L += [("wit", c, t, "bajo", 4, {"cc": 2.2e-15}) for c, t in (("tt", "27"), ("ss", "85"))]   # 2
    L += [("mut", "tt", "27", "bajo", 4, {"modo": "sinreset"})]                                 # 1
    L += [("nd", "tt", "27", "bajo", k, {"modo": "sinmuerto"}) for k in (4, 0)]                 # 2
    return L


def nombre(grp, c, t, rng, k, kw): return os.path.join(H, grp, f"{rng}_{c}{t}_k{k}")


if __name__ == "__main__":
    n = {}
    for grp, c, t, rng, k, kw in lista():
        d = nombre(grp, c, t, rng, k, kw); os.makedirs(d, exist_ok=True); open(os.path.join(d, "lec.sp"), "w").write(deck(c, t, rng, k, **kw)); n[grp] = n.get(grp, 0) + 1
    print("decks:", n, sum(n.values()))
