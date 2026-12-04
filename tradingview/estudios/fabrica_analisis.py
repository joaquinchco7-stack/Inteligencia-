"""Análisis de la fábrica: ¿lo mejor del entrenamiento (2016–21) sigue siendo bueno en la caja cerrada (2022–26)?
Uso: python3 fabrica_analisis.py <carpeta_con_fabrica_stats.npz>"""
import sys, os, json, itertools
import numpy as np
from fabrica import MERC, STOPS, RRS, SALIDAS, SENALES
Z = np.load(os.path.join(sys.argv[1], "fabrica_stats.npz"))
syms = [s for s, _ in MERC]
A = np.stack([Z[s] for s in syms])                       # mercado, hora, dir, stop, rr, salida, filtro, 8
EXCL = [int(x) for x in os.environ.get("EXCL_HORAS", "").split(",") if x]   # índices de hora (0 = 17:00 NY) que se descartan
if EXCL:
    A = A.copy(); A[:, EXCL] = 0
    print(f"(sin las horas de entrada {', '.join(f'{(h+17)%24:02d}:00 NY' for h in EXCL)}: rollover / apertura del domingo)")
FILT = [f"{d}/{v}" for d in ("todos", "lun", "mar", "mié", "jue", "vie") for v in ("todo", "vol↑", "vol↓")]
def est(x, k):
    n = x[..., 4 * k]; s = x[..., 4 * k + 1]; q = x[..., 4 * k + 2]; w = x[..., 4 * k + 3]
    with np.errstate(all="ignore"):
        m = s / n; sd = np.sqrt(np.maximum(q / n - m ** 2, 1e-12)); t = m / (sd / np.sqrt(n)); wr = w / n
    return n, m, t, wr
ntr, mtr, ttr, wtr = est(A, 0); nte, mte, tte, wte = est(A, 1)
total = A[..., 0].size
ok = (ntr >= 100) & (nte >= 60)
print(f"Estrategias generadas: {total:,}  ·  con muestra suficiente (≥100 entrenamiento, ≥60 caja): {ok.sum():,}")
print(f"  positivas en entrenamiento: {(ok & (mtr > 0)).sum():,} ({100*(ok & (mtr > 0)).sum()/ok.sum():.1f}%)  ·  positivas en la caja: {(ok & (mte > 0)).sum():,} ({100*(ok & (mte > 0)).sum()/ok.sum():.1f}%)")
print(f"  positivas en las dos: {(ok & (mtr > 0) & (mte > 0)).sum():,}")

print("\n1) ¿El entrenamiento predice la caja? Estrategias agrupadas por su Ø de entrenamiento:")
for lo, hi in ((-9, -0.2), (-0.2, -0.1), (-0.1, 0), (0, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 9)):
    m = ok & (mtr >= lo) & (mtr < hi)
    if m.sum(): print(f"   entrenamiento Ø en [{lo:+.2f},{hi:+.2f}): {m.sum():>9,} estrategias → en la caja Ø {np.nanmean(mte[m]):+.3f} · positivas {100*np.mean(mte[m]>0):.0f}%")
print("   por t de entrenamiento:")
for lo in (2, 3, 4, 5, 6):
    m = ok & (ttr >= lo)
    if m.sum(): print(f"   t ≥ {lo}: {m.sum():>8,} estrategias → caja Ø {np.nanmean(mte[m]):+.3f} · positivas {100*np.mean(mte[m]>0):.0f}% · con t caja ≥2: {100*np.mean(tte[m]>=2):.0f}%")

print("\n2) Lo que pediste: estrategias que GANAN entre 80% y 90% de las veces (en entrenamiento):")
m8 = ok & (wtr >= 0.8) & (wtr <= 0.9)
print(f"   {m8.sum():,} estrategias. Ø neto entrenamiento {np.nanmean(mtr[m8]):+.3f}R · caja {np.nanmean(mte[m8]):+.3f}R · positivas en la caja {100*np.mean(mte[m8]>0):.0f}%")
print(f"   ¿siguen ganando 80–90% en la caja? {100*np.mean((wte[m8]>=0.8)&(wte[m8]<=0.9)):.0f}%  ·  % que ganan en promedio en la caja: Ø acierto {100*np.nanmean(wte[m8]):.0f}%")
for ri, rr in enumerate(RRS):
    mm = m8.copy(); mm[..., :, :, :, :] &= False
    sel = m8 & (np.arange(len(RRS))[None, None, None, None, :, None, None] == ri)
    if sel.sum(): print(f"     objetivo {rr}R: {sel.sum():>8,} · Ø caja {np.nanmean(mte[sel]):+.3f}R · positivas {100*np.mean(mte[sel]>0):.0f}%")
m8b = m8 & (mtr > 0)
print(f"   de esas, las que además ganan plata en entrenamiento: {m8b.sum():,} → caja Ø {np.nanmean(mte[m8b]):+.3f}R · positivas {100*np.mean(mte[m8b]>0):.0f}%")

print("\n3) Las 25 mejores por t de entrenamiento (≥150 operaciones) — elegidas SIN mirar la caja:")
sel = ok & (ntr >= 150)
tt = np.where(sel, ttr, -np.inf).ravel(); top = np.argsort(tt)[::-1][:25]
filas = []
for f in top:
    ix = np.unravel_index(f, ttr.shape)
    mk, h, di, ki, ri, ex, fi = ix
    hora = f"{(h + 17) % 24:02d}:00 NY"
    print(f"   {syms[mk][:8]:8s} {hora} {SENALES[di//2]}{'(inv)' if di%2 else '':5s} stop {STOPS[ki]}ATR obj {RRS[ri]}R {SALIDAS[ex]:3s} {FILT[fi]:10s} | entr n={ntr[ix]:.0f} acierto {100*wtr[ix]:.0f}% Ø {mtr[ix]:+.3f} t={ttr[ix]:.1f} | CAJA n={nte[ix]:.0f} acierto {100*wte[ix]:.0f}% Ø {mte[ix]:+.3f} t={tte[ix]:+.1f}")
    filas.append([int(v) for v in ix])
json.dump(filas, open(os.path.join(sys.argv[1], f"fabrica_top{'_sinroll' if EXCL else ''}.json"), "w"))

print("\n4) Prueba de robustez estilo StrategyQuant: entrenamiento t ≥ 3, la estrategia vecina (stop y objetivo un paso al lado) también positiva,")
print("   y funciona en ≥ 3 mercados con los mismos bloques (sin filtro de día):")
base = ok & (ttr >= 3)
cnt = (base & (mtr > 0)).sum(0)                                   # cuántos mercados cumplen con idénticos bloques
rob = []
for ix in zip(*np.nonzero(cnt >= 3)):
    h, di, ki, ri, ex, fi = ix
    if fi % 3 != 0: continue
    vec_ok = True
    for dk, dr in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        k2, r2 = ki + dk, ri + dr
        if 0 <= k2 < len(STOPS) and 0 <= r2 < len(RRS):
            if np.nanmean(mtr[:, h, di, k2, r2, ex, fi][ok[:, h, di, k2, r2, ex, fi]]) <= 0: vec_ok = False
    if not vec_ok: continue
    mk = np.nonzero(base[:, h, di, ki, ri, ex, fi])[0]
    rob.append((ix, mk))
print(f"   {len(rob)} combinaciones pasan")
agg_tr = []; agg_te = []
for ix, mk in rob[:40]:
    h, di, ki, ri, ex, fi = ix
    n1 = ntr[mk, h, di, ki, ri, ex, fi]; n2 = nte[mk, h, di, ki, ri, ex, fi]
    m1 = (mtr[mk, h, di, ki, ri, ex, fi] * n1).sum() / n1.sum(); m2 = (mte[mk, h, di, ki, ri, ex, fi] * n2).sum() / n2.sum()
    print(f"   {(h+17)%24:02d}:00 NY {SENALES[di//2]}{'(inv)' if di%2 else ''} stop {STOPS[ki]} obj {RRS[ri]} {SALIDAS[ex]} {FILT[fi]} en {','.join(syms[i][:6] for i in mk)} | entr Ø {m1:+.3f} | CAJA Ø {m2:+.3f}  (n caja {n2.sum():.0f})")
for ix, mk in rob:
    h, di, ki, ri, ex, fi = ix
    n2 = nte[mk, h, di, ki, ri, ex, fi]; agg_te.append((mte[mk, h, di, ki, ri, ex, fi] * n2).sum() / n2.sum())
if agg_te: print(f"   TODAS las robustas en la caja: Ø {np.mean(agg_te):+.3f}R · positivas {100*np.mean(np.array(agg_te)>0):.0f}%")
