"""Prueba DURA de la única pista de la fábrica (cerrar el gap de la apertura del domingo), con velas de 1 minuto BID y ASK
reales de Dukascopy (el spread sale del dato, no de una estimación).
  · Señal: a la apertura del domingo (17:00 NY) se compara el precio con la apertura de la última hora del viernes; se opera
    a contramano (apuesta a que el gap se cierra).
  · Entrada X minutos después del primer precio del domingo (0, 5, 15, 30, 60). Compra al ASK, vende al BID.
  · Stop / objetivo en múltiplos del ATR diario de 20 días. Compra: stop y objetivo con el BID; venta: con el ASK.
    Mismo minuto stop y objetivo → stop. Sale a las 21:00 NY (4 h) si no tocó nada. Comisión $6/lote ida y vuelta.
  · Entrenamiento 2016–2021 / caja 2022–2026.
Uso: python3 gap_domingo_min.py <carpeta_duka>"""
import sys, os, lzma, struct, datetime
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fabrica as F
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York"); UTC = datetime.timezone.utc
PARES = ("GBPUSD", "EURUSD", "USDJPY", "AUDUSD", "GBPJPY", "EURJPY", "USDCAD")
def leer(path, esc):
    if not os.path.exists(path) or os.path.getsize(path) == 0: return []
    d = lzma.decompress(open(path, "rb").read()); f = os.path.basename(path)[-12:-4]
    base = datetime.datetime.strptime(f, "%Y%m%d").replace(tzinfo=UTC).timestamp(); out = []
    for i in range(len(d) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", d[i * 24:(i + 1) * 24])
        if v == 0 and o == c == l == h: continue
        out.append((int(base + t), o / esc, h / esc, l / esc, c / esc))
    return out
def semanas(carp, sym):
    esc = 1000.0 if sym.endswith("JPY") else 1e5
    fe, O, H, L, C = F.matriz(sym, carp); P = F.preparar(fe, O, H, L, C); flat = O.reshape(-1)
    for d, f in enumerate(fe):
        if f.weekday() != 0 or np.isnan(P["atr"][d]): continue
        dom = f - datetime.timedelta(days=1)
        bid, ask = [], []
        for dd in (dom, f):
            bid += leer(os.path.join(carp, "dom", f"{sym}_BID_{dd:%Y%m%d}.bi5"), esc)
            ask += leer(os.path.join(carp, "dom", f"{sym}_ASK_{dd:%Y%m%d}.bi5"), esc)
        t0 = datetime.datetime.combine(dom, datetime.time(17)).replace(tzinfo=NY).timestamp()
        A = {x[0]: x for x in ask}; B = [x for x in bid if t0 - 3600 <= x[0] < t0 + 4 * 3600 and x[0] in A]
        if len(B) < 120: continue
        yield f, P["atr"][d], flat[d * 24 - 1], t0, B, A
def simular(sem, sym, demora, stop, rr):
    com = 0.006 if sym.endswith("JPY") else 0.00006
    out = []
    for f, atr, ref, t0, B, A in sem:
        b0 = [x for x in B if x[0] >= t0]
        if not b0: continue
        ini = b0[0][0]; ent_i = next((k for k, x in enumerate(b0) if x[0] >= ini + demora * 60), None)
        if ent_i is None: continue
        bo = b0[0][1]; sg = -np.sign(bo - ref)
        if sg == 0: continue
        xb = b0[ent_i]; xa = A[xb[0]]
        ent = xa[1] if sg == 1 else xb[1]
        s = stop * atr; sl = ent - sg * s; tp = ent + sg * rr * s; r = None
        for x in b0[ent_i:]:
            a = A[x[0]]
            if sg == 1:
                if x[3] <= sl: r = (sl - ent) / s; break
                if x[2] >= tp: r = rr; break
            else:
                if a[2] >= sl: r = (ent - sl) / s; break
                if a[3] <= tp: r = rr; break
            last = (x, a)
        if r is None: r = (last[0][4] - ent) / s if sg == 1 else (ent - last[1][4]) / s
        sp = (xa[1] - xb[1]) / s
        out.append((f, r - com / s, sp))
    return out
if __name__ == "__main__":
    carp = sys.argv[1]; corte = datetime.date(2022, 1, 1)
    tot = {}
    for sym in PARES:
        sem = list(semanas(carp, sym))
        print(f"\n{sym}: {len(sem)} domingos con datos de minuto")
        for demora in (0, 5, 15, 30, 60):
            for stop, rr in ((0.2, 0.5), (0.15, 1.0), (0.3, 0.33)):
                res = simular(sem, sym, demora, stop, rr)
                if not res: continue
                tr = np.array([r for f, r, _ in res if f < corte]); te = np.array([r for f, r, _ in res if f >= corte])
                sp = np.median([x for _, _, x in res])
                tot.setdefault((demora, stop, rr), []).extend(res)
                print(f"  entra +{demora:2d} min · stop {stop} obj {rr}R · spread al entrar {sp:.2f}R | 2016–21 n={len(tr)} acierto {100*(tr>0).mean():.0f}% Ø {tr.mean():+.3f} | CAJA 2022–26 n={len(te)} acierto {100*(te>0).mean():.0f}% Ø {te.mean():+.3f}")
    print("\nCARTERA (7 pares juntos):")
    for k, res in tot.items():
        tr = np.array([r for f, r, _ in res if f < corte]); te = np.array([r for f, r, _ in res if f >= corte])
        se = te.std() / np.sqrt(len(te))
        print(f"  +{k[0]:2d} min stop {k[1]} obj {k[2]}R | 2016–21 Ø {tr.mean():+.3f} (n {len(tr)}) | CAJA Ø {te.mean():+.3f} ± {1.96*se:.3f} (n {len(te)}) acierto {100*(te>0).mean():.0f}%")
