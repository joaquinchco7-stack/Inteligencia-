"""Análisis de la FÁBRICA 3 (barrido de liquidez + giro en Londres / Nueva York). Elige con 2016–21 y mira la CAJA 2022–26.
Uso: python3 fabrica_liq_analisis.py <carpeta_liq>"""
import sys, os, json
import numpy as np
import fabrica as F
from fabrica_liq import STOPS, BES, TP1S, FRS, TP2S, FORMA, M, NIVELES, VENTANAS, CONFS, PROF, LADOS, TEND, validos
carp = sys.argv[1]; syms = [s for s, _ in F.MERC]; VEN = list(VENTANAS)
ST = np.stack([np.load(os.path.join(carp, f"liq_{s}.npy"), mmap_mode="r") for s in syms])      # mk,def,lado,tend,ex,M,8
CN = np.stack([np.load(os.path.join(carp, f"liq_cnt_{s}.npy")) for s in syms])                # mk,def,lado,tend,2
V = validos()
ntr = CN[..., None, None, 0].astype(np.float32); nte = CN[..., None, None, 1].astype(np.float32)
with np.errstate(all="ignore"):
    mA = ST[..., 0] / ntr; tA = mA / (np.sqrt(np.maximum(ST[..., 1] / ntr - mA ** 2, 1e-12)) / np.sqrt(ntr)); wA = ST[..., 2] / ntr
    mAt = ST[..., 3] / nte; tAt = mAt / (np.sqrt(np.maximum(ST[..., 4] / nte - mAt ** 2, 1e-12)) / np.sqrt(nte)); wAt = ST[..., 5] / nte
    mB = ST[..., 6] / ntr; mBt = ST[..., 7] / nte
ok = np.broadcast_to((ntr >= 80) & (nte >= 50) & V, mA.shape)
DEF = [(a, b, c, d) for a in NIVELES for b in VEN for c in CONFS for d in PROF]
desc_be = lambda b: "sin BE" if b == "no" else ("BE al TP1" if b == "tp1" else f"BE +{b}R")
def manejo(m):
    ks, kb, k1, kf, k2 = np.unravel_index(m, FORMA)
    tp1 = "sin TP1" if not np.isfinite(TP1S[k1]) else f"TP1 {TP1S[k1]}R ({int(FRS[kf]*100)}%)"
    return f"stop {STOPS[ks]} · {desc_be(BES[kb])} · {tp1} · TP2 {TP2S[k2]}R"
def entrada(k, li, ti):
    a, b, c, d = DEF[k]
    return f"{a} · {b} · {c} · mecha {d} · {LADOS[li]} · {TEND[ti]}"
total = int(V.sum()) * len(DEF) * 3 * 3 * 2 * 12
print(f"Estrategias generadas: {total:,} (cada una medida con las 2 versiones de break-even) · con muestra suficiente (≥80 trades 2016–21, ≥50 en la caja): {int(ok.sum()):,}")
ambas = ok & (mA > 0) & (mB > 0)
print(f"  ganan en 2016–21 con las dos versiones: {int(ambas.sum()):,} ({100*ambas.sum()/ok.sum():.1f}%)")
print(f"  ganan en la CAJA 2022–26 con las dos: {int((ok & (mAt > 0) & (mBt > 0)).sum()):,} ({100*(ok & (mAt > 0) & (mBt > 0)).sum()/ok.sum():.1f}%)")
print(f"  ganan en las dos épocas y las dos versiones: {int((ambas & (mAt > 0) & (mBt > 0)).sum()):,}")
print(f"  Ø de TODAS en la caja: A {np.nanmean(np.where(ok, mAt, np.nan)):+.3f} / B {np.nanmean(np.where(ok, mBt, np.nan)):+.3f}  (fábrica 2, entrada a hora fija: −0.059 / −0.10)")

print("\n1) ¿Lo mejor de 2016–21 sigue en 2022–26? (gana con A y B en 2016–21)")
for lo in (2, 3, 4, 5):
    m = ambas & (tA >= lo)
    if m.sum(): print(f"   t ≥ {lo}: {int(m.sum()):>9,} → CAJA Ø A {np.nanmean(mAt[m]):+.3f} / B {np.nanmean(mBt[m]):+.3f} · positivas (las dos) {100*np.mean((mAt[m]>0)&(mBt[m]>0)):.0f}%")

print("\n2) ALTO ACIERTO: ganan en 2016–21 (A y B) y cierran en positivo ≥ X% de las veces:")
for w in (0.6, 0.7, 0.8):
    m = ambas & (wA >= w)
    if m.sum(): print(f"   acierto ≥ {int(w*100)}%: {int(m.sum()):>9,} → CAJA acierto {100*np.nanmean(wAt[m]):.0f}% · Ø A {np.nanmean(mAt[m]):+.3f} / B {np.nanmean(mBt[m]):+.3f} · positivas {100*np.mean((mAt[m]>0)&(mBt[m]>0)):.0f}%")

print("\n3) EL PUNTO DE ENTRADA: Ø en la CAJA (todas las formas de manejo, todos los mercados), por cada pieza de la entrada")
mt = np.where(ok, mAt, np.nan); mtB = np.where(ok, mBt, np.nan); m1 = np.where(ok, mA, np.nan)
r = mt.reshape(12, len(NIVELES), len(VEN), len(CONFS), len(PROF), 3, 3, 2, M)
rB = mtB.reshape(r.shape); r1 = m1.reshape(r.shape)
for nombre, ax, vals in (("nivel", 1, NIVELES), ("ventana", 2, VEN), ("confirmación", 3, CONFS), ("mecha", 4, PROF), ("lado", 5, LADOS), ("tendencia", 6, TEND)):
    print(f"   {nombre}:")
    for i, v in enumerate(vals):
        print(f"     {v:18s} 2016–21 Ø {np.nanmean(np.take(r1, i, ax)):+.3f} | CAJA Ø A {np.nanmean(np.take(r, i, ax)):+.3f} / B {np.nanmean(np.take(rB, i, ax)):+.3f}")
ks = np.unravel_index(np.arange(M), FORMA)[0]
print("   stop:")
for i, s in enumerate(STOPS):
    print(f"     {s:18s} CAJA Ø A {np.nanmean(r[..., ks == i]):+.3f} / B {np.nanmean(rB[..., ks == i]):+.3f}")

print("\n4) Las MEJORES ENTRADAS (promedio de los 12 mercados y de todo el manejo) elegidas con 2016–21:")
e1 = np.nanmean(r1.reshape(12, len(DEF), 3, 3, 2, M), axis=(0, 4, 5)); et = np.nanmean(r.reshape(12, len(DEF), 3, 3, 2, M), axis=(0, 4, 5))
etB = np.nanmean(rB.reshape(12, len(DEF), 3, 3, 2, M), axis=(0, 4, 5))
orden = np.argsort(np.nan_to_num(e1, nan=-9).ravel())[::-1][:15]
for f in orden:
    k, li, ti = np.unravel_index(f, e1.shape)
    print(f"   {entrada(k, li, ti)} | 2016–21 Ø {e1[k, li, ti]:+.3f} | CAJA Ø A {et[k, li, ti]:+.3f} / B {etB[k, li, ti]:+.3f}")
print(f"   entradas con Ø positivo en la caja (A y B): {int(np.sum((et > 0) & (etB > 0)))} de {int(np.sum(~np.isnan(et)))}")

print("\n5) Las 30 mejores estrategias por t de 2016–21 (≥120 trades, ganan con A y B), una por mercado-entrada — SIN mirar la caja:")
sel = ambas & (ntr >= 120)
tt = np.where(sel, tA, -np.inf).ravel(); top = np.argpartition(tt, -5000)[-5000:]; top = top[np.argsort(tt[top])[::-1]]
vistos = set(); filas = []
for f in top:
    ix = np.unravel_index(f, tA.shape)                       # mk, def, lado, tend, ex, m
    if (ix[0], ix[1], ix[2]) in vistos: continue
    vistos.add((ix[0], ix[1], ix[2])); filas.append([int(x) for x in ix])
    print(f"   {syms[ix[0]][:8]:8s} {entrada(ix[1], ix[2], ix[3])} · {manejo(ix[5])} · {'4h' if ix[4] == 0 else 'día'}\n"
          f"      2016–21 n={ntr[ix[:4]][0,0]:.0f} acierto {100*wA[ix]:.0f}% Ø A {mA[ix]:+.3f} B {mB[ix]:+.3f} t={tA[ix]:.1f}"
          f" | CAJA n={nte[ix[:4]][0,0]:.0f} acierto {100*wAt[ix]:.0f}% Ø A {mAt[ix]:+.3f} B {mBt[ix]:+.3f} t={tAt[ix]:+.1f}")
    if len(filas) == 30: break
json.dump(filas, open(os.path.join(carp, "liq_top.json"), "w"))
cA = [mAt[tuple(i)] for i in filas]; cB = [mBt[tuple(i)] for i in filas]
print(f"   las 30 juntas en la CAJA: Ø A {np.mean(cA):+.3f} / B {np.mean(cB):+.3f} · positivas {sum((a > 0 and b > 0) for a, b in zip(cA, cB))}/30")

print("\n6) Robustez estilo StrategyQuant: misma regla con t ≥ 2 en 2016–21 en ≥ 4 mercados:")
base = ambas & (tA >= 2)
cnt = base.sum(0); idx = np.argwhere(cnt >= 4)
print(f"   {len(idx):,} reglas pasan")
res = []
for k, li, ti, ex, m in idx:
    mk = np.nonzero(base[:, k, li, ti, ex, m])[0]
    n2 = nte[mk, k, li, ti, 0, 0]; n1 = ntr[mk, k, li, ti, 0, 0]
    res.append((float((mA[mk, k, li, ti, ex, m] * n1).sum() / n1.sum()), float((mAt[mk, k, li, ti, ex, m] * n2).sum() / n2.sum()),
                float((mBt[mk, k, li, ti, ex, m] * n2).sum() / n2.sum()), k, li, ti, ex, m, mk, float(n2.sum())))
if res:
    print(f"   TODAS en la CAJA: Ø A {np.mean([x[1] for x in res]):+.3f} / B {np.mean([x[2] for x in res]):+.3f} · positivas {100*np.mean([(x[1] > 0 and x[2] > 0) for x in res]):.0f}%")
    res.sort(key=lambda x: -x[0]); vist = set(); c = 0
    for a1, a, b, k, li, ti, ex, m, mk, n2 in res:
        if (k, li, ti) in vist: continue
        vist.add((k, li, ti)); c += 1
        print(f"   {entrada(k, li, ti)} · {manejo(m)} · {'4h' if ex == 0 else 'día'} en {','.join(syms[i][:6] for i in mk)} | 2016–21 Ø {a1:+.3f} | CAJA Ø A {a:+.3f} B {b:+.3f} (n {n2:.0f})")
        if c == 20: break
