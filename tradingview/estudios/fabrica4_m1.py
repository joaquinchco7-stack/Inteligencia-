"""FÁBRICA 4 — datos de 1 MINUTO exportados de MT5 (FundedNext), stop FIJO en puntos y BREAK-EVEN apenas está en ganancia.
Cada estrategia = ENTRADA × MANEJO. Se mide con velas de 1 minuto, así el break-even se simula sin adivinar.

ENTRADAS (hora de Nueva York, una operación por día como máximo):
  · hora fija: cada 15 min de 03:00 a 15:00, compra o venta, con filtro de tendencia del día (ninguno / a favor / en contra)
  · ruptura de rango: Asia (20–02) roto en Londres, Londres (02–05) roto en NY, apertura 9:30–9:45 y 9:30–10:00 rota, compra/venta
  · barrido de Londres + ruptura del alto/bajo de giro (la regla del Nasdaq), con cierre de vela 1/5 min
MANEJO (puntos fijos, escalados al activo por su rango diario típico respecto al Nasdaq):
  · stop 10..200 pts · break-even al ir +1..+20 pts a favor (o sin BE), dejando 0 / +1 / +3 pts · objetivo 0.25R..5R o sin objetivo
  · salida por tiempo: 16:00 NY, 60 o 120 minutos
Reglas honestas: costo = spread real del minuto de entrada (columna SPREAD de MT5) + comisión (divisas y oro); el BE se activa el minuto SIGUIENTE al que
llega a ganancia y siempre queda por DEBAJO del gatillo; si el precio salta el stop se sale a la apertura real del minuto; stop y objetivo en el mismo minuto → stop; break-even y objetivo en el mismo minuto → break-even.
Elige con 2024–2025 y mira la CAJA (2026) recién al final.
Uso: python3 fabrica4_m1.py SIMBOLO archivo_M1.zip [salida_dir]"""
import sys, os, itertools, datetime
import numpy as np, pandas as pd

FIN = 16 * 60
STOP_NQ = np.array([10, 15, 20, 30, 40, 50, 75, 100, 150, 200], float)
BE_NQ = np.array([1, 2, 3, 5, 8, 12, 20], float)            # gatillo del break-even (pts a favor)
BE_OFF_NQ = np.array([0, 1, 3], float)                       # dónde queda el stop: entrada + X pts
TPS = np.array([0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5, np.inf])  # objetivo en R (inf = sin objetivo)
HOLD = [None, 60, 120]
COMISION = {"EURUSD": 0.00006, "GBPUSD": 0.00006, "XAUUSD": 0.06}   # ~6 USD por lote ida y vuelta; índices sin comisión                                       # minutos máximos (None = hasta 16:00)
# manejo: (stop, be_idx (-1 = sin BE), off_idx, tp, hold)
MANEJO = [(s, b, o, t, h) for s in range(len(STOP_NQ)) for b, o in ([(-1, 0)] + [(b, o) for b in range(len(BE_NQ)) for o in range(len(BE_OFF_NQ)) if BE_OFF_NQ[o] < BE_NQ[b]])
          for t in range(len(TPS)) for h in range(len(HOLD))]

def cargar(f):
    df = pd.read_csv(f, sep="\t"); df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    ts = ts - pd.to_timedelta(np.where(ts < pd.Timestamp("2024-07-07"), 6, 7), unit="h")   # servidor FundedNext → NY
    # día de trading 18:00→18:00 NY: los minutos de 18:00 en adelante pertenecen al día siguiente
    td = (ts + pd.Timedelta(hours=6)).dt.date.to_numpy()
    mn = (ts.dt.hour * 60 + ts.dt.minute).to_numpy(); mn = np.where(mn >= 18 * 60, mn - 24 * 60, mn)   # 20:00 del día anterior = -240
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    sp = df["spread"].to_numpy(float)
    pt = 10.0 ** -max(len(x.split(".")[1]) if "." in x else 0 for x in df["open"].astype(str).head(2000))   # tamaño del tick
    out = {}
    corte = np.flatnonzero(td[1:] != td[:-1]) + 1
    for a, b in zip(np.r_[0, corte], np.r_[corte, len(td)]):
        m = mn[a:b]; s = (m >= -6 * 60) & (m < FIN)
        if ((m >= 120) & (m < FIN)).sum() < 600: continue
        out[td[a]] = (m[s], o[a:b][s], h[a:b][s], l[a:b][s], c[a:b][s], sp[a:b][s] * pt)
    return out

# ---------------- entradas ----------------
def primer(mn, t): i = np.searchsorted(mn, t); return i if i < len(mn) else None

def entradas_dia(D):
    """Devuelve {nombre_entrada: (índice de minuto, lado)} para un día."""
    mn, o, h, l, c, sp = D; ev = {}
    i0 = primer(mn, 120)
    if i0 is None: return ev
    ap = o[i0]                                               # apertura de Londres 02:00 = referencia de tendencia del día
    for t in range(180, 15 * 60 + 1, 15):
        k = primer(mn, t)
        if k is None or mn[k] - t > 5: continue
        tend = np.sign(o[k] - ap)
        for lado in (1, -1):
            ev[f"hora {t//60:02d}:{t%60:02d} · {'compra' if lado == 1 else 'venta'} · sin filtro"] = (k, lado)
            if tend != 0:
                ev[f"hora {t//60:02d}:{t%60:02d} · {'compra' if lado == 1 else 'venta'} · {'a favor' if tend == lado else 'en contra'} del día"] = (k, lado)
    for nom, (a, b), (v0, v1) in (("Asia rota en Londres", (-240, 120), (120, 300)), ("Londres rota en NY", (120, 300), (480, 720)),
                                  ("rango 9:30–9:45 roto", (570, 585), (585, 720)), ("rango 9:30–10:00 roto", (570, 600), (600, 780))):
        r = (mn >= a) & (mn < b)
        if r.sum() < (b - a) * 0.6: continue
        hi, lo = h[r].max(), l[r].min(); w = np.nonzero((mn >= v0) & (mn < v1))[0]
        if not len(w): continue
        for lado, cruza in ((1, c[w] > hi), (-1, c[w] < lo)):
            j = np.nonzero(cruza)[0]
            if len(j) and w[j[0]] + 1 < len(mn):
                ev[f"{nom} · {'compra' if lado == 1 else 'venta'} (cierre 1m afuera)"] = (w[j[0]] + 1, lado)
    # barrido de Londres + ruptura del alto/bajo de giro, entrada al cierre (regla del Nasdaq)
    import nq_barrido_londres as NQ
    D5 = (mn, o, h, l, c)
    for lon in NQ.LONDRES:
        for ven in NQ.VENTANA:
            for ref in NQ.REF:
                for tf in NQ.TF:
                    for lado in (1, -1):
                        try: x = NQ.senal(D5, lon, ven, ref, tf, "cierre", lado)
                        except Exception: x = None
                        if x: ev[f"barrido Londres {lon} · NY {ven} · {ref} · {tf}m · {'compra' if lado == 1 else 'venta'}"] = (x[0], lado)
    return ev

# ---------------- manejo vectorizado ----------------
def evaluar(P, stops, bes, offs, costos):
    """P: dict con matrices (n, L) fav/adv/cls (en precio) y 'L' longitud válida. Devuelve R (n, len(MANEJO))."""
    fav, adv, cls, Lv, opn = P["fav"], P["adv"], P["cls"], P["L"], P["opn"]
    n, L = fav.shape; ar = np.arange(L)
    cF = np.maximum.accumulate(fav, 1); cA = np.maximum.accumulate(adv, 1)
    first = lambda cm, x: np.where((cm >= x).any(1), (cm >= x).argmax(1), L)      # primer minuto que alcanza x
    tS = np.stack([first(cA, s) for s in stops], 1)                                  # (n, S)
    tB = np.stack([first(cF, b) for b in bes], 1)                                    # (n, B)
    nxt = []                                                                         # próximo minuto con adv ≥ -off
    for o in offs:
        idx = np.where(adv >= -o, ar, L); nx = np.minimum.accumulate(idx[:, ::-1], 1)[:, ::-1]
        nxt.append(np.concatenate([nx, np.full((n, 1), L)], 1))
    rows = np.arange(n)
    tT = {}; R = np.empty((n, len(MANEJO)), np.float32)
    for m, (si, bi, oi, ti, hi) in enumerate(MANEJO):
        s = stops[si]; ts = tS[:, si]
        key = (si, ti)
        if key not in tT: tT[key] = first(cF, TPS[ti] * s) if np.isfinite(TPS[ti]) else np.full(n, L)
        tt = tT[key]
        te = Lv - 1 if HOLD[hi] is None else np.minimum(Lv - 1, HOLD[hi])
        if bi >= 0:
            tb = tB[:, bi]; tbk = np.where(tb + 1 <= L, nxt[oi][rows, np.minimum(tb + 1, L)], L)
            tbk = np.where(tb < ts, tbk, L)                                                 # BE solo si se activó antes del stop
        else: tbk = np.full(n, L)
        tsl = np.minimum(ts, tbk)                                                           # el stop vigente (original o BE)
        # si el precio abre el minuto más allá del stop (salto), se sale a la apertura real, nunca al nivel del stop
        op_x = opn[rows, np.minimum(tsl, L - 1)]
        r_sl = np.where(tbk <= ts, np.minimum(offs[oi], op_x) / s, np.minimum(-1.0, op_x / s))                                     # el BE está por encima del stop: si los dos caen juntos, sale en BE
        tx = np.minimum(np.minimum(tsl, tt), te)
        r = np.where(tx == te, cls[rows, np.minimum(te, L - 1)] / s, 0.0)
        r = np.where(tt == tx, TPS[ti] if np.isfinite(TPS[ti]) else 0, r)
        r = np.where(tsl == tx, r_sl, r)                                                    # empate → stop/BE (conservador)
        R[:, m] = r - costos / s
    return R

def preparar(D, k, lado, L=840):
    mn, o, h, l, c, sp = D; px = o[k]
    e = min(len(mn), k + L); hh, ll, cc = h[k:e], l[k:e], c[k:e]
    fav = (hh - px) if lado == 1 else (px - ll); adv = (px - ll) if lado == 1 else (hh - px); cl = (cc - px) * lado
    # sin minutos después de las 16:00
    v = int(np.searchsorted(mn[k:e], FIN))
    op = (o[k:e] - px) * lado
    return fav[:v], adv[:v], cl[:v], op[:v], sp[k] if sp[k] > 0 else np.median(sp)

def main():
    sym, f = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else "."
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    DD = cargar(f); fechas = sorted(DD)
    com = COMISION.get(sym, 0.0)                               # comisión ida y vuelta de FundedNext, en precio
    if com: DD = {k: v[:5] + (v[5] + com,) for k, v in DD.items()}
    rng = np.median([D[2][(D[0] >= 120) & (D[0] < FIN)].max() - D[3][(D[0] >= 120) & (D[0] < FIN)].min() for D in DD.values()])
    esc = rng / 230.0                                           # 230 pts = rango típico 02–16 NY del Nasdaq 2024–26
    stops, bes, offs = STOP_NQ * esc, BE_NQ * esc, BE_OFF_NQ * esc
    print(f"{sym}: {len(fechas)} días ({fechas[0]} → {fechas[-1]}) · rango típico {rng:.5g} · escala {esc:.4g} × puntos del Nasdaq", flush=True)
    tr = {}                                                     # nombre → lista (fecha, k, lado)
    for fe in fechas:
        for nom, (k, lado) in entradas_dia(DD[fe]).items(): tr.setdefault(nom, []).append((fe, k, lado))
    noms = sorted(tr); print(f"  entradas distintas: {len(noms)} · manejos: {len(MANEJO)} · estrategias: {len(noms)*len(MANEJO):,}", flush=True)
    res = {}
    for i, nom in enumerate(noms):
        L = 840; ops = tr[nom]; n = len(ops)
        fav = np.full((n, L), -np.inf, np.float32); adv = np.full((n, L), -np.inf, np.float32); cls = np.zeros((n, L), np.float32)
        Lv = np.zeros(n, int); cos = np.zeros(n, np.float32); opn = np.zeros((n, L), np.float32)
        for j, (fe, k, lado) in enumerate(ops):
            a, b, cl, op, sp = preparar(DD[fe], k, lado); v = len(a); opn[j, :v] = op; opn[j, 0] = 0.0
            fav[j, :v] = a; adv[j, :v] = b; cls[j, :v] = cl; cls[j, v:] = cl[-1] if v else 0; Lv[j] = max(v, 1); cos[j] = sp
        fav[:, 0] = -np.inf                                     # en el minuto de entrada solo cuenta el stop
        R = evaluar(dict(fav=fav, adv=adv, cls=cls, L=Lv, opn=opn), stops, bes, offs, cos)
        res[nom] = (np.array([fe.toordinal() for fe, _, _ in ops]), R)
        if i % 25 == 0: print(f"  {i}/{len(noms)}", flush=True)
    np.save(os.path.join(out, f"f4_{sym}.npy"), np.array([(nom, res[nom][0], res[nom][1]) for nom in noms], dtype=object), allow_pickle=True)
    print("listo", flush=True)

if __name__ == "__main__": main()
