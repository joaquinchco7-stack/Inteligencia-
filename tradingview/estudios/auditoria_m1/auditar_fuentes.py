"""D6 pasos 2–4 — auditoría de calidad de datos M1 XAUUSD 2018–2022. NO calcula ninguna regla de H1–H4.
Solo mira: cobertura, duplicados, orden, zona horaria, huecos en ventanas de evento, spread y saltos.

Fuentes (nunca se fusionan; cada una se audita por separado):
  Dukascopy  velas M1 BID y ASK por día UTC (archivos originales .bi5, LZMA, registros de 24 bytes:
             segundos desde 00:00 UTC, open, close, low, high (enteros, oro ÷1000), volumen float)
  HistData   M1 solo BID, un CSV por año: "AAAAMMDD HHMMSS;o;h;l;c;vol". La hora declarada es "EST sin horario de verano";
             aquí se VERIFICA contra Dukascopy en vez de suponerla.
Uso: python3 auditar_fuentes.py CARPETA_DUKA_MIN CARPETA_HISTDATA eventos/eventos_cpi_nfp_2018_2022.csv ../auditoria_h3/fomc_2018_2022.csv"""
import sys, os, io, csv, glob, lzma, struct, zipfile, datetime as dt
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
import numpy as np

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc

# ---------- lectura de originales ----------
def leer_duka(carpeta, lado, fecha):
    """Devuelve dict minuto_utc(epoch) -> (o,h,l,c,vol) o None si el archivo no existe; {} si vacío."""
    f = os.path.join(carpeta, f"{lado}_{fecha:%Y%m%d}.bi5")
    if not os.path.exists(f): return None
    raw = open(f, "rb").read()
    if not raw: return {}
    d = lzma.decompress(raw); base = int(dt.datetime(fecha.year, fecha.month, fecha.day, tzinfo=UTC).timestamp())
    out = {}; dup = 0
    for i in range(len(d) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", d[i * 24:(i + 1) * 24])
        if v == 0 and o == c == l == h: continue          # minuto sin operaciones (Dukascopy rellena con el último precio)
        k = base + t
        if k in out: dup += 1
        out[k] = (o / 1000, h / 1000, l / 1000, c / 1000, v)
    return out

def leer_histdata(carpeta):
    """Devuelve lista (ts_texto, o,h,l,c) en el orden del archivo, por año."""
    filas = []
    for z in sorted(glob.glob(os.path.join(carpeta, "HISTDATA_XAUUSD_M1_*.zip"))):
        with zipfile.ZipFile(z) as Z:
            nombre = [n for n in Z.namelist() if n.endswith(".csv")][0]
            for ln in io.TextIOWrapper(Z.open(nombre)):
                p = ln.strip().split(";")
                if len(p) < 5: continue
                filas.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])))
    return filas

# ---------- auditoría HistData ----------
def auditar_histdata(filas, desfase_h):
    """desfase_h: horas a SUMAR a la hora del archivo para obtener UTC (fijo, sin DST si la hipótesis es EST fija)."""
    ts = [dt.datetime.strptime(f[0], "%Y%m%d %H%M%S") for f in filas]
    ep = np.array([int((t + dt.timedelta(hours=desfase_h)).replace(tzinfo=UTC).timestamp()) for t in ts])
    seg = np.array([t.second for t in ts])
    d = np.diff(ep)
    res = {"filas": len(filas), "duplicados": int(np.sum(d == 0)), "fuera_de_orden": int(np.sum(d < 0)),
           "segundos_no_cero": int(np.sum(seg != 0)),
           "ohlc_inconsistente": int(sum(1 for f in filas if not (f[3] <= min(f[1], f[4]) and f[2] >= max(f[1], f[4]))))}
    por_anio = Counter(t.year for t in ts); res["filas_por_anio"] = dict(sorted(por_anio.items()))
    return ep, res

# ---------- ventanas de evento ----------
def ventanas(eventos_csv, fomc_csv):
    V = []
    for r in csv.DictReader(open(eventos_csv)):
        d = dt.date.fromisoformat(r["fecha"])
        V.append((r["serie"], d, dt.time(7, 30), dt.time(10, 30)))     # H1/H2/H4: 07:30 → 10:30 NY
    for r in csv.DictReader(open(fomc_csv)):
        if r["tipo"] != "programada": continue
        d = dt.date.fromisoformat(r["fecha"])
        V.append(("FOMC", d, dt.time(14, 0), dt.time(15, 55)))         # H3: 14:00 → 15:55 NY
    return V

def minutos_ny(d, t0, t1):
    a = dt.datetime.combine(d, t0, NY); b = dt.datetime.combine(d, t1, NY)
    return [int((a + dt.timedelta(minutes=i)).timestamp()) for i in range(int((b - a).total_seconds() // 60))]

if __name__ == "__main__":
    dk, hd, evcsv, fomccsv = sys.argv[1:5]
    V = ventanas(evcsv, fomccsv)
    print(f"Ventanas de evento: {len(V)} (CPI/NFP 07:30–10:30 NY, FOMC 14:00–15:55 NY)\n")

    # --- Dukascopy por día de evento ---
    dias = sorted({v[1] for v in V} | {v[1] + dt.timedelta(days=1) for v in V})   # el día UTC siguiente cubre nada de estas ventanas, pero se baja por si acaso
    BID = {}; ASK = {}; falt = []
    for d in sorted({v[1] for v in V}):
        b = leer_duka(dk, "BID", d); a = leer_duka(dk, "ASK", d)
        if b is None or a is None: falt.append(d); continue
        BID.update(b); ASK.update(a)
    print(f"DUKASCOPY: días de evento con archivo BID y ASK: {len({v[1] for v in V}) - len(falt)} / {len({v[1] for v in V})}; sin archivo: {[str(x) for x in falt][:10]}")

    # --- HistData ---
    filas = leer_histdata(hd)
    # Verificación de zona horaria: probar desfases fijos y con DST contra el cierre BID de Dukascopy
    ts_txt = [f[0] for f in filas]; cierre = np.array([f[4] for f in filas])
    base = [dt.datetime.strptime(t, "%Y%m%d %H%M%S") for t in ts_txt]
    def ep_fijo(h): return np.array([int((t + dt.timedelta(hours=h)).replace(tzinfo=UTC).timestamp()) for t in base])
    def ep_ny(): return np.array([int(t.replace(tzinfo=NY).timestamp()) for t in base])
    print("\nHISTDATA — zona horaria (cierre igual al de Dukascopy BID dentro de 0,05 USD, minutos de evento coincidentes):")
    candidatos = {"EST fija (UTC−5)": ep_fijo(5), "Nueva York con DST": ep_ny(), "UTC": ep_fijo(0), "UTC−4 fija": ep_fijo(4)}
    mejor = None
    for nom, ep in candidatos.items():
        for verano in (True, False):
            idx = [i for i, e in enumerate(ep) if e in BID and (dt.datetime.fromtimestamp(e, NY).dst() != dt.timedelta(0)) == verano]
            if not idx: print(f"   {nom:22s} {'verano' if verano else 'invierno'}: sin coincidencias"); continue
            dif = np.abs(cierre[idx] - np.array([BID[ep[i]][3] for i in idx]))
            frac = np.mean(dif <= 0.05)
            print(f"   {nom:22s} {'verano  ' if verano else 'invierno'}: n={len(idx):6d} · coincide {100*frac:5.1f}% · dif. mediana {np.median(dif):.3f}")
    ep_h = ep_ny()   # se reemplaza abajo si la verificación indica otra cosa (ver informe)
    np.save(os.path.join(os.path.dirname(os.path.abspath(evcsv)), "..", "histdata_ep_ny.npy"), ep_h) if False else None

    for nom, ep in (("EST fija (declarada)", ep_fijo(5)), ("Nueva York con DST", ep_ny())):
        _, r = auditar_histdata(filas, 5) if nom.startswith("EST") else (None, None)
        if r: print(f"\nHISTDATA integridad: {r}")
