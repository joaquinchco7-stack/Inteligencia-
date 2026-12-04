"""Modelo FVG Barrido (fxsatan.py, reglas fijas) en más mercados + simulación de prueba de fondeo.
Mercados nuevos (nunca usados para elegir nada): USDJPY, AUDUSD, USDCAD, GBPJPY, EURJPY, US30, NAS100, DAX.
Cartera elegida ANTES de ver resultados: todos los mercados sin cripto (el costo de cripto ya demostró romper el modelo).
Prueba: F1 +10%, F2 +5%, pérdida diaria 5%, pérdida total 10%, sin límite de tiempo. Riesgo 0.5% y 1% por operación.
Uso: python3 fxsatan_fondeo.py <carpeta_duka>"""
import sys, os, random, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C
import fxsatan as F
from fondeo import desafio
from auditoria import basicas, fmt
from datetime import timezone
NUEVOS = [("USDJPY", C.NY, 7, lambda p: 0.007), ("AUDUSD", C.NY, 7, lambda p: 0.00008), ("USDCAD", C.NY, 7, lambda p: 0.0001),
          ("GBPJPY", C.NY, 7, lambda p: 0.02), ("EURJPY", C.NY, 7, lambda p: 0.015),
          ("USA30IDXUSD", C.NY, 7, lambda p: 2.0), ("USATECHIDXUSD", C.NY, 7, lambda p: 1.5), ("DEUIDXEUR", C.NY, 7, lambda p: 1.5)]
VIEJOS = [a for a in F.ACT]
def linea(nom, s):
    s = [o for o in s if o["est"] == "ok"]
    if len(s) < 15: return f"  {nom:34s} n={len(s)} (pocos)"
    n, m, sd, se, lo, hi = basicas([o["rn"] for o in s])
    return f"  {nom:34s} n={n:4d} · gana {100*sum(o['rn']>0 for o in s)/n:3.0f}% · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}]"
if __name__ == "__main__":
    todo = []
    for a in NUEVOS + VIEJOS:
        try: ops = F.trades(sys.argv[1], *a)
        except Exception as e: print("  sin datos", a[0], e); continue
        for o in ops: o["sym"] = a[0]; o["nuevo"] = a in NUEVOS
        todo += ops
        print(linea(a[0] + (" (nuevo)" if a in NUEVOS else ""), ops))
    print()
    nue = [o for o in todo if o["nuevo"]]
    print(linea("MERCADOS NUEVOS juntos", nue))
    print(linea("  nuevos 2016-2022", [o for o in nue if o["t"] < F.CORTE]))
    print(linea("  nuevos 2023-2026", [o for o in nue if o["t"] >= F.CORTE]))
    cart = [o for o in todo if o["est"] == "ok" and o["sym"] not in ("BTCUSD", "ETHUSD")]
    print(linea("CARTERA sin cripto (todos)", cart))
    seq = sorted((o["tc"], o["rn"]) for o in cart)
    anios = (seq[-1][0] - seq[0][0]) / 86400 / 365.25
    rs = [r for _, r in seq]; eq = pk = dd = rach = rm = 0
    for r in rs:
        eq += r; pk = max(pk, eq); dd = max(dd, pk - eq); rach = rach + 1 if r < 0 else 0; rm = max(rm, rach)
    print(f"\n  Cartera: {len(rs)} operaciones en {anios:.1f} años ({len(rs)/anios/12:.1f} por mes) · R acumulado {sum(rs):+.1f} · DD máx {dd:.1f}R · racha máx de pérdidas {rm}")
    print("\n== Prueba de fondeo (F1 +10%, F2 +5%, diaria 5%, total 10%)")
    for rk in (0.5, 1.0):
        res = [desafio(seq[s:], rk) for s in range(len(seq))]
        fin = [x for x in res if x[0] != "abierta"]; ps = [x for x in fin if x[0] == "pasa"]
        hist = f"pasa {100*len(ps)/len(fin):3.0f}% de {len(fin)} arranques" + (f" · tarda mediana {statistics.median(x[2] for x in ps):.0f} días" if ps else "")
        random.seed(3); p = f = 0
        esp = 86400 * 365.25 * anios / len(rs)
        for _ in range(4000):
            s2 = [(k * esp, random.choice(rs)) for k in range(3000)]
            x = desafio(s2, rk)[0]; p += x == "pasa"; f += x == "falla"
        print(f"  riesgo {rk}% · histórico: {hist} · Monte Carlo: pasa {100*p/(p+f):3.0f}%")
    print("  Referencia: una moneda sin ventaja pasa ~33%.")
