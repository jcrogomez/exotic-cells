"""MISFIT-33: veredictos N1..N5. Escrito y sellado antes de la corrida oficial. Uso: python3 analiza33.py > m33.txt
'limpio' como en MISFIT-10 y 13: el flujo termina, DRC de Magic 0, LVS 0, 0 violaciones de setup y hold, 0 um de met4 de senal bajo
la obstruccion; y ademas los 28 pines del borde inferior estan donde dice la plantilla."""
import json, os, re, sys
LF = "/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow"; H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "instrument", "misfit33")); import gen_def
A0 = 9069.0                                     # celdas del nucleo de control de MISFIT-13 (m13_v1.txt, v0), um2
def cuenta(f):
    p = os.path.join(H, "..", "..", "instrument", "misfit33", "test", f)
    m = re.findall(r"TESTS=(\d+) PASS=(\d+) FAIL=(\d+) SKIP=(\d+)", open(p, errors="replace").read()) if os.path.exists(p) else []
    return tuple(map(int, m[-1])) if m else None
a, b, mu = cuenta("a.txt"), cuenta("b.txt"), cuenta("m.txt"); print(f"pruebas A (13 de siempre + 3 del registro de asiento): {a}\npruebas B (lector 2 en el puesto 1, lineas de asiento): {b}\nmutante: {mu}")
res = {}; area = {}
for rows in (32, 36):
    d = f"{LF}/misfit33_core_r{rows}"; f = d + "/runs/core/final"; lg = os.path.join(H, f"harden_r{rows}.log")
    if not os.path.exists(lg): print(f"{rows} filas: no se corrio"); continue
    log = open(lg, errors="replace").read()
    if not os.path.exists(f + "/metrics.json"):
        why = "sin metricas"
        for pat in (r"ERROR\s+\[(\w+-\d+)\]\s+([^\n]*?)\s+openroad", r"\[(DPL-\d+)\]\s+([^\n]*)", r"\[(GRT-\d+)\]\s+([^\n]*)", r"\[(DRT-\d+)\]\s+([^\n]*)"):
            m = re.search(pat, log)
            if m: why = " ".join(m.groups())[:110]; break
        res[rows] = False; print(f"{rows} filas: NO cierra ({why}; ultima linea: {([l for l in log.splitlines() if l.strip()][-1:] or [''])[0][:80]})"); continue
    m = json.load(open(f + "/metrics.json")); de = open(f"{f}/def/misfit33_core.def").read(); i = de.index("\nNETS "); s = de[i:de.index("END NETS", i)]
    ylim = rows * 2.72 - 7.04; below = 0.0
    for body in re.findall(r"(?:ROUTED|NEW)\s+met4\s+(?:\d+\s+)?((?:\(\s*[\d*]+\s+[\d*]+(?:\s+\d+)?\s*\)\s*)+)", s):
        px = py = None
        for x, y in re.findall(r"\(\s*([\d*]+)\s+([\d*]+)", body):
            x = px if x == "*" else int(x); y = py if y == "*" else int(y)
            if px is not None and min(y, py) / 1000 < ylim: below += (abs(x - px) + abs(y - py)) / 1000
            px, py = x, y
    pp = {n: (int(x), int(y)) for n, x, y in re.findall(r"- (\S+) \+ NET \S+ .*?(?:PLACED|FIXED) \( (\d+) (\d+) \)", de[de.index("\nPINS "):de.index("END PINS")], re.S)}
    mal = [n for n, _, x in gen_def.PINS if pp.get(n) != (int(round(x * 1000)), 500)]
    ok = (m.get("magic__drc_error__count") == 0 and m.get("design__lvs_error__count") == 0 and m.get("timing__setup_vio__count") == 0 and m.get("timing__hold_vio__count") == 0 and below == 0 and not mal)
    cells = m["design__instance__area__stdcell"] - m["design__instance__area__class:fill_cell"] - m["design__instance__area__class:tap_cell"]; res[rows] = ok; area[rows] = cells
    print(f"{rows} filas: {'cierra limpio' if ok else 'NO limpio'} | DRC {m.get('magic__drc_error__count')}, LVS {m.get('design__lvs_error__count')}, setup ws {m.get('timing__setup__ws'):.2f} ns, hold ws {m.get('timing__hold__ws'):.2f} ns, "
          f"viol. setup {m.get('timing__setup_vio__count')}, hold {m.get('timing__hold_vio__count')} | celdas {cells:.0f} um2 ({(cells/A0-1)*100:+.1f} % frente al control de MISFIT-13), cable {m.get('route__wirelength')} um, "
          f"met4 bajo y = {ylim:.2f}: {below:.1f} um, pines inferiores fuera de plantilla: {mal}")
V = lambda x: "cumplida" if x else "FALSA"
print(f"N1 (16 de 16 en A y 3 de 3 en B): {V(a == (16, 16, 0, 0) and b == (3, 3, 0, 0))}")
print(f"N2 (el mutante hace fallar al menos una prueba de B): {V(mu is not None and mu[2] >= 1)}")
print(f"N3 (apuesta: el bloque de 32 filas cierra limpio): {V(res.get(32) is True)}")
print("N4 (si no, el de 36 filas cierra limpio): " + ("no aplica (32 filas cierra)" if res.get(32) else V(res.get(36) is True)))
ar = area.get(32, area.get(36)); print("N5 (celdas entre +2 y +7 % sobre el control de MISFIT-13): " + ("sin dato" if ar is None else f"{V(2 <= (ar/A0-1)*100 <= 7)} ({(ar/A0-1)*100:+.1f} %)"))
adop = 32 if res.get(32) else 36 if res.get(36) else None
print("SE ADOPTA: " + (f"misfit33_core de {adop} filas" if adop and a == (16, 16, 0, 0) and b == (3, 3, 0, 0) and mu and mu[2] >= 1 else "nada: " + ("pruebas o mutante" if adop else "ningun bloque cierra")))
