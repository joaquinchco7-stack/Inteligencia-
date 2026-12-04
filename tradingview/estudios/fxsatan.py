"""Modelo estilo FXSATAN (barrido + cambio de estructura + FVG de la ruptura + entrada en el 50%), reglas fijas:
 · Liquidez: máximo / mínimo del día anterior (PDH / PDL).
 · Venta (compra en espejo): una vela de 1H barre el PDH. H = máximo desde el barrido hasta la ruptura.
   Pivote = último mínimo de 1H (más bajo que 2 velas a cada lado) anterior a la vela del barrido.
   Ruptura (MSS) = primer cierre debajo del pivote después del barrido, dentro de 24 h.
 · FVG elegido: el FVG bajista del tramo H→ruptura más cercano a la vela de la ruptura, y solo si su 50% está en la
   mitad superior del tramo (premium). Entrada: orden límite en el 50% del FVG, válida 12 h.
 · Stop: H. Objetivo: PDL. Solo si el R:R ≥ 2. Misma vela stop y objetivo → stop; llenado + objetivo → ambigua (fuera).
 · Costos ida y vuelta: oro 0.40 · plata 0.03 · BTC/ETH 0.10% · EURUSD/GBPUSD 0.7 pips.
 · Variantes: todos · a favor del CRT diario · en contra · horario Londres/NY (ruptura entre 02 y 12 NY).
Uso: python3 fxsatan.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from auditoria import sim, basicas, fmt
from datetime import timezone
CORTE = datetime.datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp()
ACT = [("XAUUSD", C.NY, 7, lambda p: 0.40), ("BTCUSD", timezone.utc, 0, lambda p: p * 0.001), ("XAGUSD", C.NY, 7, lambda p: 0.03),
       ("ETHUSD", timezone.utc, 0, lambda p: p * 0.001), ("EURUSD", C.NY, 7, lambda p: 0.00007), ("GBPUSD", C.NY, 7, lambda p: 0.00007)]
def pivote(b, i, d):
    x = b[i]["l"] if d == -1 else b[i]["h"]
    w = [b[j]["l"] if d == -1 else b[j]["h"] for j in range(i - 2, i + 3)]
    return (x == min(w) if d == -1 else x == max(w)) and w.count(x) == 1
def trades(carpeta, sym, tz, sh, costo):
    h1 = duka.cargar(carpeta, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    vd = C.agrupar(h1, "D", tz, sh)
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
            if imss is None: continue
            seg = h1[isw:imss + 1]
            iH = isw + max(range(len(seg)), key=lambda j: seg[j]["h"] if d == -1 else -seg[j]["l"])
            H = h1[iH]["h"] if d == -1 else h1[iH]["l"]
            if iH >= imss: continue
            L = min(v["l"] for v in h1[iH:imss + 1]) if d == -1 else max(v["h"] for v in h1[iH:imss + 1])
            fvg = None
            for j in range(imss, iH + 1, -1):
                a, c = h1[j - 2], h1[j]
                if d == -1 and a["l"] > c["h"]: fvg = (c["h"], a["l"]); break
                if d == 1 and a["h"] < c["l"]: fvg = (a["h"], c["l"]); break
            if fvg is None: continue
            ce = (fvg[0] + fvg[1]) / 2; mitad = (H + L) / 2
            if (d == -1 and ce < mitad) or (d == 1 and ce > mitad): continue
            ries = abs(H - ce)
            if ries <= 0 or (d == -1 and obj >= ce) or (d == 1 and obj <= ce): continue
            if abs(ce - obj) / ries < 2: continue
            T = h1[imss]["t"] + 3600
            est, r, _, tc = sim(h1, imss + 1, d, ce, H, obj, None, 0, T + 12 * 3600)
            if est != "ok": out.append(dict(t=T, est=est)); continue
            hNY = datetime.datetime.fromtimestamp(h1[imss]["t"], C.NY).hour
            out.append(dict(t=T, tc=tc, est=est, rn=r - costo(ce) / ries, rr=abs(ce - obj) / ries,
                            ali="a favor" if crt == d else "en contra" if crt == -d else "sin CRT D", kz=2 <= hNY < 12))
    return out
def linea(nom, s):
    s = [o for o in s if o["est"] == "ok"]
    if len(s) < 15: return f"    {nom:30s} n={len(s)} (pocos)"
    n, m, sd, se, lo, hi = basicas([o["rn"] for o in s])
    return f"    {nom:30s} n={n:4d} · gana {100*sum(o['rn']>0 for o in s)/n:3.0f}% · R:R medio 1:{statistics.mean(o['rr'] for o in s):.1f} · Ø neto {fmt(m)} · IC95 [{fmt(lo)}, {fmt(hi)}]"
if __name__ == "__main__":
    for sym, tz, sh, costo in ACT:
        ops = trades(sys.argv[1], sym, tz, sh, costo)
        tot = len(ops); ne = sum(o["est"] == "noej" for o in ops); am = sum(o["est"] == "amb" for o in ops)
        print(f"\n== {sym}: {tot} setups · no ejecutados {ne} · ambiguos {am}")
        for per, f in (("2016/19–2022", lambda o: o["t"] < CORTE), ("2023–2026", lambda o: o["t"] >= CORTE)):
            s = [o for o in ops if f(o) and o["est"] == "ok"]
            print(f"  {per}:")
            print(linea("todos", s))
            print(linea("a favor del CRT diario", [o for o in s if o["ali"] == "a favor"]))
            print(linea("en contra del CRT diario", [o for o in s if o["ali"] == "en contra"]))
            print(linea("ruptura en Londres/NY", [o for o in s if o["kz"]]))
