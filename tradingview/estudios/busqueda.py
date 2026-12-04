"""Búsqueda masiva de variantes del modelo FVG Barrido con CAJA CERRADA.
Protocolo (fijado antes de correr):
  · 12 mercados sin cripto, H1 Dukascopy 2016–2026. Detección fija: barrido del PDH/PDL, ruptura del pivote (2/2) en ≤24 velas,
    FVG de la ruptura más cercano a la vela de ruptura.
  · Variantes (5.184): entrada en el FVG (borde cercano / 50% / borde lejano / mercado al cierre de la ruptura) ×
    stop (extremo barrido / extremo + 10% del tramo / borde lejano del FVG) × objetivo (liquidez opuesta del día anterior /
    2R fijo / 3R fijo / extremo del tramo de ruptura) × R:R mínimo (1 / 2 / 3) × validez (6 / 12 / 24 h) ×
    horario (todo / Londres-NY) × filtro premium-discount (sí / no) × CRT diario (sin filtro / a favor / en contra).
  · Conservador: misma vela stop y objetivo → stop; llenado + objetivo → ambigua (fuera). Máx 5 días abierta (sale al cierre).
  · Entrenamiento: 2016–2021. CAJA CERRADA: 2022–2026 (no se mira hasta elegir).
  · Se eligen las 20 mejores variantes por Ø neto de entrenamiento (mínimo 150 operaciones) y se informa su resultado en la caja.
Uso: python3 busqueda.py <carpeta_duka>"""
import sys, os, bisect, datetime, itertools, statistics, json
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone
CORTE = datetime.datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp()
MERC = [("XAUUSD", 0.40), ("XAGUSD", 0.03), ("EURUSD", 0.00007), ("GBPUSD", 0.00007), ("USDJPY", 0.007), ("AUDUSD", 0.00008),
        ("USDCAD", 0.0001), ("GBPJPY", 0.02), ("EURJPY", 0.015), ("USA30IDXUSD", 2.2), ("USATECHIDXUSD", 1.5), ("DEUIDXEUR", 1.5)]
CARP = sys.argv[1] if len(sys.argv) > 1 else ""
def pivote(b, i, d):
    x = b[i]["l"] if d == -1 else b[i]["h"]
    w = [b[j]["l"] if d == -1 else b[j]["h"] for j in range(i - 2, i + 3)]
    return (x == min(w) if d == -1 else x == max(w)) and w.count(x) == 1
def setups(sym):
    h1 = duka.cargar(CARP, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    vd = C.agrupar(h1, "D", C.NY, 7)
    cd = [x for x in tipos_crt(vd, ahora) if x["tipo"] == "3 velas"]; fd = mot.resolver(cd)
    out = []
    for k in range(1, len(vd)):
        D, P = vd[k], vd[k - 1]
        i0, i1 = mot.idx(D["ini"]), mot.idx(D["fin"])
        if i1 - i0 < 10: continue
        kc = bisect.bisect_right(fd, D["ini"]) - 1
        crt = cd[kc]["dir"] if kc >= 0 and cd[kc]["fin_act"] > D["ini"] else 0
        for d, nivel, obj in ((-1, P["h"], P["l"]), (1, P["l"], P["h"])):
            isw = next((i for i in range(i0, i1) if (h1[i]["h"] > nivel if d == -1 else h1[i]["l"] < nivel)), None)
            if isw is None or isw < 30: continue
            piv = next((i for i in range(isw - 3, isw - 26, -1) if pivote(h1, i, d)), None)
            if piv is None: continue
            pl = h1[piv]["l"] if d == -1 else h1[piv]["h"]
            imss = next((i for i in range(isw, min(isw + 24, len(h1))) if (h1[i]["c"] < pl if d == -1 else h1[i]["c"] > pl)), None)
            if imss is None or imss + 1 >= len(h1): continue
            seg = h1[isw:imss + 1]
            iH = isw + max(range(len(seg)), key=lambda j: seg[j]["h"] if d == -1 else -seg[j]["l"])
            if iH >= imss: continue
            H = h1[iH]["h"] if d == -1 else h1[iH]["l"]
            L = min(v["l"] for v in h1[iH:imss + 1]) if d == -1 else max(v["h"] for v in h1[iH:imss + 1])
            fvg = None
            for j in range(imss, iH + 1, -1):
                a, c = h1[j - 2], h1[j]
                if d == -1 and a["l"] > c["h"]: fvg = (c["h"], a["l"]); break     # (cercano, lejano) para venta
                if d == 1 and a["h"] < c["l"]: fvg = (c["l"], a["h"]); break      # (cercano, lejano) para compra
            if fvg is None: continue
            hNY = datetime.datetime.fromtimestamp(h1[imss]["t"], C.NY).hour
            out.append(dict(i=imss, d=d, H=H, L=L, cerca=fvg[0], lejos=fvg[1], close=h1[imss]["c"], obj=obj,
                            crt=crt, kz=2 <= hNY < 12, t=h1[imss]["t"]))
    arr = [(v["h"], v["l"], v["c"]) for v in h1]
    return sym, out, arr
def sim(arr, i0, d, ent, sl, tp, validez, mercado):
    fase = 1 if mercado else 0
    for k in range(i0 + 1, min(i0 + 1 + 120, len(arr))):
        h, l, c = arr[k]
        slH = l <= sl if d == 1 else h >= sl
        tpH = h >= tp if d == 1 else l <= tp
        if fase == 0:
            if k - i0 > validez: return None
            if (l <= ent if d == 1 else h >= ent):
                if slH: return -1.0
                if tpH: return None
                fase = 1; continue
            if tpH: return None
        else:
            if slH: return -1.0
            if tpH: return abs(tp - ent) / abs(ent - sl)
    if fase == 1: return d * (arr[min(i0 + 120, len(arr) - 1)][2] - ent) / abs(ent - sl)
    return None
GRID = list(itertools.product(("cercano", "50%", "lejano", "mercado"), ("extremo", "extremo+10%", "FVG lejano"),
                              ("liquidez", "2R", "3R", "tramo"), (1, 2, 3), (6, 12, 24), (False, True), (True, False), ("no", "favor", "contra")))
DATA = None
def evaluar(var):
    ent_m, sl_m, tp_m, rrmin, val, kz, prem, crtf = var
    tr, te = [], []
    for sym, cost, sets, arr in DATA:
        for s in sets:
            d = s["d"]
            if kz and not s["kz"]: continue
            if crtf == "favor" and s["crt"] != d: continue
            if crtf == "contra" and s["crt"] != -d: continue
            ent = {"cercano": s["cerca"], "50%": (s["cerca"] + s["lejos"]) / 2, "lejano": s["lejos"], "mercado": s["close"]}[ent_m]
            if prem and ((d == -1 and ent < (s["H"] + s["L"]) / 2) or (d == 1 and ent > (s["H"] + s["L"]) / 2)): continue
            rng = abs(s["H"] - s["L"])
            sl = {"extremo": s["H"], "extremo+10%": s["H"] - d * 0.1 * rng, "FVG lejano": s["lejos"] - d * 1e-9}[sl_m]
            ries = (sl - ent) if d == -1 else (ent - sl)
            if ries <= 0: continue
            tp = {"liquidez": s["obj"], "2R": ent + d * 2 * ries, "3R": ent + d * 3 * ries, "tramo": s["L"]}[tp_m]
            if (d == -1 and tp >= ent) or (d == 1 and tp <= ent): continue
            if abs(tp - ent) / ries < rrmin: continue
            r = sim(arr, s["i"], d, ent, sl, tp, val, ent_m == "mercado")
            if r is None: continue
            (tr if s["t"] < CORTE else te).append(r - cost / ries)
    f = lambda v: (len(v), statistics.mean(v) if v else 0.0, statistics.stdev(v) if len(v) > 1 else 0.0)
    return var, f(tr), f(te)
def init(data):
    global DATA; DATA = data
if __name__ == "__main__":
    data = []
    for sym, cost in MERC:
        s, sets, arr = setups(sym); data.append((s, cost, sets, arr)); print(sym, len(sets), "setups", flush=True)
    with Pool(4, initializer=init, initargs=(data,)) as p:
        res = p.map(evaluar, GRID, chunksize=20)
    json.dump([[list(map(str, v)), a, b] for v, a, b in res], open("busqueda_resultados.json", "w"))
    ok = [r for r in res if r[1][0] >= 150]
    print(f"\nVariantes: {len(res)} · con ≥150 operaciones en entrenamiento: {len(ok)}")
    pos_tr = sum(r[1][1] > 0 for r in ok); pos_te = sum(r[2][1] > 0 for r in ok if r[2][0] >= 30)
    print(f"Positivas en entrenamiento: {pos_tr} · positivas en la caja cerrada: {pos_te} de {sum(r[2][0] >= 30 for r in ok)}")
    ok.sort(key=lambda r: -r[1][1])
    print("\nTOP 20 elegidas SOLO por entrenamiento (2016–2021) → su resultado en la CAJA CERRADA (2022–2026):")
    for v, a, b in ok[:20]:
        se = b[2] / b[0] ** 0.5 if b[0] > 1 else 0
        print(f"  {'/'.join(map(str, v)):70s} entren. n={a[0]:4d} Ø {a[1]:+.3f} │ caja n={b[0]:4d} Ø {b[1]:+.3f} ± {1.96*se:.3f}")
    med = statistics.median(r[2][1] for r in ok if r[2][0] >= 30)
    top = [r[2][1] for r in ok[:20] if r[2][0] >= 30]
    print(f"\nCaja cerrada: Ø medio de las top 20 {statistics.mean(top):+.3f} vs mediana de todas las variantes {med:+.3f}")
