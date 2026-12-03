"""Control de distancia + efecto en trades.
(a) Retroceso medido DESDE EL CIERRE de la vela 2 (sin ventaja de distancia): ¿la vela 3 llega a
    cierre ± 50% de (cierre → extremo barrido)? según el color de la vela 2.
(b) Operaciones válidas de CRT Ritmo v2.2 (cierre y límite), gestión 50/50, costos: Ø neto según el color de la vela 2.
Uso: python3 retroceso_v3b.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from auditoria import sim, basicas, fmt
from datetime import timezone
ACT = [("XAUUSD", C.NY, 7, True, 25, False, lambda p: 0.40), ("BTCUSD", timezone.utc, 0, False, 50, True, lambda p: p * 0.001),
       ("XAGUSD", C.NY, 7, True, 25, False, lambda p: 0.03), ("ETHUSD", timezone.utc, 0, False, 50, True, lambda p: p * 0.001)]
def pr(ok, n): return f"{100*ok/n:3.0f}% ± {196*((ok/n)*(1-ok/n)/n)**.5:2.0f} (n={n})" if n >= 20 else f"n={n}"
for sym, tz, sh, clave, pct, primer, costo in ACT:
    h1 = duka.cargar(sys.argv[1], sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    v4 = C.agrupar(h1, "4H", tz, sh); ini = [v["ini"] for v in v4]
    cd = [x for x in tipos_crt(C.agrupar(h1, "D", tz, sh), ahora) if x["tipo"] == "3 velas"]; fd = mot.resolver(cd)
    A = {}; B = {}; cnt = {}
    for x in tipos_crt(v4, ahora):
        if x["tipo"] != "3 velas": continue
        i2 = bisect.bisect_left(ini, x["ini2"])
        if i2 + 1 >= len(v4) or v4[i2 + 1]["fin"] > ahora: continue
        c2, c3 = v4[i2], v4[i2 + 1]; d = x["dir"]
        contraria = (c2["c"] < c2["o"]) if d == 1 else (c2["c"] > c2["o"])
        col = "vela 2 contraria" if contraria else "vela 2 a favor"
        nivel = c2["c"] + (x["inv"] - c2["c"]) * 0.5
        A.setdefault(col, []).append(c3["l"] <= nivel if d == 1 else c3["h"] >= nivel)
        # (b) señales válidas v2.2
        T = x["conf"]; k = bisect.bisect_right(fd, T) - 1
        if k < 0: continue
        st = cd[k]
        if st["fin_act"] <= T or st["dir"] != d: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"], C.NY).hour not in (1, 5, 9): continue
        rng = x["crh"] - x["crl"]; cnt[st["conf"]] = cnt.get(st["conf"], 0) + 1
        if rng <= 0 or abs(x["inv"] - (x["crl"] if d == 1 else x["crh"])) / rng >= 1 / 3: continue
        if primer and cnt[st["conf"]] != 1: continue
        if abs(x["c2"] - x["inv"]) <= 0: continue
        tp3 = st["tgt"] if ((d == 1 and st["tgt"] > x["tgt"]) or (d == -1 and st["tgt"] < x["tgt"])) else None
        for modo, p in (("cierre", 0), ("límite", pct)):
            ent = x["c2"] + (x["inv"] - x["c2"]) * p / 100
            est, r, _, _ = sim(h1, mot.idx(T), d, ent, x["inv"], x["tgt"], tp3, 1 if p == 0 else 0, T + 8 * 3600)
            B.setdefault((modo, col), []).append((est, None if r is None else r - costo(ent) / abs(ent - x["inv"])))
    print(f"\n== {sym}")
    for col in ("vela 2 contraria", "vela 2 a favor"):
        v = A[col]; print(f"  (a) {col:17s}: la vela 3 llega al 50% medido DESDE EL CIERRE {pr(sum(v), len(v))}")
    for modo in ("cierre", "límite"):
        for col in ("vela 2 contraria", "vela 2 a favor"):
            v = B.get((modo, col), []); ok = [r for e, r in v if e == "ok"]
            llen = f" · se llena {100*sum(e in ('ok','amb') for e,_ in v)/len(v):.0f}%" if modo == "límite" and v else ""
            if len(ok) >= 10:
                n, m, sd, se, lo, hi = basicas(ok)
                print(f"  (b) entrada {modo:6s} · {col:17s}: n={n:3d}{llen} · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}]")
