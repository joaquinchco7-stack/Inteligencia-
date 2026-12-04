"""Análisis de la FÁBRICA 2 (TP1 parcial + break-even + TP2). Elige con 2016–21 y mira la CAJA 2022–26.
Uso: python3 fabrica_be_analisis.py <carpeta_be>"""
import sys, os, json
import numpy as np
import fabrica as F
from fabrica_be import STOPS, BES, TP1S, FRS, TP2S, HORAS, FORMA, M, validos
carp = sys.argv[1]; syms = [s for s, _ in F.MERC]
ST = np.stack([np.load(os.path.join(carp, f"be_{s}.npy"), mmap_mode="r") for s in syms])      # mk,h,dir,ex,M,filt,8
CN = np.stack([np.load(os.path.join(carp, f"be_cnt_{s}.npy")) for s in syms])                # mk,h,dir,filt,2
V = validos()
ntr = CN[:, :, :, None, None, :, 0]; nte = CN[:, :, :, None, None, :, 1]
with np.errstate(all="ignore"):
    mA = ST[..., 0] / ntr; sdA = np.sqrt(np.maximum(ST[..., 1] / ntr - mA ** 2, 1e-12)); tA = mA / (sdA / np.sqrt(ntr)); wA = ST[..., 2] / ntr
    mAt = ST[..., 3] / nte; sdAt = np.sqrt(np.maximum(ST[..., 4] / nte - mAt ** 2, 1e-12)); tAt = mAt / (sdAt / np.sqrt(nte)); wAt = ST[..., 5] / nte
    mB = ST[..., 6] / ntr; mBt = ST[..., 7] / nte
ok = (ntr >= 100) & (nte >= 60) & V[None, None, None, None, :, None]
ok = np.broadcast_to(ok, mA.shape)
desc_be = lambda b: "sin BE" if b == "no" else ("BE al TP1" if b == "tp1" else f"BE a +{b}R")
def nombre(ix):
    mk, hi, di, ex, m, fi = ix
    ks, kb, k1, kf, k2 = np.unravel_index(m, FORMA)
    tp1 = "sin TP1" if not np.isfinite(TP1S[k1]) else f"TP1 {TP1S[k1]}R ({int(FRS[kf]*100)}%)"
    return (f"{syms[mk][:8]:8s} {(HORAS[hi]+17)%24:02d}:00 NY {F.SENALES[di//2]}{'(inv)' if di%2 else ''} · stop {STOPS[ks]}ATR · "
            f"{desc_be(BES[kb])} · {tp1} · TP2 {TP2S[k2]}R · {'4h' if ex == 0 else 'día'} · {['todo','vol↑','vol↓'][fi]}")
total = int(V.sum()) * 12 * len(HORAS) * 24 * 2 * 3
print(f"Estrategias generadas: {total:,} (cada una medida con las 2 versiones de break-even)  ·  con muestra suficiente: {int(ok.sum()):,}")
ambas = ok & (mA > 0) & (mB > 0)
print(f"  ganan en 2016–21 con las dos versiones: {int(ambas.sum()):,} ({100*ambas.sum()/ok.sum():.1f}%)")
print(f"  ganan en la CAJA 2022–26 con las dos: {int((ok & (mAt > 0) & (mBt > 0)).sum()):,}")
print(f"  ganan en las dos épocas y las dos versiones: {int((ambas & (mAt > 0) & (mBt > 0)).sum()):,}")

print("\n1) ¿Lo mejor de 2016–21 sigue en 2022–26? (filtro: gana con las dos versiones de BE en 2016–21)")
for lo in (2, 3, 4, 5, 6):
    m = ambas & (tA >= lo)
    if m.sum(): print(f"   t ≥ {lo}: {int(m.sum()):>9,} estrategias → CAJA Ø A {np.nanmean(mAt[m]):+.3f} / B {np.nanmean(mBt[m]):+.3f} · positivas (las dos) {100*np.mean((mAt[m]>0)&(mBt[m]>0)):.0f}%")

print("\n2) ALTO ACIERTO (lo que pediste): ganan plata en 2016–21 (A y B) y cierran en positivo ≥ X% de las veces:")
for w in (0.6, 0.7, 0.8, 0.9):
    m = ambas & (wA >= w)
    if m.sum(): print(f"   acierto ≥ {int(w*100)}%: {int(m.sum()):>9,} → CAJA acierto {100*np.nanmean(wAt[m]):.0f}% · Ø A {np.nanmean(mAt[m]):+.3f} / B {np.nanmean(mBt[m]):+.3f} · positivas {100*np.mean((mAt[m]>0)&(mBt[m]>0)):.0f}%")

print("\n3) ¿Ayuda el manejo en general? Promedio en la CAJA de TODAS las estrategias, según el break-even y el TP1:")
mt = np.where(ok, mAt, np.nan); mtB = np.where(ok, mBt, np.nan)
r = mt.reshape(*mt.shape[:4], *FORMA, 3); rB = mtB.reshape(*mt.shape[:4], *FORMA, 3)
for kb, b in enumerate(BES):
    print(f"   {desc_be(b):12s} Ø caja A {np.nanmean(r[:, :, :, :, :, kb]):+.3f} · B {np.nanmean(rB[:, :, :, :, :, kb]):+.3f}")
for k1, t in enumerate(TP1S):
    print(f"   {'sin TP1' if not np.isfinite(t) else f'TP1 {t}R':12s} Ø caja A {np.nanmean(r[:, :, :, :, :, :, k1]):+.3f} · B {np.nanmean(rB[:, :, :, :, :, :, k1]):+.3f}")

print("\n4) Las 30 mejores por t de 2016–21 (≥150 operaciones, ganan con A y B) — elegidas SIN mirar la caja:")
sel = ambas & (ntr >= 150)
tt = np.where(sel, tA, -np.inf).ravel(); top = np.argpartition(tt, -3000)[-3000:]; top = top[np.argsort(tt[top])[::-1]]
vistos = set(); filas = []
for f in top:
    ix = np.unravel_index(f, tA.shape)
    clave = (ix[0], ix[1], ix[2])                              # una por mercado-hora-dirección (si no, son 30 copias)
    if clave in vistos: continue
    vistos.add(clave); filas.append([int(x) for x in ix])
    print(f"   {nombre(ix)}\n      2016–21 n={ntr[ix[0],ix[1],ix[2],0,0,ix[5]]:.0f} acierto {100*wA[ix]:.0f}% Ø A {mA[ix]:+.3f} B {mB[ix]:+.3f} t={tA[ix]:.1f}"
          f" | CAJA n={nte[ix[0],ix[1],ix[2],0,0,ix[5]]:.0f} acierto {100*wAt[ix]:.0f}% Ø A {mAt[ix]:+.3f} B {mBt[ix]:+.3f} t={tAt[ix]:+.1f}")
    if len(filas) == 30: break
json.dump(filas, open(os.path.join(carp, "be_top.json"), "w"))
cajaA = [mAt[tuple(i)] for i in filas]; cajaB = [mBt[tuple(i)] for i in filas]
print(f"   las 30 juntas en la CAJA: Ø A {np.mean(cajaA):+.3f} / B {np.mean(cajaB):+.3f} · positivas {sum((a>0 and b>0) for a,b in zip(cajaA,cajaB))}/30")

print("\n5) Robustez estilo StrategyQuant: misma regla (hora, dirección, manejo, salida, filtro) con t ≥ 2 en 2016–21 en ≥ 4 mercados:")
base = ambas & (tA >= 2)
cnt = base.sum(0)
idx = np.argwhere(cnt >= 4)
print(f"   {len(idx):,} reglas pasan")
res = []
for hi, di, ex, m, fi in idx:
    mk = np.nonzero(base[:, hi, di, ex, m, fi])[0]
    n2 = nte[mk, hi, di, 0, 0, fi]
    a = float((mAt[mk, hi, di, ex, m, fi] * n2).sum() / n2.sum()); b = float((mBt[mk, hi, di, ex, m, fi] * n2).sum() / n2.sum())
    n1 = ntr[mk, hi, di, 0, 0, fi]; a1 = float((mA[mk, hi, di, ex, m, fi] * n1).sum() / n1.sum())
    res.append((a1, a, b, hi, di, ex, m, fi, mk))
if res:
    print(f"   TODAS en la CAJA: Ø A {np.mean([x[1] for x in res]):+.3f} / B {np.mean([x[2] for x in res]):+.3f} · positivas {100*np.mean([(x[1]>0 and x[2]>0) for x in res]):.0f}%")
    res.sort(key=lambda x: -x[0])
    for a1, a, b, hi, di, ex, m, fi, mk in res[:20]:
        print(f"   {nombre((mk[0], hi, di, ex, m, fi))[9:]} en {','.join(syms[i][:6] for i in mk)} | 2016–21 Ø {a1:+.3f} | CAJA Ø A {a:+.3f} B {b:+.3f}")
