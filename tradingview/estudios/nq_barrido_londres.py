"""NASDAQ (USATECHIDXUSD, Dukascopy velas de 1 minuto): BARRIDO DEL ALTO/BAJO DE LONDRES + ROMPE EL ALTO QUE CREÓ EL BAJO → 1:1.

Regla del trader (compra; la venta es el espejo):
  1. Rango de Londres (máximo y mínimo de la sesión de Londres).
  2. En la ventana de Nueva York el precio BARRE el mínimo de Londres (opera por debajo).
  3. Cuando rompe "el alto que creó ese bajo" → COMPRA. Stop en el extremo del barrido. Objetivo 1:1 (también se mide 1.5 y 2).
Variantes (todas se reportan; la regla original es la marcada con ★):
  londres:   02–05 NY (killzone) ★ · 03–08 NY (sesión completa hasta la apertura de NY)
  ventana:   barrido entre 08:00 y 11:00 NY ★ · entre 09:30 y 12:00 NY
  alto ref:  "choch"  = último alto de giro (fractal) ANTES del extremo del barrido (se actualiza si el barrido hace nuevos bajos) ★
             "origen" = el alto de giro desde el que cayó el precio para formar el mínimo de Londres
  giro:      fractal de 2 velas a cada lado, en velas de 1 min o de 5 min ★(5 min)
  gatillo:   "toque" = orden stop en el alto (entra apenas lo pasa) ★ · "cierre" = una vela de 5 min cierra arriba, entra a la apertura siguiente
  lado:      los dos ★ · solo compras · solo ventas
Reglas conservadoras dentro de la vela de 1 minuto: stop y objetivo en el mismo minuto → STOP; en el minuto de la entrada solo cuenta el stop.
Costo FundedNext NDX100: 1.5 puntos por operación. Stop mínimo 5 puntos (si el stop es más chico, no se opera). Cierra a las 16:00 NY.
Uso: python3 nq_barrido_londres.py <carpeta_min>
     o bien: python3 nq_barrido_londres.py NDX100_M1_....csv   (export M1 de MT5)"""
import sys, os, glob, lzma, struct, datetime, itertools
import numpy as np
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York"); UTC = datetime.timezone.utc
COSTO = 1.5; STOP_MIN = 5.0
LONDRES = {"02-05": (2 * 60, 5 * 60), "03-08": (3 * 60, 8 * 60)}
VENTANA = {"08-11": (8 * 60, 11 * 60), "0930-12": (9 * 60 + 30, 12 * 60)}
REF = ["choch", "origen"]; TF = [1, 5]; GAT = ["toque", "cierre"]; RRS = [0.5, 1.0, 1.5, 2.0]; BUF = [0.0, 2.0]
FIN = 16 * 60

def cargar_dia(f, fecha):
    raw = open(f, "rb").read()
    if not raw: return None
    d = np.frombuffer(lzma.decompress(raw), dtype=">i4").reshape(-1, 6)
    base = datetime.datetime(fecha.year, fecha.month, fecha.day, tzinfo=UTC).timestamp()
    t = base + d[:, 0]; o, c, l, h = (d[:, k] / 1000.0 for k in (1, 2, 3, 4))
    vol = d[:, 5].view(">f4")
    ok = ~((vol == 0) & (o == c) & (o == l) & (o == h))
    return t[ok], o[ok], h[ok], l[ok], c[ok]

def dias_csv(f):
    """CSV M1 exportado de MT5 (FundedNext), hora del servidor pasada a hora de Nueva York."""
    import pandas as pd
    df = pd.read_csv(f, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    # FundedNext cambió el reloj del servidor: NY+6 hasta el 05/07/2024, NY+7 desde el 08/07/2024
    # (verificado con el pico de volumen de las 9:30 NY y el corte diario de las 17:00 NY)
    ts = ts - pd.to_timedelta(np.where(ts < pd.Timestamp("2024-07-07"), 6, 7), unit="h")
    mn = (ts.dt.hour * 60 + ts.dt.minute).to_numpy(); fe = ts.dt.date.to_numpy()
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    sel = (mn >= 120) & (mn < FIN)
    out = {}
    corte = np.flatnonzero(fe[1:] != fe[:-1]) + 1
    for a, b in zip(np.r_[0, corte], np.r_[corte, len(fe)]):
        s = sel[a:b]
        if s.sum() < 600: continue
        out[fe[a]] = (mn[a:b][s].astype(int), o[a:b][s], h[a:b][s], l[a:b][s], c[a:b][s])
    return out

def dias(carp):
    """Devuelve {fecha NY: (minuto NY desde 00:00, O, H, L, C)} con datos de 02:00 a 16:00 NY."""
    if carp.lower().endswith((".csv", ".zip", ".gz")): return dias_csv(carp)
    out = {}
    for f in sorted(glob.glob(os.path.join(carp, "USATECHIDXUSD_*.bi5"))):
        fe = datetime.datetime.strptime(os.path.basename(f)[14:22], "%Y%m%d").date()
        x = cargar_dia(f, fe)
        if x is None or len(x[0]) < 300: continue
        t, o, h, l, c = x
        off = datetime.datetime(fe.year, fe.month, fe.day, 12, tzinfo=NY).utcoffset().total_seconds()
        mn = ((t + off) % 86400) // 60
        fny = fe; dia = (datetime.date(fe.year, fe.month, fe.day) - datetime.date(1970, 1, 1)).days
        sel = (mn >= 120) & (mn < FIN) & (((t + off) // 86400) == dia)
        if sel.sum() < 600: continue
        out[fny] = (mn[sel].astype(int), o[sel], h[sel], l[sel], c[sel])
    return out

def a5(mn, o, h, l, c):
    k = mn // 5; u, idx = np.unique(k, return_index=True); fin = np.r_[idx[1:], len(k)]
    return (u * 5, o[idx], np.maximum.reduceat(h, idx), np.minimum.reduceat(l, idx), c[fin - 1], fin - 1)

def fractales(h, l, n=2):
    """Altos/bajos de giro confirmados: índice del giro y del momento en que se confirma (n velas después)."""
    sh = [i for i in range(n, len(h) - n) if h[i] == h[i - n:i + n + 1].max() and h[i] > h[i - n:i].max()]
    sl = [i for i in range(n, len(l) - n) if l[i] == l[i - n:i + n + 1].min() and l[i] < l[i - n:i].min()]
    return np.array(sh, int), np.array(sl, int)

def senal(D, lon, ven, ref, tf, gat, lado):
    """Busca la entrada de UN lado en un día. lado=+1 barre el bajo y compra; -1 barre el alto y vende.
    Devuelve (índice de minuto de entrada, precio de entrada, extremo del barrido) o None."""
    mn, o, h, l, c = D
    if lado == -1: h, l, o, c = -l, -h, -o, -c                 # espejo: todo se trata como compra
    a, b = LONDRES[lon]; v0, v1 = VENTANA[ven]
    il = (mn >= a) & (mn < b)
    if il.sum() < 60: return None
    LL = l[il].min()
    entre = (mn >= b) & (mn < v0)
    if entre.any() and l[entre].min() < LL: return None          # el bajo ya se barrió antes de la ventana
    if tf == 5: M, O_, H_, L_, C_, ult = a5(mn, o, h, l, c)
    else: M, O_, H_, L_, C_, ult = mn, o, h, l, c, np.arange(len(mn))
    sh, _ = fractales(H_, L_)
    # barrido: primera vela de la ventana (en el marco tf) con bajo < LL
    w = np.nonzero((M >= v0) & (M < v1) & (L_ < LL))[0]
    if not len(w): return None
    j0 = w[0]
    if ref == "origen":
        ilt = np.nonzero((M >= a) & (M < b))[0]
        jlow = ilt[np.argmin(L_[ilt])]
        cand = sh[(sh < jlow) & (sh + 2 <= jlow)]
        if not len(cand): return None
        href = H_[cand[-1]]
    ext = L_[j0]; jext = j0
    for j in range(j0, len(M)):
        if M[j] >= v1 and j > j0: break
        if L_[j] < ext: ext = L_[j]; jext = j
        if ref == "choch":
            cand = sh[(sh < jext) & (sh + 2 <= j)]             # giro confirmado antes de ahora y anterior al extremo
            if not len(cand): continue
            href = H_[cand[-1]]
        if href <= ext: continue
        if j == jext and gat == "toque": continue                # la misma vela que hace el extremo no cuenta como ruptura
        if gat == "toque" and H_[j] > href:
            # minuto exacto (en datos de 1 min) en que pasa el alto
            if tf == 5:
                k0 = ult[j - 1] + 1 if j > 0 else 0
                ks = np.nonzero(h[k0:ult[j] + 1] > href)[0]
                k = k0 + ks[0]
            else: k = j
            px = max(href, o[k])
            ext2 = min(ext, l[k0:k].min()) if tf == 5 and k > k0 else ext
            return k, px * lado, ext2 * lado
        if gat == "cierre" and C_[j] > href and j + 1 < len(M):
            k = ult[j] + 1
            if k >= len(mn): return None
            return k, o[k] * lado, ext * lado
    return None

# ---------- STOPS: estructural (extremo del barrido), FIJO en puntos (sin ATR) y en % del precio ----------
STOPS = ([("barrido", 0.0), ("barrido", 2.0)] + [("fijo", p) for p in (25, 50, 75, 100, 150, 200)]
         + [("pct", p) for p in (0.2, 0.35, 0.5, 0.75, 1.0)])
RRS = [0.2, 0.25, 0.33, 0.5, 0.75, 1.0, 1.5, 2.0]          # objetivo = RR × stop  (menor que 1 = "ratio negativo")
def nombre_stop(s): return f"stop barrido+{s[1]:g}pt" if s[0] == "barrido" else (f"stop fijo {s[1]:g} pts" if s[0] == "fijo" else f"stop {s[1]:g}% del precio")

def resultados(D, k, px, ext, lado):
    """R neto de UNA entrada para todos los stops × objetivos. Devuelve matriz (stops, rr) con NaN si el stop no es válido.
    Conservador: stop y objetivo en el mismo minuto → stop; en el minuto de la entrada solo cuenta el stop; hueco → sale a la apertura."""
    mn, o, h, l, c = D
    adv = ((px - l[k:]) if lado == 1 else (h[k:] - px)); fav = ((h[k:] - px) if lado == 1 else (px - l[k:]))
    fav = fav.copy(); fav[0] = -np.inf
    opa = ((px - o[k:]) if lado == 1 else (o[k:] - px)); opa[0] = -np.inf
    runA = np.maximum.accumulate(adv); runF = np.maximum.accumulate(fav)
    fin = ((c[-1] - px) * lado)
    out = np.full((len(STOPS), len(RRS)), np.nan)
    for i, (modo, v) in enumerate(STOPS):
        s = (abs(px - ext) + v) if modo == "barrido" else (v if modo == "fijo" else px * v / 100)
        if s < STOP_MIN: continue
        js = np.searchsorted(runA, s)                        # primer minuto que toca el stop
        for q, rr in enumerate(RRS):
            t = rr * s; jt = np.searchsorted(runF, t)
            if js < len(runA) and js <= jt:
                perd = max(s, opa[js]) if js > 0 else s
                out[i, q] = (-perd - COSTO) / s
            elif jt < len(runF): out[i, q] = (t - COSTO) / s
            else: out[i, q] = (fin - COSTO) / s
    return out

if __name__ == "__main__":
    DD = dias(sys.argv[1]); fechas = sorted(DD)
    print(f"Días con datos de 1 minuto: {len(fechas)} ({fechas[0]} → {fechas[-1]})")
    filas = []
    for lon, ven, ref, tf, gat in itertools.product(LONDRES, VENTANA, REF, TF, GAT):
        res = {}
        for f in fechas:
            for ld in (1, -1):
                x = senal(DD[f], lon, ven, ref, tf, gat, ld)
                if x is not None: res[f, ld] = (x[0], resultados(DD[f], x[0], x[1], x[2], ld))
        for lados in ("los dos", "compras", "ventas"):
            mats = []; Y = []
            for f in fechas:
                op = [(res[f, ld][0], ld) for ld in ((1, -1) if lados == "los dos" else ((1,) if lados == "compras" else (-1,))) if (f, ld) in res]
                if not op: continue
                k, ld = min(op)
                mats.append(res[f, ld][1]); Y.append(f.year)
            if not mats: continue
            A = np.array(mats); Y = np.array(Y)
            for i, s in enumerate(STOPS):
                for q, rr in enumerate(RRS):
                    R = A[:, i, q]; ok = ~np.isnan(R)
                    filas.append(((lon, ven, ref, tf, gat, lados), s, rr, R[ok], Y[ok]))
    def linea(R, Y):
        t = R.mean() / (R.std() / np.sqrt(len(R)) + 1e-12)
        anios = " ".join(f"{y % 100:02d}:{R[Y == y].sum():+.0f}" for y in sorted(set(Y)))
        return f"n={len(R):4d} acierto {100*(R > 0).mean():3.0f}% Ø {R.mean():+.3f}R t={t:+.1f} total {R.sum():+.0f}R | por año (R) {anios}"
    print("\n★ REGLA ORIGINAL (Londres 02–05, barrido 08–11 NY, alto de giro antes del extremo, 5 min, entra al tocar, los dos lados, stop en el barrido, 1:1):")
    for cfg, s, rr, R, Y in filas:
        if cfg == ("02-05", "08-11", "choch", 5, "toque", "los dos") and s == ("barrido", 0.0) and rr == 1.0 and len(R): print("   " + linea(R, Y))
    val = [x for x in filas if len(x[3]) >= 40]
    print(f"\nVariantes medidas: {len(filas):,} · con ≥ 40 operaciones: {len(val):,} · con Ø positivo: {sum(x[3].mean() > 0 for x in val):,}")
    print("\nPROMEDIO de todas las entradas según el STOP y el OBJETIVO (Ø R neto · acierto):")
    print("   " + " " * 24 + "".join(f"{f'{rr}R':>15s}" for rr in RRS))
    for s in STOPS:
        celdas = []
        for rr in RRS:
            v = [x[3] for x in val if x[1] == s and x[2] == rr]
            celdas.append(f"{np.mean([r.mean() for r in v]):+.3f} {100*np.mean([(r > 0).mean() for r in v]):3.0f}%" if v else "-")
        print(f"   {nombre_stop(s):24s}" + "".join(f"{c:>15s}" for c in celdas))
    print("\nLas 25 mejores variantes (≥ 60 operaciones), con su resultado por año:")
    for cfg, s, rr, R, Y in sorted([x for x in val if len(x[3]) >= 60], key=lambda x: -x[3].mean())[:25]:
        print(f"   {' · '.join(str(v) for v in cfg)} · {nombre_stop(s)} · objetivo {rr}R\n      {linea(R, Y)}")
