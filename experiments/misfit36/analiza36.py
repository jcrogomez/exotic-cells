"""MISFIT-36: veredictos W1..W9. Sellado antes de la pasada oficial. Uso: python3 analiza36.py > m36.txt
Tambien: python3 analiza36.py limpio <filas>  -> sale con 0 si el bloque de esas filas cerro limpio (lo usa corre.sh)."""
import json, os, re, sys
LF = "/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow"; H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "instrument", "misfit36")); import gen_def
rd = lambda f: open(os.path.join(H, f), errors="replace").read() if os.path.exists(os.path.join(H, f)) else ""
def bloque(rows):
    """(cierra limpio, texto)"""
    f = f"{LF}/misfit36_core_r{rows}/runs/core/final"; log = rd(f"harden_r{rows}.log")
    if not log: return None, "no se corrio"
    if not os.path.exists(f + "/metrics.json"):
        m = re.search(r"\[(DPL-\d+)\]\s+([^\n]*?)\s{2,}", log) or re.search(r"ERROR\s+([^\n]{0,90})", log); return False, "NO cierra (" + (" ".join(m.groups()) if m else "sin metricas") + ")"
    m = json.load(open(f + "/metrics.json")); de = open(f"{f}/def/misfit36_core.def").read(); i = de.index("\nNETS "); s = de[i:de.index("END NETS", i)]
    ylim = rows * 2.72 - 7.04; below = 0.0
    for body in re.findall(r"(?:ROUTED|NEW)\s+met4\s+(?:\d+\s+)?((?:\(\s*[\d*]+\s+[\d*]+(?:\s+\d+)?\s*\)\s*)+)", s):
        px = py = None
        for x, y in re.findall(r"\(\s*([\d*]+)\s+([\d*]+)", body):
            x = px if x == "*" else int(x); y = py if y == "*" else int(y)
            if px is not None and min(y, py) / 1000 < ylim: below += (abs(x - px) + abs(y - py)) / 1000
            px, py = x, y
    pp = {n: (int(x), int(y)) for n, x, y in re.findall(r"- (\S+) \+ NET \S+ .*?(?:PLACED|FIXED) \( (\d+) (\d+) \)", de[de.index("\nPINS "):de.index("END PINS")], re.S)}
    mal = [n for n, _, x in gen_def.PINS if pp.get(n) != (int(round(x * 1000)), 500)]
    nl = open(f"{f}/nl/misfit36_core.nl.v").read(); pg = sorted(re.findall(r"(sky130_fd_sc_hd__\w+) \\u_pg([01])\.(u_\w+) ", nl))
    want = sorted((c, g, n) for g in "01" for c, n in (("sky130_fd_sc_hd__and2_1", "u_and"), ("sky130_fd_sc_hd__inv_1", "u_inv"), ("sky130_fd_sc_hd__nor2_1", "u_n1"), ("sky130_fd_sc_hd__nor2_1", "u_n2"), ("sky130_fd_sc_hd__dlygate4sd3_1", "u_d1"), ("sky130_fd_sc_hd__dlygate4sd3_1", "u_d2"), ("sky130_fd_sc_hd__inv_1", "u_i1")))
    ok = (m.get("magic__drc_error__count") == 0 and m.get("design__lvs_error__count") == 0 and m.get("timing__setup_vio__count") == 0 and m.get("timing__hold_vio__count") == 0 and below == 0 and not mal and pg == want)
    cells = m["design__instance__area__stdcell"] - m["design__instance__area__class:fill_cell"] - m["design__instance__area__class:tap_cell"]
    return ok, (f"{'cierra limpio' if ok else 'NO limpio'} | DRC {m.get('magic__drc_error__count')}, LVS {m.get('design__lvs_error__count')}, setup ws {m.get('timing__setup__ws'):.2f} ns, hold ws {m.get('timing__hold__ws'):.2f} ns, viol. setup {m.get('timing__setup_vio__count')}, "
                f"hold {m.get('timing__hold_vio__count')} | celdas {cells:.0f} um2, met4 bajo y = {ylim:.2f}: {below:.1f} um, pines inferiores fuera de plantilla: {mal}, generadores de fases intactos (14 celdas): {pg == want}")
if len(sys.argv) > 2 and sys.argv[1] == "limpio": sys.exit(0 if bloque(int(sys.argv[2]))[0] else 1)
def cuenta(f):
    m = re.findall(r"TESTS=(\d+) PASS=(\d+) FAIL=(\d+) SKIP=(\d+)", rd(f)); return tuple(map(int, m[-1])) if m else None
T = os.path.join("..", "..", "instrument", "misfit36", "test"); a, b, mu = cuenta(os.path.join(T, "a.txt")), cuenta(os.path.join(T, "b.txt")), cuenta(os.path.join(T, "m.txt")); gl = cuenta(os.path.join("..", "..", "instrument", "misfit36", "gl.txt"))
print(f"pruebas A: {a}; pruebas B: {b}; mutante: {mu}; puertas: {gl}")
B = {r: bloque(r) for r in (36, 40)}; [print(f"{r} filas: {B[r][1]}") for r in (36, 40)]
def lin(f): return {l.split(":")[0]: l for l in rd(f).splitlines() if ": DRC-GDS" in l}
mc, tl = lin("macro.txt"), lin("tesela.txt"); MV = ("ok", "noXcal", "noGNDcal", "noVDDcal", "fasecruz"); TV = ("ok", "noGND2", "noVDD2", "selcruz", "noGND1", "noEN", "selabierto", "fasecruz", "fasecorta")
print("macro:"); [print("  " + mc.get(k, f"{k}: (falta)")) for k in MV]; print("tesela:"); [print("  " + tl.get(k, f"{k}: (falta)")) for k in TV]
pc = rd("precheck.txt").strip(); kl = {l.split(" |")[0]: l for l in rd("klayout.txt").splitlines() if " | KLayout mr:" in l}; print(pc or "(falta precheck.txt)"); [print(kl.get(t, f"{t}: (falta)")) for t in ("reader2c_macro", "tt_um_misfit36")]
def c(d, k):
    l = d.get(k, ""); drc = re.search(r"violations=(\d+)", l); lost = re.search(r"only through the substrate: (\d+)", l)
    return dict(drc=int(drc.group(1)) if drc else None, match="Circuits match uniquely" in l, prop="property errors: 0" in l, lost=int(lost.group(1)) if lost else None, hay="Final result" in l)
sano = lambda d: c(d, "ok")["drc"] == 0 and c(d, "ok")["match"] and c(d, "ok")["prop"] and c(d, "ok")["lost"] == 0
lvsno = lambda d, k: c(d, k)["hay"] and not c(d, k)["match"]; masasi = lambda d, k: c(d, k)["match"] and (c(d, k)["lost"] or 0) > 0
def nk(t, deck):
    x = re.search(rf"KLayout {deck}: (\d+)", kl.get(t, "")); return int(x.group(1)) if x else None
V = lambda x: "cumplida" if x else "FALSA"; pm = re.search(r"precheck: (\w+); pasan (\d+); fallan (\d+)", pc)
w1 = a == (16, 16, 0, 0) and b == (5, 5, 0, 0) and mu is not None and mu[2] >= 1
w2 = B[36][0] is False and B[40][0] is True
w3 = sano(mc); w4 = all(lvsno(mc, k) for k in ("noXcal", "noVDDcal", "fasecruz")) and masasi(mc, "noGNDcal")
w5 = sano(tl); w6 = all(lvsno(tl, k) for k in ("noVDD2", "selcruz", "noEN", "selabierto", "fasecruz", "fasecorta")) and all(masasi(tl, k) for k in ("noGND2", "noGND1"))
w7 = bool(pm) and pm.group(1) == "pasa" and pm.group(2) == "15" and pm.group(3) == "0"; w8 = gl == (8, 8, 0, 0)
w9 = all(nk(t, d) == 0 for t in ("reader2c_macro", "tt_um_misfit36") for d in ("mr", "full"))
print(f"W1 (pruebas: A 16 de 16, B 5 de 5, y el mutante hace fallar alguna): {V(w1)}")
print(f"W2 (el nucleo con calibrador no cierra en 36 filas y cierra limpio en 40, con los 14 celdas de los generadores intactas): {V(w2)}")
print(f"W3 (macro con calibrador: 0 violaciones, LVS coincide, masa continua): {V(w3)}")
print(f"W4 (a ciegas, macro: noXcal, noVDDcal y fasecruz no coinciden en LVS; noGNDcal coincide y la comprobacion de masa lo marca): {V(w4)}")
print(f"W5 (tesela con calibrador: 0 violaciones, LVS coincide, masa continua): {V(w5)}")
print(f"W6 (a ciegas, tesela: seis mutantes de cableado no coinciden en LVS; los dos de masa coinciden y la comprobacion de masa los marca): {V(w6)}")
print(f"W7 (a ciegas: precheck 15 de 15): {V(w7)}")
print(f"W8 (a ciegas: netlist de puertas del nucleo colocado, 8 de 8): {V(w8)}")
print(f"W9 (a ciegas: los dos decks de KLayout dan 0 en el macro y en la tesela): {V(w9)}: {[nk(t, d) for t in ('reader2c_macro', 'tt_um_misfit36') for d in ('mr', 'full')]}")
print("SE ADOPTA: " + ("la tesela de ensayo con el calibrador dentro" if w1 and w3 and w4 and w5 and w6 and w7 and (B[36][0] or B[40][0]) else "nada"))
inv = [f"macro {k}" for k in MV if not c(mc, k)["hay"]] + [f"tesela {k}" for k in TV if not c(tl, k)["hay"]] + ([] if pm else ["precheck"]) + ([] if gl else ["puertas"]) + [f"KLayout {t}" for t in ("reader2c_macro", "tt_um_misfit36") if nk(t, "mr") is None or nk(t, "full") is None]
print("pasada valida" if not inv else f"PASADA INVALIDA: sin resultado en {inv}")
