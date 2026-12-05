"""FÁBRICA 5 — VWAP, PERFIL DE VOLUMEN (POC / VAH / VAL) y tomas de liquidez con FVG / order block. Datos M1 de MT5 (FundedNext).
El volumen es el de TICKS de MT5 (cantidad de cambios de precio por minuto): en CFD no hay volumen de contratos.

Indicadores:
  · VWAP anclado a las 9:30 NY y al inicio del día de trading (18:00 NY), con bandas de ±k desvíos (ponderados por volumen)
  · Perfil de volumen del día ANTERIOR (índices: 9:30–16:00; divisas y oro: día completo): POC, VAH, VAL (área de valor 70 %)
  · Toma de liquidez: el precio pasa el bajo/alto de Londres (02–05 NY) o del día anterior entre 8:00 y 12:00 NY
  · FVG de 5 min (hueco entre la vela 1 y la 3) y order block (última vela en contra antes del desplazamiento)
ENTRADAS (una por día y tipo, ventana 9:30–15:00 NY salvo que se diga otra cosa):
  A1 retroceso al VWAP a favor: el precio estuvo N min del mismo lado del VWAP y lo toca → entra a favor
  A2 recupera el VWAP después de barrer liquidez (cierre de 1 min del otro lado del VWAP)
  A3 reversión desde bandas: cierre fuera de ±k desvíos → entra hacia el VWAP
  A4 zona de ruido + VWAP (Zarattini, Aziz y Barbon 2024): rompe la banda de ruido de 14 días Y está del lado del VWAP, chequeo cada :00/:30
  B1 primer toque del POC del día anterior
  B2 regla del 80 %: abre fuera del área de valor de ayer, cierra adentro 1 o 2 velas de 30 min seguidas → hacia el otro extremo
  B3 rechazo en el borde del área de valor (toca VAH desde arriba → compra; VAL desde abajo → venta)
  B4 toma de liquidez + vuelta a la FVG / order block de 5 min, con y sin coincidencia con el POC de ayer
  C  momento del día (Gao y otros 2018): signo de la suba desde el cierre de ayer hasta las 10:00 → opera 15:30–16:00
MANEJO: stop estructural (debajo del barrido / de la zona) o fijo (0.25 / 0.5 / 1 rango típico × 0.1)
        objetivo 0.5R / 1R / 2R / 3R o a NIVEL: VWAP, POC de ayer, el otro extremo del área de valor
        break-even al llegar a +0.5R (o sin BE) · salida a las 15:55 o a los 120 min
Costos: spread real del minuto + comisión (divisas/oro). Entrada límite (FVG/OB/POC) se llena al nivel o a la apertura si la salta.
Elige con 2024–2025, mira la CAJA 2026 al final.
Uso: python3 fabrica5_vwap_perfil.py SIMBOLO archivo_M1.zip"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrica4_m1 as F4

INDICES = {"NDX100", "GER30", "US30"}
FIN = 15 * 60 + 55; RTH = 9 * 60 + 30
CORTE = pd.Timestamp("2026-01-01").date()

def cargar(f, sym):
    df = pd.read_csv(f, sep="\t"); df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    ts = ts - pd.to_timedelta(np.where(ts < pd.Timestamp("2024-07-07"), 6, 7), unit="h")
    td = (ts + pd.Timedelta(hours=6)).dt.date.to_numpy()
    mn = (ts.dt.hour * 60 + ts.dt.minute).to_numpy(); mn = np.where(mn >= 18 * 60, mn - 24 * 60, mn)
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    v = df["tickvol"].to_numpy(float); pt = 10.0 ** -max(len(x.split(".")[1]) if "." in x else 0 for x in df["open"].astype(str).head(2000))
    sp = df["spread"].to_numpy(float) * pt + F4.COMISION.get(sym, 0.0)
    out = []; corte = np.flatnonzero(td[1:] != td[:-1]) + 1
    for a, b in zip(np.r_[0, corte], np.r_[corte, len(td)]):
        m = mn[a:b]; s = (m >= -360) & (m < 16 * 60)
        if ((m >= 120) & (m < 16 * 60)).sum() < 600: continue
        out.append((td[a], m[s], o[a:b][s], h[a:b][s], l[a:b][s], c[a:b][s], v[a:b][s], sp[a:b][s]))
    return out

def perfil(h, l, v, paso):
    """POC, VAH, VAL repartiendo el volumen de cada minuto entre los escalones de precio que tocó."""
    lo = np.floor(l.min() / paso); hi = np.ceil(h.max() / paso); nb = int(hi - lo) + 1
    vol = np.zeros(nb); a = (np.floor(l / paso) - lo).astype(int); b = (np.floor(h / paso) - lo).astype(int)
    for i in range(len(v)): vol[a[i]:b[i] + 1] += v[i] / (b[i] - a[i] + 1)
    p = int(np.argmax(vol)); tot = vol.sum(); lo_i = hi_i = p; acc = vol[p]
    while acc < 0.7 * tot and (lo_i > 0 or hi_i < nb - 1):
        up = vol[hi_i + 1] if hi_i < nb - 1 else -1; dn = vol[lo_i - 1] if lo_i > 0 else -1
        if up >= dn: hi_i += 1; acc += up
        else: lo_i -= 1; acc += dn
    return (lo + p + 0.5) * paso, (lo + hi_i + 1) * paso, (lo + lo_i) * paso

def vwap(h, l, c, v, desde):
    tp = (h + l + c) / 3; w = np.where(desde, v, 0.0); cw = np.cumsum(w); cw = np.where(cw > 0, cw, np.nan)
    vw = np.cumsum(w * tp) / cw; var = np.cumsum(w * tp * tp) / cw - vw ** 2
    return vw, np.sqrt(np.maximum(var, 0))

def a5(mn, o, h, l, c):
    k = mn // 5; u, idx = np.unique(k, return_index=True); fin = np.r_[idx[1:], len(k)]
    return u * 5, o[idx], np.maximum.reduceat(h, idx), np.minimum.reduceat(l, idx), c[fin - 1], fin - 1, idx

def senales(dias, sym, rango):
    """Lista de operaciones: (fecha, nombre, k, lado, precio, stop_estructural, {nivel: precio objetivo})."""
    ops = []; ind = sym in INDICES; paso = rango / 100
    mov = {}                                              # para la zona de ruido: |precio/apertura − 1| por minuto, últimos 14 días
    hist = []
    for di in range(1, len(dias)):
        fe, mn, o, h, l, c, v, sp = dias[di]; _, pm, po, ph, pl, pc, pv, _ = dias[di - 1]
        r_prev = (pm >= RTH) & (pm < 16 * 60) if ind else np.ones(len(pm), bool)
        if r_prev.sum() < 200: continue
        poc, vah, val = perfil(ph[r_prev], pl[r_prev], pv[r_prev], paso)
        pdh, pdl = ph[r_prev].max(), pl[r_prev].min(); cierre_ayer = pc[r_prev][-1]
        iR = np.searchsorted(mn, RTH); iF = np.searchsorted(mn, FIN)
        if iR >= len(mn) or mn[iR] - RTH > 5 or iF <= iR + 60: continue
        lon = (mn >= 120) & (mn < 300)
        if lon.sum() < 60: continue
        lonH, lonL = h[lon].max(), l[lon].min()
        vw = {"9:30": vwap(h, l, c, v, mn >= RTH), "18:00": vwap(h, l, c, v, np.ones(len(mn), bool))}
        def add(nom, k, lado, px, stp, extra=None):
            if k is None or k >= iF - 5: return
            tg = {"VWAP 9:30": vw["9:30"][0][k], "POC ayer": poc, "otro extremo VA": vah if lado == 1 else val}
            if extra: tg.update(extra)
            ops.append((fe, nom, int(k), lado, float(px), None if stp is None else float(stp), tg))
        ven = np.arange(iR, iF - 60)                                         # 9:30 → ~14:55
        # ---------- A1 retroceso al VWAP ----------
        for an, (V, _) in vw.items():
            for N in (15, 30, 60):
                for lado in (1, -1):
                    lado_ok = (l > V) if lado == 1 else (h < V)
                    run = np.zeros(len(mn), int)
                    for i in range(1, len(mn)): run[i] = run[i - 1] + 1 if lado_ok[i - 1] else 0
                    toca = (l <= V) if lado == 1 else (h >= V)
                    j = [i for i in ven if run[i] >= N and toca[i] and np.isfinite(V[i])]
                    if j: add(f"A1 retroceso al VWAP {an} tras {N} min · {'compra' if lado == 1 else 'venta'}", j[0], lado, V[j[0]] if (o[j[0]] - V[j[0]]) * lado > 0 else o[j[0]], None)
        # ---------- toma de liquidez (para A2 y B4) ----------
        barridos = []
        for nivel, (bajo, alto) in (("Londres", (lonL, lonH)), ("día anterior", (pdl, pdh))):
            w = np.nonzero((mn >= 480) & (mn < 720))[0]
            for lado, cruza, ref in ((1, l[w] < bajo, bajo), (-1, h[w] > alto, alto)):
                prev = (mn >= 300) & (mn < 480)
                if prev.any() and ((l[prev].min() < bajo) if lado == 1 else (h[prev].max() > alto)): continue
                jj = np.nonzero(cruza)[0]
                if len(jj): barridos.append((nivel, lado, w[jj[0]], ref))
        for nivel, lado, j0, ref in barridos:
            fin_b = min(j0 + 90, iF - 60)
            ext = (np.minimum.accumulate(l[j0:fin_b]) if lado == 1 else np.maximum.accumulate(h[j0:fin_b]))
            for an, (V, _) in vw.items():
                cond = (c[j0:fin_b] > V[j0:fin_b]) if lado == 1 else (c[j0:fin_b] < V[j0:fin_b])
                q = np.nonzero(cond)[0]
                if len(q) and j0 + q[0] + 1 < iF - 5:
                    k = j0 + q[0] + 1; add(f"A2 barre {nivel} y recupera VWAP {an} · {'compra' if lado == 1 else 'venta'}", k, lado, o[k], ext[q[0]])
            # ---------- B4 FVG / order block de 5 min después del barrido ----------
            M5, O5, H5, L5, C5, ult, pri = a5(mn, o, h, l, c)
            b0 = np.searchsorted(M5, mn[j0] // 5 * 5)
            for zona in ("FVG", "OB"):
                for conPOC in (False, True):
                    z = None
                    for i in range(b0 + 2, min(b0 + 14, len(M5) - 1)):
                        hueco = (L5[i] > H5[i - 2]) if lado == 1 else (H5[i] < L5[i - 2])
                        if not hueco: continue
                        if zona == "FVG": top, bot = (L5[i], H5[i - 2]) if lado == 1 else (H5[i], L5[i - 2])
                        else:
                            ob = [t for t in range(i - 1, b0 - 1, -1) if (C5[t] < O5[t]) == (lado == 1)]
                            if not ob: break
                            t = ob[0]; top, bot = (H5[t], L5[t]) if lado == 1 else (L5[t], H5[t])
                        z = (i, top, bot); break
                    if z is None: continue
                    i, top, bot = z
                    if conPOC and not (min(top, bot) - 0.1 * rango <= poc <= max(top, bot) + 0.1 * rango): continue
                    desde = ult[i] + 1; hasta = iF - 5
                    toca = (l[desde:hasta] <= top) if lado == 1 else (h[desde:hasta] >= top)
                    q = np.nonzero(toca)[0]
                    if not len(q): continue
                    k = desde + q[0]; px = min(top, o[k]) if lado == 1 else max(top, o[k])
                    extremo = l[j0:k + 1].min() if lado == 1 else h[j0:k + 1].max()
                    add(f"B4 barre {nivel} + {zona}{' con POC' if conPOC else ''} · {'compra' if lado == 1 else 'venta'}", k, lado, px, extremo)
        # ---------- A3 bandas ----------
        for an, (V, SD) in vw.items():
            for kk in (2.0, 2.5, 3.0):
                for lado in (1, -1):
                    cond = (c < V - kk * SD) if lado == 1 else (c > V + kk * SD)
                    q = [i for i in ven if cond[i] and SD[i] > 0]
                    if q and q[0] + 1 < iF - 5:
                        k = q[0] + 1; ext = l[k - 5:k + 1].min() if lado == 1 else h[k - 5:k + 1].max()
                        add(f"A3 banda {kk:g}σ del VWAP {an} · {'compra' if lado == 1 else 'venta'}", k, lado, o[k], ext)
        # ---------- A4 zona de ruido + VWAP ----------
        ap = o[iR]; rel = np.abs(c[iR:iF] / ap - 1); mins = mn[iR:iF] - RTH
        if len(hist) >= 14:
            sig = np.nanmean(np.stack(hist[-14:]), 0)
            arriba, abajo = max(ap, cierre_ayer), min(ap, cierre_ayer)
            for t in range(30, 330, 30):
                q = np.nonzero(mins == t)[0]
                if not len(q): continue
                k = iR + q[0]
                up = arriba * (1 + sig[t]); dn = abajo * (1 - sig[t]); V = vw["9:30"][0][k]
                if c[k - 1] > up and c[k - 1] > V: add("A4 zona de ruido + VWAP · compra", k, 1, o[k], min(dn, V)); break
                if c[k - 1] < dn and c[k - 1] < V: add("A4 zona de ruido + VWAP · venta", k, -1, o[k], max(up, V)); break
        fila = np.full(400, np.nan); fila[mins[mins < 400]] = rel[mins < 400]; hist.append(fila)
        # ---------- B1 / B2 / B3 perfil de volumen ----------
        ab = o[iR]
        for lado in (1, -1):
            q = [i for i in ven if ((l[i] <= poc) if lado == 1 else (h[i] >= poc))]
            if q and ((ab > poc) if lado == 1 else (ab < poc)):
                k = q[0]; add(f"B1 primer toque del POC de ayer · {'compra' if lado == 1 else 'venta'}", k, lado, min(poc, o[k]) if lado == 1 else max(poc, o[k]), None)
        M30 = (mn[iR:iF] - RTH) // 30
        for n_conf in (1, 2):
            for lado, afuera in ((-1, ab > vah), (1, ab < val)):
                if not afuera: continue
                cierres = []
                for b in range(0, int(M30.max()) + 1):
                    idx = np.nonzero(M30 == b)[0]
                    if not len(idx): continue
                    cc = c[iR + idx[-1]]; cierres.append((iR + idx[-1], val <= cc <= vah))
                for z in range(n_conf - 1, len(cierres)):
                    if all(cierres[z - y][1] for y in range(n_conf)):
                        k = cierres[z][0] + 1
                        if k < iF - 5: add(f"B2 regla del 80% ({n_conf} vela{'s' if n_conf > 1 else ''} de 30m adentro) · {'compra' if lado == 1 else 'venta'}", k, lado, o[k], (l[iR:k].min() if lado == 1 else h[iR:k].max()))
                        break
        for lado, borde, desde_afuera in ((1, vah, ab > vah), (-1, val, ab < val)):
            if not desde_afuera: continue
            q = [i for i in ven if ((l[i] <= borde) if lado == 1 else (h[i] >= borde))]
            if q: k = q[0]; add(f"B3 rechazo en el borde del área de valor ({'VAH' if lado == 1 else 'VAL'}) · {'compra' if lado == 1 else 'venta'}", k, lado, min(borde, o[k]) if lado == 1 else max(borde, o[k]), None)
        # ---------- C momento del día ----------
        if ind:
            k10 = np.searchsorted(mn, 600); k1530 = np.searchsorted(mn, 930)
            if k10 < len(mn) and k1530 < iF:
                lado = 1 if c[k10 - 1] > cierre_ayer else -1
                add("C momento del día (cierre ayer→10:00 decide 15:30–15:55)", k1530, lado, o[k1530], None)
    return ops

STOPF = [0.10, 0.20, 0.35]                      # stop fijo = fracción del rango típico del día
RRS = [0.5, 1.0, 2.0, 3.0]; NIV = ["VWAP 9:30", "POC ayer", "otro extremo VA"]
MANEJO = [(st, tg, be, sal) for st in ["estructural"] + [f"fijo {x:g}" for x in STOPF]
          for tg in [f"{r:g}R" for r in RRS] + NIV for be in (False, True) for sal in ("15:55", "120 min")]

def medir(dias_idx, dias, ops, rango):
    """R neto de cada operación para cada manejo. Mismas reglas conservadoras de la Fábrica 4."""
    R = np.full((len(ops), len(MANEJO)), np.nan, np.float32)
    for j, (fe, nom, k, lado, px, stp, tg) in enumerate(ops):
        _, mn, o, h, l, c, v, sp = dias[dias_idx[fe]]
        e = np.searchsorted(mn, FIN); costo = sp[k]
        fav = ((h[k:e] - px) if lado == 1 else (px - l[k:e])).copy(); adv = (px - l[k:e]) if lado == 1 else (h[k:e] - px)
        opn = (o[k:e] - px) * lado; opn[0] = 0.0; fav[0] = -np.inf; cl = (c[k:e] - px) * lado
        if len(fav) < 2: continue
        cA = np.maximum.accumulate(adv); cF = np.maximum.accumulate(fav); L = len(fav)
        primero = lambda arr, x: int(np.argmax(arr >= x)) if (arr >= x).any() else L
        for m, (st, tgn, be, sal) in enumerate(MANEJO):
            if st == "estructural" and stp is None: continue
            s = (abs(px - stp) + 0.02 * rango) if st == "estructural" else float(st.split()[1]) * rango
            if s < 0.03 * rango: continue
            if tgn.endswith("R"): t = float(tgn[:-1]) * s
            else:
                t = (tg[tgn] - px) * lado
                if not np.isfinite(t) or t < 0.25 * s: continue                     # el nivel tiene que estar a favor y a ≥ 0.25R
            te = L - 1 if sal == "15:55" else min(L - 1, 120)
            ts = primero(cA, s); tt = primero(cF, t)
            tb = primero(cF, 0.5 * s) if be else L
            tbk = L
            if tb < ts and tb + 1 < L:
                q = np.nonzero(adv[tb + 1:] >= 0)[0]; tbk = tb + 1 + q[0] if len(q) else L
            tsl = min(ts, tbk); tx = min(tsl, tt, te)
            if tx == tsl and tsl < L: r = (min(0.0, opn[tsl]) / s) if tbk <= ts else min(-1.0, opn[tsl] / s)
            elif tx == tt: r = t / s
            else: r = cl[te] / s
            R[j, m] = r - costo / s
    return R

def main():
    sym, f = sys.argv[1], sys.argv[2]
    dias = cargar(f, sym); idx = {d[0]: i for i, d in enumerate(dias)}
    rango = np.median([d[3][(d[1] >= 120)].max() - d[4][(d[1] >= 120)].min() for d in dias])
    ops = senales(dias, sym, rango)
    R = medir(idx, dias, ops, rango)
    noms = sorted(set(o[1] for o in ops)); fe = np.array([o[0] for o in ops]); nn = np.array([o[1] for o in ops])
    sel = fe < CORTE
    print(f"\n################ {sym} · {len(dias)} días · rango típico {rango:.5g} · {len(noms)} entradas × {len(MANEJO)} manejos = {len(noms)*len(MANEJO):,} estrategias · {len(ops):,} señales")
    filas = []
    for nom in noms:
        q = nn == nom
        for m in range(len(MANEJO)):
            a = R[q & sel, m]; b = R[q & ~sel, m]; a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
            if len(a) < 40 or len(b) < 15: continue
            ta = a.mean() / (a.std() + 1e-9) * np.sqrt(len(a)); tb = b.mean() / (b.std() + 1e-9) * np.sqrt(len(b))
            filas.append((nom, m, len(a), a.mean(), ta, (a > 0).mean(), len(b), b.mean(), tb, (b > 0).mean()))
    F = pd.DataFrame(filas, columns=["entrada", "m", "n24", "m24", "t24", "w24", "n26", "m26", "t26", "w26"])
    F["manejo"] = [" · ".join(map(str, MANEJO[m])) for m in F.m]
    print(f"  con muestra suficiente: {len(F):,} · Ø de todas 2024–25 {F.m24.mean():+.3f}R · CAJA 2026 {F.m26.mean():+.3f}R")
    print("\n  CADA ENTRADA con 1:1 y 1:2 (stop estructural si tiene, si no fijo 0.2 rango), sin BE, salida 15:55:")
    for nom in noms:
        for tgn in ("1R", "2R"):
            for st in ("estructural", "fijo 0.2"):
                m = MANEJO.index((st, tgn, False, "15:55")); g = F[(F.entrada == nom) & (F.m == m)]
                if len(g):
                    g = g.iloc[0]; print(f"    {nom[:62]:62s} {tgn} {st:11s} | 24–25 n={g.n24:4d} acierto {100*g.w24:3.0f}% Ø {g.m24:+.3f} t={g.t24:+.1f} | 2026 n={g.n26:3d} acierto {100*g.w26:3.0f}% Ø {g.m26:+.3f} t={g.t26:+.1f}")
                    break
    print("\n  OBJETIVO A NIVEL (stop fijo 0.2 rango, sin BE): ¿ir al VWAP, al POC o al otro extremo?")
    for tgn in NIV:
        g = F[F.manejo.str.startswith(f"fijo 0.2 · {tgn} · False · 15:55")]
        if len(g): print(f"    {tgn:16s} Ø 2024–25 {g.m24.mean():+.3f} · CAJA {g.m26.mean():+.3f} · acierto CAJA {100*g.w26.mean():.0f}%")
    print("\n  ¿LO MEJOR DE 2024–25 SIGUE EN 2026?")
    for lo in (2, 3):
        g = F[F.t24 >= lo]
        if len(g): print(f"    t ≥ {lo}: {len(g):5d} → CAJA Ø {g.m26.mean():+.3f} · positivas {100*(g.m26 > 0).mean():.0f}%")
    print("\n  LAS 12 MEJORES de 2024–25 (una por entrada), SIN mirar la caja:")
    top = F.sort_values("t24", ascending=False).drop_duplicates("entrada").head(12)
    for _, g in top.iterrows():
        print(f"    {g.entrada} · {g.manejo}\n       24–25 n={g.n24} acierto {100*g.w24:.0f}% Ø {g.m24:+.3f} t={g.t24:+.1f} | CAJA 2026 n={g.n26} acierto {100*g.w26:.0f}% Ø {g.m26:+.3f} t={g.t26:+.1f}")
    print(f"    juntas en la CAJA: Ø {top.m26.mean():+.3f} · positivas {(top.m26 > 0).sum()}/{len(top)}")
    F.to_csv(os.path.join(os.path.dirname(os.path.abspath(f)), f"f5_{sym}.csv"), index=False)

if __name__ == "__main__": main()
