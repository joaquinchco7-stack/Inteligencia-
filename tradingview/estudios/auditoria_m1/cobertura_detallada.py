"""D6 / JARVIS ronda 5, puntos 3 y 4 — COBERTURA DETALLADA de Dukascopy M1 y CALIBRACIÓN contra FundedNext 2024.
NO evalúa hipótesis: no calcula sorpresas, entradas, stops ni resultados de operaciones. No interpola ni rellena con HistData.
Complementa a auditar_m1.py v2 (registrado); no lo reemplaza. Criterios fijados ANTES de correr (hash en REGISTRO_PREREGISTROS.txt).

DEFINICIONES
· Minuto AUSENTE: no hay registro en el archivo. Minuto RELLENO: registro con volumen 0 y OHLC plano (Dukascopy repite el último
  precio cuando no hubo operaciones). Ambos cuentan como FALTANTE; se informan por separado. BID y ASK por separado.
· Ventanas por hipótesis (hora NY; el minuto final no se incluye):
    H1/H2  ventana 08:29–10:30 · núcleo 08:29–08:36 (minuto previo, señal 08:30–08:34, entrada 08:35)
    H4     ventana 07:30–10:30 · núcleo 07:30–08:36 (rango previo + señal + primera hora de cruce posible desde 08:30)
    H3     ventana 13:59–15:55 · núcleo 13:59–14:31 (minuto previo, señal 14:00–14:29, entrada 14:30)
· Estado por evento e hipótesis (BID y ASK juntos):
    COMPLETO     0 minutos faltantes en toda la ventana
    INCOMPLETO   0 faltantes en el núcleo y ≤ 5 en el resto de la ventana
    DESCARTADO   falta un archivo, o ≥ 1 faltante en el núcleo, o > 5 en el resto, o ask < bid en algún minuto del núcleo
· Ticks (aparte de M1): minutos del núcleo con ≥ 1 tick / minutos del núcleo. Archivo horario ausente = sin ticks.
· H1/H2/H4 usan solo eventos VERIFICADOS (aclaración 2); se informa también la cobertura de los 120.

CALIBRACIÓN FUNDEDNEXT 2024 (por día de la lista de calibración; 2025+ no se lee):
· desfase de reloj: el que maximiza la coincidencia de cierres (±0,15 USD) entre FundedNext y Dukascopy BID; se compara con el supuesto
  del cargador (servidor = NY+6 antes del 2024-07-07, NY+7 después).
· precios: diferencia de cierre con el desfase hallado (mediana, p95, p99), en todo el día y en 08:25–10:30 / 13:55–15:55.
· spreads: FundedNext (columna spread × tamaño de tick) vs Dukascopy (ask − bid de cierre), mediana del día y máximo en 08:30–08:35 / 14:00–14:05.
· cobertura: minutos con datos 07:30–16:00 NY en cada fuente, y minutos que tiene una y no la otra.
· eventos: rango (máx − mín) del minuto del dato en cada fuente y razón FN/Duka; ¿coincide el minuto de mayor rango?;
  correlación de variaciones de 1 min 08:30–10:30 (o 14:00–15:55); coincidencia del SIGNO del movimiento 08:30→08:34 (14:00→14:29) entre fuentes.
  Esto compara FUENTES en 2024 (verificación secundaria, ya contaminada); no usa sorpresas ni resultados.
Uso: python3 -I cobertura_detallada.py DUKA_MIN DUKA_TICKS EVENTOS_CSV FOMC_CSV EVIDENCIA_CSV FUNDEDNEXT_ZIP DUKA_CAL CARPETA_SALIDA"""
import sys, os, csv, lzma, struct, datetime as dt
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
import numpy as np

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
VENT = {"H1H2": ((8, 29), (10, 30), (8, 29), (8, 36)), "H4": ((7, 30), (10, 30), (7, 30), (8, 36)), "H3": ((13, 59), (15, 55), (13, 59), (14, 31))}

def ep(d, h, m, tz=NY): return int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp())
def rango(d, a, b): return list(range(ep(d, *a), ep(d, *b), 60))

def leer_min(carpeta, lado, d):
    """→ (None si no hay archivo) o dict epoch → (o,h,l,c,v, relleno:bool)"""
    f = os.path.join(carpeta, f"{lado}_{d:%Y%m%d}.bi5")
    if not os.path.exists(f): return None
    raw = open(f, "rb").read()
    if not raw: return {}
    x = lzma.decompress(raw); base = ep(d, 0, 0, UTC); out = {}
    for i in range(len(x) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", x[i * 24:(i + 1) * 24])
        out[base + t] = (o / 1000, h / 1000, l / 1000, c / 1000, v, v == 0 and o == c == l == h)
    return out

def leer_ticks_min(carpeta, d_ny, a, b):
    """minutos (epoch) con ≥1 tick entre a y b (hora NY); None si falta algún archivo horario."""
    t0 = dt.datetime.fromtimestamp(ep(d_ny, *a), UTC); t1 = dt.datetime.fromtimestamp(ep(d_ny, *b) - 1, UTC)
    horas = sorted({(t0 + dt.timedelta(hours=k)).replace(minute=0, second=0) for k in range(int((t1 - t0).total_seconds() // 3600) + 2)
                    if (t0 + dt.timedelta(hours=k)).replace(minute=0, second=0) <= t1})
    mins = set()
    for H in horas:
        f = os.path.join(carpeta, f"T_{H:%Y%m%d}_{H.hour:02d}.bi5")
        if not os.path.exists(f): return None
        raw = open(f, "rb").read()
        if not raw: continue
        arr = np.frombuffer(lzma.decompress(raw), dtype=">i4,>i4,>i4,>f4,>f4")
        mins |= set(((int(H.timestamp()) * 1000 + arr["f0"].astype(np.int64)) // 60000 * 60).tolist())
    return mins

def falt(M, D):
    aus = [m for m in M if m not in D]; rel = [m for m in M if m in D and D[m][5]]
    return aus, rel

def hhmm(e): return dt.datetime.fromtimestamp(e, NY).strftime("%H:%M")

if __name__ == "__main__":
    DK, DT, EV, FO, EVI, FN, DC, OUT = sys.argv[1:9]; os.makedirs(OUT, exist_ok=True)
    clase = {}
    for r in csv.DictReader(open(EVI)):
        clase[(r["serie"], r["fecha"])] = "FALTANTE" if r["nivel_evidencia"] != "A" else ("VERIFICADO" if r["forecast_igual"] == "sí" else "DISCREPANCIA")
    eventos = [(r["serie"], dt.date.fromisoformat(r["fecha"])) for r in csv.DictReader(open(EV))]
    eventos += [("FOMC", dt.date.fromisoformat(r["fecha"])) for r in csv.DictReader(open(FO)) if r["tipo"] == "programada"]
    eventos.sort(key=lambda x: (x[1], x[0]))

    filas = []; por_min = defaultdict(lambda: Counter()); hueco_0829 = []
    for serie, d in eventos:
        B = leer_min(DK, "BID", d); A = leer_min(DK, "ASK", d)
        hips = ("H3",) if serie == "FOMC" else ("H1H2", "H4")
        for hp in hips:
            ini, fin, ci, cf = VENT[hp]; M = rango(d, ini, fin); C = set(rango(d, ci, cf))
            r = dict(serie=serie, fecha=str(d), anio=d.year, hipotesis={"H1H2": "H1" if serie == "CPI" else "H2"}.get(hp, hp),
                     consenso=clase.get((serie, str(d)), "no aplica"), archivo_bid=B is not None, archivo_ask=A is not None,
                     min_ventana=len(M), min_nucleo=len(C))
            if B is None or A is None:
                r.update(estado="DESCARTADO", motivo="falta archivo " + ("BID" if B is None else "") + (" ASK" if A is None else ""))
                filas.append(r); continue
            ab, rb = falt(M, B); aa, ra = falt(M, A)
            fb = set(ab) | set(rb); fa = set(aa) | set(ra); f_all = fb | fa
            fn = sorted(m for m in f_all if m in C)
            neg = [m for m in C if m in B and m in A and A[m][3] < B[m][3]]
            resto = len([m for m in f_all if m not in C])
            if fn: est, mot = "DESCARTADO", f"{len(fn)} faltantes en el núcleo: " + " ".join(hhmm(m) for m in fn[:8])
            elif resto > 5: est, mot = "DESCARTADO", f"{resto} faltantes fuera del núcleo"
            elif neg: est, mot = "DESCARTADO", f"ask < bid en {len(neg)} minutos del núcleo"
            elif resto: est, mot = "INCOMPLETO", f"{resto} faltantes fuera del núcleo: " + " ".join(hhmm(m) for m in sorted(f_all)[:8])
            else: est, mot = "COMPLETO", ""
            tk = leer_ticks_min(DT, d, ci, cf)
            r.update(ausentes_bid=len(ab), rellenos_bid=len(rb), ausentes_ask=len(aa), rellenos_ask=len(ra),
                     faltantes_nucleo=len(fn), faltantes_resto=resto, ask_menor_bid_nucleo=len(neg),
                     ticks_archivos="sí" if tk is not None else "no",
                     ticks_min_nucleo=len([m for m in C if tk is not None and m in tk]), estado=est, motivo=mot)
            filas.append(r)
            if hp in ("H1H2", "H3"):
                hito = ep(d, 8, 30) if hp == "H1H2" else ep(d, 14, 0)
                for m in M:
                    k = (serie if serie == "FOMC" else "CPI/NFP", (m - hito) // 60)
                    por_min[k]["n"] += 1; por_min[k]["bid"] += m in B and not B[m][5]; por_min[k]["ask"] += m in A and not A[m][5]
                    por_min[k]["ticks"] += tk is not None and m in tk
                if hp == "H1H2":
                    g = [hhmm(m) + ("B" if m in fb else "") + ("A" if m in fa else "") for m in rango(d, (8, 29), (8, 36)) if m in f_all]
                    if g: hueco_0829.append((serie, str(d), clase.get((serie, str(d))), g))

    cols = list(dict.fromkeys(k for f in filas for k in f))
    with open(os.path.join(OUT, "cobertura_por_evento.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(filas)
    with open(os.path.join(OUT, "cobertura_por_minuto.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["grupo", "minuto_rel_dato", "eventos", "con_bid", "con_ask", "con_ticks"])
        for (g, k), c in sorted(por_min.items()): w.writerow([g, k, c["n"], c["bid"], c["ask"], c["ticks"]])

    print(f"COBERTURA DETALLADA DUKASCOPY · generado {dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC · {len(eventos)} eventos\n")
    print("1) ARCHIVOS M1 POR AÑO (eventos con BID / con ASK / total)")
    ev_unicos = {(s, d) for s, d in eventos}
    for y in range(2018, 2023):
        e = [(s, d) for s, d in ev_unicos if d.year == y]
        print(f"   {y}: BID {sum(os.path.exists(os.path.join(DK, f'BID_{d:%Y%m%d}.bi5')) for _, d in e)} · "
              f"ASK {sum(os.path.exists(os.path.join(DK, f'ASK_{d:%Y%m%d}.bi5')) for _, d in e)} · total {len(e)}")
    print("\n2) ESTADO POR HIPÓTESIS Y AÑO (COMPLETO / INCOMPLETO / DESCARTADO)")
    for hp, filtro in (("H1", lambda f: True), ("H2", lambda f: True), ("H4", lambda f: True), ("H3", lambda f: True)):
        for sub, cond in (("todos", lambda f: True), ("VERIFICADOS", lambda f: f["consenso"] == "VERIFICADO")):
            if hp == "H3" and sub == "VERIFICADOS": continue
            F = [f for f in filas if f["hipotesis"] == hp and cond(f)]
            if not F: continue
            t = Counter(f["estado"] for f in F)
            pa = " · ".join(f"{y}: {sum(1 for f in F if f['anio']==y and f['estado']!='DESCARTADO')}/{sum(1 for f in F if f['anio']==y)}" for y in range(2018, 2023))
            print(f"   {hp} {sub:11s} COMPLETO {t['COMPLETO']:3d} · INCOMPLETO {t['INCOMPLETO']:3d} · DESCARTADO {t['DESCARTADO']:3d} de {len(F):3d} | usables por año {pa}")
    print("\n3) FALTANTES ENTRE 08:29 Y 08:35 ET (CPI/NFP; B = falta BID, A = falta ASK)")
    if not hueco_0829: print("   ninguno")
    for s, d, c, g in hueco_0829: print(f"   {s} {d} ({c}): {' '.join(g)}")
    print("\n4) EVENTOS DESCARTADOS O INCOMPLETOS (motivo)")
    for f in filas:
        if f["estado"] != "COMPLETO": print(f"   {f['hipotesis']:3s} {f['serie']:4s} {f['fecha']} [{f['consenso']}] → {f['estado']}: {f['motivo']}")
    print("\n5) FALTANTES BID vs ASK (suma sobre ventanas; ausente = sin registro, relleno = volumen 0 y precio plano)")
    for hp in ("H1", "H2", "H4", "H3"):
        F = [f for f in filas if f["hipotesis"] == hp and "ausentes_bid" in f]
        print(f"   {hp}: BID ausentes {sum(f['ausentes_bid'] for f in F)} · rellenos {sum(f['rellenos_bid'] for f in F)} | "
              f"ASK ausentes {sum(f['ausentes_ask'] for f in F)} · rellenos {sum(f['rellenos_ask'] for f in F)}")
    print("\n6) COBERTURA POR MINUTO (eventos con dato real / eventos), minutos clave")
    for (g, k), c in sorted(por_min.items()):
        if (g == "CPI/NFP" and -1 <= k <= 6) or (g == "FOMC" and (-1 <= k <= 1 or 29 <= k <= 30)) or c["bid"] < c["n"] or c["ask"] < c["n"]:
            print(f"   {g:7s} {k:+4d} min: BID {c['bid']}/{c['n']} · ASK {c['ask']}/{c['n']} · ticks {c['ticks']}/{c['n']}")
    print("\n7) TICKS (aparte de M1): núcleo con todos sus minutos con ticks / con archivos de ticks / eventos")
    for hp in ("H1", "H2", "H4", "H3"):
        F = [f for f in filas if f["hipotesis"] == hp and "ticks_archivos" in f]
        print(f"   {hp}: completo {sum(1 for f in F if f['ticks_min_nucleo'] == f['min_nucleo'])} · con archivos {sum(1 for f in F if f['ticks_archivos']=='sí')} · eventos {len(F)}")

    # ------------------------------------------------------------- calibración FundedNext 2024
    print("\n8) CALIBRACIÓN DUKASCOPY vs FUNDEDNEXT 2024 (sin fusionar)")
    import pandas as pd
    df = pd.read_csv(FN, sep="\t"); df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    keep = (ts >= "2023-12-31") & (ts < "2025-01-01"); df = df[keep]; ts = ts[keep]          # solo 2024 (2025+ no se lee)
    pt = 10.0 ** -max(len(x.split(".")[1]) if "." in x else 0 for x in df["open"].astype(str).head(2000))
    FNd = {int(t.timestamp()): (o, h, l, c, s * pt) for t, o, h, l, c, s in
           zip(ts, df["open"].to_numpy(float), df["high"].to_numpy(float), df["low"].to_numpy(float), df["close"].to_numpy(float), df["spread"].to_numpy(float))}
    cal = sorted({dt.date.fromisoformat(os.path.basename(x)[4:8] + "-" + os.path.basename(x)[8:10] + "-" + os.path.basename(x)[10:12])
                  for x in os.listdir(DC) if x.startswith("BID_2024") and x.endswith(".bi5")})
    ev24 = {}
    for x in "2024-01-05 2024-02-02 2024-03-08 2024-04-05 2024-05-03 2024-06-07 2024-07-05 2024-08-02 2024-09-06 2024-10-04 2024-11-01 2024-12-06".split(): ev24[x] = "NFP"
    for x in "2024-01-11 2024-02-13 2024-03-12 2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10 2024-11-13 2024-12-11".split(): ev24[x] = "CPI" if x != "2024-06-12" else "CPI+FOMC"
    for x in "2024-01-31 2024-03-20 2024-05-01 2024-07-31 2024-09-18 2024-11-07 2024-12-18".split(): ev24[x] = "FOMC"
    filc = []
    for d in cal:
        B = leer_min(DC, "BID", d); A = leer_min(DC, "ASK", d)
        if not B or not A: filc.append(dict(fecha=str(d), estado="falta archivo Dukascopy")); continue
        mejor = None
        for off in range(0, 10):
            dd = [abs(FNd[e + off * 3600][3] - v[3]) for e, v in B.items() if not v[5] and e + off * 3600 in FNd]
            if len(dd) > 100:
                sc = float(np.mean(np.array(dd) <= 0.15))
                if mejor is None or sc > mejor[1]: mejor = (off, sc)
        if mejor is None: filc.append(dict(fecha=str(d), estado="sin datos FundedNext")); continue
        off = mejor[0]; ny = int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=NY).utcoffset().total_seconds() // 3600)
        supuesto = 6 if d < dt.date(2024, 7, 7) else 7
        W = rango(d, (7, 30), (16, 0))
        dB = [m for m in W if m in B and not B[m][5]]; dF = [m for m in W if m + off * 3600 in FNd]
        dif = np.array([abs(FNd[m + off * 3600][3] - B[m][3]) for m in W if m in B and not B[m][5] and m + off * 3600 in FNd])
        spD = np.array([A[m][3] - B[m][3] for m in W if m in A and m in B and not B[m][5]])
        spF = np.array([FNd[m + off * 3600][4] for m in W if m + off * 3600 in FNd])
        r = dict(fecha=str(d), evento=ev24.get(str(d), "control"), desfase_servidor_utc=off, desfase_servidor_ny=off - ny, supuesto_cargador_ny=supuesto,
                 coincide_supuesto="sí" if off - ny == supuesto else "NO", coincidencia_cierres_pct=round(100 * mejor[1], 1),
                 min_duka=len(dB), min_fn=len(dF), solo_duka=len(set(dB) - set(dF)), solo_fn=len(set(dF) - set(dB)),
                 dif_cierre_mediana=round(float(np.median(dif)), 3), dif_cierre_p95=round(float(np.percentile(dif, 95)), 3),
                 dif_cierre_p99=round(float(np.percentile(dif, 99)), 3),
                 spread_duka_mediana=round(float(np.median(spD)), 3), spread_fn_mediana=round(float(np.median(spF)), 3))
        ev = ev24.get(str(d))
        for nom, hh, fin, s0, s1 in ((("cpinfp", (8, 30), (10, 30), (8, 30), (8, 34)),) if ev and ev != "FOMC" else ()) + \
                                     ((("fomc", (14, 0), (15, 55), (14, 0), (14, 29)),) if ev and "FOMC" in ev else ()):
            h0 = ep(d, *hh); m0 = h0 + off * 3600
            if h0 in B and m0 in FNd:
                rD = B[h0][1] - B[h0][2]; rF = FNd[m0][1] - FNd[m0][2]
                r[f"{nom}_rango_min_dato_duka"] = round(rD, 2); r[f"{nom}_rango_min_dato_fn"] = round(rF, 2)
                r[f"{nom}_razon_rango_fn_duka"] = round(rF / rD, 3) if rD else ""
            zD = {m: B[m][1] - B[m][2] for m in range(h0 - 600, h0 + 900, 60) if m in B}
            zF = {m: FNd[m + off * 3600][1] - FNd[m + off * 3600][2] for m in range(h0 - 600, h0 + 900, 60) if m + off * 3600 in FNd}
            if zD and zF: r[f"{nom}_min_mayor_rango_igual"] = "sí" if max(zD, key=zD.get) == max(zF, key=zF.get) else "NO"
            Mx = [m for m in rango(d, hh, fin) if m in B and m - 60 in B and m + off * 3600 in FNd and m - 60 + off * 3600 in FNd]
            if len(Mx) > 10:
                a1 = np.array([B[m][3] - B[m - 60][3] for m in Mx]); a2 = np.array([FNd[m + off * 3600][3] - FNd[m - 60 + off * 3600][3] for m in Mx])
                r[f"{nom}_corr_ret_1m"] = round(float(np.corrcoef(a1, a2)[0, 1]), 4)
            p0, p1 = ep(d, *s0), ep(d, *s1)
            if all(x in B for x in (p0, p1)) and all(x + off * 3600 in FNd for x in (p0, p1)):
                sD = np.sign(B[p1][3] - B[p0][0]); sF = np.sign(FNd[p1 + off * 3600][3] - FNd[p0 + off * 3600][0])
                r[f"{nom}_signo_impulso_igual"] = "sí" if sD == sF else "NO"
            sp_ev_D = [A[m][3] - B[m][3] for m in range(h0, h0 + 300, 60) if m in A and m in B]
            sp_ev_F = [FNd[m + off * 3600][4] for m in range(h0, h0 + 300, 60) if m + off * 3600 in FNd]
            if sp_ev_D and sp_ev_F: r[f"{nom}_spread_max_5min_duka"] = round(max(sp_ev_D), 3); r[f"{nom}_spread_max_5min_fn"] = round(max(sp_ev_F), 3)
        filc.append(r)
    colc = list(dict.fromkeys(k for f in filc for k in f))
    with open(os.path.join(OUT, "calibracion_fundednext_2024.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colc); w.writeheader(); w.writerows(filc)
    ok = [f for f in filc if "desfase_servidor_utc" in f]
    print(f"   días de calibración con ambas fuentes: {len(ok)} de {len(filc)} · sin datos: {[f['fecha'] for f in filc if f not in ok]}")
    if ok:
        print(f"   reloj: desfase hallado = supuesto del cargador en {sum(f['coincide_supuesto']=='sí' for f in ok)} de {len(ok)} días; distintos: "
              f"{[(f['fecha'], 'NY+' + str(f['desfase_servidor_ny']), 'supuesto NY+' + str(f['supuesto_cargador_ny'])) for f in ok if f['coincide_supuesto'] != 'sí']}")
        print(f"   coincidencia de cierres (±0,15): mediana {np.median([f['coincidencia_cierres_pct'] for f in ok]):.1f} % · peor {min(f['coincidencia_cierres_pct'] for f in ok):.1f} %")
        print(f"   diferencia de cierre: mediana de medianas {np.median([f['dif_cierre_mediana'] for f in ok]):.3f} USD · p99 típico {np.median([f['dif_cierre_p99'] for f in ok]):.3f} · peor p99 {max(f['dif_cierre_p99'] for f in ok):.3f}")
        print(f"   spread mediano: Dukascopy {np.median([f['spread_duka_mediana'] for f in ok]):.3f} USD vs FundedNext {np.median([f['spread_fn_mediana'] for f in ok]):.3f} USD")
        print(f"   cobertura 07:30–16:00 NY: minutos solo en Dukascopy (suma) {sum(f['solo_duka'] for f in ok)} · solo en FundedNext {sum(f['solo_fn'] for f in ok)}")
        for nom in ("cpinfp", "fomc"):
            E = [f for f in ok if f"{nom}_rango_min_dato_duka" in f]
            if not E: continue
            rz = [f[f"{nom}_razon_rango_fn_duka"] for f in E if f[f"{nom}_razon_rango_fn_duka"] != ""]
            print(f"   {nom.upper()} ({len(E)} días): rango del minuto del dato FN/Duka mediana {np.median(rz):.3f} (mín {min(rz):.3f}, máx {max(rz):.3f}) · "
                  f"minuto de mayor rango igual {sum(f.get(nom+'_min_mayor_rango_igual')=='sí' for f in E)}/{len(E)} · "
                  f"signo del impulso igual {sum(f.get(nom+'_signo_impulso_igual')=='sí' for f in E)}/{len(E)} · "
                  f"corr. 1 min mediana {np.median([f[nom+'_corr_ret_1m'] for f in E if nom+'_corr_ret_1m' in f]):.4f}")
            print(f"        spread máx. en los 5 min del dato: Dukascopy mediana {np.median([f[nom+'_spread_max_5min_duka'] for f in E if nom+'_spread_max_5min_duka' in f]):.3f} · "
                  f"FundedNext mediana {np.median([f[nom+'_spread_max_5min_fn'] for f in E if nom+'_spread_max_5min_fn' in f]):.3f}")
    print("\nFIN")
