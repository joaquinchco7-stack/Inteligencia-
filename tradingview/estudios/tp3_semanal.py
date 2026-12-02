"""¿Llega menos al TP3 cuando el CRT semanal está en contra? Operaciones v2.2 (entrada al cierre de la vela 2),
gestión 50/50. Semanal: CRT semanal activo al abrir la vela de detección: a favor / en contra / sin CRT.
Uso: python3 tp3_semanal.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from auditoria import sim
from datetime import timezone
for sym, tz, sh, clave, primer, costo in (("XAUUSD", C.NY, 7, True, False, lambda p: 0.40), ("BTCUSD", timezone.utc, 0, False, True, lambda p: p * 0.001),
                                          ("XAGUSD", C.NY, 7, True, False, lambda p: 0.03), ("ETHUSD", timezone.utc, 0, False, True, lambda p: p * 0.001)):
    h1 = duka.cargar(sys.argv[1], sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    c4 = [x for x in tipos_crt(C.agrupar(h1, "4H", tz, sh), ahora) if x["tipo"] == "3 velas"]
    cd = [x for x in tipos_crt(C.agrupar(h1, "D", tz, sh), ahora) if x["tipo"] == "3 velas"]; fd = mot.resolver(cd)
    cw = [x for x in tipos_crt(C.agrupar(h1, "W", tz, sh), ahora) if x["tipo"] == "3 velas"]; fw = mot.resolver(cw)
    cnt = {}; G = {}
    for x in c4:
        T = x["conf"]; k = bisect.bisect_right(fd, T) - 1
        if k < 0: continue
        st = cd[k]
        if st["fin_act"] <= T or st["dir"] != x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"], C.NY).hour not in (1, 5, 9): continue
        d = x["dir"]; rng = x["crh"] - x["crl"]; cnt[st["conf"]] = cnt.get(st["conf"], 0) + 1
        if rng <= 0 or abs(x["inv"] - (x["crl"] if d == 1 else x["crh"])) / rng >= 1 / 3: continue
        if primer and cnt[st["conf"]] != 1: continue
        if abs(x["c2"] - x["inv"]) <= 0: continue
        tp3 = st["tgt"] if ((d == 1 and st["tgt"] > x["tgt"]) or (d == -1 and st["tgt"] < x["tgt"])) else None
        if tp3 is None: continue
        kw = bisect.bisect_right(fw, T) - 1
        w = cw[kw]["dir"] if kw >= 0 and cw[kw]["fin_act"] > T else 0
        grupo = "a favor" if w == d else "en contra" if w == -d else "sin CRT semanal"
        est, r, _, _ = sim(h1, mot.idx(T), d, x["c2"], x["inv"], x["tgt"], tp3, 1, T)
        if est != "ok": continue
        r2 = abs(x["tgt"] - x["c2"]) / abs(x["c2"] - x["inv"])
        llego3 = r > 0.5 * r2 + 1e-9
        llego2 = r > 0
        G.setdefault(grupo, []).append((llego2, llego3, r - costo(x["c2"]) / abs(x["c2"] - x["inv"])))
    print(f"\n== {sym}")
    for g in ("a favor", "sin CRT semanal", "en contra"):
        v = G.get(g, [])
        if len(v) < 10: print(f"  {g:16s}: n={len(v)} (pocos)"); continue
        n = len(v); p3 = sum(a[1] for a in v) / n; p2 = sum(a[0] for a in v) / n
        print(f"  {g:16s}: n={n:3d} · llega al TP2 {100*p2:3.0f}% · llega al TP3 {100*p3:3.0f}% (± {196*(p3*(1-p3)/n)**.5:.0f}) · Ø neto {statistics.mean(a[2] for a in v):+.2f}R")
