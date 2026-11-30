"""MISFIT-32: veredictos T1..T6. Sellado antes de lanzar ningun deck de la lista. Uso: python3 analiza32.py > m32.txt
Control: calibracion con fuente ideal de MISFIT-29 (periodo -> corriente equivalente; q = I_eq / f).
Referencia de cada deck: el mismo puesto con fases ideales de 1 ns de tiempo muerto y flancos de 0,1 ns (MISFIT-31, grupo c, misma esquina y k)."""
import os, re
import gen32 as g
G = g.G; H = g.H; M29 = os.path.join(H, "..", "misfit29"); M31 = os.path.join(H, "..", "misfit31")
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
def fasesmed(f):
    d = {}
    if not os.path.exists(f): return d
    for l in open(f, errors="replace"):
        m = re.match(r"^(g1f|g2r|g2f|g1r|gbr) = ([-+0-9.eE]+)", l)
        if m: d[m.group(1)] = float(m.group(2))
    return d

FIT = {}
for c, t in G.CORN:
    pts = [(i, lee(os.path.join(M29, "a", f"bajo_{c}{t}_cal_{i:.4e}", "lec.log")).get("T")) for k, i in g.g9.g.CAL("bajo") if k == "cal"]
    FIT[(c, t)] = None if any(p[1] is None for p in pts) else fit(pts)
fk = lambda k: g.F0 / 2 ** k
def qde(c, t, T, k):
    fp = FIT[(c, t)]
    return None if fp is None or T is None or T <= fp[2] else (fp[0] / (T - fp[2]) + fp[1]) / fk(k)
def qref(c, t, k): return qde(c, t, lee(os.path.join(M31, "c", f"bajo_{c}{t}_k{k}", "lec.log")).get("T"), k)

R = {}; D = {}; bad = []
for x in g.lista():
    grp, c, t, k, kw = x; key = (grp, c, t, k, tuple(sorted(kw.items()))); p = os.path.join(g.nombre(*x), "lec.log"); r = lee(p); R[key] = r
    if r["fin"] != "salida 0": bad.append((key, r["fin"]))
    q = qde(c, t, r.get("T"), k); q0 = qref(c, t, k); D[key] = None if None in (q, q0) else (q / q0 - 1) * 100
    s = f"{grp} {c} {t} k = {k} {dict(kw)}: " + ("sin periodo" if "T" not in r else f"T*f = {r['T']*fk(k):.3f}, q = " + ("-" if q is None else f"{q*1e15:.3f} fC") + ", frente a la referencia " + ("-" if D[key] is None else f"{D[key]:+.2f} %")) + f", sano {sano(r)}"
    if grp == "gen":
        m = fasesmed(p); d12 = m["g2r"] - m["g1f"] if "g2r" in m and "g1f" in m else None; d21 = m["g1r"] - m["g2f"] if "g1r" in m and "g2f" in m else None
        sk = m["gbr"] - m["g1f"] if "gbr" in m and "g1f" in m else None
        tc = 1 / fk(k); d12, d21, sk = (None if v is None else ((v + tc / 4) % tc) - tc / 4 for v in (d12, d21, sk)); R[key]["dead"] = (d12, d21)   # el indice del flanco puede caer un ciclo antes o despues
        s += "; tiempos muertos a 0,9 V: " + ", ".join("-" if v is None else f"{v*1e9:.3f} ns" for v in (d12, d21)) + "; p1b tras p1: " + ("-" if sk is None else f"{sk*1e12:.0f} ps") + f"; regular {regular(r, fk(k))}, contador {cuenta(r)}"
    print(s)
def sel(grp, cond): return [(k, D[k]) for k in D if k[0] == grp and cond(k)]
kwd = lambda k: dict(k[4]); ok = lambda L, lim: bool(L) and all(v is not None and abs(v) <= lim and sano(R[k]) for k, v in L)
t1 = sel("dt", lambda k: (k[1], k[2]) == ("tt", "27") and kwd(k)["dt"] in (5e-10, 2e-9, 4e-9))
t2a = sel("dt", lambda k: kwd(k)["dt"] == 2e-10); t2b = sel("dt", lambda k: (k[1], k[2]) != ("tt", "27") and kwd(k)["dt"] == 4e-9)
t3 = sel("ed", lambda k: True); t4 = sel("sk", lambda k: True); t5 = sel("gen", lambda k: True); w = sel("dt", lambda k: kwd(k)["dt"] == 0.0)
ok5 = len(t5) == 6 and all(v is not None and abs(v) <= 3 and sano(R[k]) and regular(R[k], fk(k[3])) and cuenta(R[k]) and all(d is not None and d >= 1.5e-10 for d in R[k]["dead"]) for k, v in t5)
print("\n## Veredictos"); V = lambda b: "cumplida" if b else "FALSA"; fm = lambda L: ", ".join("-" if v is None else f"{v:+.2f}" for k, v in L)
print(f"T1 (tiempo muerto 0,5 / 2 / 4 ns a tt 27: q dentro de +-1 % de la referencia): {V(len(t1) == 3 and ok(t1, 1))}: {fm(t1)}")
print(f"T2 (tiempo muerto 0,2 ns en tres esquinas: +-2 %; 4 ns a ff -40 y ss 85: +-1 %): {V(len(t2a) == 3 and ok(t2a, 2) and len(t2b) == 2 and ok(t2b, 1))}: {fm(t2a)} | {fm(t2b)}")
print(f"T3 (flancos de 0,3 y 1,0 ns: +-2 %): {V(len(t3) == 2 and ok(t3, 2))}: {fm(t3)}")
print(f"T4 (p1b desplazada +-0,2 ns: +-1,5 %): {V(len(t4) == 2 and ok(t4, 1.5))}: {fm(t4)}")
print(f"T5 (generador de celdas, 6 decks: sanos, regulares, contador bien, los dos tiempos muertos >= 0,15 ns, q dentro de +-3 %): {V(ok5)}: {fm(t5)}")
vw = w[0][1] if len(w) == 1 else None; print(f"T6 (testigo, sin tiempo muerto: q +1,5..+6 %): {V(vw is not None and 1.5 <= vw <= 6)}: " + ("-" if vw is None else f"{vw:+.2f} %"))
inv = []
if bad: inv.append(f"decks que no acabaron en 'salida 0': {bad}")
if vw is None or vw < 1.0: inv.append("testigo no visto: sin tiempo muerto q sube menos de +1 %")
print("tanda valida" if not inv else "TANDA INVALIDA:\n  " + "\n  ".join(inv))
