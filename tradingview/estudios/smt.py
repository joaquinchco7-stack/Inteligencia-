"""SMT: ¿el CRT (turtle soup de la vela 1) funciona mejor cuando el activo 'hermano' NO barre su nivel?
Oro vs Plata (SI=F, misma dirección) y vs Dólar DXY (DX-Y.NYB, inversa). BTC vs ETH (ETH-USD)."""
import sys, os, bisect, datetime, io, contextlib, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C
with contextlib.redirect_stdout(io.StringIO()):
    from casc import velas
from datetime import timezone
random.seed(7)
ahora = datetime.datetime.now(timezone.utc).timestamp()
def operar(h1, ts, t0, d, ent, stop, tgt, hmax=96):
    ries = abs(ent - stop)
    if ries <= 0: return None
    for v in h1[bisect.bisect_left(ts, t0):]:
        if v["t"] > t0 + hmax*3600: return d*(v["c"]-ent)/ries
        if (v["l"] <= stop if d == 1 else v["h"] >= stop): return -1.0
        if (v["h"] >= tgt if d == 1 else v["l"] <= tgt): return abs(tgt-ent)/ries
    return None
def fila(n, v, mitad):
    if not v: return f"  {n:40s}: —"
    rs=[r for r,_ in v]; a=[r for r,t in v if t<mitad]; b=[r for r,t in v if t>=mitad]
    ms=sorted(sum(random.choice(rs) for _ in rs)/len(rs) for _ in range(2000))
    m=lambda x: f"{sum(x)/len(x):+.2f}" if x else "—"
    return f"  {n:40s}: {len(rs):4d} · acierto {100*sum(r>0 for r in rs)/len(rs):3.0f}% · Ø {sum(rs)/len(rs):+.2f}R IC95 [{ms[50]:+.2f},{ms[1949]:+.2f}] · años {m(a)} / {m(b)}"
casos = [("XAUUSD (oro)", "GC=F", C.NY, 7, [("Plata", "SI=F", 1), ("DXY", "DX-Y.NYB", -1)]),
         ("BTCUSDT", "BTC-USD", timezone.utc, 0, [("ETH", "ETH-USD", 1)])]
for nom, sym, tz, sh, pares in casos:
    h1 = velas(sym); ts=[v["t"] for v in h1]; mitad=h1[0]["t"]+(h1[-1]["t"]-h1[0]["t"])/2
    print("\n=====", nom, datetime.datetime.fromtimestamp(h1[0]["t"]).date(), "→", datetime.datetime.fromtimestamp(h1[-1]["t"]).date())
    socios = {}
    for pn, ps, corr in pares:
        ph = velas(ps)
        socios[pn] = (corr, {tf: {round(x["ini"]): x for x in C.agrupar(ph, tf, tz, sh)} for tf in ("D", "4H")})
    for tf in ("D", "4H"):
        vv = C.agrupar(h1, tf, tz, sh); crts = C.lista_crt(vv, ahora); idx = {round(x["ini"]): i for i, x in enumerate(vv)}
        cd = C.lista_crt(C.agrupar(h1, "D", tz, sh), ahora)
        G = {}
        for x in crts:
            i2 = idx.get(round(x["ini2"]))
            if i2 is None or i2 < 1: continue
            k1, k2 = round(vv[i2-1]["ini"]), round(x["ini2"])
            mid=(x["crh"]+x["crl"])/2
            tp1 = mid if ((x["dir"]==1 and mid>x["c2"]) or (x["dir"]==-1 and mid<x["c2"])) else (x["c2"]+x["tgt"])/2
            r2 = operar(h1, ts, x["conf"], x["dir"], x["c2"], x["inv"], x["tgt"]); r1 = operar(h1, ts, x["conf"], x["dir"], x["c2"], x["inv"], tp1)
            if r2 is None or r1 is None: continue
            ali = True
            if tf == "4H":
                d = C.estado_en(cd, h1, x["conf"]); ali = d is not None and d["dir"] == x["dir"]
            etiquetas = ["todos"]
            smt_alguno = False
            for pn, (corr, tabla) in socios.items():
                p1, p2 = tabla[tf].get(k1), tabla[tf].get(k2)
                if not p1 or not p2: continue
                # dirección equivalente en el socio: bajista en oro (barre máximo) ↔ en DXY (inverso) barre mínimo
                d_soc = x["dir"] * corr
                barrio = (p2["h"] > p1["h"]) if d_soc == -1 else (p2["l"] < p1["l"])
                etiquetas.append(f"SMT {pn}" if not barrio else f"sin SMT {pn}")
                smt_alguno |= not barrio
            etiquetas.append("SMT (algún socio)" if smt_alguno else "sin ninguna SMT")
            for e in etiquetas:
                for pref, ok in (("", True), ("alin.D · ", tf == "4H" and ali)):
                    if not ok: continue
                    G.setdefault((pref+e, "TP1"), []).append((r1, x["conf"])); G.setdefault((pref+e, "TP2"), []).append((r2, x["conf"]))
        print(f" CRT {tf} (entrada cierre vela 2, stop mecha)")
        for k in sorted(G, key=lambda k: (k[1], k[0])):
            print(fila(f"{k[0]} · {k[1]}", G[k], mitad))
