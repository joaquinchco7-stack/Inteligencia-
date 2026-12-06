"""Diagnóstico descriptivo de la calibración 2024 (no registrado; no toca 2018–22 ni hipótesis):
diferencia CON SIGNO FN close − Duka BID close y FN close − Duka MID close, 07:30–16:00 NY, con el desfase del supuesto."""
import sys, os, csv, datetime as dt, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[3]); import cobertura_detallada as cd
DC, FN = sys.argv[1], sys.argv[2]
df = pd.read_csv(FN, sep="\t"); df.columns = [c.strip("<>").lower() for c in df.columns]
ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
k = (ts >= "2023-12-31") & (ts < "2025-01-01"); df = df[k]; ts = ts[k]
FNd = {int(t.timestamp()): c for t, c in zip(ts, df["close"].to_numpy(float))}
print("fecha       sesgo_bid  sesgo_mid  |res-sesgo|<=0.15  precio")
for x in sorted(os.listdir(DC)):
    if not (x.startswith("BID_2024") and x.endswith(".bi5")): continue
    d = dt.date(int(x[4:8]), int(x[8:10]), int(x[10:12]))
    B = cd.leer_min(DC, "BID", d); A = cd.leer_min(DC, "ASK", d)
    ny = int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=cd.NY).utcoffset().total_seconds() // 3600)
    off = (6 if d < dt.date(2024, 7, 7) else 7) + ny
    W = cd.rango(d, (7, 30), (16, 0))
    m = [w for w in W if w in B and w in A and not B[w][5] and w + off * 3600 in FNd]
    db = np.array([FNd[w + off * 3600] - B[w][3] for w in m]); dm = np.array([FNd[w + off * 3600] - (A[w][3] + B[w][3]) / 2 for w in m])
    print(f"{d}  {np.median(db):+.3f}    {np.median(dm):+.3f}    {100*np.mean(abs(db-np.median(db))<=0.15):5.1f} %   {B[m[0]][3]:.0f}")
