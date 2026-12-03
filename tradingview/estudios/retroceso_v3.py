"""Afirmación (post de X): en un CRT alcista, si la vela 2 cierra BAJISTA, la vela 3 retrocede al menos al 50% de la
mecha inferior de la vela 2; si cierra ALCISTA, solo un retroceso leve. Al revés en el bajista.
Medimos, en CRT de 4H (todos, y solo los alineados con el CRT diario), si la vela 3 llega al 50% de la mecha de la
vela 2 (desde el cuerpo hasta el extremo barrido), según el color de la vela 2. También la profundidad media.
Uso: python3 retroceso_v3.py <carpeta_duka>"""
import sys, os, bisect, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone
ACT = [("XAUUSD", C.NY, 7), ("BTCUSD", timezone.utc, 0), ("XAGUSD", C.NY, 7), ("ETHUSD", timezone.utc, 0), ("EURUSD", C.NY, 7), ("GBPUSD", C.NY, 7)]
def pr(ok, n): return f"{100*ok/n:3.0f}% ± {196*((ok/n)*(1-ok/n)/n)**.5:2.0f} (n={n})" if n >= 20 else f"n={n}"
TOT = {}
for sym, tz, sh in ACT:
    h1 = duka.cargar(sys.argv[1], sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    v4 = C.agrupar(h1, "4H", tz, sh); ini = [v["ini"] for v in v4]
    cd = [x for x in tipos_crt(C.agrupar(h1, "D", tz, sh), ahora) if x["tipo"] == "3 velas"]; fd = mot.resolver(cd)
    R = {}
    for x in tipos_crt(v4, ahora):
        if x["tipo"] != "3 velas": continue
        i2 = bisect.bisect_left(ini, x["ini2"])
        if i2 + 1 >= len(v4): continue
        c2, c3 = v4[i2], v4[i2 + 1]
        if c3["fin"] > ahora: continue
        d = x["dir"]
        cuerpo = min(c2["o"], c2["c"]) if d == 1 else max(c2["o"], c2["c"])
        mecha = (cuerpo - c2["l"]) if d == 1 else (c2["h"] - cuerpo)
        if mecha <= 0: continue
        nivel = cuerpo - 0.5 * mecha if d == 1 else cuerpo + 0.5 * mecha
        llega = c3["l"] <= nivel if d == 1 else c3["h"] >= nivel
        prof = ((cuerpo - c3["l"]) if d == 1 else (c3["h"] - cuerpo)) / mecha     # en mechas (1 = toda la mecha)
        en_contra = (c2["c"] < c2["o"]) if d == 1 else (c2["c"] > c2["o"])         # vela 2 de color contrario al CRT
        k = bisect.bisect_right(fd, x["conf"]) - 1
        ali = k >= 0 and cd[k]["fin_act"] > x["conf"] and cd[k]["dir"] == d
        for grupo in (("todos", True), ("alineados con el D", ali)):
            if not grupo[1]: continue
            key = (grupo[0], "vela 2 contraria" if en_contra else "vela 2 a favor")
            R.setdefault(key, []).append((llega, prof)); TOT.setdefault(key, []).append((llega, prof))
    print(f"\n== {sym}")
    for g in ("todos", "alineados con el D"):
        for c in ("vela 2 contraria", "vela 2 a favor"):
            v = R.get((g, c), [])
            if v: print(f"  {g:19s} · {c:17s}: la vela 3 llega al 50% de la mecha {pr(sum(a for a,_ in v), len(v))} · profundidad mediana {statistics.median(p for _,p in v):.2f} mechas")
print("\n== LOS 6 ACTIVOS JUNTOS")
for g in ("todos", "alineados con el D"):
    for c in ("vela 2 contraria", "vela 2 a favor"):
        v = TOT[(g, c)]
        print(f"  {g:19s} · {c:17s}: la vela 3 llega al 50% de la mecha {pr(sum(a for a,_ in v), len(v))} · profundidad mediana {statistics.median(p for _,p in v):.2f} mechas")
