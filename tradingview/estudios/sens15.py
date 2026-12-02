"""Sensibilidad intrabar: las MISMAS señales (v2.2, detectadas en H1) simuladas con velas de 15m (de datos de 1 minuto).
Mismas reglas conservadoras en las dos. No se elige ninguna temporalidad: solo se mide cuánto cambia y por qué.
Uso: python3 sens15.py <carpeta_duka>   (requiere auditoria_ops_v2.2.json)"""
import sys, os, json, datetime, statistics
sys.path.insert(0, os.path.dirname(__file__))
import duka
from auditoria import sim, basicas, fmt
from datetime import timezone
CARP = sys.argv[1]
ops = json.load(open(os.path.join(os.path.dirname(__file__), "auditoria_ops_v2.2.json")))
cache = {}
def m15(sym, t0, dias=7):
    out = []
    d = datetime.datetime.fromtimestamp(t0, timezone.utc).date()
    for k in range(dias):
        dd = d + datetime.timedelta(days=k)
        key = (sym, dd)
        if key not in cache:
            cache[key] = duka.cargar_min(CARP, sym, dd)
        m = cache[key]
        if m is None:
            if dd.weekday() >= 5 and sym == "XAUUSD": continue
            return out, False
        g = {}
        for v in m:
            b = v["t"] // 900 * 900
            if b not in g: g[b] = dict(t=b, o=v["o"], h=v["h"], l=v["l"], c=v["c"])
            else: x = g[b]; x["h"] = max(x["h"], v["h"]); x["l"] = min(x["l"], v["l"]); x["c"] = v["c"]
        out += [g[b] for b in sorted(g)]
    return out, True
def tipo(est, r, o):
    if est != "ok": return est
    if r == -1.0: return "stop"
    r2 = abs(o["tp2"] - o["ent"]) / abs(o["ent"] - o["sl"])
    if o["tp3v"] is None: return "TP2"
    if abs(r - 0.5 * r2) < 1e-9: return "BE tras TP2"
    return "TP3"
for sym in ("XAUUSD", "BTCUSD"):
    for modo in ("cierre", "limite"):
        S = [o for o in ops if o["sym"] == sym and o["modo"] == modo]
        cambios = {}; pares = []; sin = 0; n = 0
        for o in S:
            b, completo = m15(sym, o["t"])
            b = [v for v in b if v["t"] >= o["t"]]
            if not b: sin += 1; continue
            est, r, _, tc = sim(b, 0, o["dir"], o["ent"], o["sl"], o["tp2"], o["tp3v"], 1 if modo == "cierre" else 0, o["t"] + 8 * 3600, dur=900)
            if est == "abierta" and not completo: sin += 1; continue
            n += 1
            a1 = tipo(o["est"], o["r"], o); a2 = tipo(est, r, o)
            cambios[(a1, a2)] = cambios.get((a1, a2), 0) + 1
            if o["est"] == "ok" and est == "ok": pares.append((o["rn"], r - o["cR"]))
        dist = sum(v for (a, b), v in cambios.items() if a != b)
        print(f"\n== {sym} · {modo}: {n} señales comparadas · sin datos de 1 minuto {sin} · resultado distinto en {dist} ({100 * dist / max(1, n):.0f}%)")
        for (a, b), v in sorted(cambios.items(), key=lambda z: -z[1]):
            if a != b: print(f"   H1 {a:12s} → 15m {b:12s}: {v}")
        if len(pares) > 5:
            h = [p[0] for p in pares]; q = [p[1] for p in pares]
            nn, m1, *_ = basicas(h); _, m2, *_r = basicas(q); d = [y - x for x, y in pares]; _, md, sd, se, lo, hi = basicas(d)
            print(f"   Cerradas en las dos (n={nn}): Ø neto H1 {fmt(m1)} · 15m {fmt(m2)} · diferencia {fmt(md)} IC95 [{fmt(lo)}, {fmt(hi)}]")
