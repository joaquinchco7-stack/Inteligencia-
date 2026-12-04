"""FÁBRICA 3 — ENTRADA INTELIGENTE: barrido de liquidez + giro, en las sesiones de Londres y Nueva York.
Mismo manejo que la fábrica 2 (TP1 parcial + break-even + TP2) y mismo protocolo (12 mercados, H1 Dukascopy 2016–2026,
costos FundedNext, se elige con 2016–21 y se mira la CAJA CERRADA 2022–26).

Entrada (la vela de 1 h que barre se llama "vela del barrido"):
  nivel de liquidez (7): máximo/mínimo del día anterior · rango de Asia (19:00–02:00 NY) · rango de Londres (02:00–07:00 NY,
        solo para la sesión de NY) · semana anterior · máximo/mínimo del día hasta ese momento · últimos 3 días · últimas 4 velas
        El nivel tiene que estar INTACTO (no barrido antes en el día / desde que se formó).
  ventana (3): Londres (vela del barrido 02:00–06:00 NY) · Nueva York (07:00–11:00 NY) · las dos
  confirmación (4): a) la vela pasa el nivel y CIERRA de vuelta adentro
                    b) a + la vela cierra en contra (bajista si barrió arriba)
                    c) a + cierra en la mitad opuesta de la vela (mecha de rechazo ≥ 50 %)
                    d) a + la vela siguiente cierra más allá del cuerpo de la vela del barrido (entrada una vela después)
  profundidad (2): cualquiera / la mecha pasa el nivel ≥ 0,1 ATR
  lado (3): los dos (el primer barrido de la ventana) / solo ventas (barridos de máximos) / solo compras
  tendencia (3): todo / a favor de la media de 20 días / en contra
  Se toma solo el PRIMER barrido válido de la ventana, un trade por día. Entrada a la apertura de la vela siguiente.
Manejo:
  stop (6): 0,15 / 0,2 / 0,3 / 0,5 ATR diario · ESTRUCTURAL: detrás de la mecha del barrido + 0,05 ATR · + 0,15 ATR (mínimo 0,1 ATR)
  break-even (6) × TP1 parcial (5) × % que cierra (2) × TP2 (5) × salida (2: 4 h / fin del día), igual que la fábrica 2,
  con las DOS versiones de break-even (A: se activa en la vela siguiente · B: misma vela, sale en BE si volvió).
Uso: python3 fabrica_liq.py <carpeta_duka> <carpeta_salida>"""
import sys, os, time, datetime
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import fabrica as F
from fabrica_be import BES, TP1S, FRS, TP2S
STOPS = ["0.15", "0.2", "0.3", "0.5", "estr+0.05", "estr+0.15"]
FORMA = (len(STOPS), len(BES), len(TP1S), len(FRS), len(TP2S))
M = int(np.prod(FORMA))
NIVELES = ["dia_anterior", "asia", "londres", "semana_anterior", "dia_hasta_ahora", "ultimos_3_dias", "ultimas_4_velas"]
VENTANAS = {"londres": range(9, 14), "nueva_york": range(14, 19), "las_dos": range(9, 19)}   # índice de vela (0 = 17:00 NY)
CONFS = ["cierra_adentro", "vela_en_contra", "mecha_50", "vela_siguiente"]
PROF = ["cualquiera", "≥0.1ATR"]
LADOS = ["los_dos", "solo_ventas", "solo_compras"]
TEND = ["todo", "a_favor_MA20", "en_contra_MA20"]
E0, E1 = 10, 21                                   # horas de entrada posibles (03:00–13:00 NY)
NDEF = len(NIVELES) * len(VENTANAS) * len(CONFS) * len(PROF)
def validos():
    v = np.ones(FORMA, bool)
    v[:, :, 0, 1, :] = False
    v[:, 5, 0, :, :] = False
    return v.reshape(-1)

def gestion(O, H, L, C, s, h, d, cR, version):
    """Igual que fabrica_be.gestion pero con el tamaño de stop por día y por opción: s (n, 6). Devuelve (2 salidas, n, M)."""
    n = len(O)
    sh = lambda a, ax: np.asarray(a, float).reshape([-1 if i == ax else 1 for i in range(6)])
    ent = O[:, h].reshape(n, 1, 1, 1, 1, 1)
    S = s.reshape(n, len(STOPS), 1, 1, 1, 1); CR = cR.reshape(n, len(STOPS), 1, 1, 1, 1)
    t1 = sh(TP1S, 3); f = sh(FRS, 4); t2 = sh(TP2S, 5)
    bt = np.empty((1, 1, len(BES), len(TP1S), 1, 1))
    for i, b in enumerate(BES): bt[0, 0, i, :, 0, 0] = np.inf if b == "no" else (TP1S if b == "tp1" else b)
    full = (n,) + FORMA
    alive = np.ones(full, bool); tp1d = np.zeros(full, bool); beon = np.zeros(full, bool)
    rem = np.ones(full); acc = np.zeros(full)
    fin4 = min(h + 3, 23); out = []
    for j in range(h, 24):
        fav = (d * ((H if d == 1 else L)[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / S
        adv = (d * ((L if d == 1 else H)[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / S
        opn = (d * (O[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / S
        slr = np.where(beon, CR, -1.0)
        hs = alive & (adv <= slr)
        px = slr if j == h else np.minimum(slr, opn)
        acc += np.where(hs, rem * px, 0); alive &= ~hs
        h1 = alive & ~tp1d & (fav >= t1)
        acc += np.where(h1, f * t1, 0); rem = np.where(h1, 1 - f, rem); tp1d |= h1
        h2 = alive & (fav >= t2)
        acc += np.where(h2, rem * t2, 0); alive &= ~h2
        trig = alive & ~beon & (fav >= bt)
        if version == "B":
            sal = trig & (adv <= CR)
            acc += np.where(sal, rem * CR, 0); alive &= ~sal
        beon |= trig
        if j == fin4 or j == 23:
            cl = (d * (C[:, j].reshape(n, 1, 1, 1, 1, 1) - ent)) / S
            out.append((acc + np.where(alive, rem * cl, 0) - CR).reshape(n, M))
    if len(out) == 1: out = out * 2
    return np.stack(out).astype(np.float32)

def niveles(fechas, O, H, L, C):
    """Niveles de máximos/mínimos (n, 24 velas) y el índice desde el que tienen que seguir intactos."""
    n = len(fechas); DH, DL = H.max(1), L.min(1)
    PDH = np.r_[np.nan, DH[:-1]]; PDL = np.r_[np.nan, DL[:-1]]
    H3 = np.array([np.nan if i < 3 else DH[i - 3:i].max() for i in range(n)]); L3 = np.array([np.nan if i < 3 else DL[i - 3:i].min() for i in range(n)])
    sem = np.array([f.isocalendar()[:2] for f in fechas]); PWH = np.full(n, np.nan); PWL = PWH.copy()
    i = 0; prevH = prevL = np.nan
    while i < n:
        j = i
        while j < n and tuple(sem[j]) == tuple(sem[i]): j += 1
        PWH[i:j] = prevH; PWL[i:j] = prevL; prevH = DH[i:j].max(); prevL = DL[i:j].min(); i = j
    out = {}
    for nv in NIVELES:
        hi = np.full((n, 24), np.nan); lo = hi.copy(); desde = np.zeros(24, int)
        for b in range(24):
            if nv == "dia_anterior": hi[:, b], lo[:, b] = PDH, PDL
            elif nv == "semana_anterior": hi[:, b], lo[:, b] = PWH, PWL
            elif nv == "ultimos_3_dias": hi[:, b], lo[:, b] = H3, L3
            elif nv == "asia" and b >= 9: hi[:, b], lo[:, b] = H[:, 2:9].max(1), L[:, 2:9].min(1); desde[b] = 9
            elif nv == "londres" and b >= 14: hi[:, b], lo[:, b] = H[:, 9:14].max(1), L[:, 9:14].min(1); desde[b] = 14
            elif nv == "dia_hasta_ahora" and b >= 1: hi[:, b], lo[:, b] = H[:, :b].max(1), L[:, :b].min(1); desde[b] = b
            elif nv == "ultimas_4_velas" and b >= 4: hi[:, b], lo[:, b] = H[:, b - 4:b].max(1), L[:, b - 4:b].min(1); desde[b] = b
        out[nv] = (hi, lo, desde)
    return out

def eventos(O, H, L, C, atr, nv, ven, conf, prof):
    """Primer barrido válido de la ventana, por lado. Devuelve dict lado → (vela de entrada o -1, extremo de la mecha)."""
    n = len(O); hi, lo, desde = nv
    res = {}
    for lado in (-1, 1):                                    # -1 = barrió máximos → vende · +1 = barrió mínimos → compra
        ent = np.full(n, -1); ext = np.full(n, np.nan)
        for b in ven:
            lvl = hi[:, b] if lado == -1 else lo[:, b]
            if np.isnan(lvl).all(): continue
            a = desde[b]
            if lado == -1:
                intacto = (H[:, a:b].max(1) <= lvl) if b > a else np.ones(n, bool)
                pasa = H[:, b] > lvl; vuelve = C[:, b] < lvl; mecha = H[:, b] - lvl
                c_b = C[:, b] < O[:, b]; c_c = (H[:, b] - C[:, b]) >= 0.5 * (H[:, b] - L[:, b])
            else:
                intacto = (L[:, a:b].min(1) >= lvl) if b > a else np.ones(n, bool)
                pasa = L[:, b] < lvl; vuelve = C[:, b] > lvl; mecha = lvl - L[:, b]
                c_b = C[:, b] > O[:, b]; c_c = (C[:, b] - L[:, b]) >= 0.5 * (H[:, b] - L[:, b])
            ok = intacto & pasa & vuelve & ~np.isnan(lvl)
            if conf == "vela_en_contra": ok &= c_b
            if conf == "mecha_50": ok &= c_c
            e = b + 1
            if conf == "vela_siguiente":
                if b + 1 > 23: continue
                cuerpo = np.minimum(O[:, b], C[:, b]) if lado == -1 else np.maximum(O[:, b], C[:, b])
                ok &= (C[:, b + 1] < cuerpo) if lado == -1 else (C[:, b + 1] > cuerpo)
                e = b + 2
            if prof == "≥0.1ATR": ok &= mecha >= 0.1 * atr
            nuevo = ok & (ent < 0)
            ent[nuevo] = e
            ex = H[:, b:e].max(1) if lado == -1 else L[:, b:e].min(1)
            ext[nuevo] = ex[nuevo]
        res[lado] = (ent, ext)
    return res

def mercado(args):
    sym, costo, carp = args
    t0 = time.time()
    fechas, O, H, L, C = F.matriz(sym, carp); P = F.preparar(fechas, O, H, L, C)
    n = len(fechas); tr = np.array([x < F.CORTE for x in fechas])
    atr = P["atr"]; valido = ~np.isnan(atr) & ~np.isnan(P["PDH"])
    DC = P["DC"]; ma20 = np.array([np.nan if i < 21 else DC[i - 20:i].mean() for i in range(n)])
    valido &= ~np.isnan(ma20)
    atr = np.nan_to_num(atr, nan=1.0)
    NV = niveles(fechas, O, H, L, C)
    # todos los eventos (para saber el stop estructural de cada día y hora de entrada no hace falta: depende del evento)
    EV = []
    for nv in NIVELES:
        for vn, ven in VENTANAS.items():
            for cf in CONFS:
                for pf in PROF:
                    EV.append(eventos(O, H, L, C, atr, NV[nv], ven, cf, pf))
    st = np.zeros((NDEF, 3, 3, 2, M, 8), np.float32); cnt = np.zeros((NDEF, 3, 3, 2), np.float32)
    for v in "AB":
        # R para cada hora de entrada, lado y salida. El stop estructural depende del extremo de la mecha → se calcula
        # con el extremo de las 2 velas anteriores a la entrada (= vela del barrido, o barrido + confirmación).
        R = {}
        for lado in (-1, 1):
            for e in range(E0, E1):
                ent = O[:, e]
                ex = H[:, e - 2:e].max(1) if lado == -1 else L[:, e - 2:e].min(1)
                dist = np.abs(ex - ent)
                s = np.stack([atr * 0.15, atr * 0.2, atr * 0.3, atr * 0.5,
                              np.maximum(dist + 0.05 * atr, 0.1 * atr), np.maximum(dist + 0.15 * atr, 0.1 * atr)], 1)
                R[lado, e] = gestion(O, H, L, C, s, e, lado, costo / s, v)
        for k, ev in enumerate(EV):
            for li, lados in enumerate(((-1, 1), (-1,), (1,))):
                ent = np.full(n, -1); sd = np.zeros(n, int)
                for lado in lados:
                    e2 = ev[lado][0]
                    if len(lados) == 2:
                        otro = ev[-lado][0]
                        usa = (e2 >= 0) & ((otro < 0) | (e2 < otro))     # el primero que aparece; empate → nada
                    else: usa = e2 >= 0
                    ent = np.where(usa, e2, ent); sd = np.where(usa, lado, sd)
                act = (ent >= 0) & valido
                dias = np.nonzero(act)[0]
                fav = sd[dias] * (O[dias, ent[dias]] - ma20[dias]) > 0
                filas = np.zeros((3, 2, len(dias)), np.float32)
                for ti, m in enumerate((np.ones(len(dias), bool), fav, ~fav)):
                    filas[ti, 0] = m & tr[dias]; filas[ti, 1] = m & ~tr[dias]
                if v == "A": cnt[k, li] = filas.sum(2)
                Fm = filas.reshape(6, -1)
                for xi in range(2):
                    G = np.empty((len(dias), M), np.float32)
                    for lado in (-1, 1):
                        for e in range(E0, E1):
                            sel = (sd[dias] == lado) & (ent[dias] == e)
                            if sel.any(): G[sel] = R[lado, e][xi][dias[sel]]
                    if v == "A":
                        r1 = (Fm @ G).reshape(3, 2, M); r2 = (Fm @ (G * G)).reshape(3, 2, M); r3 = (Fm @ (G > 1e-6).astype(np.float32)).reshape(3, 2, M)
                        st[k, li, :, xi, :, 0] = r1[:, 0]; st[k, li, :, xi, :, 1] = r2[:, 0]; st[k, li, :, xi, :, 2] = r3[:, 0]
                        st[k, li, :, xi, :, 3] = r1[:, 1]; st[k, li, :, xi, :, 4] = r2[:, 1]; st[k, li, :, xi, :, 5] = r3[:, 1]
                    else:
                        r1 = (Fm @ G).reshape(3, 2, M)
                        st[k, li, :, xi, :, 6] = r1[:, 0]; st[k, li, :, xi, :, 7] = r1[:, 1]
        del R
    print(f"{sym}: {NDEF * 3 * 3 * 2 * int(validos().sum()):,} estrategias × versión A/B · {time.time()-t0:.0f}s", flush=True)
    return sym, st, cnt

if __name__ == "__main__":
    carp, sal = sys.argv[1], sys.argv[2]
    os.makedirs(sal, exist_ok=True)
    with Pool(int(os.environ.get("PROCS", 3))) as p:
        for sym, st, cnt in p.imap_unordered(mercado, [(s, c, carp) for s, c in F.MERC]):
            np.save(os.path.join(sal, f"liq_{sym}.npy"), st); np.save(os.path.join(sal, f"liq_cnt_{sym}.npy"), cnt)
