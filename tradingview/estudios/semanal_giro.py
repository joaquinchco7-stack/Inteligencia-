"""Hipótesis: con el semanal EN CONTRA, el CRT diario primero toma su objetivo (liquidez cercana) y después el precio
gira y va a buscar el objetivo semanal.
Para cada CRT diario (6 activos): semanal activo al confirmarse el diario → a favor / en contra / sin CRT.
  1) ¿Llega el diario a su objetivo? (antes de cerrar más allá de la invalidación; misma vela → falla)
  2) Si llegó: ¿el precio GIRA y vuelve al cierre de la vela 2 del diario dentro de 5 días?
  3) Solo "en contra": ¿llega al objetivo SEMANAL dentro de 10 días después de tocar el objetivo diario?
Uso: python3 semanal_giro.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone
ACT = [("XAUUSD", C.NY, 7), ("BTCUSD", timezone.utc, 0), ("XAGUSD", C.NY, 7), ("ETHUSD", timezone.utc, 0), ("EURUSD", C.NY, 7), ("GBPUSD", C.NY, 7)]
def pr(ok, n): return f"{100*ok/n:4.0f}% ± {196*((ok/n)*(1-ok/n)/n)**.5:2.0f} (n={n})" if n >= 10 else f"n={n}"
tot = {}
for sym, tz, sh in ACT:
    h1 = duka.cargar(sys.argv[1], sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    cd = [x for x in tipos_crt(C.agrupar(h1, "D", tz, sh), ahora) if x["tipo"] == "3 velas"]
    cw = [x for x in tipos_crt(C.agrupar(h1, "W", tz, sh), ahora) if x["tipo"] == "3 velas"]; fw = mot.resolver(cw)
    R = {}
    for x in cd:
        T = x["conf"]; d = x["dir"]
        kw = bisect.bisect_right(fw, T) - 1
        W = cw[kw] if kw >= 0 and cw[kw]["fin_act"] > T else None
        g = "sin CRT semanal" if W is None else "a favor" if W["dir"] == d else "en contra"
        # 1) objetivo diario
        th = None
        for v in mot.h1[mot.idx(T):]:
            tg = v["h"] >= x["tgt"] if d == 1 else v["l"] <= x["tgt"]
            iv = v["c"] < x["inv"] if d == 1 else v["c"] > x["inv"]
            if iv: break
            if tg: th = v["t"] + 3600; break
        r = R.setdefault(g, [0, 0, 0, 0, 0, 0])
        r[0] += 1
        if th is None: continue
        r[1] += 1
        # 2) giro: vuelve al cierre de la vela 2 en 5 días
        i = mot.idx(th)
        if any((v["l"] <= x["c2"] if d == 1 else v["h"] >= x["c2"]) for v in mot.h1[i:i + 120]): r[2] += 1
        # 3) en contra: llega al objetivo semanal en 10 días
        if W is not None and W["dir"] != d:
            r[3] += 1
            if any((v["h"] >= W["tgt"] if W["dir"] == 1 else v["l"] <= W["tgt"]) for v in mot.h1[i:i + 240]): r[4] += 1
    print(f"\n== {sym}")
    for g in ("a favor", "sin CRT semanal", "en contra"):
        r = R.get(g, [0] * 6); t = tot.setdefault(g, [0] * 6)
        for j in range(6): t[j] += r[j]
        print(f"  {g:16s}: llega al objetivo diario {pr(r[1], r[0])} · después gira a la vela 2 en 5 días {pr(r[2], r[1])}" + (f" · llega al objetivo SEMANAL en 10 días {pr(r[4], r[3])}" if g == "en contra" else ""))
print("\n== LOS 6 ACTIVOS JUNTOS")
for g in ("a favor", "sin CRT semanal", "en contra"):
    r = tot[g]
    print(f"  {g:16s}: llega al objetivo diario {pr(r[1], r[0])} · después gira a la vela 2 en 5 días {pr(r[2], r[1])}" + (f" · llega al objetivo SEMANAL en 10 días {pr(r[4], r[3])}" if g == "en contra" else ""))
