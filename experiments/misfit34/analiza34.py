"""MISFIT-34: veredictos U1..U6. Sellado antes de la pasada oficial. Uso: python3 analiza34.py > m34.txt
Lee bloque/metrics.json, tesela.txt (una linea por variante, de instrument/misfit34/lvs.sh) y precheck.txt."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(H, f), errors="replace").read() if os.path.exists(os.path.join(H, f)) else ""
m = json.loads(rd("bloque/metrics.json") or "{}"); t = {l.split(":")[0]: l for l in rd("tesela.txt").splitlines() if ":" in l}; pc = rd("precheck.txt").strip()
print("bloque:", {k: m.get(k) for k in ("magic__drc_error__count", "design__lvs_error__count", "timing__setup_vio__count", "timing__hold_vio__count", "timing__setup__ws", "timing__hold__ws")})
for k in ("ok", "noGND2", "noVDD2", "selcruz", "noGND1", "noEN", "selabierto"): print(t.get(k, f"{k}: (falta)"))
print(pc or "(falta precheck.txt)")
def campos(k):
    l = t.get(k, ""); drc = re.search(r"violations=(\d+)", l); lost = re.search(r"only through the substrate: (\d+)", l)
    return (int(drc.group(1)) if drc else None, "Circuits match uniquely" in l, "property errors: 0" in l, int(lost.group(1)) if lost else None, bool(l) and "Final result" in l)
V = lambda b: "cumplida" if b else "FALSA"
u1 = m.get("magic__drc_error__count") == 0 and m.get("design__lvs_error__count") == 0 and m.get("timing__setup_vio__count") == 0 and m.get("timing__hold_vio__count") == 0
d, ma, pr, lo, ex = campos("ok"); u2 = d == 0 and ma and pr and lo == 0
lvsno = lambda k: campos(k)[4] and not campos(k)[1]
u3 = all(lvsno(k) for k in ("noVDD2", "selcruz", "noEN")); u4 = all(campos(k)[1] and (campos(k)[3] or 0) > 0 for k in ("noGND2", "noGND1"))
u5 = lvsno("selabierto"); pm = re.search(r"precheck: (\w+); pasan (\d+); fallan (\d+)", pc); u6 = bool(pm) and pm.group(1) == "pasa" and pm.group(2) == "15" and pm.group(3) == "0"
print(f"U1 (el nucleo recolocado cierra limpio): {V(u1)}")
print(f"U2 (tesela sana: 0 violaciones, LVS coincide, sin errores de propiedad, 0 terminales que lleguen a masa solo por el sustrato): {V(u2)}")
print(f"U3 (noVDD2, selcruz y noEN: el LVS no coincide): {V(u3)}")
print(f"U4 (noGND2 y noGND1: el LVS coincide y la comprobacion de masa los marca): {V(u4)}")
print(f"U5 (a ciegas: selabierto, el LVS no coincide): {V(u5)}")
print(f"U6 (precheck de Tiny Tapeout: 15 de 15): {V(u6)}")
print("SE ADOPTA: " + ("la tesela de ensayo y la comprobacion de masa por dos extracciones" if u1 and u2 and u3 and u4 and u6 else "nada"))
inv = [k for k in ("ok", "noGND2", "noVDD2", "selcruz", "noGND1", "noEN", "selabierto") if not campos(k)[4]]
print("pasada valida" if not inv and pm else f"PASADA INVALIDA: sin resultado en {inv}{'' if pm else ' y sin precheck'}")
