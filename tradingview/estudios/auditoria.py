"""Auditoría estadística de CRT Ritmo v2.1 — réplica en Python de las reglas del indicador (sin cambios).
Oro: CRT 4H a favor del diario, vela clave 1/5/9 NY, barrido < 1/3. BTC: barrido < 1/3 + 1er 4H alineado (def. A).
Entradas: cierre de la vela 2 y límite (oro 25% · BTC 50%, validez 8 h). Gestión 50/50 con TP3 = objetivo diario.
Reglas intrabar v2.1: fill+SL → −1 · fill+TP2 → ambigua (fuera) · SL+TP2 → −1 · TP2+entrada → ½R2 · TP2+TP3 sin entrada → TP3.
Costos por defecto del indicador: oro 0.40 USD ida y vuelta · BTC 0.10%.
Alineación como en Pine: el CRT diario tiene que seguir activo DESPUÉS de procesar la vela de detección.
Uso: python3 auditoria.py <carpeta_duka>  → imprime el informe y guarda auditoria_ops.json"""
import sys, os, json, math, random, statistics, datetime, bisect
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone

LIM_H = 8
VERSION = os.environ.get("CRT_VERSION", "v2.2")   # v2.1 = como estaba · v2.2 = sin anticipación + vencimiento estricto
CORTE = datetime.datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp()
TV_DESDE = datetime.datetime(2025, 12, 29, tzinfo=timezone.utc).timestamp()   # ~47 semanas antes del 27/11/2026

def sim(h1, i0, d, ent, sl, tp2, tp3, fase, vence, dur=3600):
    """Devuelve (estado, R bruto, t_fill, t_cierre). estado: ok · amb · noej · abierta"""
    ries = abs(ent - sl); r2 = abs(tp2 - ent) / ries
    r3 = abs(tp3 - ent) / ries if tp3 is not None else None
    tfill = h1[i0]["t"] if fase == 1 else None
    for v in h1[i0:]:
        up = d == 1
        slH = v["l"] <= sl if up else v["h"] >= sl
        t2H = v["h"] >= tp2 if up else v["l"] <= tp2
        beH = v["l"] <= ent if up else v["h"] >= ent
        t3H = tp3 is not None and (v["h"] >= tp3 if up else v["l"] <= tp3)
        if fase == 0:
            if VERSION != "v2.1" and os.environ.get("CRT_VENCE") != "viejo" and v["t"] + dur > vence:   # v2.2: la vela termina después del vencimiento
                return "noej", None, None, v["t"] + dur
            if beH:                        # fill
                tfill = v["t"]
                if slH: return "ok", -1.0, tfill, v["t"] + dur
                if t2H: return "amb", None, tfill, v["t"] + dur
                fase = 1
            elif t2H or ((VERSION == "v2.1" or os.environ.get("CRT_VENCE") == "viejo") and v["t"] >= vence):
                return "noej", None, None, v["t"] + dur
        elif fase == 1:
            if slH: return "ok", -1.0, tfill, v["t"] + dur
            if t2H:
                if tp3 is None: return "ok", r2, tfill, v["t"] + dur
                if beH: return "ok", 0.5 * r2, tfill, v["t"] + dur
                if t3H: return "ok", 0.5 * r2 + 0.5 * r3, tfill, v["t"] + dur
                fase = 2
        else:
            if beH: return "ok", 0.5 * r2, tfill, v["t"] + dur
            if t3H: return "ok", 0.5 * r2 + 0.5 * r3, tfill, v["t"] + dur
    return "abierta", None, tfill, None

def operaciones(carpeta):
    ops = []
    for sym, tz, sh, clave, pct, costo in (("XAUUSD", C.NY, 7, True, 25, lambda p: 0.40), ("BTCUSD", timezone.utc, 0, False, 50, lambda p: p * 0.001)):
        h1 = duka.cargar(carpeta, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
        vd = C.agrupar(h1, "D", tz, sh)
        c4 = [x for x in tipos_crt(C.agrupar(h1, "4H", tz, sh), ahora) if x["tipo"] == "3 velas"]
        cd = [x for x in tipos_crt(vd, ahora) if x["tipo"] == "3 velas"]; cf = mot.resolver(cd)
        # ATR14 diario / precio, para el régimen de volatilidad (solo descriptivo)
        dfin = [v["fin"] for v in vd]; tr = []
        for k, v in enumerate(vd):
            pc = vd[k - 1]["c"] if k else v["o"]
            tr.append(max(v["h"] - v["l"], abs(v["h"] - pc), abs(v["l"] - pc)) / v["c"])
        cnt = {}
        for x in c4:
            T = x["conf"]
            k = bisect.bisect_right(cf, T) - 1
            if k < 0: continue
            st = cd[k]
            # v2.1: el diario se resolvía con la misma vela de detección (anticipación) · v2.2: estado al abrir la vela
            if st["fin_act"] <= (T + 3600 if VERSION == "v2.1" else T): continue
            if st["dir"] != x["dir"]: continue
            pine_vs_py = st["fin_act"] <= T + 3600            # (siempre False aquí)
            if clave and datetime.datetime.fromtimestamp(x["ini2"], C.NY).hour not in (1, 5, 9): continue
            d = x["dir"]; rng = x["crh"] - x["crl"]; cnt[st["conf"]] = cnt.get(st["conf"], 0) + 1
            if rng <= 0 or abs(x["inv"] - (x["crl"] if d == 1 else x["crh"])) / rng >= 1 / 3: continue
            if not clave and cnt[st["conf"]] != 1: continue
            ries = abs(x["c2"] - x["inv"])
            if ries <= 0: continue
            tp3 = st["tgt"] if ((d == 1 and st["tgt"] > x["tgt"]) or (d == -1 and st["tgt"] < x["tgt"])) else None
            i0 = mot.idx(T)
            kd = bisect.bisect_right(dfin, T) - 1
            atr = statistics.mean(tr[max(0, kd - 13):kd + 1]) if kd >= 0 else None
            for modo, p in (("cierre", 0), ("limite", pct)):
                ent = x["c2"] + (x["inv"] - x["c2"]) * p / 100
                if abs(ent - x["inv"]) <= 0: continue
                est, r, tfill, tcie = sim(h1, i0, d, ent, x["inv"], x["tgt"], tp3, 1 if p == 0 else 0, T + LIM_H * 3600)
                cR = costo(ent) / abs(ent - x["inv"])
                ops.append(dict(sym=sym, modo=modo, t=T, crtD=st["conf"], dir=d, est=est, r=r, rn=None if r is None else r - cR,
                                cR=cR, ent=ent, sl=x["inv"], tp2=x["tgt"], tp3v=tp3, tfill=tfill, tcie=tcie, atr=atr, tp3=tp3 is not None,
                                ries_pct=abs(ent - x["inv"]) / ent * 100))
    return ops

# ───────────────────────── estadística ─────────────────────────
def tcrit(n):
    tabla = {5: 2.571, 10: 2.228, 15: 2.131, 20: 2.086, 30: 2.042, 40: 2.021, 60: 2.0, 120: 1.98}
    for k in sorted(tabla):
        if n - 1 <= k: return tabla[k]
    return 1.96

def basicas(rs):
    n = len(rs); m = statistics.mean(rs); sd = statistics.stdev(rs) if n > 1 else float("nan"); se = sd / math.sqrt(n)
    return n, m, sd, se, m - tcrit(n) * se, m + tcrit(n) * se

def cluster_se(ops):
    """Error estándar robusto por conglomerado (CRT diario)."""
    g = {}
    for o in ops: g.setdefault(o["crtD"], []).append(o["rn"])
    n = sum(len(v) for v in g.values()); m = sum(sum(v) for v in g.values()) / n; G = len(g)
    s = sum((sum(v) - len(v) * m) ** 2 for v in g.values())
    return math.sqrt(s * G / (G - 1)) / n, G

def boot_cluster(ops, B=10000, seed=7):
    g = {}
    for o in ops: g.setdefault(o["crtD"], []).append(o["rn"])
    grupos = list(g.values()); random.seed(seed); res = []
    for _ in range(B):
        s = c = 0
        for _ in range(len(grupos)):
            v = grupos[random.randrange(len(grupos))]; s += sum(v); c += len(v)
        res.append(s / c)
    res.sort()
    q = lambda p: res[int(p * (B - 1))]
    return dict(p2_5=q(0.025), p5=q(0.05), p50=q(0.5), p95=q(0.95), p97_5=q(0.975), Pmayor0=sum(x > 0 for x in res) / B)

def racha_dd(rs):
    eq = pk = dd = 0; rmax = rc = 0
    for r in rs:
        eq += r; pk = max(pk, eq); dd = max(dd, pk - eq)
        rc = rc + 1 if r < 0 else 0; rmax = max(rmax, rc)
    return rmax, dd

def prob_dd(ops, n_tr, niveles, B=5000, seed=11):
    """P(drawdown máx ≥ nivel) en una secuencia de n_tr operaciones, re-muestreando CRT diarios completos."""
    g = {}
    for o in ops: g.setdefault(o["crtD"], []).append(o["rn"])
    grupos = list(g.values()); random.seed(seed); cuenta = {L: 0 for L in niveles}; rachas = []
    for _ in range(B):
        seq = []
        while len(seq) < n_tr: seq += grupos[random.randrange(len(grupos))]
        rm, dd = racha_dd(seq[:n_tr]); rachas.append(rm)
        for L in niveles:
            if dd >= L: cuenta[L] += 1
    rachas.sort()
    return {L: cuenta[L] / B for L in niveles}, rachas[B // 2], rachas[int(0.95 * B)]

def fmt(x, d=3):
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:+.{d}f}"

def informe(ops):
    P = print
    hechas = lambda s, m: [o for o in ops if o["sym"] == s and o["modo"] == m and o["est"] == "ok"]
    for sym in ("XAUUSD", "BTCUSD"):
        P(f"\n{'=' * 100}\n{sym}\n{'=' * 100}")
        for m in ("cierre", "limite"):
            todas = [o for o in ops if o["sym"] == sym and o["modo"] == m]
            cnt = {e: sum(o["est"] == e for o in todas) for e in ("ok", "noej", "amb", "abierta")}
            P(f"\n--- Entrada: {m}  · señales {len(todas)} · ejecutadas y cerradas {cnt['ok']} · no ejecutadas {cnt['noej']} · ambiguas {cnt['amb']} · abiertas al final {cnt['abierta']}")
            for per, f in (("TODO", lambda o: True), ("2016/19-2022", lambda o: o["t"] < CORTE), ("2023-2026", lambda o: o["t"] >= CORTE), ("Últimas ~47 sem (periodo TV)", lambda o: o["t"] >= TV_DESDE)):
                s = [o for o in hechas(sym, m) if f(o)]
                if len(s) < 3: P(f"  {per:30s}: n={len(s)}"); continue
                n, mu, sd, se, lo, hi = basicas([o["rn"] for o in s]); cse, G = cluster_se(s)
                bru = statistics.mean(o["r"] for o in s)
                P(f"  {per:30s}: n={n:3d} · CRT D={G:3d} · Ø bruto {fmt(bru)} · Ø neto {fmt(mu)} · DE {sd:.3f} · EE {se:.3f} · IC95 [{fmt(lo)}, {fmt(hi)}] · EE agrup. {cse:.3f} · IC95 agrup. [{fmt(mu - 1.96 * cse)}, {fmt(mu + 1.96 * cse)}]")
            s = hechas(sym, m)
            # dependencia
            g = {}
            for o in s: g.setdefault(o["crtD"], []).append(o["rn"])
            tam = {}
            for v in g.values(): tam[len(v)] = tam.get(len(v), 0) + 1
            mult = sum(len(v) for v in g.values() if len(v) > 1)
            P(f"  Dependencia: {len(s)} ops en {len(g)} CRT diarios · tamaños {dict(sorted(tam.items()))} · ops en CRT con >1 op: {mult} ({100 * mult / max(1, len(s)):.0f}%)")
            dia = [statistics.mean(v) for v in g.values()]
            n, mu, sd, se, lo, hi = basicas(dia)
            P(f"  Por CRT diario (Ø de cada día como 1 obs.): n={n} · Ø {fmt(mu)} · DE {sd:.3f} · IC95 [{fmt(lo)}, {fmt(hi)}]")
            pares = [(v[0], v[1]) for v in g.values() if len(v) > 1]
            if len(pares) >= 5:
                a = [p[0] for p in pares]; b = [p[1] for p in pares]
                try: P(f"  Correlación 1ª vs 2ª op del mismo CRT D: {statistics.correlation(a, b):+.2f} (n={len(pares)})")
                except Exception: pass
            # bootstrap
            bs = boot_cluster(s)
            P(f"  Bootstrap por CRT diario (10.000): p2.5 {fmt(bs['p2_5'])} · p5 {fmt(bs['p5'])} · mediana {fmt(bs['p50'])} · p95 {fmt(bs['p95'])} · p97.5 {fmt(bs['p97_5'])} · P(Ø>0) {100 * bs['Pmayor0']:.0f}%")
            s23 = [o for o in s if o["t"] >= CORTE]
            if len(s23) >= 10:
                b2 = boot_cluster(s23)
                P(f"  Bootstrap 2023-26:                p2.5 {fmt(b2['p2_5'])} · mediana {fmt(b2['p50'])} · p97.5 {fmt(b2['p97_5'])} · P(Ø>0) {100 * b2['Pmayor0']:.0f}%")
            # por año / trimestre / volatilidad
            P("  Por año: " + " · ".join(f"{y}: n={len(v)} Ø {fmt(statistics.mean(v), 2)}" for y, v in sorted(_agrupa(s, lambda o: datetime.datetime.fromtimestamp(o['t'], timezone.utc).year).items())))
            tri = _agrupa(s, lambda o: (datetime.datetime.fromtimestamp(o['t'], timezone.utc).month - 1) // 3 + 1)
            P("  Por trimestre del año (todos los años juntos): " + " · ".join(f"T{k}: n={len(v)} Ø {fmt(statistics.mean(v), 2)}" for k, v in sorted(tri.items())))
            qq = _agrupa(s, lambda o: f"{datetime.datetime.fromtimestamp(o['t'], timezone.utc).year}T{(datetime.datetime.fromtimestamp(o['t'], timezone.utc).month - 1) // 3 + 1}")
            pos = sum(statistics.mean(v) > 0 for v in qq.values())
            P(f"  Trimestres calendario: {len(qq)} con operaciones · Ø>0 en {pos} ({100 * pos / len(qq):.0f}%) · mejor {fmt(max(statistics.mean(v) for v in qq.values()), 2)} · peor {fmt(min(statistics.mean(v) for v in qq.values()), 2)}")
            atrs = sorted(o["atr"] for o in s if o["atr"] is not None)
            if len(atrs) >= 9:
                c1, c2 = atrs[len(atrs) // 3], atrs[2 * len(atrs) // 3]
                vol = _agrupa(s, lambda o: "baja" if o["atr"] < c1 else "media" if o["atr"] < c2 else "alta")
                P(f"  Volatilidad (ATR14 diario / precio, tercios de la muestra: <{100 * c1:.2f}% · <{100 * c2:.2f}%): " + " · ".join(f"{k}: n={len(vol[k])} Ø {fmt(statistics.mean(vol[k]), 2)}" for k in ("baja", "media", "alta") if k in vol))
            # rachas y riesgo
            rs = [o["rn"] for o in sorted(s, key=lambda o: o["tcie"])]
            rm, dd = racha_dd(rs)
            bins = [(-9, -0.99), (-0.99, -0.01), (-0.01, 0.01), (0.01, 1), (1, 2), (2, 4), (4, 99)]
            nom = ["≈ −1R (stop)", "−1..0", "≈ 0 (BE)", "0..1R", "1..2R", "2..4R", ">4R"]
            P(f"  Racha máx. de pérdidas (orden de cierre): {rm} · DD máx. histórico {dd:.1f}R · R acumulado {sum(rs):+.1f}R")
            P("  Distribución neta: " + " · ".join(f"{nm}: {sum(lo_ < r <= hi_ for r in rs)}" for (lo_, hi_), nm in zip(bins, nom)) + f" · máx {max(rs):+.1f}R")
            nyr = max(10, round(len(s) / ((max(o['t'] for o in s) - min(o['t'] for o in s)) / 86400 / 365.25)))
            pdd, rmed, r95 = prob_dd(s, nyr, (5, 10, 15, 20))
            P(f"  Riesgo en 1 año (~{nyr} ops, bootstrap por CRT D): P(DD≥5R) {100 * pdd[5]:.0f}% · P(DD≥10R) {100 * pdd[10]:.0f}% · P(DD≥15R) {100 * pdd[15]:.0f}% · P(DD≥20R) {100 * pdd[20]:.0f}% · racha de pérdidas mediana {rmed}, p95 {r95}")
            # costos y tenencia
            hold = [(o["tcie"] - o["tfill"]) / 3600 for o in s if o["tfill"] and o["tcie"]]
            noches = [_noches(o["tfill"], o["tcie"]) for o in s if o["tfill"] and o["tcie"]]
            P(f"  Costo medio {statistics.mean(o['cR'] for o in s):.3f}R (mediana {statistics.median(o['cR'] for o in s):.3f}R, p90 {sorted(o['cR'] for o in s)[int(0.9 * len(s))]:.3f}R) · riesgo mediano {statistics.median(o['ries_pct'] for o in s):.2f}% del precio · tenencia mediana {statistics.median(hold):.0f} h (p90 {sorted(hold)[int(0.9 * len(hold))]:.0f} h) · noches (17:00 NY) medias {statistics.mean(noches):.2f}")
            for extra in (0.5, 1.0):
                rs2 = [o["rn"] - extra * o["cR"] for o in s]
                P(f"    Sensibilidad: costo +{int(extra * 100)}% → Ø {fmt(statistics.mean(rs2))}")
            # deslizamiento en stops: 10% del riesgo extra en cada −1R
            rs3 = [o["rn"] - (0.10 if o["r"] == -1.0 else 0) for o in s]
            P(f"    Sensibilidad: deslizamiento de 0.10R en cada stop → Ø {fmt(statistics.mean(rs3))}")
        # comparación de entradas sobre las mismas señales
        P(f"\n--- Comparación cierre vs límite sobre las MISMAS señales ({sym})")
        ci = {o["t"]: o for o in ops if o["sym"] == sym and o["modo"] == "cierre"}
        li = {o["t"]: o for o in ops if o["sym"] == sym and o["modo"] == "limite"}
        comunes = [t for t in ci if t in li]
        cat = {}
        for t in comunes: cat.setdefault(li[t]["est"], []).append(t)
        for e, ts in sorted(cat.items()):
            rc = [ci[t]["rn"] for t in ts if ci[t]["est"] == "ok"]
            rl = [li[t]["rn"] for t in ts if li[t]["est"] == "ok"]
            P(f"  Límite '{e}': {len(ts)} señales · Ø de esas mismas al cierre {fmt(statistics.mean(rc)) if rc else '—'} (n={len(rc)})" + (f" · Ø con límite {fmt(statistics.mean(rl))}" if rl else ""))
        amb = [ci[t]["rn"] for t in cat.get("amb", []) if ci[t]["est"] == "ok"]
        both = [t for t in comunes if ci[t]["est"] == "ok" and li[t]["est"] == "ok"]
        if both:
            dif = [li[t]["rn"] - ci[t]["rn"] for t in both]
            n, mu, sd, se, lo, hi = basicas(dif)
            P(f"  Ejecutadas en las dos: n={n} · diferencia límite − cierre Ø {fmt(mu)} · IC95 [{fmt(lo)}, {fmt(hi)}] · mismo resultado de signo en {sum((li[t]['rn'] > 0) == (ci[t]['rn'] > 0) for t in both)} de {n}")
        tot_c = [ci[t]["rn"] for t in comunes if ci[t]["est"] == "ok"]
        tot_l = [li[t]["rn"] if li[t]["est"] == "ok" else 0.0 for t in comunes if ci[t]["est"] == "ok"]
        P(f"  Por oportunidad (no ejecutada/ambigua = 0R): cierre Ø {fmt(statistics.mean(tot_c))} · límite Ø {fmt(statistics.mean(tot_l))} · R total cierre {sum(tot_c):+.1f} · límite {sum(tot_l):+.1f}")

def _agrupa(s, key):
    g = {}
    for o in s: g.setdefault(key(o), []).append(o["rn"])
    return g

def _noches(t0, t1):
    n = 0; d = datetime.datetime.fromtimestamp(t0, C.NY).replace(hour=17, minute=0, second=0, microsecond=0)
    if d.timestamp() <= t0: d += datetime.timedelta(days=1)
    while d.timestamp() < t1: n += 1; d += datetime.timedelta(days=1)
    return n

if __name__ == "__main__":
    ops = operaciones(sys.argv[1])
    json.dump(ops, open(os.path.join(os.path.dirname(__file__), f"auditoria_ops_{VERSION}.json"), "w"))
    informe(ops)
