"""MISFIT-29: veredictos D1..D9 y M1..M3. Escrito y sellado antes de lanzar ningun deck. Uso: python3 analiza29.py > m29.txt
Lee los decks de gen29.lista(), los de MISFIT-28 como control (rango bajo de e1/, rango alto de a/) y macro.txt, mutantes.txt, masa.txt."""
import os, sys
import gen29 as g9
g = g9.g; G = g9.G; H = g9.H; M28 = os.path.join(H, "..", "misfit28")
from lee28 import lee


def fit(pts):
    (i1, t1), (i2, t2), (i3, t3) = pts
    def gg(il):
        a1, a3 = 1 / (i1 - il), 1 / (i3 - il); q = (t1 - t3) / (a1 - a3); td = t3 - q * a3
        return q / (i2 - il) + td - t2, q, td
    lo, hi = -i1 * 5, i1 * 0.999; flo, fhi = gg(lo)[0], gg(hi)[0]
    if flo * fhi > 0: return None
    for _ in range(200):
        mid = (lo + hi) / 2; fm = gg(mid)[0]
        if flo * fm <= 0: hi = mid
        else: lo, flo = mid, fm
    il = (lo + hi) / 2; _, q, td = gg(il); return q, il, td


def sano(r): return len(r["ed"]) == 18 and len(r["el"]) == 18 and len(r["eh"]) == 18 and not r["medias"] and r["fin"] == "salida 0"
def regular(r): return "T" in r and 0.97 <= r["pmin"] and r["pmax"] <= 1.03
def cuenta(r):
    e = r["ed"]
    if not all(k in e for k in (4, 5, 16, 17)) or "txa" not in r or "txb" not in r: return False
    return -1e-9 <= r["txa"] - e[4] <= 2e-8 and -1e-9 <= r["txb"] - e[16] <= 2e-8


def r28(c, t, rng, k, i): return lee(os.path.join(M28, "e1" if rng == "bajo" else "", "a", f"{rng}_{c}{t}_{k}_{i:.4e}", "lec.log"))
R = {}; bad = []
for x in g9.lista():
    grp, c, t, rng, k, i, kw = x; r = lee(os.path.join(g9.nombre(*x), "lec.log")); R[(grp, c, t, rng, k, i)] = r
    if r["fin"] != "salida 0": bad.append((grp, rng, c, t, k, i, r["fin"]))
D4 = []; D7 = []; FIT = {}
for rng in G.LP:
    for c, t in G.CORN:
        print(f"\n## rango {rng} · {c} {t}"); casos = g.CAL(rng); rr = {(k, i): R[("a", c, t, rng, k, i)] for k, i in casos}
        for (k, i), r in rr.items(): D4.append((rng, c, t, k, i, "sano", sano(r))); D4.append((rng, c, t, k, i, "regular", regular(r)))
        if rng == "bajo": D4 += [(rng, c, t, k, i, "contador", cuenta(r)) for (k, i), r in rr.items()]
        cal = [(i, rr[(k, i)].get("T")) for k, i in casos if k == "cal"]; fp = None if any(x[1] is None for x in cal) else fit(cal)
        c28 = [(i, r28(c, t, rng, k, i).get("T")) for k, i in casos if k == "cal"]; f28 = None if any(x[1] is None for x in c28) else fit(c28)
        if fp is None or f28 is None: print("  SIN AJUSTE:", cal, c28); D7.append((rng, c, t, None)); continue
        q, il, td = fp; FIT[(rng, c, t)] = fp; d = (q / f28[0] - 1) * 100; D7.append((rng, c, t, d))
        print(f"  Q = {q*1e15:.2f} fC (MISFIT-28: {f28[0]*1e15:.2f} fC, {d:+.2f} %), IL = {il*1e12:+.3f} pA, td = {td*1e9:.2f} ns; nodo minimo {min(r.get('xmin', 9) for r in rr.values()):.3f} V")
        for (k, i), r in sorted(rr.items(), key=lambda x: x[0][1]):
            if k != "oos": continue
            T = r.get("T"); e = None if T is None else ((q / (T - td) + il) / i - 1) * 100; D4.append((rng, c, t, k, i, "lectura", e is not None and abs(e) <= 3))
            print(f"  fuera de muestra {i:.3e} A: " + ("sin periodo" if T is None else f"error {e:+.2f} %, dispersion {r['dis']:.2f} %, intervalos {r['pmin']:.3f}..{r['pmax']:.3f}"))
print("\n## puesto 6 frente a puesto 0"); D5 = []
for c, t in G.CORN:
    for rng in G.LP:
        i = g9.IP6[rng]; a = R[("a", c, t, rng, "oos", i)].get("T"); b = R[("p6", c, t, rng, "oos", i)]; lim = 0.5 if rng == "alto" else 1.0
        d = None if a is None or "T" not in b else (b["T"] / a - 1) * 100; ok = d is not None and abs(d) <= lim and sano(b); D5.append(ok)
        print(f"  {rng} {c} {t}: " + ("sin periodo" if d is None else f"{d:+.3f} % (tope {lim} %), sano {sano(b)}") + f" -> {'bien' if ok else 'MAL'}")
print("\n## seleccion: 3,16 nA en el puesto 1 sin seleccionar"); D6 = []
for c, t in G.CORN:
    r = R[("ais", c, t, "bajo", "oos", g9.IAIS)]; n = max(len(r["ed"]), len(r["el"])); ok = n == 0 and r["fin"] == "salida 0"; D6.append(ok)
    print(f"  {c} {t}: {n} flancos (a 0,3 o 0,9 V), nodo minimo {r.get('xmin')}, {r['fin']} -> {'bien' if ok else 'MAL'}")
print("\n## testigo: +2 fF en el nodo, rango alto, 1 uA"); D8 = []; visto = []
for c, t in (("tt", "27"), ("ss", "85")):
    a = R[("a", c, t, "alto", "oos", 1e-6)].get("T"); b = R[("tw", c, t, "alto", "oos", 1e-6)].get("T"); fp = FIT.get(("alto", c, t))
    d = None if None in (a, b, fp) else ((b - fp[2]) / (a - fp[2]) - 1) * 100; D8.append(d is not None and 0.7 <= d <= 1.6); visto.append(d is not None and d >= 0.3)
    print(f"  {c} {t}: Q " + ("sin dato" if d is None else f"{d:+.3f} %") + f" -> {'bien' if D8[-1] else 'MAL'}")
print("\n## convergencia en el paso, rango alto, 1 uA, paso tres veces menor"); D9 = []
for c, t in G.CORN:
    a = R[("a", c, t, "alto", "oos", 1e-6)].get("T"); b = R[("fino", c, t, "alto", "oos", 1e-6)]
    d = None if a is None or "T" not in b else (a / b["T"] - 1) * 100; ok = d is not None and abs(d) <= 0.1 and sano(b); D9.append(ok)
    print(f"  {c} {t}: " + ("sin periodo" if d is None else f"{d:+.4f} %, sano {sano(b)}") + f" -> {'bien' if ok else 'MAL'}")
def txt(f): return open(os.path.join(H, f)).read().strip() if os.path.exists(os.path.join(H, f)) else "(falta " + f + ")"
mac, mut, masa = txt("macro.txt"), txt("mutantes.txt"), txt("masa.txt"); print("\n## fisico\n" + mac + "\n" + mut + "\n" + masa)
lin = lambda s, k: next((l for l in s.splitlines() if l.startswith(k)), "")
d1 = "violations=0" in mac and "Circuits match uniquely" in mac
d2 = "do not match" in lin(mut, "noX:") and "do not match" in lin(mut, "noGND:")
d3 = bool(lin(mut, "selcruz:")) and "Circuits match uniquely" not in lin(mut, "selcruz:")
m1 = "Circuits match uniquely" in lin(masa, "masa, corte none:"); m2 = "do not match" in lin(masa, "masa, corte matriz:"); m3 = "do not match" in lin(masa, "masa, corte fe:")
print("\n## Veredictos"); V = lambda b: "cumplida" if b else "FALSA"
print(f"D1 (macro: 0 violaciones y LVS coincide): {V(d1)}"); print(f"D2 (noX y noGND: LVS distinto): {V(d2)}"); print(f"D3 (selcruz: el LVS lo marca): {V(d3)}")
f4 = [x for x in D4 if not x[-1]]; n4 = {k: sum(1 for x in D4 if x[5] == k) for k in ("sano", "regular", "contador", "lectura")}
d4 = not f4 and n4 == {"sano": 48, "regular": 48, "contador": 24, "lectura": 24}; print(f"D4 (48 decks sanos y regulares, contador en 24, 24 lecturas dentro de +-3 %): {V(d4)} (comprobaciones {n4}); fallan: {f4}")
print(f"D5 (puesto 6 frente a puesto 0): {V(len(D5) == 8 and all(D5))} ({sum(D5)} de 8)"); print(f"D6 (puesto sin seleccionar: ningun flanco): {V(len(D6) == 4 and all(D6))} ({sum(D6)} de 4)")
ok7 = [x[3] is not None and ((0.1 <= x[3] <= 2.5) if x[0] == "alto" else abs(x[3]) <= 1.0) for x in D7]
print(f"D7 (Q frente a MISFIT-28: alto +0,1..+2,5 %, bajo +-1,0 %): {V(len(ok7) == 8 and all(ok7))} ({sum(ok7)} de 8): " + ", ".join(f"{x[0]} {x[1]} {x[2]} " + ("-" if x[3] is None else f"{x[3]:+.2f}") for x in D7))
print(f"D8 (testigo +2 fF: Q alto +0,7..+1,6 %): {V(len(D8) == 2 and all(D8))} ({sum(D8)} de 2)"); print(f"D9 (rango alto, paso tres veces menor: periodo dentro de 0,1 %): {V(len(D9) == 4 and all(D9))} ({sum(D9)} de 4)")
print(f"M1 (copia sin tomas: coincide): {V(m1)}"); print(f"M2 (masa de la matriz cortada: distinto): {V(m2)}"); print(f"M3 (masa de la parte analogica cortada: distinto): {V(m3)}")
inv = []
if bad: inv.append(f"decks que no acabaron en 'salida 0': {bad}")
if not (len(visto) == 2 and all(visto)): inv.append("testigo de +2 fF no visto (cambio de Q menor de +0,3 %)")
print("tanda valida" if not inv else "TANDA INVALIDA:\n  " + "\n  ".join(inv))
