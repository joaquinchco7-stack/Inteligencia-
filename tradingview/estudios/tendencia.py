"""Seguimiento de tendencia en velas DIARIAS, con reglas clásicas de la literatura (sin optimizar):
  A · Donchian 55/20 (tortugas): entra al cierre sobre el máximo de 55 días (venta: bajo el mínimo); sale con el canal
      opuesto de 20 días. Stop inicial 2 ATR(20).
  B · Donchian 20/10: igual con 20 / 10 días.
  C · Medias 50/200: entra cuando la media de 50 cruza la de 200; sale en el cruce contrario. Stop inicial 3 ATR.
  D · Momentum 12 meses: cada mes, compra si el precio subió en 252 días y vende si bajó; mantiene 1 mes. Stop 3 ATR.
Ejecución: señal al cierre del día, entrada a la apertura del día siguiente. Stop tocado en el día → sale en el stop
(o en la apertura si hubo hueco). Salida por canal/cruce al cierre → sale a la apertura siguiente.
Costos: spread/comisión de FundedNext + financiamiento (swap) estimado 4% anual del nominal mientras está abierta.
Riesgo = distancia al stop inicial (1R). Cartera: 12 mercados sin cripto, 2016–2026 (Dukascopy H1 → velas diarias 17:00 NY).
Prueba FundedNext Stellar 2-Step con patrimonio diario (marcado a mercado): F1 +8%, F2 +5%, diaria 5%, total 10%.
Uso: python3 tendencia.py <carpeta_duka>"""
import sys, os, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from auditoria import basicas, fmt
from datetime import timezone
CORTE = datetime.datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp()
MERC = [("XAUUSD", 0.40), ("XAGUSD", 0.03), ("EURUSD", 0.00007), ("GBPUSD", 0.00007), ("USDJPY", 0.007), ("AUDUSD", 0.00008),
        ("USDCAD", 0.0001), ("GBPJPY", 0.02), ("EURJPY", 0.015), ("USA30IDXUSD", 2.2), ("USATECHIDXUSD", 1.5), ("DEUIDXEUR", 1.5)]
SWAP_ANUAL = 0.04
def diarias(sym):
    h1 = duka.cargar(sys.argv[1], sym)
    return [v for v in C.agrupar(h1, "D", C.NY, 7) if v["h"] > v["l"]]
def atr(b, k, n=20):
    tr = [max(b[j]["h"] - b[j]["l"], abs(b[j]["h"] - b[j - 1]["c"]), abs(b[j]["l"] - b[j - 1]["c"])) for j in range(k - n + 1, k + 1)]
    return sum(tr) / n
def sistema(b, nombre):
    """Devuelve señales: lista de (k_señal, dir, mult_stop, regla_salida)."""
    out = []
    c = [v["c"] for v in b]
    for k in range(260, len(b) - 1):
        if nombre in ("A", "B"):
            n = 55 if nombre == "A" else 20
            hi = max(v["h"] for v in b[k - n:k]); lo = min(v["l"] for v in b[k - n:k])
            if c[k] > hi: out.append((k, 1))
            elif c[k] < lo: out.append((k, -1))
        elif nombre == "C":
            m50 = sum(c[k - 49:k + 1]) / 50; m200 = sum(c[k - 199:k + 1]) / 200
            p50 = sum(c[k - 50:k]) / 50; p200 = sum(c[k - 200:k]) / 200
            if p50 <= p200 and m50 > m200: out.append((k, 1))
            elif p50 >= p200 and m50 < m200: out.append((k, -1))
        else:
            d0 = datetime.datetime.fromtimestamp(b[k]["ini"], C.NY); d1 = datetime.datetime.fromtimestamp(b[k + 1]["ini"], C.NY)
            if d0.month != d1.month:
                out.append((k, 1 if c[k] > c[k - 252] else -1))
    return out
def operar(b, nombre, costo):
    trades = []; libre_desde = 0
    stopm = 2.0 if nombre in ("A", "B") else 3.0
    for k, d in sistema(b, nombre):
        if k < libre_desde: continue                         # una posición a la vez por mercado
        e = k + 1; ent = b[e]["o"]; a = atr(b, k); sl = ent - d * stopm * a; ries = stopm * a
        if ries <= 0: continue
        diario = []; prev = ent; sal = None; j = e
        while j < len(b):
            v = b[j]
            if (v["l"] <= sl if d == 1 else v["h"] >= sl):
                px = min(v["o"], sl) if d == 1 else max(v["o"], sl)
                diario.append((j, d * (px - prev) / ries)); sal = j; break
            diario.append((j, d * (v["c"] - prev) / ries)); prev = v["c"]
            salir = False
            if nombre in ("A", "B"):
                n = 20 if nombre == "A" else 10
                if j - n >= 0:
                    lo = min(x["l"] for x in b[j - n:j]); hi = max(x["h"] for x in b[j - n:j])
                    salir = v["c"] < lo if d == 1 else v["c"] > hi
            elif nombre == "C":
                cc = [x["c"] for x in b[j - 200:j + 1]]
                m50 = sum(cc[-50:]) / 50; m200 = sum(cc[-200:]) / 200
                salir = (m50 < m200) if d == 1 else (m50 > m200)
            else:
                if j + 1 < len(b):
                    d0 = datetime.datetime.fromtimestamp(v["ini"], C.NY); d1 = datetime.datetime.fromtimestamp(b[j + 1]["ini"], C.NY)
                    salir = d0.month != d1.month
            if salir and j + 1 < len(b):
                px = b[j + 1]["o"]; diario.append((j + 1, d * (px - prev) / ries)); sal = j + 1; break
            j += 1
        if sal is None: break
        dias = sal - e + 1
        costoR = costo / ries + SWAP_ANUAL * ent * dias / 365 / ries
        diario[-1] = (diario[-1][0], diario[-1][1] - costoR)
        R = sum(x for _, x in diario)
        trades.append(dict(t=b[e]["ini"], tfin=b[sal]["ini"], R=R, dias=dias, diario=[(b[jj]["ini"], x) for jj, x in diario]))
        libre_desde = sal
    return trades
def prueba(equity_dias, riesgo, fases=(8, 5), dmax=5, tmax=10):
    """equity_dias: lista ordenada (dia, R_del_dia_cartera). Devuelve 'pasa'/'falla'/'abierta' y días."""
    i = 0
    for obj in fases:
        bal = 100.0
        while True:
            if i >= len(equity_dias): return "abierta", 0
            dia, r = equity_dias[i]; i += 1
            inicio = bal; bal += riesgo * r
            if inicio - bal >= dmax or 100 - bal >= tmax: return "falla", i
            if bal - 100 >= obj: break
    return "pasa", i
if __name__ == "__main__":
    datos = {s: (diarias(s), c) for s, c in MERC}
    for nombre in ("A", "B", "C", "D"):
        todos = []
        for s, (b, c) in datos.items():
            for t in operar(b, nombre, c): t["sym"] = s; todos.append(t)
        print(f"\n== Sistema {nombre}: {len(todos)} operaciones en 12 mercados")
        for per, f in (("2016–2021", lambda t: t["t"] < CORTE), ("2022–2026", lambda t: t["t"] >= CORTE), ("todo", lambda t: True)):
            rs = [t["R"] for t in todos if f(t)]
            n, m, sd, se, lo, hi = basicas(rs)
            print(f"  {per:10s} n={n:4d} · gana {100*sum(r>0 for r in rs)/n:3.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}] · R total {sum(rs):+.1f} · días medios {statistics.mean(t['dias'] for t in todos if f(t)):.0f}")
        por = {}
        for t in todos: por.setdefault(t["sym"], []).append(t["R"])
        print("  por mercado: " + " · ".join(f"{s[:6]} {statistics.mean(v):+.2f}" for s, v in por.items()))
        # cartera diaria marcada a mercado
        dia = {}
        for t in todos:
            for dd, x in t["diario"]: dia[dd] = dia.get(dd, 0) + x
        serie = sorted(dia.items())
        eq = pk = mdd = 0
        for _, x in serie: eq += x; pk = max(pk, eq); mdd = max(mdd, pk - eq)
        print(f"  cartera: R total {eq:+.1f} en {len(serie)} días · DD máx (marcado a mercado) {mdd:.1f}R")
        for rk in (0.1, 0.2, 0.3, 0.5):
            starts = list(range(0, len(serie) - 1, 21))
            res = [prueba(serie[s:], rk) for s in starts]
            fin = [x for x in res if x[0] != "abierta"]; ps = [x for x in fin if x[0] == "pasa"]
            if fin:
                print(f"    riesgo {rk}% por operación: FundedNext 2-Step pasa {100*len(ps)/len(fin):3.0f}% de {len(fin)} arranques mensuales" + (f" · tarda mediana {statistics.median(x[1] for x in ps)/21:.0f} meses" if ps else ""))
