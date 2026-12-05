"""Robustez entre activos (estilo StrategyQuant) de la FÁBRICA 4: la MISMA regla (entrada + manejo, en puntos escalados)
tiene que ganar en 2024–25 en varios activos a la vez. Recién después se mira la CAJA 2026.
Uso: python3 fabrica4_robustez.py <carpeta_con_resumen_*.npz> [...]"""
import sys, glob, os
import numpy as np
import fabrica4_m1 as F
from fabrica4_analisis import desc

archs = sorted(sum((glob.glob(os.path.join(c, "resumen_*.npz")) for c in sys.argv[1:]), []))
Z = [np.load(a) for a in archs]; syms = [os.path.basename(a)[8:-4] for a in archs]
noms = sorted(set.intersection(*(set(z["noms"].tolist()) for z in Z)))          # entradas que existen en todos los activos
pos = [[list(z["noms"]).index(n) for n in noms] for z in Z]
mS = np.stack([z["mS"][p] for z, p in zip(Z, pos)]); tS = np.stack([z["tS"][p] for z, p in zip(Z, pos)]); mC = np.stack([z["mC"][p] for z, p in zip(Z, pos)])
nS = np.stack([z["nS"][p] for z, p in zip(Z, pos)]); nC = np.stack([z["nC"][p] for z, p in zip(Z, pos)])
ok = np.isfinite(mS) & np.isfinite(mC) & (nS[:, :, None] >= 80) & (nC[:, :, None] >= 30)
print(f"Activos: {', '.join(syms)} · reglas: {mS.shape[1]*mS.shape[2]:,} · total estrategias (regla × activo): {int(ok.sum()):,}")
for t0 in (1.5, 2.0, 2.5):
    gana = ok & (tS >= t0)
    cnt = gana.sum(0)
    for k in range(2, len(syms) + 1):
        sel = cnt >= k
        if not sel.any(): continue
        # resultado en la CAJA, promediando SOLO los activos donde la regla ganó en 2024–25 (cartera elegida sin mirar la caja)
        caja = np.where(gana, mC * nC[:, :, None], 0).sum(0) / np.maximum(np.where(gana, nC[:, :, None], 0).sum(0), 1)
        c = caja[sel]
        print(f"  t ≥ {t0} en ≥ {k} activos: {int(sel.sum()):>7,} reglas → CAJA 2026 Ø {c.mean():+.3f}R · positivas {100*np.mean(c > 0):.0f}%")
gana = ok & (tS >= 2.0); cnt = gana.sum(0)
caja = np.where(gana, mC * nC[:, :, None], 0).sum(0) / np.maximum(np.where(gana, nC[:, :, None], 0).sum(0), 1)
sel24 = np.where(gana, mS * nS[:, :, None], 0).sum(0) / np.maximum(np.where(gana, nS[:, :, None], 0).sum(0), 1)
idx = np.argwhere(cnt >= 3)
orden = sorted(idx.tolist(), key=lambda x: (-cnt[x[0], x[1]], -sel24[x[0], x[1]]))
print("\nReglas que ganan (t ≥ 2) en 3 o más activos en 2024–25, y su CAJA 2026 (activo por activo):")
for i, m in orden[:25]:
    act = [syms[a] for a in range(len(syms)) if gana[a, i, m]]
    det = " · ".join(f"{syms[a][:6]} {mC[a, i, m]:+.3f}" for a in range(len(syms)) if gana[a, i, m])
    print(f"  {noms[i]} · {desc(m, 1.0)}  [unidades base; cada activo las escala por su rango diario]\n"
          f"     gana en {len(act)}: 2024–25 Ø {sel24[i, m]:+.3f} | CAJA Ø {caja[i, m]:+.3f} ({det})")
