"""Análisis de la FÁBRICA 4 (1 minuto, stop fijo + break-even rápido) y SIMULADOR de la prueba FundedNext Stellar 2-Step.
Elige SOLO con 2024–2025 y recién después mira la CAJA 2026 (datos que no se usaron para elegir).
Uso: python3 fabrica4_analisis.py <carpeta_f4>"""
import sys, os, glob, datetime
import numpy as np
import fabrica4_m1 as F

CORTE = datetime.date(2026, 1, 1).toordinal()
desc = lambda m, esc: (lambda s, b, o, t, h: f"stop {F.STOP_NQ[s]*esc:.4g} · " + ("sin BE" if b < 0 else f"BE a +{F.BE_NQ[b]*esc:.3g} (deja +{F.BE_OFF_NQ[o]*esc:.2g})")
                       + f" · objetivo {'sin objetivo' if not np.isfinite(F.TPS[t]) else f'{F.TPS[t]:g}R'} · {'hasta 16:00' if F.HOLD[h] is None else f'máx {F.HOLD[h]} min'}")(*F.MANEJO[m])

def prueba(R, riesgo, nsim=4000, nmax=1500, seed=0):
    """Stellar 2-Step: fase 1 +8 %, fase 2 +5 %, pérdida máx 10 %, diaria 5 % (1 operación por día → solo la total importa
    mientras el riesgo sea < 5 %). Sortea las operaciones al azar (con reposición). Devuelve (pasa %, días mediana)."""
    rng = np.random.default_rng(seed); R = np.asarray(R, np.float64)
    if len(R) < 20: return np.nan, np.nan
    x = R[rng.integers(0, len(R), (nsim, nmax))] * riesgo
    eq = np.cumsum(x, 1)
    def cruce(eq, obj):
        up = np.where((eq >= obj).any(1), (eq >= obj).argmax(1), nmax); dn = np.where((eq <= -10).any(1), (eq <= -10).argmax(1), nmax)
        return up, dn
    u1, d1 = cruce(eq, 8.0); p1 = u1 < d1
    x2 = R[rng.integers(0, len(R), (nsim, nmax))] * riesgo; u2, d2 = cruce(np.cumsum(x2, 1), 5.0); p2 = u2 < d2
    pas = p1 & p2
    return 100 * pas.mean(), float(np.median((u1 + u2)[pas])) if pas.any() else np.nan

def main():
    carp = sys.argv[1]
    for f in sorted(glob.glob(os.path.join(carp, "f4_*.npy"))):
        sym = os.path.basename(f)[3:-4]
        A = np.load(f, allow_pickle=True)
        noms = [a[0] for a in A]; esc = None
        log = open(os.path.join(carp, f"{sym.lower()[:3]}.log")).read() if os.path.exists(os.path.join(carp, f"{sym.lower()[:3]}.log")) else ""
        try: esc = float(log.split("escala ")[1].split(" ")[0])
        except Exception: esc = 1.0
        nE, nM = len(A), len(F.MANEJO)
        mS = np.full((nE, nM), np.nan); tS = mS.copy(); wS = mS.copy(); mC = mS.copy(); tC = mS.copy(); wC = mS.copy(); nS = np.zeros(nE); nC = np.zeros(nE)
        for i, (_, d, R) in enumerate(A):
            s = d < CORTE; c = ~s; nS[i] = s.sum(); nC[i] = c.sum()
            for msk, mm, tt, ww in ((s, mS, tS, wS), (c, mC, tC, wC)):
                if msk.sum() < 10: continue
                X = R[msk].astype(np.float64); mm[i] = X.mean(0); sd = X.std(0) + 1e-9; tt[i] = mm[i] / sd * np.sqrt(len(X)); ww[i] = (X > 0).mean(0)
        np.savez_compressed(os.path.join(carp, f"resumen_{sym}.npz"), noms=np.array(noms), mS=mS, tS=tS, mC=mC, tC=tC, wS=wS, wC=wC, nS=nS, nC=nC, esc=esc)
        ok = (nS[:, None] >= 80) & (nC[:, None] >= 30) & np.isfinite(mS) & np.isfinite(mC)
        print(f"\n================ {sym} · {nE} entradas × {nM} manejos = {nE*nM:,} estrategias · con muestra suficiente: {int(ok.sum()):,}")
        print(f"  Ø de TODAS: 2024–25 {np.nanmean(np.where(ok, mS, np.nan)):+.3f}R · CAJA 2026 {np.nanmean(np.where(ok, mC, np.nan)):+.3f}R")
        print(f"  ganan en 2024–25: {100*np.mean(mS[ok] > 0):.1f}% · ganan en 2026: {100*np.mean(mC[ok] > 0):.1f}% · ganan en las dos: {100*np.mean((mS[ok] > 0) & (mC[ok] > 0)):.1f}%")
        MA = np.array(F.MANEJO)
        print("\n  ¿AYUDA EL BREAK-EVEN? (Ø de la CAJA 2026 y acierto, todas las entradas)")
        for b in range(-1, len(F.BE_NQ)):
            sel = MA[:, 1] == b; X = np.where(ok[:, sel], mC[:, sel], np.nan); W = np.where(ok[:, sel], wC[:, sel], np.nan)
            print(f"    {'sin BE' if b < 0 else f'BE a +{F.BE_NQ[b]*esc:.3g} pts':16s} Ø {np.nanmean(X):+.3f}R · cierra en positivo {100*np.nanmean(W):.0f}%")
        print("  POR STOP FIJO:")
        for s in range(len(F.STOP_NQ)):
            sel = MA[:, 0] == s; X = np.where(ok[:, sel], mC[:, sel], np.nan); Y = np.where(ok[:, sel], mS[:, sel], np.nan)
            print(f"    stop {F.STOP_NQ[s]*esc:7.4g}  2024–25 Ø {np.nanmean(Y):+.3f} · CAJA Ø {np.nanmean(X):+.3f}")
        print("\n  ¿LO MEJOR DE 2024–25 SIGUE EN 2026?")
        for lo in (2, 3, 4):
            m = ok & (tS >= lo)
            if m.sum(): print(f"    t ≥ {lo} en 2024–25: {int(m.sum()):>8,} → CAJA Ø {np.nanmean(mC[m]):+.3f} · positivas {100*np.mean(mC[m] > 0):.0f}%")
        # las 15 mejores por t (una por entrada), SIN mirar la caja
        tt = np.where(ok & (nS[:, None] >= 120), tS, -np.inf); orden = np.argsort(tt.ravel())[::-1]; vistos = set(); top = []
        for f_ in orden:
            i, m = divmod(int(f_), nM)
            if i in vistos or not np.isfinite(tt[i, m]): continue
            vistos.add(i); top.append((i, m))
            if len(top) == 15: break
        print("\n  LAS 15 MEJORES de 2024–25 (una por entrada) y qué hicieron en la CAJA 2026, con la PRUEBA de fondeo simulada:")
        print("  (pasa% = probabilidad de pasar F1 +8% y F2 +5% sin tocar −10%, sorteando las operaciones de ese período)")
        for i, m in top:
            Rs = A[i][2][A[i][1] < CORTE, m]; Rc = A[i][2][A[i][1] >= CORTE, m]
            pr = {rk: (prueba(Rs, rk)[0], prueba(Rc, rk)[0]) for rk in (1.0, 2.0)}
            print(f"   {noms[i]} · {desc(m, esc)}\n"
                  f"      2024–25 n={int(nS[i])} acierto {100*wS[i,m]:.0f}% Ø {mS[i,m]:+.3f}R t={tS[i,m]:.1f} | CAJA 2026 n={int(nC[i])} acierto {100*wC[i,m]:.0f}% Ø {mC[i,m]:+.3f}R t={tC[i,m]:+.1f}\n"
                  f"      prueba de fondeo: riesgo 1% → pasa {pr[1.0][0]:.0f}% (24–25) / {pr[1.0][1]:.0f}% (2026) · riesgo 2% → {pr[2.0][0]:.0f}% / {pr[2.0][1]:.0f}%")
        cajas = [mC[i, m] for i, m in top]
        print(f"  las 15 juntas en la CAJA: Ø {np.mean(cajas):+.3f}R · positivas {sum(x > 0 for x in cajas)}/15")
    print("\nREFERENCIA (sin ventaja): una moneda con Ø 0R pasa la 2-Step según el riesgo por operación:")
    for rk in (0.5, 1.0, 2.0, 3.0):
        mon = np.r_[np.ones(500), -np.ones(500)]; mon2 = np.r_[np.full(500, 1.0), -np.ones(500)] - 0.05
        print(f"   riesgo {rk}%: moneda 1:1 sin costo pasa {prueba(mon, rk)[0]:.0f}% · con costo 0.05R pasa {prueba(mon2, rk)[0]:.0f}%")

if __name__ == "__main__": main()
