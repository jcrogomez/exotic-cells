"""MISFIT-31: veredictos P1..P3 (fisico) y G1..G6 (electrico). Sellado antes de lanzar ningun deck de la lista. Uso: python3 analiza31.py > m31.txt
Control: calibracion con fuente ideal de MISFIT-29 (rango bajo) para pasar periodo a corriente equivalente; q = I_eq / f.
Referencia del puesto grueso: el calibrador en esquema de MISFIT-30 (misma esquina, misma k)."""
import os, re, statistics
import gen31 as g
G = g.G; H = g.H; M29 = os.path.join(H, "..", "misfit29"); M30 = os.path.join(H, "..", "misfit30")
from lee28 import lee
from analiza29_fit import fit

def sano(r): return len(r["ed"]) == 18 and len(r["el"]) == 18 and len(r["eh"]) == 18 and not r["medias"] and r["fin"] == "salida 0"
def regular(r, f):
    if "T" not in r: return False
    lim = max(0.03 * r["T"], 1.05 / f); return (1 - r["pmin"]) * r["T"] <= lim and (r["pmax"] - 1) * r["T"] <= lim
def cuenta(r):
    e = r["ed"]
    if not all(k in e for k in (4, 5, 16, 17)) or "txa" not in r or "txb" not in r: return False
    return -1e-9 <= r["txa"] - e[4] <= 2e-8 and -1e-9 <= r["txb"] - e[16] <= 2e-8

FIT = {}
for c, t in G.CORN:
    pts = [(i, lee(os.path.join(M29, "a", f"bajo_{c}{t}_cal_{i:.4e}", "lec.log")).get("T")) for k, i in g.g9.g.CAL("bajo") if k == "cal"]
    FIT[(c, t)] = None if any(p[1] is None for p in pts) else fit(pts)
fk = lambda k: g.F0 / 2 ** k
def qde(c, t, T, k):
    fp = FIT[(c, t)]
    return None if fp is None or T is None or T <= fp[2] else (fp[0] / (T - fp[2]) + fp[1]) / fk(k)

R = {}; bad = []
for x in g.lista():
    r = lee(os.path.join(g.nombre(*x), "lec.log")); R[x] = r
    if r["fin"] != "salida 0": bad.append((x, r["fin"]))
G1 = []; Q = {}; G2 = []; G3 = []
for grp, puesto, nom in (("c", 1, "COARSE (placa)"), ("fn", 0, "FINE (sin placa)")):
    for c, t in G.CORN:
        print(f"\n## puesto {nom} · {c} {t}"); qs = []
        for k in g.KS:
            r = R[(grp, c, t, puesto, k)]; T = r.get("T"); q = qde(c, t, T, k); qs.append(q)
            G1 += [(grp, c, t, k, "sano", sano(r)), (grp, c, t, k, "regular", regular(r, fk(k))), (grp, c, t, k, "contador", cuenta(r))]
            s = f"  k = {k}, f = {fk(k):.4e} Hz: " + ("sin periodo" if T is None else f"T*f = {T*fk(k):.3f}, intervalos {r['pmin']:.4f}..{r['pmax']:.4f}, q = " + ("-" if q is None else f"{q*1e15:.3f} fC"))
            if grp == "c":
                q30 = qde(c, t, lee(os.path.join(M30, "f", f"bajo_{c}{t}_k{k}", "lec.log")).get("T"), k); d = None if None in (q, q30) else q / q30; G3.append(d)
                s += "; frente al esquema de MISFIT-30: " + ("-" if d is None else f"x{d:.3f}")
            print(s)
        if None in qs: Q[(grp, c, t)] = None; G2.append((grp, c, t, None))
        else: m = statistics.mean(qs); Q[(grp, c, t)] = m; G2.append((grp, c, t, max(abs(q / m - 1) for q in qs) * 100)); print(f"  q media = {m*1e15:.3f} fC, desvio maximo {G2[-1][3]:.2f} %")
print("\n## razon COARSE / FINE por esquina"); RZ = []
for c, t in G.CORN:
    a, b = Q[("c", c, t)], Q[("fn", c, t)]; RZ.append(None if None in (a, b) else a / b); print(f"  {c} {t}: " + ("-" if RZ[-1] is None else f"{RZ[-1]:.3f}"))
print("\n## los dos puestos de calibracion parados: 3,16 nA por el puesto 0 de la matriz, frente a MISFIT-29"); G6 = []
for c, t in G.CORN:
    a = lee(os.path.join(M29, "a", f"bajo_{c}{t}_oos_{g.IIDLE:.4e}", "lec.log")).get("T"); b = R[("idle", c, t, None, 0)]
    d = None if a is None or "T" not in b else (b["T"] / a - 1) * 100
    ok = d is not None and sano(b) and ((-1.5 <= d <= -0.5) if (c, t) == ("ff", "85") else abs(d) <= 0.5); G6.append(ok)
    print(f"  {c} {t}: " + ("sin periodo" if d is None else f"{d:+.3f} %, sano {sano(b)}") + f" -> {'bien' if ok else 'MAL'}")
fis = open(os.path.join(H, "fisico.txt")).read() if os.path.exists(os.path.join(H, "fisico.txt")) else "(falta fisico.txt)"; print("\n## fisico\n" + fis.strip())
lin = lambda k: next((l for l in fis.splitlines() if l.startswith(k)), "")
limpio = lambda l: "violations=0" in l and "KLayout mr 0 full 0" in l and "Circuits match uniquely" in l and "property errors: 0" in l
p1 = limpio(lin("ok:")) and limpio(lin("ok (final):")); p2 = all(bool(lin(k)) and "Circuits match uniquely" not in lin(k) for k in ("fases cruzadas:", "pozo a masa:"))
caps = sorted(float(x) for x in re.findall(r"GND ([0-9.]+)f", lin("capacidad"))); p3 = len(caps) == 2 and 0.10 <= caps[0] <= 0.25 and 1.85 <= caps[1] <= 2.25
print("\n## Veredictos"); V = lambda b: "cumplida" if b else "FALSA"
print(f"P1 (r2cal: 0 violaciones en Magic y en los dos decks de KLayout, LVS coincide, sin errores de propiedad): {V(p1)}")
print(f"P2 (dos referencias alteradas: el LVS no coincide): {V(p2)}")
print(f"P3 (cableado isla-masa: 0,10..0,25 fF sin placa y 1,85..2,25 fF con placa): {V(p3)}: {caps}")
f1 = [x for x in G1 if not x[-1]]; n1 = {k: sum(1 for x in G1 if x[4] == k) for k in ("sano", "regular", "contador")}
print(f"G1 (24 decks sanos, regulares y con la cuenta bien): {V(not f1 and n1 == {'sano': 24, 'regular': 24, 'contador': 24})} ({n1}); fallan: {f1}")
ok2 = [x[3] is not None and x[3] <= 3 for x in G2]; print(f"G2 (q igual en las tres frecuencias dentro de +-3 %, por puesto y esquina): {V(len(ok2) == 8 and all(ok2))}: " + ", ".join(f"{x[0]} {x[1]} {x[2]} " + ("-" if x[3] is None else f"{x[3]:.2f} %") for x in G2))
print(f"G3 (puesto grueso dibujado: q entre 1,00 y 1,20 veces la del esquema, 12 de 12): {V(len(G3) == 12 and all(x is not None and 1.00 <= x <= 1.20 for x in G3))}: " + ", ".join("-" if x is None else f"{x:.3f}" for x in G3))
qf = Q.get(("fn", "tt", "27")); print(f"G4 (puesto fino: q a tt 27 entre 0,8 y 1,6 fC): {V(qf is not None and 0.8e-15 <= qf <= 1.6e-15)}: " + ("-" if qf is None else f"{qf*1e15:.3f} fC"))
okr = all(x is not None for x in RZ) and max(RZ) / min(RZ) <= 1.05
print(f"G5 (la razon grueso / fino cambia menos de 5 % entre esquinas): {V(okr)}: " + ", ".join("-" if x is None else f"{x:.3f}" for x in RZ))
print(f"G6 (parados: dentro de +-0,5 % en tres esquinas; a ff 85 entre -1,5 y -0,5 %): {V(len(G6) == 4 and all(G6))} ({sum(G6)} de 4)")
inv = []
if bad: inv.append(f"decks que no acabaron en 'salida 0': {bad}")
if None in RZ or not all(x >= 1.5 for x in RZ): inv.append("testigo no visto: el puesto con placa no da al menos 1,5 veces la carga del que no la tiene")
print("tanda valida" if not inv else "TANDA INVALIDA:\n  " + "\n  ".join(inv))
