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
Uso: python3 nq_barrido_londres.py <carpeta_min>"""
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

def dias(carp):
    """Devuelve {fecha NY: (minuto NY desde 00:00, O, H, L, C)} con datos de 02:00 a 16:00 NY."""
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

def resultado(D, k, px, ext, lado, rr, buf):
    mn, o, h, l, c = D
    stop = ext - buf * lado; r = (px - stop) * lado
    if r < STOP_MIN: return None
    tp = px + lado * rr * r
    for i in range(k, len(mn)):
        adv = l[i] if lado == 1 else h[i]; fav = h[i] if lado == 1 else l[i]
        if (adv - stop) * lado <= 0:
            sal = stop if i == k else (min(stop, o[i]) if lado == 1 else max(stop, o[i]))
            return ((sal - px) * lado - COSTO) / r
        if i > k and (fav - tp) * lado >= 0: return (rr * r - COSTO) / r
    return ((c[-1] - px) * lado - COSTO) / r

if __name__ == "__main__":
    DD = dias(sys.argv[1]); fechas = sorted(DD)
    print(f"Días con datos de 1 minuto: {len(fechas)} ({fechas[0]} → {fechas[-1]})")
    filas = []
    for lon, ven, ref, tf, gat in itertools.product(LONDRES, VENTANA, REF, TF, GAT):
        ev = {}
        for f in fechas:
            s = {ld: senal(DD[f], lon, ven, ref, tf, gat, ld) for ld in (1, -1)}
            ev[f] = s
        for lados in ("los dos", "compras", "ventas"):
            for rr, buf in itertools.product(RRS, BUF):
                R = []; Y = []
                for f in fechas:
                    s = ev[f]
                    if lados == "los dos":
                        op = [x for x in ((s[1], 1), (s[-1], -1)) if x[0] is not None]
                        if not op: continue
                        x, ld = min(op, key=lambda z: z[0][0])
                    elif lados == "compras":
                        if s[1] is None: continue
                        x, ld = s[1], 1
                    else:
                        if s[-1] is None: continue
                        x, ld = s[-1], -1
                    k, px, ext = x
                    rv = resultado(DD[f], k, px, ext, ld, rr, buf)
                    if rv is not None: R.append(rv); Y.append(f.year)
                filas.append(((lon, ven, ref, tf, gat, lados, rr, buf), np.array(R), np.array(Y)))
    def linea(cfg, R, Y):
        if len(R) < 20: return f"   {cfg}: pocas operaciones ({len(R)})"
        t = R.mean() / (R.std() / np.sqrt(len(R)))
        anios = " ".join(f"{y}:{R[Y == y].sum():+.0f}" for y in sorted(set(Y)))
        return (f"   n={len(R):4d} acierto {100*(R > 0).mean():3.0f}% Ø {R.mean():+.3f}R t={t:+.1f} total {R.sum():+.0f}R | por año {anios}")
    print("\n★ REGLA ORIGINAL (Londres 02–05, barrido 08–11 NY, alto de giro antes del extremo en 5 min, entra al tocar, los dos lados, 1:1, sin colchón):")
    for cfg, R, Y in filas:
        if cfg == ("02-05", "08-11", "choch", 5, "toque", "los dos", 1.0, 0.0): print(linea(cfg, R, Y))
    print("\nTODAS las variantes con objetivo 1:1 (ordenadas por Ø):")
    sel = [x for x in filas if x[0][6] == 1.0 and len(x[1]) >= 20]
    for cfg, R, Y in sorted(sel, key=lambda x: -x[1].mean()):
        print(f"   {' · '.join(str(v) for v in cfg[:6])} · colchón {cfg[7]}"); print("  " + linea(cfg, R, Y))
    todas = [x for x in filas if len(x[1]) >= 20]
    print(f"\nResumen de las {len(todas)} variantes (todas las RR): Ø de los promedios {np.mean([x[1].mean() for x in todas]):+.3f}R · positivas {sum(x[1].mean() > 0 for x in todas)}")
    for rr in RRS:
        v = [x[1].mean() for x in todas if x[0][6] == rr]
        print(f"   objetivo {rr}R: Ø {np.mean(v):+.3f} · positivas {sum(np.array(v) > 0)}/{len(v)}")
