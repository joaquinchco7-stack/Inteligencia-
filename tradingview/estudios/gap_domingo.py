"""La única pista de la fábrica: entrar en la APERTURA DEL DOMINGO (17:00 NY, primera vela de la semana) a contramano del
movimiento de la última hora (= cerrar el gap del fin de semana). Se mide en Dukascopy y en los datos REALES de FundedNext
(CSV exportado de MT5, que trae el spread de cada vela), en el mismo período.
Uso: python3 gap_domingo.py <carpeta_duka> <csv FundedNext> ..."""
import sys, os, datetime
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fabrica as F, duka
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
COM = {"GBPUSD": 0.00006, "EURUSD": 0.00006, "USDJPY": 0.006, "GBPJPY": 0.006}     # comisión ida y vuelta ≈ $6/lote
PUNTO = {"GBPUSD": 1e-5, "EURUSD": 1e-5, "USDJPY": 1e-3, "GBPJPY": 1e-3}
def leer(path):
    out = []; sp = {}
    for ln in open(path, encoding="utf-8", errors="ignore"):
        p = ln.strip().split("\t")
        if len(p) < 9 or p[0].startswith("<"): continue
        srv = datetime.datetime.strptime(p[0] + " " + p[1], "%Y.%m.%d %H:%M:%S")
        ny = (srv - datetime.timedelta(hours=7)).replace(tzinfo=NY)
        o, h, l, c = map(float, p[2:6]); t = int(ny.timestamp())
        out.append({"t": t, "o": o, "h": h, "l": l, "c": c}); sp[t] = int(p[8])
    out.sort(key=lambda v: v["t"]); return out, sp
def medir(fechas, O, H, L, C, costo_dia, desde, hasta, stop=0.2, rr=0.5, salida=3):
    P = F.preparar(fechas, O, H, L, C); R = []
    flat = O.reshape(-1)
    for d, f in enumerate(fechas):
        if f.weekday() != 0 or not (desde <= f <= hasta) or np.isnan(P["atr"][d]): continue
        ent = O[d, 0]; prev = flat[d * 24 - 1]                 # apertura de la última vela del viernes
        sg = -np.sign(ent - prev)
        if sg == 0: continue
        s = stop * P["atr"][d]; sl = ent - sg * s; tp = ent + sg * rr * s; r = None
        for j in range(0, salida + 1):
            if (L[d, j] <= sl if sg == 1 else H[d, j] >= sl): r = -1 if j == 0 else sg * ((min(sl, O[d, j]) if sg == 1 else max(sl, O[d, j])) - ent) / s; break
            if (H[d, j] >= tp if sg == 1 else L[d, j] <= tp): r = rr; break
        if r is None: r = sg * (C[d, salida] - ent) / s
        R.append(r - costo_dia(d) / s)
    R = np.array(R); return len(R), R.mean() if len(R) else np.nan, (R > 0).mean() if len(R) else np.nan
for path in sys.argv[2:]:
    sym = os.path.basename(path).split("-", 1)[-1].split("_")[0]
    fn, sp = leer(path)
    orig = duka.cargar
    duka.cargar = lambda carpeta, s, fn=fn: fn
    fe2, O2, H2, L2, C2 = F.matriz(sym, "")
    duka.cargar = orig
    fe1, O1, H1, L1, C1 = F.matriz(sym, sys.argv[1])
    desde, hasta = max(fe1[0], fe2[0]), min(fe1[-1], fe2[-1])
    # spread real de FundedNext en la vela de apertura del domingo
    t0 = {datetime.datetime.combine(f, datetime.time(0)).replace(tzinfo=NY).timestamp() - 7 * 3600: f for f in fe2}
    spd = [sp[int(t)] for t in t0 if int(t) in sp and t0[t].weekday() == 0]
    sp_dom = {}
    for t, f in t0.items():
        if int(t) in sp: sp_dom[f] = sp[int(t)] * PUNTO[sym]
    print(f"\n{sym}  {desde} → {hasta}   spread FundedNext en la vela del domingo 17:00: mediana {np.median(spd):.0f} puntos, p90 {np.percentile(spd,90):.0f} (normal: {np.median(list(sp.values())):.0f})")
    for stop, rr, sal in ((0.2, 0.5, 3), (0.15, 1.0, 3), (0.1, 2.0, 3), (0.3, 0.33, 3)):
        n1, m1, w1 = medir(fe1, O1, H1, L1, C1, lambda d: dict(F.MERC)[sym], desde, hasta, stop, rr, sal)
        n2, m2, w2 = medir(fe2, O2, H2, L2, C2, lambda d: dict(F.MERC)[sym], desde, hasta, stop, rr, sal)
        n3, m3, w3 = medir(fe2, O2, H2, L2, C2, lambda d: sp_dom.get(fe2[d], 0) + COM[sym], desde, hasta, stop, rr, sal)
        print(f"  stop {stop}ATR obj {rr}R: Dukascopy n={n1} acierto {100*w1:.0f}% Ø {m1:+.3f} | FundedNext costo normal n={n2} acierto {100*w2:.0f}% Ø {m2:+.3f} | FundedNext con SPREAD REAL del domingo Ø {m3:+.3f} (acierto {100*w3:.0f}%)")
