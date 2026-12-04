"""Cierre del gap del domingo con velas H1 BID y ASK reales de Dukascopy: compra al ASK, vende al BID, el stop y el objetivo
se miden del lado que corresponde (compra → BID, venta → ASK). Así el spread de la apertura (que se abre mucho) entra solo.
Entrada en la apertura de las 17:00 NY (primer precio) o de las 18:00 NY (1 hora después). Salida a las 4 h.
Uso: python3 gap_domingo_ask.py <carpeta_duka>"""
import sys, os, datetime
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fabrica as F
PARES = ("GBPUSD", "EURUSD", "USDJPY", "AUDUSD")
CORTE = datetime.date(2022, 1, 1)
def simular(sym, carp, e, stop, rr):
    fb, Ob, Hb, Lb, Cb = F.matriz(sym, carp); fa, Oa, Ha, La, Ca = F.matriz(sym, os.path.join(carp, "ask"))
    P = F.preparar(fb, Ob, Hb, Lb, Cb); ia = {f: i for i, f in enumerate(fa)}; flat = Ob.reshape(-1)
    com = 0.006 if sym.endswith("JPY") else 0.00006; out = []
    for d, f in enumerate(fb):
        if f.weekday() != 0 or np.isnan(P["atr"][d]) or f not in ia: continue
        a = ia[f]; sg = -np.sign(Ob[d, 0] - flat[d * 24 - 1])
        if sg == 0: continue
        ent = Oa[a, e] if sg == 1 else Ob[d, e]; s = stop * P["atr"][d]; sl = ent - sg * s; tp = ent + sg * rr * s; r = None
        for j in range(e, e + 4):
            if sg == 1:
                if Lb[d, j] <= sl: r = (min(sl, Ob[d, j]) - ent) / s if j > e else -1; break
                if Hb[d, j] >= tp: r = rr; break
            else:
                if Ha[a, j] >= sl: r = (ent - max(sl, Oa[a, j])) / s if j > e else -1; break
                if La[a, j] <= tp: r = rr; break
        if r is None: r = (Cb[d, e + 3] - ent) / s if sg == 1 else (ent - Ca[a, e + 3]) / s
        out.append((f, r - com / s, (Oa[a, e] - Ob[d, e]) / s))
    return out
if __name__ == "__main__":
    carp = sys.argv[1]; cart = {}
    for sym in PARES:
        print(f"\n{sym}")
        for e in (0, 1):
            for stop, rr in ((0.2, 0.5), (0.15, 1.0), (0.3, 0.33), (0.1, 2.0)):
                res = simular(sym, carp, e, stop, rr); cart.setdefault((e, stop, rr), []).extend(res)
                tr = np.array([r for f, r, _ in res if f < CORTE]); te = np.array([r for f, r, _ in res if f >= CORTE])
                print(f"  entra {'17:00' if e == 0 else '18:00'} NY · stop {stop} obj {rr}R · spread al entrar (mediana) {np.median([x for *_, x in res]):.2f}R"
                      f" | 2016–21 n={len(tr)} acierto {100*(tr>0).mean():.0f}% Ø {tr.mean():+.3f} | CAJA n={len(te)} acierto {100*(te>0).mean():.0f}% Ø {te.mean():+.3f}")
    print("\nCARTERA 4 pares:")
    for k, res in cart.items():
        tr = np.array([r for f, r, _ in res if f < CORTE]); te = np.array([r for f, r, _ in res if f >= CORTE])
        print(f"  {'17:00' if k[0] == 0 else '18:00'} stop {k[1]} obj {k[2]}R | 2016–21 Ø {tr.mean():+.3f} | CAJA Ø {te.mean():+.3f} ± {1.96*te.std()/np.sqrt(len(te)):.3f} (n {len(te)}) acierto {100*(te>0).mean():.0f}%")
