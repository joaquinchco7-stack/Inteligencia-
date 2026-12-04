"""Modelo FVG Barrido con los precios EXACTOS de FundedNext (CSV exportados de MT5, hora del servidor = NY + 7)
vs Dukascopy en el MISMO período. Uso: python3 fxsatan_fn.py <carpeta_duka> <csv1> [<csv2> ...]"""
import sys, os, datetime, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
import fxsatan as F
from auditoria import basicas, fmt
from datetime import timezone
COSTO = {"XAUUSD": lambda p: 0.40, "EURUSD": lambda p: 0.00007, "GBPUSD": lambda p: 0.00007, "USDJPY": lambda p: 0.007,
         "GBPJPY": lambda p: 0.02, "US30": lambda p: 2.2, "NDX100": lambda p: 2.0, "GER30": lambda p: 1.5}
def leer_csv(path):
    out = []
    for ln in open(path, encoding="utf-8", errors="ignore"):
        p = ln.strip().split("\t")
        if len(p) < 6 or p[0].startswith("<"): continue
        srv = datetime.datetime.strptime(p[0] + " " + p[1], "%Y.%m.%d %H:%M:%S")
        ny = (srv - datetime.timedelta(hours=7)).replace(tzinfo=C.NY)
        o, h, l, c = map(float, p[2:6])
        out.append({"t": int(ny.timestamp()), "o": o, "h": h, "l": l, "c": c})
    out.sort(key=lambda v: v["t"]); return out
orig = duka.cargar
res = []
for path in sys.argv[2:]:
    sym = os.path.basename(path).split("-", 1)[-1].split("_")[0]
    fn = leer_csv(path); t0, t1 = fn[0]["t"], fn[-1]["t"]
    duka.cargar = lambda carpeta, s, fn=fn: fn
    a = F.trades(sys.argv[1], sym, C.NY, 7, COSTO[sym])
    duka.cargar = orig
    try:
        dk = [v for v in orig(sys.argv[1], sym) if t0 <= v["t"] <= t1]
    except Exception: dk = []
    b = []
    if len(dk) > 1000:
        duka.cargar = lambda carpeta, s, dk=dk: dk
        b = F.trades(sys.argv[1], sym, C.NY, 7, COSTO[sym]); duka.cargar = orig
    def r(s):
        s = [o for o in s if o["est"] == "ok"]
        if len(s) < 5: return f"n={len(s)}"
        n, m, sd, se, lo, hi = basicas([o["rn"] for o in s])
        return f"n={n:3d} · gana {100*sum(o['rn']>0 for o in s)/n:3.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}] · R acum {sum(o['rn'] for o in s):+.1f}"
    print(f"\n== {sym} · {datetime.date.fromtimestamp(t0)} a {datetime.date.fromtimestamp(t1)}")
    print(f"  FundedNext : setups {len(a)} · {r(a)}")
    if b:
        print(f"  Dukascopy  : setups {len(b)} · {r(b)}")
        ta = {o['t'] for o in a if o['est'] == 'ok'}; tb = {o['t'] for o in b if o['est'] == 'ok'}
        print(f"  Mismas operaciones (misma hora de ruptura): {len(ta & tb)} de {len(ta)} (FN) / {len(tb)} (Dukascopy)")
    else:
        print("  Dukascopy  : sin datos de este período todavía")
    res += [o for o in a if o["est"] == "ok"]
n, m, sd, se, lo, hi = basicas([o["rn"] for o in res])
print(f"\n== TODOS los CSV de FundedNext juntos: n={n} · gana {100*sum(o['rn']>0 for o in res)/n:.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}] · R acum {sum(o['rn'] for o in res):+.1f}")
