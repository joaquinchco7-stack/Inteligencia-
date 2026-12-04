"""FÁBRICA 2 — estrategias con MANEJO DE LA OPERACIÓN: TP1 parcial + break-even rápido + TP2 final (idea del trader).

Mismo protocolo que fabrica.py (12 mercados, H1 2016–2026, costos FundedNext, entrenamiento 2016–21 / CAJA CERRADA 2022–26),
sin las horas del rollover (16:00, 17:00 y 18:00 NY). Bloques:
  entrada: mercado (12) × hora (21) × dirección (24 = 12 señales × directa/inversa)
  manejo:  stop (5: 0.15 / 0.2 / 0.3 / 0.5 / 0.75 ATR diario)
           × break-even (6: no / a +0.2R / +0.33R / +0.5R / +0.75R / al tocar el TP1) — el stop pasa a entrada + costos
           × TP1 parcial (5: no / 0.25R / 0.33R / 0.5R / 0.75R) × cuánto cierra en el TP1 (2: 50% / 75%)
           × TP2 final (5: 1R / 1.5R / 2R / 3R / 5R) × salida por tiempo (2: 4 h / cierre del día)
  filtro: (3: todo / volatilidad alta / baja)
Reglas dentro de la vela de 1 hora (no se ve el orden de los precios):
  · stop y TP en la misma vela → STOP. Break-even y TP2 en la misma vela → break-even.
  · Break-even, dos versiones y la estrategia tiene que ganar en LAS DOS:
      A) el break-even se activa recién en la vela siguiente a la que tocó el disparador;
      B) se activa en la misma vela y, si esa vela también volvió a la entrada, sale en break-even.
Uso: python3 fabrica_be.py <carpeta_duka> <carpeta_salida>"""
import sys, os, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import fabrica as F
STOPS = np.array([0.15, 0.2, 0.3, 0.5, 0.75])
BES = ["no", 0.2, 0.33, 0.5, 0.75, "tp1"]
TP1S = np.array([np.inf, 0.25, 0.33, 0.5, 0.75])
FRS = np.array([0.5, 0.75])
TP2S = np.array([1.0, 1.5, 2.0, 3.0, 5.0])
HORAS = [h for h in range(24) if h not in (0, 1, 23)]
FORMA = (len(STOPS), len(BES), len(TP1S), len(FRS), len(TP2S))
M = int(np.prod(FORMA))
def validos():
    v = np.ones(FORMA, bool)
    v[:, :, 0, 1, :] = False                 # sin TP1: la fracción no importa
    v[:, 5, 0, :, :] = False                 # break-even "al TP1" sin TP1 = repetido
    return v.reshape(-1)
def gestion(O, H, L, C, atr, h, d, costo, version):
    """R neto por día para todas las combinaciones de manejo. Devuelve (2 salidas, días, M)."""
    n = len(O)
    sh = lambda a, ax: np.asarray(a, float).reshape([-1 if i == ax else 1 for i in range(6)])
    ent = O[:, h].reshape(n, 1, 1, 1, 1, 1)
    s = atr.reshape(n, 1, 1, 1, 1, 1) * sh(STOPS, 1)
    t1 = sh(TP1S, 3); f = sh(FRS, 4); t2 = sh(TP2S, 5)
    bt = np.empty((1, 1, len(BES), len(TP1S), 1, 1))
    for i, b in enumerate(BES): bt[0, 0, i, :, 0, 0] = np.inf if b == "no" else (TP1S if b == "tp1" else b)
    cR = costo / s
    full = (n,) + FORMA
    alive = np.ones(full, bool); tp1d = np.zeros(full, bool); beon = np.zeros(full, bool)
    rem = np.ones(full); acc = np.zeros(full)
    fin4 = min(h + 3, 23); out = []
    for j in range(h, 24):
        fav = (d * ((H if d == 1 else L)[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / s
        adv = (d * ((L if d == 1 else H)[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / s
        opn = (d * (O[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / s
        slr = np.where(beon, cR, -1.0)
        hs = alive & (adv <= slr)
        px = slr if j == h else np.minimum(slr, opn)
        acc += np.where(hs, rem * px, 0); alive &= ~hs
        h1 = alive & ~tp1d & (fav >= t1)
        acc += np.where(h1, f * t1, 0); rem = np.where(h1, 1 - f, rem); tp1d |= h1
        h2 = alive & (fav >= t2)
        acc += np.where(h2, rem * t2, 0); alive &= ~h2
        trig = alive & ~beon & (fav >= bt)
        if version == "B":
            sal = trig & (adv <= cR)
            acc += np.where(sal, rem * cR, 0); alive &= ~sal
        beon |= trig
        if j == fin4 or j == 23:
            cl = (d * (C[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / s
            out.append((acc + np.where(alive, rem * cl, 0) - cR).reshape(n, M))
    if len(out) == 1: out = out * 2
    return np.stack(out)
def mercado(args):
    sym, costo, carp = args
    fechas, O, H, L, C = F.matriz(sym, carp); P = F.preparar(fechas, O, H, L, C)
    n = len(fechas); tr = np.array([x < F.CORTE for x in fechas])
    valido = ~np.isnan(P["atr"]) & ~np.isnan(P["PDH"])
    filt = P["filt"][[0, 1, 2]] & valido[None]                         # todo / vol↑ / vol↓ (todos los días de la semana)
    Mtr = (filt & tr[None]).astype(float); Mte = (filt & ~tr[None]).astype(float)
    atr = np.nan_to_num(P["atr"], nan=1.0)
    st = np.zeros((len(HORAS), 24, 2, M, 3, 8), np.float32); cnt = np.zeros((len(HORAS), 24, 3, 2), np.float32)
    t0 = time.time()
    for hi, h in enumerate(HORAS):
        R = {(v, d): gestion(O, H, L, C, atr, h, d, costo, v) for v in "AB" for d in (1, -1)}
        for si in range(12):
            for inv in (0, 1):
                sg = P["sen"][h, si] * (-1 if inv else 1); act = (sg != 0)
                k = si * 2 + inv
                cnt[hi, k, :, 0] = (Mtr * act).sum(1); cnt[hi, k, :, 1] = (Mte * act).sum(1)
                for ex in range(2):
                    RA = np.where((sg == 1)[:, None], R["A", 1][ex], np.where((sg == -1)[:, None], R["A", -1][ex], 0))
                    RB = np.where((sg == 1)[:, None], R["B", 1][ex], np.where((sg == -1)[:, None], R["B", -1][ex], 0))
                    for q, Mx in enumerate((Mtr, Mte)):
                        st[hi, k, ex, :, :, 3 * q + 0] = (Mx @ RA).T
                        st[hi, k, ex, :, :, 3 * q + 1] = (Mx @ RA ** 2).T
                        st[hi, k, ex, :, :, 3 * q + 2] = (Mx @ (RA > 1e-6)).T
                        st[hi, k, ex, :, :, 6 + q] = (Mx @ RB).T
    print(f"{sym}: {st[..., 0].size * 3 // 3:,} estrategias × versión A/B · {time.time()-t0:.0f}s", flush=True)
    return sym, st, cnt
if __name__ == "__main__":
    carp, sal = sys.argv[1], sys.argv[2]
    with Pool(4) as p:
        for sym, st, cnt in p.imap_unordered(mercado, [(s, c, carp) for s, c in F.MERC]):
            np.save(os.path.join(sal, f"be_{sym}.npy"), st); np.save(os.path.join(sal, f"be_cnt_{sym}.npy"), cnt)
