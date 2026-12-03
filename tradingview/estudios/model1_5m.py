"""Model #1 / cambio de estructura en 5 min (video "CRTology ep. 7"), sobre las MISMAS señales válidas de CRT Ritmo v2.2.
Reglas fijadas antes de mirar (ejemplo bajista; alcista en espejo):
  · H = máximo barrido de la vela 2 (= stop del indicador). Swing previo = último mínimo pivote de 5 min
    (más bajo que 2 velas a cada lado) ANTES de la vela de 5 min que hizo H, dentro de las 4 h previas.
  · Cambio de estructura (MSS): primer cierre de 5 min por debajo de ese mínimo, después de H, a más tardar al final de la vela 3.
  · Entrada: orden límite en el 50% del tramo H → mínimo de la vela del MSS (equilibrio). Vale hasta el fin de la vela 3;
    si el precio llega al TP2 antes de llenarse → no ejecutada.
  · Stop: H. Gestión igual que el indicador: 50% en TP2 (CRT L), stop a la entrada, 50% al objetivo diario (TP3).
  · Simulación en velas de 1 min (misma vela stop y objetivo → stop; llenado + TP2 → ambigua), y si se acaban los
    datos de 1 min, sigue en velas de 1 h. Costos: oro 0.40 USD · BTC 0.10%.
Comparación: entrada al cierre de la vela 2 y límite del indicador, sobre las mismas señales.
Uso: python3 model1_5m.py <carpeta_duka>   (requiere auditoria_ops_v2.2.json)"""
import sys, os, json, datetime, statistics
sys.path.insert(0, os.path.dirname(__file__))
import duka
from auditoria import sim, basicas, fmt
from datetime import timezone
CARP = sys.argv[1]
ops = json.load(open(os.path.join(os.path.dirname(__file__), "auditoria_ops_v2.2.json")))
H1 = {s: duka.cargar(CARP, s) for s in ("XAUUSD", "BTCUSD")}
COSTO = {"XAUUSD": lambda p: 0.40, "BTCUSD": lambda p: p * 0.001}
cache = {}
def minutos(sym, t0, t1):
    out = []; d = datetime.datetime.fromtimestamp(t0, timezone.utc).date()
    while datetime.datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() < t1:
        k = (sym, d)
        if k not in cache: cache[k] = duka.cargar_min(CARP, sym, d)
        m = cache[k]
        if m is None:
            if not (sym == "XAUUSD" and d.weekday() >= 5): return out, False
        else: out += m
        d += datetime.timedelta(days=1)
    return [v for v in out if t0 <= v["t"] < t1], True
def agrupa(m, seg):
    g = {}
    for v in m:
        b = v["t"] // seg * seg
        if b not in g: g[b] = dict(t=b, o=v["o"], h=v["h"], l=v["l"], c=v["c"])
        else: x = g[b]; x["h"] = max(x["h"], v["h"]); x["l"] = min(x["l"], v["l"]); x["c"] = v["c"]
    return [g[b] for b in sorted(g)]
def tipo(r, ent, sl, tp2):
    return None if r is None else r
res = {}
for o in ops:
    if o["modo"] != "cierre": continue
    sym, d, T, sl, tp2, tp3 = o["sym"], o["dir"], o["t"], o["sl"], o["tp2"], o["tp3v"]
    key = sym; R = res.setdefault(key, dict(senales=0, sin_datos=0, sin_mss=0, noej=0, amb=0, ok=[], cierre=[], limite=[], pares=[]))
    R["senales"] += 1
    m, completo = minutos(sym, T - 8 * 3600, T + 4 * 3600)
    if not completo or len(m) < 400: R["sin_datos"] += 1; continue
    b5 = agrupa(m, 300)
    v2 = [v for v in b5 if T - 4 * 3600 <= v["t"] < T]
    if not v2: R["sin_datos"] += 1; continue
    iH = max(range(len(b5)), key=lambda i: (b5[i]["h"] if d == -1 else -b5[i]["l"]) if T - 4 * 3600 <= b5[i]["t"] < T else -1e18)
    H = b5[iH]["h"] if d == -1 else b5[iH]["l"]
    piv = None
    for i in range(iH - 1, 1, -1):
        if b5[i]["t"] < b5[iH]["t"] - 4 * 3600: break
        if i + 2 >= len(b5): continue
        w = [b5[j]["l"] if d == -1 else b5[j]["h"] for j in range(i - 2, i + 3)]
        if (d == -1 and w[2] == min(w) and w.count(w[2]) == 1) or (d == 1 and w[2] == max(w) and w.count(w[2]) == 1):
            piv = w[2]; break
    if piv is None: R["sin_mss"] += 1; continue
    imss = None
    for i in range(iH + 1, len(b5)):
        if b5[i]["t"] >= T + 4 * 3600: break
        if (b5[i]["c"] < piv) if d == -1 else (b5[i]["c"] > piv): imss = i; break
    if imss is None: R["sin_mss"] += 1; continue
    ext = min(v["l"] for v in b5[iH:imss + 1]) if d == -1 else max(v["h"] for v in b5[iH:imss + 1])
    ent = (H + ext) / 2; ries = abs(ent - H)
    if ries <= 0 or (d == -1 and ent <= tp2) or (d == 1 and ent >= tp2): R["sin_mss"] += 1; continue
    t_ini = max(T, b5[imss]["t"] + 300)
    # serie: 1 min desde t_ini hasta donde haya datos, luego 1 h
    m2, _ = minutos(sym, t_ini, t_ini + 6 * 86400)
    serie = [dict(t=v["t"], o=v["o"], h=v["h"], l=v["l"], c=v["c"]) for v in m2]
    fin1 = (serie[-1]["t"] + 60) if serie else t_ini
    serie += [v for v in H1[sym] if v["t"] >= (fin1 // 3600 + (1 if fin1 % 3600 else 0)) * 3600]
    # sim con dur por vela: velas de 1 min primero; el vencimiento se evalúa por inicio de vela (dur=60 en el tramo de 1 min)
    est, r, _, _ = sim(serie, 0, d, ent, H, tp2, tp3, 0, T + 4 * 3600, dur=60)
    if est == "noej": R["noej"] += 1; continue
    if est == "amb": R["amb"] += 1; continue
    if est != "ok": R["sin_datos"] += 1; continue
    rn = r - COSTO[sym](ent) / ries
    R["ok"].append(rn)
    R["pares"].append((o["rn"], rn, ries / abs(o["ent"] - o["sl"])))
for sym, R in res.items():
    print(f"\n== {sym}: {R['senales']} señales válidas del indicador")
    print(f"  sin datos de 1 min: {R['sin_datos']} · sin cambio de estructura en la vela 3: {R['sin_mss']} · orden no ejecutada: {R['noej']} · ambigua: {R['amb']} · operadas: {len(R['ok'])}")
    if len(R["ok"]) >= 10:
        n, m, sd, se, lo, hi = basicas(R["ok"])
        print(f"  Model #1 en 5 min        : n={n:3d} · gana {100*sum(x>0 for x in R['ok'])/n:3.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}] · stop mediano {statistics.median(p[2] for p in R['pares']):.2f}× el del indicador")
        c = [p[0] for p in R["pares"]]; n2, m2, sd2, se2, lo2, hi2 = basicas(c)
        print(f"  Las MISMAS señales, entrada al cierre de la vela 2 del indicador: Ø neto {fmt(m2)} · IC95 [{fmt(lo2)}, {fmt(hi2)}]")
        dif = [p[1] - p[0] for p in R["pares"]]; _, md, _, _, lod, hid = basicas(dif)
        print(f"  Diferencia Model #1 − indicador (mismas señales): {fmt(md)} · IC95 [{fmt(lod)}, {fmt(hid)}]")
        per_op = R["ok"] + [0.0] * (R["noej"] + R["amb"] + R["sin_mss"])
        print(f"  Por oportunidad (sin MSS / no ejecutada / ambigua = 0R): Model #1 Ø {fmt(statistics.mean(per_op))} sobre {len(per_op)} señales con datos")
