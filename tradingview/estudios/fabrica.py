"""FÁBRICA DE ESTRATEGIAS (estilo StrategyQuant) — millones de estrategias intradía con CAJA CERRADA.

Protocolo fijado ANTES de correr:
  · 12 mercados sin cripto, velas H1 Dukascopy 2016–2026, día de trading 17:00→17:00 NY (como MT5 FundedNext).
  · Bloques que combina el generador (cada combinación es una estrategia):
      mercado (12) × hora de entrada (24) × dirección (24 = 12 señales × directa/inversa) × stop en ATR diario (7)
      × objetivo en R (8: 0.25…3) × salida por tiempo (2: a las 4 h o al cierre del día) × filtro (18: día de la semana × volatilidad)
  · Entrada a la apertura de la hora elegida. Stop y objetivo fijos. Misma vela toca stop y objetivo → STOP (conservador).
    Hueco de apertura más allá del stop → sale en la apertura. Costos de FundedNext (spread + comisión) restados en cada operación.
  · ENTRENAMIENTO 2016–2021. CAJA CERRADA 2022–2026: se elige SOLO con entrenamiento y después se mira la caja.
Uso: python3 fabrica.py <carpeta_duka>"""
import sys, os, datetime, json, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import duka
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
MERC = [("XAUUSD", 0.40), ("XAGUSD", 0.03), ("EURUSD", 0.00007), ("GBPUSD", 0.00007), ("USDJPY", 0.007), ("AUDUSD", 0.00008),
        ("USDCAD", 0.0001), ("GBPJPY", 0.02), ("EURJPY", 0.015), ("USA30IDXUSD", 2.2), ("USATECHIDXUSD", 1.5), ("DEUIDXEUR", 1.5)]
STOPS = np.array([0.10, 0.15, 0.20, 0.30, 0.50, 0.75, 1.00])            # × ATR diario de 20 días
RRS = np.array([0.25, 0.33, 0.50, 0.75, 1.0, 1.5, 2.0, 3.0])
SALIDAS = ("4h", "dia")
SENALES = ("dia_ant", "vs_apertura", "vs_cierre_ant", "mom_1h", "mom_4h", "rango_hoy", "media20", "liq_cercana",
           "barrido_pdhl", "vs_semana", "siempre", "ruptura_pdhl")
CORTE = datetime.date(2022, 1, 1)

def matriz(sym, carpeta):
    """Velas H1 → matrices (días × 24) de O/H/L/C, hora 0 = 17:00 NY. Huecos rellenados con el último cierre (sin movimiento)."""
    h1 = duka.cargar(carpeta, sym)
    dias = {}
    for v in h1:
        loc = datetime.datetime.fromtimestamp(v["t"], NY) + datetime.timedelta(hours=7)
        dias.setdefault(loc.date(), {})[loc.hour] = v
    fechas = [f for f in sorted(dias) if f.weekday() < 5 and len(dias[f]) >= 18]
    n = len(fechas); O = np.full((n, 24), np.nan); H = O.copy(); L = O.copy(); Cc = O.copy()
    prev = None
    for i, f in enumerate(fechas):
        for h in range(24):
            v = dias[f].get(h)
            if v: O[i, h], H[i, h], L[i, h], Cc[i, h] = v["o"], v["h"], v["l"], v["c"]; prev = v["c"]
            elif prev is not None: O[i, h] = H[i, h] = L[i, h] = Cc[i, h] = prev
    ok = ~np.isnan(O).any(1); ok[0] = False
    return [f for f, k in zip(fechas, ok) if k], O[ok], H[ok], L[ok], Cc[ok]

def preparar(fechas, O, H, L, C):
    n = len(fechas)
    DH, DL, DO, DC = H.max(1), L.min(1), O[:, 0], C[:, 23]
    PDH = np.r_[np.nan, DH[:-1]]; PDL = np.r_[np.nan, DL[:-1]]; PDC = np.r_[np.nan, DC[:-1]]; PDO = np.r_[np.nan, DO[:-1]]
    tr = np.maximum(DH - DL, np.maximum(abs(DH - np.r_[np.nan, DC[:-1]]), abs(DL - np.r_[np.nan, DC[:-1]])))
    atr20 = np.array([np.nan if i < 21 else tr[i - 20:i].mean() for i in range(n)])   # solo días anteriores
    atr5 = np.array([np.nan if i < 6 else tr[i - 5:i].mean() for i in range(n)])
    ma20 = np.array([np.nan if i < 21 else DC[i - 20:i].mean() for i in range(n)])
    semana = np.zeros(n); wo = DO[0]
    for i, f in enumerate(fechas):
        if i == 0 or f.isocalendar()[1] != fechas[i - 1].isocalendar()[1]: wo = DO[i]
        semana[i] = wo
    flatO = O.reshape(-1)
    sen = np.zeros((24, 12, n))
    for h in range(24):
        cur = O[:, h]
        hh = H[:, :h].max(1) if h else np.full(n, np.nan); ll = L[:, :h].min(1) if h else np.full(n, np.nan)
        idx = np.arange(n) * 24 + h
        o1 = flatO[np.maximum(idx - 1, 0)]; o4 = flatO[np.maximum(idx - 4, 0)]
        s = sen[h]
        s[0] = np.sign(PDC - PDO)
        s[1] = np.sign(cur - DO) if h else np.sign(cur - PDC)
        s[2] = np.sign(cur - PDC)
        s[3] = np.sign(cur - o1); s[4] = np.sign(cur - o4)
        s[5] = np.nan_to_num(np.sign((hh + ll) / 2 - cur)) if h else 0       # parte baja del rango de hoy → compra
        s[6] = np.sign(cur - ma20)
        s[7] = np.where(PDH - cur < cur - PDL, 1, -1)                         # hacia la liquidez más cercana
        if h:
            bh = (hh > PDH) & (cur < PDH); bl = (ll < PDL) & (cur > PDL)
            s[8] = np.where(bh & ~bl, -1, np.where(bl & ~bh, 1, 0))           # barrió PDH y volvió → vende
        s[9] = np.sign(cur - semana)
        s[10] = 1
        s[11] = np.where(cur > PDH, 1, np.where(cur < PDL, -1, 0))
    sen = np.nan_to_num(sen)
    wd = np.array([f.weekday() for f in fechas])
    filt = []
    for dsem in (None, 0, 1, 2, 3, 4):
        for vol in (None, 1, -1):
            m = np.ones(n, bool)
            if dsem is not None: m &= wd == dsem
            if vol == 1: m &= atr5 > atr20
            if vol == -1: m &= atr5 <= atr20
            filt.append(m)
    return dict(atr=atr20, sen=sen, filt=np.array(filt), PDH=PDH, PDL=PDL, PDC=PDC, DO=DO, DH=DH, DL=DL, DC=DC)

def resultados(O, H, L, C, atr, h, costo):
    """R neto de comprar y vender a la apertura de la hora h, para todos los stops × objetivos × salidas. Forma (2, 7, 8, 2, días)."""
    n = len(O); ent = O[:, h][:, None, None]; s = (atr[:, None, None] * STOPS[None, :, None])
    out = np.full((2, len(STOPS), len(RRS), 2, n), np.nan)
    for di, d in enumerate((1, -1)):
        sl = ent - d * s; tp = ent + d * RRS[None, None, :] * s
        vivo = np.ones((n, len(STOPS), len(RRS)), bool); R = np.full(vivo.shape, np.nan)
        for j in range(h, 24):
            hi, lo, op = H[:, j][:, None, None], L[:, j][:, None, None], O[:, j][:, None, None]
            if d == 1: gs = lo <= sl; gt = hi >= tp; pxs = np.minimum(sl, op) if j > h else sl
            else: gs = hi >= sl; gt = lo <= tp; pxs = np.maximum(sl, op) if j > h else sl
            st = vivo & gs; tg = vivo & gt & ~gs
            R = np.where(st, d * (pxs - ent) / s, R); R = np.where(tg, RRS[None, None, :] * 1.0, R)
            vivo &= ~(st | tg)
            if j == min(h + 3, 23):                                          # salida a las 4 h
                R4 = np.where(vivo, d * (C[:, j][:, None, None] - ent) / s, R)
        Rd = np.where(vivo, d * (C[:, 23][:, None, None] - ent) / s, R)
        cR = costo / s
        out[di, :, :, 0] = np.moveaxis(R4 - cR, 0, -1); out[di, :, :, 1] = np.moveaxis(Rd - cR, 0, -1)
    return out

def correr(carpeta):
    t0 = time.time(); todo = {}; meta = {}
    for sym, costo in MERC:
        fechas, O, H, L, C = matriz(sym, carpeta); P = preparar(fechas, O, H, L, C)
        tr = np.array([f < CORTE for f in fechas]); valido = ~np.isnan(P["atr"]) & ~np.isnan(P["PDH"])
        F = P["filt"] & valido[None]                                              # 18 × días
        Ftr, Fte = (F & tr[None]).astype(float), (F & ~tr[None]).astype(float)
        st = np.zeros((24, 24, len(STOPS), len(RRS), 2, 18, 8), np.float32)       # hora, dirección, stop, rr, salida, filtro, estadísticos
        for h in range(24):
            res = np.nan_to_num(resultados(O, H, L, C, P["atr"], h, costo))       # (2, 7, 8, 2, n)
            for si in range(12):
                sg = P["sen"][h, si]
                for inv in (0, 1):
                    sgn = sg if not inv else -sg
                    R = np.where(sgn == 1, res[0], np.where(sgn == -1, res[1], 0))   # (7, 8, 2, n)
                    act = (sgn != 0).astype(float)
                    Rf = R.reshape(-1, R.shape[-1])
                    for k, M in enumerate((Ftr, Fte)):
                        Ma = M * act[None]
                        st[h, si * 2 + inv, ..., :, 4 * k + 0] = (Ma @ np.ones(len(act))).reshape(1, 1, 1, 18).repeat(len(STOPS), 0).repeat(len(RRS), 1).repeat(2, 2)
                        st[h, si * 2 + inv, ..., :, 4 * k + 1] = (Rf @ Ma.T).reshape(len(STOPS), len(RRS), 2, 18)
                        st[h, si * 2 + inv, ..., :, 4 * k + 2] = ((Rf ** 2) @ Ma.T).reshape(len(STOPS), len(RRS), 2, 18)
                        st[h, si * 2 + inv, ..., :, 4 * k + 3] = ((Rf > 0) @ Ma.T).reshape(len(STOPS), len(RRS), 2, 18)
        todo[sym] = st; meta[sym] = (fechas[0].isoformat(), fechas[-1].isoformat(), len(fechas))
        print(f"{sym}: {st[..., 0].size:,} estrategias · {len(fechas)} días · {time.time()-t0:.0f}s", flush=True)
    return todo, meta

if __name__ == "__main__":
    todo, meta = correr(sys.argv[1])
    np.savez_compressed(os.path.join(sys.argv[2] if len(sys.argv) > 2 else ".", "fabrica_stats.npz"), **todo)
    json.dump(meta, open("fabrica_meta.json", "w"))
