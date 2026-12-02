"""Estadística del setup de la skill (ruptura del rango de apertura, ORB) ANTES de operarlo.
Usa las funciones de trader-timemachine tal cual (parse_bars, full_sessions, history_replay):
rango de 15 min, entrada al cierre de la primera vela de 5 min por encima del máximo del rango,
stop en la mitad del rango, objetivo 1R y 2R (2R es el defecto de trader-exit), salida 15:55.
Universo fijado ANTES de mirar resultados: ETF y acciones más líquidas de EE.UU. + GC=F y BTC-USD.
Control: el mismo setup hacia abajo (venta). Costos por acción ida y vuelta: 0.02 USD (0.01 y 0.05 en sensibilidad).
Datos: Yahoo 5 min, últimos ~60 días (un solo régimen de mercado). Uso: python3 orb_skill.py <carpeta_cache>"""
import sys, os, json, time, random, statistics, datetime, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".claude", "skills", "trader-timemachine"))
import timemachine as T
CACHE = sys.argv[1]
UNIVERSO = ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "NFLX", "AVGO", "JPM",
            "BAC", "XOM", "WMT", "COST", "UNH", "V", "MA", "KO", "PEP", "INTC", "MU", "PLTR", "COIN", "MSTR", "SMCI", "BA",
            "DIS", "NKE", "CRM", "ORCL", "ADBE", "UBER", "SHOP", "SOFI", "F", "GM", "GC=F", "BTC-USD"]
def bajar(sym):
    f = os.path.join(CACHE, sym.replace("=", "_") + ".json")
    if os.path.exists(f): return open(f).read()
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=60d&interval=5m" % sym
    for k in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode()
            open(f, "w").write(t); time.sleep(1); return t
        except Exception as e:
            time.sleep(5 * (k + 1))
    return None
def costo(sym, precio):
    if sym == "BTC-USD": return precio * 0.001
    if sym == "GC=F": return 0.40
    return COSTO_ACC
ahora = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)   # la skill usa UTC sin zona
datos = {}
for s in UNIVERSO:
    t = bajar(s)
    if not t: print("sin datos", s); continue
    try:
        meta, bars, _ = T.parse_bars(T.chart_result(t, s), ahora)
    except Exception as e:
        print("error", s, e); continue
    full, _ = T.full_sessions(T.split_sessions(bars), "2099-01-01")
    datos[s] = full
LAST = 76   # vela que empieza 15:50 → salida 15:55
def trades(side, tr):
    out = []
    for s, ses in datos.items():
        h = T.history_replay(ses, {"setup": "orb", "or_minutes": 15, "stop_rule": "or_mid", "target_r": tr}, LAST, side=side)
        for x in h["trades"]:
            risk = abs(x["entry"] - x["stop"])
            out.append(dict(sym=s, date=x["date"], R=x["R"], risk=risk, entry=x["entry"], out=x["outcome"]))
    return out
def resumen(nombre, tt, costo_acc=None):
    global COSTO_ACC
    rs = [x["R"] - costo(x["sym"], x["entry"]) / x["risk"] for x in tt]
    n = len(rs); m = statistics.mean(rs); sd = statistics.stdev(rs)
    g = {}
    for x, r in zip(tt, rs): g.setdefault(x["date"], []).append(r)
    grupos = list(g.values()); random.seed(5); bs = []
    for _ in range(5000):
        S = C = 0
        for _ in grupos:
            v = grupos[random.randrange(len(grupos))]; S += sum(v); C += len(v)
        bs.append(S / C)
    bs.sort()
    bruto = statistics.mean(x["R"] for x in tt)
    cR = statistics.mean(costo(x["sym"], x["entry"]) / x["risk"] for x in tt)
    print(f"  {nombre:38s} n={n:5d} · días {len(grupos):2d} · objetivo {100*sum(x['out']=='target' for x in tt)/n:3.0f}% · stop {100*sum(x['out']=='stop' for x in tt)/n:3.0f}% · cierre {100*sum(x['out']=='close' for x in tt)/n:3.0f}% · Ø bruto {bruto:+.3f}R · costo {cR:.3f}R · Ø neto {m:+.3f}R · IC95 (bootstrap por día) [{bs[125]:+.3f}, {bs[4874]:+.3f}] · P(Ø>0) {100*sum(b>0 for b in bs)/len(bs):.0f}%")
COSTO_ACC = 0.02
fechas = sorted({d for v in datos.values() for d, _ in v})
print(f"Datos: {len(datos)} símbolos · {fechas[0]} a {fechas[-1]} · {len(fechas)} sesiones completas")
for tr in (1, 2):
    print(f"\n== Objetivo {tr}R (costo acciones 0.02 USD por acción ida y vuelta)")
    L = trades("buy", tr); Sv = trades("sell", tr)
    acc = lambda tt: [x for x in tt if x["sym"] not in ("GC=F", "BTC-USD", "SPY", "QQQ", "IWM")]
    resumen("Compra · acciones", acc(L))
    resumen("Compra · ETF (SPY QQQ IWM)", [x for x in L if x["sym"] in ("SPY", "QQQ", "IWM")])
    resumen("Compra · oro GC=F", [x for x in L if x["sym"] == "GC=F"])
    resumen("Compra · BTC-USD", [x for x in L if x["sym"] == "BTC-USD"])
    resumen("Control: venta · acciones", acc(Sv))
    for c in (0.01, 0.05):
        COSTO_ACC = c; resumen(f"Compra · acciones · costo {c:.2f}", acc(L))
    COSTO_ACC = 0.02
    st = {}
    for x in acc(L): st.setdefault(x["sym"], []).append(x["R"] - costo(x["sym"], x["entry"]) / x["risk"])
    pos = sum(statistics.mean(v) > 0 for v in st.values())
    print(f"  Por acción: Ø neto positivo en {pos} de {len(st)} (cada una con ~20-40 trades: ruido alto)")
