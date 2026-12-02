"""Validación fuera de muestra REAL: activos nunca usados para elegir nada (plata y ETH).
Reglas de CRT Ritmo v2.2 sin cambios: plata = reglas del oro (vela clave 1/5/9 NY, barrido<1/3, límite 25%);
ETH = reglas de BTC (barrido<1/3, 1er 4H, límite 50%). Gestión 50/50, reglas intrabar conservadoras.
Hipótesis fijadas ANTES de mirar (salieron del estudio de oro/BTC):
  A · no operar si el costo supera el 20% del riesgo (stop chico para el costo)
  B · operar solo con volatilidad alta: ATR14 diario/precio en el tercio superior de los 252 días ANTERIORES
Criterio: una idea entra al indicador solo si mejora el Ø neto en los DOS activos nuevos.
Costos: plata 0.03 USD/oz ida y vuelta · ETH 0.10% · (oro 0.40 · BTC 0.10% como referencia).
Uso: python3 validacion.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from auditoria import sim, basicas, fmt, boot_cluster
from datetime import timezone

ACTIVOS = [  # sym, tz, shift, clave, pct límite, costo, primer 4H, nuevo
    ("XAGUSD", C.NY, 7, True, 25, lambda p: 0.03, False, True),
    ("ETHUSD", timezone.utc, 0, False, 50, lambda p: p * 0.001, True, True),
    ("XAUUSD", C.NY, 7, True, 25, lambda p: 0.40, False, False),
    ("BTCUSD", timezone.utc, 0, False, 50, lambda p: p * 0.001, True, False),
]

def operaciones(carpeta, sym, tz, sh, clave, pct, costo, primer):
    h1 = duka.cargar(carpeta, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    vd = C.agrupar(h1, "D", tz, sh)
    c4 = [x for x in tipos_crt(C.agrupar(h1, "4H", tz, sh), ahora) if x["tipo"] == "3 velas"]
    cd = [x for x in tipos_crt(vd, ahora) if x["tipo"] == "3 velas"]; cf = mot.resolver(cd)
    dfin = [v["fin"] for v in vd]; tr = []
    for k, v in enumerate(vd):
        pc = vd[k - 1]["c"] if k else v["o"]
        tr.append(max(v["h"] - v["l"], abs(v["h"] - pc), abs(v["l"] - pc)) / v["c"])
    atr = [statistics.mean(tr[max(0, k - 13):k + 1]) for k in range(len(tr))]
    cnt = {}; ops = []
    for x in c4:
        T = x["conf"]; k = bisect.bisect_right(cf, T) - 1
        if k < 0: continue
        st = cd[k]
        if st["fin_act"] <= T or st["dir"] != x["dir"]: continue          # v2.2: estado al abrir la vela
        if clave and datetime.datetime.fromtimestamp(x["ini2"], C.NY).hour not in (1, 5, 9): continue
        d = x["dir"]; rng = x["crh"] - x["crl"]; cnt[st["conf"]] = cnt.get(st["conf"], 0) + 1
        if rng <= 0 or abs(x["inv"] - (x["crl"] if d == 1 else x["crh"])) / rng >= 1 / 3: continue
        if primer and cnt[st["conf"]] != 1: continue
        if abs(x["c2"] - x["inv"]) <= 0: continue
        tp3 = st["tgt"] if ((d == 1 and st["tgt"] > x["tgt"]) or (d == -1 and st["tgt"] < x["tgt"])) else None
        kd = bisect.bisect_right(dfin, T) - 1          # última vela diaria CERRADA antes de la señal
        alta = None
        if kd >= 252:
            hist = sorted(atr[kd - 252:kd]); alta = atr[kd] >= hist[int(len(hist) * 2 / 3)]
        for modo, p in (("cierre", 0), ("limite", pct)):
            ent = x["c2"] + (x["inv"] - x["c2"]) * p / 100
            if abs(ent - x["inv"]) <= 0: continue
            est, r, tf, tc = sim(h1, mot.idx(T), d, ent, x["inv"], x["tgt"], tp3, 1 if p == 0 else 0, T + 8 * 3600)
            cR = costo(ent) / abs(ent - x["inv"])
            ops.append(dict(modo=modo, t=T, crtD=st["conf"], est=est, r=r, rn=None if r is None else r - cR, cR=cR, alta=alta))
    return ops, h1[0]["t"], h1[-1]["t"]

def linea(nombre, s, base_n=None):
    s = [o for o in s if o["est"] == "ok"]
    if len(s) < 10: return f"  {nombre:34s} n={len(s)} (pocas)"
    n, m, sd, se, lo, hi = basicas([o["rn"] for o in s]); bs = boot_cluster(s, B=4000)
    return f"  {nombre:34s} n={n:4d} · gana {100*sum(o['rn']>0 for o in s)/n:3.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}] · P(Ø>0) {100*bs['Pmayor0']:.0f}%"

if __name__ == "__main__":
    for sym, tz, sh, clave, pct, costo, primer, nuevo in ACTIVOS:
        ops, t0, t1 = operaciones(sys.argv[1], sym, tz, sh, clave, pct, costo, primer)
        print(f"\n== {sym} {'(NUEVO: nunca usado)' if nuevo else '(referencia: ya usado para elegir)'} · {datetime.date.fromtimestamp(t0)} a {datetime.date.fromtimestamp(t1)}")
        for modo in ("cierre", "limite"):
            s = [o for o in ops if o["modo"] == modo]
            con = [o for o in s if o["alta"] is not None]       # B necesita 1 año previo: misma ventana para comparar
            print(f" Entrada {modo}:")
            print(linea("Base (reglas actuales)", s))
            print(linea("A · costo ≤ 20% del riesgo", [o for o in s if o["cR"] <= 0.20]))
            print(linea("   descartadas por A", [o for o in s if o["cR"] > 0.20]))
            print(linea("Base desde que hay 1 año de ATR", con))
            print(linea("B · solo volatilidad alta", [o for o in con if o["alta"]]))
            print(linea("   descartadas por B", [o for o in con if not o["alta"]]))
