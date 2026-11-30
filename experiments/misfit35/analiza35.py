"""MISFIT-35: veredictos V1..V4. Sellado antes de la primera corrida. Uso: python3 analiza35.py > m35.txt"""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(H, f), errors="replace").read() if os.path.exists(os.path.join(H, f)) else ""
g = dict(re.findall(r"^(gl|gl_mut): TESTS=(\d+ PASS=\d+ FAIL=\d+ SKIP=\d+)", rd("gl.txt"), re.M)); k = {l.split(" |")[0]: l for l in rd("klayout.txt").splitlines() if " | KLayout mr:" in l}
print("puertas:", g); [print(k.get(t, f"{t}: (falta)")) for t in ("reader2_unit", "reader2_macro", "tt_um_misfit34")]
num = lambda s: tuple(map(int, re.findall(r"\d+", s))) if s else None
a, m = num(g.get("gl")), num(g.get("gl_mut"))
def n(t, deck):
    x = re.search(rf"KLayout {deck}: (\d+)", k.get(t, "")); return int(x.group(1)) if x else None
V = lambda b: "cumplida" if b else "FALSA"; T = ("reader2_unit", "reader2_macro", "tt_um_misfit34")
print(f"V1 (netlist de puertas del nucleo colocado: 6 de 6): {V(a == (6, 6, 0, 0))}")
print(f"V2 (con dos lineas de asiento cambiadas falla al menos una): {V(m is not None and m[2] >= 1)}")
print(f"V3 (deck de fabricacion de KLayout: 0 en unidad, macro y tesela): {V(all(n(t, 'mr') == 0 for t in T))}: {[n(t, 'mr') for t in T]}")
print(f"V4 (apuesta sin base: deck completo con las reglas de frente activadas, 0 en los tres): {V(all(n(t, 'full') == 0 for t in T))}: {[n(t, 'full') for t in T]}")
inv = ([] if a and m else ["sin resultado de las pruebas de puertas"]) + [f"sin informe de KLayout para {t}" for t in T if n(t, "mr") is None or n(t, "full") is None]
print("corrida valida" if not inv else "CORRIDA INVALIDA: " + "; ".join(inv))
