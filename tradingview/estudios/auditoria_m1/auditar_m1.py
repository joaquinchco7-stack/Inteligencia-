"""D6 — AUDITORÍA DE APTITUD DE DATOS M1 XAUUSD 2018–2022 (+ calibración 2024). NO evalúa ninguna regla de H1–H4.
Solo mide calidad: cobertura, duplicados, orden, zona horaria, spreads, saltos y ticks. No calcula direcciones,
señales ni resultados de operaciones. Las fuentes se auditan por separado y nunca se fusionan.

Criterios de aptitud de una ventana (fijados ANTES de correr este script, sin mirar resultados de hipótesis):
  · ventana CPI/NFP 07:30–10:30 NY; FOMC 14:00–15:55 NY
  · tramo crítico CPI/NFP 07:30–08:40 (rango previo de H4, señal y entrada de H1/H2); FOMC 14:00–14:35 (señal y entrada de H3)
  · APTA si: archivo BID y ASK presentes, 0 minutos faltantes en el tramo crítico, ≤ 5 faltantes en el resto,
    ask ≥ bid en todos los minutos, y ticks presentes en el tramo crítico (para resolver el orden stop/objetivo dentro del minuto).
  · APTA CON MARCA: igual pero sin ticks (se aplicará la regla conservadora: si stop y objetivo caen en el mismo minuto, cuenta el stop).
  · NO APTA: falta archivo, falta algún minuto del tramo crítico, o > 5 faltantes en el resto.
  "Minuto faltante" = minuto sin ninguna operación (Dukascopy rellena esos minutos con volumen 0 y precio plano; se tratan como faltantes).

Formatos originales:
  Dukascopy M1 {BID,ASK}_candles_min_1.bi5: LZMA, registros de 24 bytes >5if: seg. desde 00:00 UTC, open, close, low, high (÷1000), volumen
  Dukascopy ticks HHh_ticks.bi5: LZMA, registros de 20 bytes >3i2f: ms desde la hora UTC, ask, bid (÷1000), vol ask, vol bid
  HistData M1 (solo BID): "AAAAMMDD HHMMSS;o;h;l;c;vol" — zona horaria VERIFICADA aquí (la documentación dice EST fija)
  FundedNext MT5 M1 (bid + spread en puntos), hora del servidor — desfase VERIFICADO aquí contra Dukascopy (UTC)
Uso: python3 -I auditar_m1.py DUKA_MIN DUKA_TICKS HISTDATA EVENTOS_CSV FOMC_CSV FUNDEDNEXT_XAU_ZIP DUKA_CAL_2024 SALIDA_CSV"""
import sys, os, io, csv, glob, lzma, struct, zipfile, datetime as dt
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
import numpy as np

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc

def ep(d, h, m, tz=NY): return int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp())

# ----------------------------------------------------------------- lectores
def leer_duka_min(carpeta, lado, fecha):
    f = os.path.join(carpeta, f"{lado}_{fecha:%Y%m%d}.bi5")
    if not os.path.exists(f): return None, {}
    raw = open(f, "rb").read()
    if not raw: return {}, {"vacio": 1}
    d = lzma.decompress(raw); base = ep(fecha, 0, 0, UTC)
    out = {}; info = Counter(); prev = -1
    for i in range(len(d) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", d[i * 24:(i + 1) * 24])
        info["registros"] += 1
        if t <= prev: info["fuera_de_orden_o_dup"] += 1
        prev = t
        if t % 60: info["segundo_no_cero"] += 1
        if v == 0 and o == c == l == h: info["minutos_sin_operaciones"] += 1; continue
        if not (l <= min(o, c) and h >= max(o, c)): info["ohlc_inconsistente"] += 1
        out[base + t] = (o / 1000, h / 1000, l / 1000, c / 1000, v)
    return out, info

def leer_ticks(carpeta, d_utc, hora):
    f = os.path.join(carpeta, f"T_{d_utc:%Y%m%d}_{hora:02d}.bi5")
    if not os.path.exists(f): return None
    raw = open(f, "rb").read()
    if not raw: return np.zeros((0, 3))
    d = lzma.decompress(raw); base = ep(d_utc, hora, 0, UTC) * 1000
    a = np.frombuffer(d, dtype=">i4,>i4,>i4,>f4,>f4")
    return np.column_stack([base + a["f0"].astype(np.int64), a["f1"] / 1000, a["f2"] / 1000])   # ms, ask, bid

def leer_histdata(carpeta):
    T = []; O = []; H = []; L = []; C = []
    for z in sorted(glob.glob(os.path.join(carpeta, "HISTDATA_XAUUSD_M1_*.zip"))):
        with zipfile.ZipFile(z) as Z:
            n = [x for x in Z.namelist() if x.endswith(".csv")][0]
            for ln in io.TextIOWrapper(Z.open(n)):
                p = ln.strip().split(";")
                if len(p) < 5: continue
                T.append(p[0]); O.append(float(p[1])); H.append(float(p[2])); L.append(float(p[3])); C.append(float(p[4]))
    base = [dt.datetime.strptime(t, "%Y%m%d %H%M%S") for t in T]
    return base, np.array(O), np.array(H), np.array(L), np.array(C)

def leer_fundednext(zipf):
    import pandas as pd
    df = pd.read_csv(zipf, sep="\t"); df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    pt = 10.0 ** -max(len(x.split(".")[1]) if "." in x else 0 for x in df["open"].astype(str).head(2000))
    return ts, df["close"].to_numpy(float), df["high"].to_numpy(float), df["low"].to_numpy(float), df["spread"].to_numpy(float) * pt

# ----------------------------------------------------------------- utilidades
def ventanas(evcsv, fomccsv):
    V = []
    for r in csv.DictReader(open(evcsv)):
        V.append(dict(serie=r["serie"], fecha=dt.date.fromisoformat(r["fecha"]), ini=(7, 30), fin=(10, 30), crit=(8, 40), hito=(8, 30)))
    for r in csv.DictReader(open(fomccsv)):
        if r["tipo"] == "programada":
            V.append(dict(serie="FOMC", fecha=dt.date.fromisoformat(r["fecha"]), ini=(14, 0), fin=(15, 55), crit=(14, 35), hito=(14, 0)))
    return sorted(V, key=lambda v: (v["fecha"], v["serie"]))

def minutos(d, a, b): return list(range(ep(d, *a), ep(d, *b), 60))
def pct(x, q): return float(np.percentile(x, q)) if len(x) else float("nan")

# ----------------------------------------------------------------- principal
if __name__ == "__main__":
    DK, DT, HD, EV, FO, FN, DC, SAL = sys.argv[1:9]
    V = ventanas(EV, FO)
    print(f"AUDITORÍA DE DATOS M1 XAUUSD · {len(V)} ventanas de evento (120 CPI/NFP + 39 FOMC) · generado {dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC\n")

    # ---------- Dukascopy M1 por ventana
    BID = {}; ASK = {}; info_tot = Counter(); sin_arch = set()
    for d in sorted({v["fecha"] for v in V}):
        b, ib = leer_duka_min(DK, "BID", d); a, ia = leer_duka_min(DK, "ASK", d)
        if b is None or a is None: sin_arch.add(d); continue
        BID.update(b); ASK.update(a); info_tot.update({"BID_" + k: n for k, n in ib.items()}); info_tot.update({"ASK_" + k: n for k, n in ia.items()})

    # ---------- HistData: zona horaria
    hb, ho, hh, hl, hc = leer_histdata(HD)
    hip = {"EST fija UTC−5 (documentada)": lambda t: int((t + dt.timedelta(hours=5)).replace(tzinfo=UTC).timestamp()),
           "Nueva York con horario de verano": lambda t: int(t.replace(tzinfo=NY).timestamp()),
           "UTC": lambda t: int(t.replace(tzinfo=UTC).timestamp())}
    dias_ev = {v["fecha"] for v in V}
    idx_ev = [i for i, t in enumerate(hb) if (t.date() in dias_ev)]
    print("1) ZONA HORARIA DE HISTDATA — % de minutos de los días de evento cuyo cierre coincide con Dukascopy BID (±0,10 USD):")
    mejor = None
    for nom, f in hip.items():
        res = {}
        for verano in (True, False):
            sel = [(f(hb[i]), hc[i]) for i in idx_ev]
            sel = [(e, c) for e, c in sel if e in BID and (dt.datetime.fromtimestamp(e, NY).dst() != dt.timedelta(0)) == verano]
            dif = np.array([abs(c - BID[e][3]) for e, c in sel])
            res[verano] = (len(dif), 100 * np.mean(dif <= 0.10) if len(dif) else float("nan"), np.median(dif) if len(dif) else float("nan"))
        print(f"   {nom:34s} verano: n={res[True][0]:6d} coincide {res[True][1]:5.1f}% (mediana {res[True][2]:.3f}) · invierno: n={res[False][0]:6d} coincide {res[False][1]:5.1f}% (mediana {res[False][2]:.3f})")
        sc = min(res[True][1], res[False][1])
        if mejor is None or sc > mejor[1]: mejor = (nom, sc)
    print(f"   → zona adoptada para HistData: {mejor[0]}")
    # desfase por día (detecta semanas donde el cambio de horario de EE. UU. y de Europa no coinciden)
    porDia = defaultdict(list)
    for i in idx_ev: porDia[hb[i].date()].append(i)
    raros = []
    for d, ii in sorted(porDia.items()):
        sc = {}
        for k in (-1, 0, 1):
            e = [(int((hb[i] + dt.timedelta(hours=k)).replace(tzinfo=NY).timestamp()), hc[i]) for i in ii]
            dd = [abs(c - BID[x][3]) for x, c in e if x in BID]
            if len(dd) > 100: sc[k] = np.mean(np.array(dd) <= 0.10)
        if sc and max(sc, key=sc.get) != 0: raros.append((str(d), max(sc, key=sc.get), round(100 * max(sc.values()), 1)))
    print(f"   días de evento donde HistData calza mejor con otro desfase que NY: {raros if raros else 'ninguno'}\n")
    HD_DIAS_RAROS = {x[0] for x in raros}
    fz = hip[mejor[0]]
    HDm = {}; hd_dup = 0; hd_ord = 0; prev = None; fuera = []
    for i, t in enumerate(hb):
        e = fz(t)
        if e in HDm: hd_dup += 1
        if prev is not None and e <= prev: hd_ord += 1; fuera.append(hb[i - 1].strftime("%Y-%m-%d %H:%M") + "→" + t.strftime("%H:%M"))
        prev = e; HDm[e] = (ho[i], hh[i], hl[i], hc[i])
    hd_ohlc = int(np.sum(~((hl <= np.minimum(ho, hc)) & (hh >= np.maximum(ho, hc)))))

    # ---------- 2) Integridad
    print("2) INTEGRIDAD DE LOS ARCHIVOS ORIGINALES")
    print(f"   Dukascopy (días de evento): {dict(info_tot)}")
    print(f"   Dukascopy días sin archivo: {len(sin_arch)} {sorted(str(x) for x in sin_arch)[:8]}")
    print(f"   HistData: {len(hb):,} filas · duplicados {hd_dup} · fuera de orden {hd_ord} {fuera[:6]} · OHLC inconsistente {hd_ohlc}\n")

    # ---------- 3) Cobertura, spreads, ticks por ventana
    filas = []
    for v in V:
        d = v["fecha"]; M = minutos(d, v["ini"], v["fin"]); Mc = set(minutos(d, v["ini"], v["crit"]))
        r = dict(serie=v["serie"], fecha=str(d), anio=d.year)
        if d in sin_arch:
            r.update(duka="sin archivo", apto_duka="NO APTA", motivo_duka="falta archivo Dukascopy"); filas.append(r); continue
        falt_b = [m for m in M if m not in BID]; falt_a = [m for m in M if m not in ASK]
        falt = sorted(set(falt_b) | set(falt_a)); fc = [m for m in falt if m in Mc]
        sp = np.array([ASK[m][3] - BID[m][3] for m in M if m in BID and m in ASK])
        neg = int(np.sum(sp < 0))
        hito = ep(d, *v["hito"]); sp_h = [ASK[m][3] - BID[m][3] for m in range(hito, hito + 300, 60) if m in BID and m in ASK]
        # ticks del tramo crítico
        a0 = dt.datetime.fromtimestamp(ep(d, *v["ini"]), UTC); a1 = dt.datetime.fromtimestamp(ep(d, *v["crit"]) - 1, UTC)
        horas = sorted({(x.date(), x.hour) for x in (a0, a1, a0 + (a1 - a0) / 2)})
        tk = [leer_ticks(DT, hd_, hh_) for hd_, hh_ in horas]
        if any(t is None for t in tk): tks = None
        else:
            tks = np.vstack(tk) if tk else np.zeros((0, 3))
            tks = tks[(tks[:, 0] >= ep(d, *v["ini"]) * 1000) & (tks[:, 0] < ep(d, *v["crit"]) * 1000)]
        if tks is not None and len(tks):
            orden_ok = bool(np.all(np.diff(tks[:, 0]) >= 0))
            mins_con_tick = len(set((tks[:, 0] // 60000).astype(int)))
            hit = (tks[:, 0] >= hito * 1000) & (tks[:, 0] < (hito + 60) * 1000)
            th = tks[hit]
            salto = float(np.max(np.abs(np.diff(th[:, 2])))) if len(th) > 1 else float("nan")
            hueco_s = float(np.max(np.diff(tks[:, 0])) / 1000) if len(tks) > 1 else float("nan")
            sp_tick_max = float(np.max(th[:, 1] - th[:, 2])) if len(th) else float("nan")
            # consistencia ticks vs M1 BID (máximo y mínimo del minuto)
            cons = []
            for m in sorted(Mc):
                s = tks[(tks[:, 0] >= m * 1000) & (tks[:, 0] < (m + 60) * 1000), 2]
                if len(s) and m in BID: cons.append(abs(s.max() - BID[m][1]) < 0.011 and abs(s.min() - BID[m][2]) < 0.011)
            cons_pct = 100 * np.mean(cons) if cons else float("nan")
        else:
            orden_ok = None; mins_con_tick = 0; salto = hueco_s = sp_tick_max = cons_pct = float("nan")
        # rango 1 min alrededor del hito: ¿el minuto de mayor rango es el del dato?
        rng = {m: BID[m][1] - BID[m][2] for m in range(hito - 600, hito + 900, 60) if m in BID}
        min_max = (max(rng, key=rng.get) - hito) // 60 if rng else None
        rngh = {m: HDm[m][1] - HDm[m][2] for m in range(hito - 600, hito + 900, 60) if m in HDm}
        min_max_h = (max(rngh, key=rngh.get) - hito) // 60 if rngh else None
        # comparación con HistData (mismo minuto, BID vs BID)
        comunes = [m for m in M if m in BID and m in HDm]
        dif = np.array([abs(BID[m][3] - HDm[m][3]) for m in comunes])
        rb = np.array([BID[m][3] - BID[m - 60][3] for m in comunes if m - 60 in BID and m - 60 in HDm])
        rh = np.array([HDm[m][3] - HDm[m - 60][3] for m in comunes if m - 60 in BID and m - 60 in HDm])
        corr = float(np.corrcoef(rb, rh)[0, 1]) if len(rb) > 10 and rb.std() > 0 and rh.std() > 0 else float("nan")
        falt_h = [m for m in M if m not in HDm]; fch = [m for m in falt_h if m in Mc]
        # aptitud
        if fc: ap, mot = "NO APTA", f"{len(fc)} min faltantes en tramo crítico"
        elif len(falt) > 5: ap, mot = "NO APTA", f"{len(falt)} min faltantes en la ventana"
        elif neg: ap, mot = "NO APTA", f"{neg} minutos con ask < bid"
        elif tks is None or mins_con_tick < len(Mc) - 2: ap, mot = "APTA CON MARCA", "sin ticks completos: regla conservadora stop-primero"
        else: ap, mot = "APTA", ""
        apt_h = "NO APTA" if fch or len(falt_h) > 5 or str(d) in HD_DIAS_RAROS else "APTA (solo BID, sin spread)"
        r.update(duka="ok", min_ventana=len(M), falt_duka=len(falt), falt_critico_duka=len(fc), ask_menor_bid=neg,
                 spread_mediano=round(float(np.median(sp)), 3) if len(sp) else "", spread_p95=round(pct(sp, 95), 3),
                 spread_hito_max_m1=round(max(sp_h), 3) if sp_h else "", ticks_tramo_critico=0 if tks is None else len(tks),
                 min_con_ticks=mins_con_tick, min_tramo_critico=len(Mc), ticks_en_orden=orden_ok,
                 salto_max_tick_hito=round(salto, 3), hueco_max_ticks_s=round(hueco_s, 1), spread_tick_max_hito=round(sp_tick_max, 3),
                 ticks_vs_m1_pct=round(cons_pct, 1), minuto_mayor_rango_vs_hito_duka=min_max, minuto_mayor_rango_vs_hito_hd=min_max_h,
                 falt_hd=len(falt_h), falt_critico_hd=len(fch), dif_cierre_mediana_hd=round(float(np.median(dif)), 3) if len(dif) else "",
                 dif_cierre_p99_hd=round(pct(dif, 99), 3), corr_ret_1m_hd=round(corr, 4), apto_duka=ap, motivo_duka=mot, apto_hd=apt_h)
        filas.append(r)

    claves = sorted({k for f in filas for k in f}, key=lambda k: list(filas[[i for i, f in enumerate(filas) if k in f][0]].keys()).index(k))
    claves = list(dict.fromkeys([k for f in filas for k in f]))
    with open(SAL, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=claves); w.writeheader(); w.writerows(filas)

    print("3) APTITUD POR VENTANA (Dukascopy = fuente principal)")
    tab = Counter((f["serie"], f["apto_duka"]) for f in filas)
    for s in ("CPI", "NFP", "FOMC"):
        print(f"   {s:5s} " + " · ".join(f"{k}: {tab[(s, k)]}" for k in ("APTA", "APTA CON MARCA", "NO APTA")))
    print("   por año:")
    for y in range(2018, 2023):
        c = Counter(f["apto_duka"] for f in filas if f["anio"] == y)
        print(f"     {y}: APTA {c['APTA']} · CON MARCA {c['APTA CON MARCA']} · NO APTA {c['NO APTA']}")
    for f in filas:
        if f["apto_duka"] != "APTA": print(f"     {f['serie']:4s} {f['fecha']} → {f['apto_duka']}: {f['motivo_duka']}")
    ok = [f for f in filas if f.get("duka") == "ok"]

    print("\n4) SPREADS DUKASCOPY (ask − bid al cierre de cada minuto, USD), mediana de las ventanas por año:")
    for y in range(2018, 2023):
        s = [f["spread_mediano"] for f in ok if f["anio"] == y and f["spread_mediano"] != ""]
        p = [f["spread_p95"] for f in ok if f["anio"] == y]
        hmax = [f["spread_hito_max_m1"] for f in ok if f["anio"] == y and f["spread_hito_max_m1"] != ""]
        if not s or not hmax: print(f"   {y}: sin datos"); continue
        print(f"   {y}: mediano {np.median(s):.3f} · p95 típico {np.median(p):.3f} · máx. en los 5 min del dato: mediana {np.median(hmax):.3f}, peor {max(hmax):.3f}")

    print("\n5) TIMESTAMPS: minuto de mayor rango alrededor del dato (0 = el minuto 08:30 o 14:00 exacto):")
    for col, nom in (("minuto_mayor_rango_vs_hito_duka", "Dukascopy"), ("minuto_mayor_rango_vs_hito_hd", "HistData")):
        c = Counter(f[col] for f in ok if f[col] is not None)
        print(f"   {nom:10s} " + ", ".join(f"{k:+d} min: {n}" for k, n in sorted(c.items())))

    print("\n6) TICKS Y SALTOS en el minuto del dato (Dukascopy):")
    sal = np.array([f["salto_max_tick_hito"] for f in ok if f["salto_max_tick_hito"] == f["salto_max_tick_hito"]])
    hue = np.array([f["hueco_max_ticks_s"] for f in ok if f["hueco_max_ticks_s"] == f["hueco_max_ticks_s"]])
    spt = np.array([f["spread_tick_max_hito"] for f in ok if f["spread_tick_max_hito"] == f["spread_tick_max_hito"]])
    con = np.array([f["ticks_vs_m1_pct"] for f in ok if f["ticks_vs_m1_pct"] == f["ticks_vs_m1_pct"]])
    if len(sal) == 0 or len(con) == 0: sal = spt = hue = con = np.array([np.nan])
    print(f"   ventanas con ticks: {len(sal)} · salto máx. entre ticks consecutivos (bid): mediana {np.median(sal):.2f} USD, p90 {pct(sal,90):.2f}, máx {sal.max():.2f}")
    print(f"   spread máx. por tick en el minuto del dato: mediana {np.median(spt):.2f}, p90 {pct(spt,90):.2f}, máx {spt.max():.2f}")
    print(f"   hueco máx. sin ticks en el tramo crítico: mediana {np.median(hue):.1f} s, máx {hue.max():.1f} s")
    print(f"   máximos y mínimos de los ticks = M1 BID: {np.median(con):.1f}% de los minutos (mediana por ventana), peor ventana {con.min():.1f}%")
    print(f"   ticks en orden temporal: {sum(1 for f in ok if f['ticks_en_orden'] is True)} de {sum(1 for f in ok if f['ticks_en_orden'] is not None)}")

    print("\n7) DUKASCOPY vs HISTDATA (sin fusionar; BID contra BID, mismo minuto):")
    d1 = np.array([f["dif_cierre_mediana_hd"] for f in ok if f["dif_cierre_mediana_hd"] != ""])
    d9 = np.array([f["dif_cierre_p99_hd"] for f in ok if f["dif_cierre_p99_hd"] == f["dif_cierre_p99_hd"]])
    cr = np.array([f["corr_ret_1m_hd"] for f in ok if f["corr_ret_1m_hd"] == f["corr_ret_1m_hd"]])
    if len(d1) == 0 or len(d9) == 0 or len(cr) == 0: d1 = d9 = cr = np.array([np.nan])
    print(f"   diferencia de cierre: mediana {np.median(d1):.3f} USD · p99 típico {np.median(d9):.3f} · peor p99 {d9.max():.3f}")
    print(f"   correlación de variaciones de 1 min: mediana {np.median(cr):.4f} · peor {cr.min():.4f}")
    ch = Counter(f["apto_hd"] for f in ok); print(f"   HistData por ventana: {dict(ch)}")

    # ---------- 8) Calibración FundedNext 2024
    print("\n8) CALIBRACIÓN CONTRA FUNDEDNEXT 2024 (no es validación histórica; 2025+ no se toca):")
    fts, fc_, fh_, fl_, fsp = leer_fundednext(FN)
    dias_cal = sorted({dt.date.fromisoformat(os.path.basename(x)[4:12][:4] + "-" + os.path.basename(x)[8:10] + "-" + os.path.basename(x)[10:12])
                       for x in glob.glob(os.path.join(DC, "BID_2024*.bi5"))})
    import pandas as pd
    fidx = pd.Series(np.arange(len(fts)), index=fts)
    for d in dias_cal:
        b, _ = leer_duka_min(DC, "BID", d); a, _ = leer_duka_min(DC, "ASK", d)
        if not b: continue
        mejor = None
        for off in range(0, 10):
            m = 0; difs = []
            for e, (o, h, l, c, vv) in b.items():
                t = pd.Timestamp(dt.datetime.fromtimestamp(e, UTC).replace(tzinfo=None) + dt.timedelta(hours=off))
                if t in fidx.index: difs.append(abs(fc_[fidx[t]] - c))
            if difs:
                sc = np.mean(np.array(difs) <= 0.15)
                if mejor is None or sc > mejor[1]: mejor = (off, sc, np.median(difs), len(difs))
        if mejor is None: print(f"   {d}: sin datos FundedNext"); continue
        off = mejor[0]
        sp_d = np.array([a[e][3] - b[e][3] for e in b if e in a]); sp_f = []
        for e in b:
            t = pd.Timestamp(dt.datetime.fromtimestamp(e, UTC).replace(tzinfo=None) + dt.timedelta(hours=off))
            if t in fidx.index: sp_f.append(fsp[fidx[t]])
        ny_off = off + int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=NY).utcoffset().total_seconds() // 3600)
        print(f"   {d}: servidor = UTC+{off} (= NY+{ny_off}) · coincide {100*mejor[1]:5.1f}% · dif. cierre mediana {mejor[2]:.3f} · spread mediano Dukascopy {np.median(sp_d):.3f} vs FundedNext {np.median(sp_f):.3f}")
    print("\nFIN")
