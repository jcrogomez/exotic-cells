"""MISFIT-30: veredictos F1..F9, H1, H2. Escrito y sellado antes de lanzar ningun deck de la lista. Uso: python3 analiza30.py > m30.txt
Control: la calibracion con fuente ideal de MISFIT-29 (grupo a) por esquina y rango; con ella cada periodo se pasa a corriente
equivalente I_eq, y la carga por paquete es q = I_eq / f."""
import os, statistics
import gen30 as g
g9 = g.g9; G = g.G; H = g.H; M29 = os.path.join(H, "..", "misfit29")
from lee28 import lee
from analiza29_fit import fit


def sano(r): return len(r["ed"]) == 18 and len(r["el"]) == 18 and len(r["eh"]) == 18 and not r["medias"] and r["fin"] == "salida 0"
def regular(r, f):                                                   # cada intervalo a menos de un ciclo de reloj (o 3 %) de la media
    if "T" not in r: return False
    lim = max(0.03 * r["T"], 1.05 / f); return (1 - r["pmin"]) * r["T"] <= lim and (r["pmax"] - 1) * r["T"] <= lim
def cuenta(r):
    e = r["ed"]
    if not all(k in e for k in (4, 5, 16, 17)) or "txa" not in r or "txb" not in r: return False
    return -1e-9 <= r["txa"] - e[4] <= 2e-8 and -1e-9 <= r["txb"] - e[16] <= 2e-8


FIT29 = {}
for rng in G.LP:
    for c, t in G.CORN:
        pts = [(i, lee(os.path.join(M29, "a", f"{rng}_{c}{t}_cal_{i:.4e}", "lec.log")).get("T")) for k, i in g9.g.CAL(rng) if k == "cal"]
        FIT29[(rng, c, t)] = None if any(p[1] is None for p in pts) else fit(pts)
def ieq(rng, c, t, T):
    fp = FIT29[(rng, c, t)]
    return None if fp is None or T is None or T <= fp[2] else fp[0] / (T - fp[2]) + fp[1]

R = {}; bad = []
for x in g.lista():
    grp, c, t, rng, k, kw = x; r = lee(os.path.join(g.nombre(*x), "lec.log")); R[(grp, c, t, rng, k)] = r
    if r["fin"] != "salida 0": bad.append((grp, rng, c, t, k, r["fin"]))
fk = lambda k: g.F0 / 2 ** k
def qef(grp, c, t, rng, k):
    i = ieq(rng, c, t, R[(grp, c, t, rng, k)].get("T")); return None if i is None else i / fk(k)

F1 = []; QB = {}; F2 = []
for c, t in G.CORN:
    print(f"\n## rango bajo · {c} {t} · calibrador a f = 50 MHz / 2^k"); rr = {k: R[("f", c, t, "bajo", k)] for k in g.KBAJO}
    for k, r in rr.items(): F1 += [(c, t, k, "sano", sano(r)), (c, t, k, "regular", regular(r, fk(k))), (c, t, k, "contador", cuenta(r))]
    pts = [(fk(k), rr[k].get("T")) for k in g.KCAL]; fp = None if any(p[1] is None for p in pts) else fit(pts)
    if fp is None: print("  SIN AJUSTE propio:", pts)
    else: print(f"  ajuste propio (k = {g.KCAL}): paquetes por ciclo n0 = {fp[0]:.3f}, fL = {fp[1]:+.1f} Hz, td = {fp[2]*1e9:.2f} ns")
    qs = []
    for k in g.KBAJO:
        r = rr[k]; T = r.get("T"); q = qef("f", c, t, "bajo", k); qs.append(q); s = f"  k = {k:2d}, f = {fk(k):.4e} Hz: "
        if T is None: print(s + "sin periodo"); continue
        s += f"T = {T:.6e} s, T*f = {T*fk(k):.3f}, intervalos {r['pmin']:.4f}..{r['pmax']:.4f}, q = " + ("-" if q is None else f"{q*1e15:.3f} fC")
        if k in g.KOOS:
            e = None if fp is None or T <= fp[2] else ((fp[0] / (T - fp[2]) + fp[1]) / fk(k) - 1) * 100; F1.append((c, t, k, "lectura", e is not None and abs(e) <= 3))
            s += "; lectura propia " + ("-" if e is None else f"{e:+.2f} %")
        print(s)
    if None in qs: F2.append((c, t, None)); QB[(c, t)] = None
    else:
        m = statistics.mean(qs); QB[(c, t)] = m; d = [(q / m - 1) * 100 for q in qs]; F2.append((c, t, max(abs(x) for x in d)))
        print(f"  q media = {m*1e15:.3f} fC; desvios por k: " + ", ".join(f"{x:+.2f}" for x in d) + " %")
print("\n## calibrador presente y parado: 3,16 nA por el puesto 0, frente a MISFIT-29"); F5 = []
for c, t in G.CORN:
    a = lee(os.path.join(M29, "a", f"bajo_{c}{t}_oos_{g.IIDLE:.4e}", "lec.log")).get("T"); b = R[("idle", c, t, "bajo", 0)]
    d = None if a is None or "T" not in b else (b["T"] / a - 1) * 100; ok = d is not None and abs(d) <= 0.5 and sano(b); F5.append(ok)
    print(f"  {c} {t}: " + ("sin periodo" if d is None else f"{d:+.3f} %, sano {sano(b)}") + f" -> {'bien' if ok else 'MAL'}")
print("\n## testigo: condensador de 2,2 fF en vez de 2,0 fF, k = 4"); F6 = []; visto = []
for c, t in (("tt", "27"), ("ss", "85")):
    a = qef("f", c, t, "bajo", 4); b = qef("wit", c, t, "bajo", 4); d = None if None in (a, b) else (b / a - 1) * 100
    F6.append(d is not None and 4 <= d <= 10); visto.append(d is not None and d >= 2); print(f"  {c} {t}: q " + ("sin dato" if d is None else f"{d:+.2f} %") + f" -> {'bien' if F6[-1] else 'MAL'}")
print("\n## mutante: el interruptor de vaciado no cierra nunca (p2 = 0), tt 27, k = 4")
r = R[("mut", "tt", "27", "bajo", 4)]; f7 = len(r["ed"]) < 18 and r["fin"] == "salida 0"; print(f"  flancos a 0,9 V: {len(r['ed'])}, {r['fin']} -> {'bien' if f7 else 'MAL'}")
print("\n## sin tiempo muerto entre fases, tt 27"); F8 = []
for k in (4, 0):
    a = qef("f", "tt", "27", "bajo", k); b = qef("nd", "tt", "27", "bajo", k); d = None if None in (a, b) else (b / a - 1) * 100
    F8.append(d is not None and abs(d) <= 5 and sano(R[("nd", "tt", "27", "bajo", k)])); print(f"  k = {k}: q " + ("sin dato" if d is None else f"{d:+.2f} %") + f" -> {'bien' if F8[-1] else 'MAL'}")
print("\n## convergencia en el paso: k = 4 con paso tres veces menor"); F9 = []
for c, t in G.CORN:
    a = R[("f", c, t, "bajo", 4)].get("T"); b = R[("fino", c, t, "bajo", 4)]
    d = None if a is None or "T" not in b else (a - b["T"]) * 10 * fk(4); ok = d is not None and abs(d) <= 1.05 and sano(b); F9.append(ok)
    print(f"  {c} {t}: " + ("sin periodo" if d is None else f"diez intervalos difieren {d:+.3f} ciclos de reloj, sano {sano(b)}") + f" -> {'bien' if ok else 'MAL'}")
print("\n## rango alto, k = 1 y 0"); H1 = []; H2 = []
for c, t in G.CORN:
    qs = []
    for k in g.KALTO:
        r = R[("h", c, t, "alto", k)]; ok = sano(r) and regular(r, fk(k)); H1.append(ok); q = qef("h", c, t, "alto", k); qs.append(q)
        print(f"  {c} {t} k = {k}: " + ("sin periodo" if "T" not in r else f"T*f = {r['T']*fk(k):.3f}, intervalos {r['pmin']:.4f}..{r['pmax']:.4f}, q = " + ("-" if q is None else f"{q*1e15:.3f} fC")) + f" -> {'bien' if ok else 'MAL'}")
    ra = None if None in qs or QB[(c, t)] is None else statistics.mean(qs) / QB[(c, t)]; H2.append(ra); print(f"  {c} {t}: q alto / q bajo = " + ("-" if ra is None else f"{ra:.3f}"))

print("\n## Veredictos"); V = lambda b: "cumplida" if b else "FALSA"
f1 = [x for x in F1 if not x[-1]]; n1 = {k: sum(1 for x in F1 if x[3] == k) for k in ("sano", "regular", "contador", "lectura")}
print(f"F1 (24 decks sanos, regulares y con la cuenta bien; 12 lecturas propias dentro de +-3 %): {V(not f1 and n1 == {'sano': 24, 'regular': 24, 'contador': 24, 'lectura': 12})} (comprobaciones {n1}); fallan: {f1}")
ok2 = [x[2] is not None and x[2] <= 5 for x in F2]; print(f"F2 (q igual en las seis frecuencias dentro de +-5 %, por esquina): {V(len(ok2) == 4 and all(ok2))}: " + ", ".join(f"{x[0]} {x[1]} " + ("-" if x[2] is None else f"{x[2]:.2f} %") for x in F2))
q0 = QB.get(("tt", "27")); d3 = [None if q0 is None or QB[ct] is None else (QB[ct] / q0 - 1) * 100 for ct in G.CORN]
print(f"F3 (q de cada esquina dentro de +-10 % de la de tt 27): {V(all(x is not None and abs(x) <= 10 for x in d3))}: " + ", ".join("-" if x is None else f"{x:+.2f} %" for x in d3))
print(f"F4 (q a tt 27 entre 2,0 y 4,5 fC): {V(q0 is not None and 2.0e-15 <= q0 <= 4.5e-15)}: " + ("-" if q0 is None else f"{q0*1e15:.3f} fC"))
print(f"F5 (calibrador parado: periodo dentro de +-0,5 % del de MISFIT-29): {V(len(F5) == 4 and all(F5))} ({sum(F5)} de 4)")
print(f"F6 (testigo +10 % de condensador: q +4..+10 %): {V(len(F6) == 2 and all(F6))} ({sum(F6)} de 2)")
print(f"F7 (mutante sin vaciado: menos de 18 flancos): {V(f7)}")
print(f"F8 (sin tiempo muerto: q cambia menos de +-5 %): {V(len(F8) == 2 and all(F8))} ({sum(F8)} de 2)")
print(f"F9 (paso tres veces menor: diez intervalos a menos de un ciclo de reloj): {V(len(F9) == 4 and all(F9))} ({sum(F9)} de 4)")
print(f"H1 (rango alto: 8 decks sanos y regulares): {V(len(H1) == 8 and all(H1))} ({sum(H1)} de 8)")
print(f"H2 (q alto / q bajo entre 1,1 y 1,8): {V(all(x is not None and 1.1 <= x <= 1.8 for x in H2))}")
inv = []
if bad: inv.append(f"decks que no acabaron en 'salida 0': {bad}")
if not (len(visto) == 2 and all(visto)): inv.append("testigo de +10 % de condensador no visto (q sube menos de +2 %)")
print("tanda valida" if not inv else "TANDA INVALIDA:\n  " + "\n  ".join(inv))
