"""Estudio largo (Dukascopy 1H: oro desde 2016, BTC desde 2017).
1) Cascadas y velas clave  2) Tipos de CRT (3 velas vs Inside bar) en 4H y D
3) Entrada TBS + Model #1 en 1H dentro del CRT diario (y del de 4H) vs entrada al cierre de la vela 2.
Conservador: si stop y objetivo caen en la misma vela de 1H → pérdida."""
import sys, os, bisect, datetime, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from datetime import timezone
random.seed(7); NY = C.NY
CARP = sys.argv[1]

def tipos_crt(vv, ahora):
    """CRT de 3 velas e Inside bar (vela madre + 1 vela adentro + vela que barre)."""
    out = []
    for i in range(1, len(vv)):
        v = vv[i]
        if v["fin"] > ahora: continue
        for tipo, m in (("3 velas", i-1), ("Inside bar", i-2)):
            if m < 0: continue
            M = vv[m]
            if tipo == "Inside bar" and not (vv[i-1]["h"] <= M["h"] and vv[i-1]["l"] >= M["l"]): continue
            bH = v["h"] > M["h"] and v["l"] >= M["l"]; bL = v["l"] < M["l"] and v["h"] <= M["h"]
            if not (M["l"] < v["c"] < M["h"]) or not (bH or bL): continue
            d = 1 if bL else -1
            out.append({"tipo": tipo, "dir": d, "tgt": M["h"] if d == 1 else M["l"], "inv": v["l"] if d == 1 else v["h"],
                        "conf": v["fin"], "ini2": v["ini"], "c2": v["c"], "crh": M["h"], "crl": M["l"]})
    return out

class Motor:
    def __init__(s, h1):
        s.h1 = h1; s.ts = [v["t"] for v in h1]
    def idx(s, t): return bisect.bisect_left(s.ts, t)
    def resolver(s, crts):
        """Hora en que cada CRT dejó de estar activo (objetivo tocado o cierre de 1H más allá de la mecha)."""
        for x in crts:
            x["fin_act"] = float("inf")
            for v in s.h1[s.idx(x["conf"]):]:
                if (x["dir"] == 1 and v["h"] >= x["tgt"]) or (x["dir"] == -1 and v["l"] <= x["tgt"]) or \
                   (x["dir"] == 1 and v["c"] < x["inv"]) or (x["dir"] == -1 and v["c"] > x["inv"]):
                    x["fin_act"] = v["t"] + 3600; break
        confs = [x["conf"] for x in crts]
        return confs
    def activo(s, crts, confs, T):
        k = bisect.bisect_right(confs, T) - 1
        if k < 0: return None
        x = crts[k]
        return x if x["fin_act"] > T else None
    def operar(s, t0, d, ent, stop, tgt, hmax=120):
        ries = abs(ent - stop)
        if ries <= 0 or (d == 1 and tgt <= ent) or (d == -1 and tgt >= ent): return None
        for v in s.h1[s.idx(t0):]:
            if v["t"] > t0 + hmax * 3600: return d * (v["c"] - ent) / ries
            if (v["l"] <= stop if d == 1 else v["h"] >= stop): return -1.0
            if (v["h"] >= tgt if d == 1 else v["l"] <= tgt): return abs(tgt - ent) / ries
        return None

def fila(n, rs, t0, t1):
    if len(rs) < 8: return f"  {n:52s}: {len(rs)} casos"
    v = [r for r, _ in rs]; terc = (t1 - t0) / 3
    p = [[r for r, t in rs if t0 + k*terc <= t < t0 + (k+1)*terc] for k in range(3)]
    ms = sorted(sum(random.choice(v) for _ in v) / len(v) for _ in range(1500))
    f = lambda x: f"{sum(x)/len(x):+.2f}" if x else "—"
    return (f"  {n:52s}: {len(v):5d} · acierto {100*sum(r>0 for r in v)/len(v):3.0f}% · Ø {sum(v)/len(v):+.2f}R "
            f"IC95 [{ms[37]:+.2f},{ms[1462]:+.2f}] · tercios {f(p[0])} / {f(p[1])} / {f(p[2])}")

def tbs_m1(mot, x, d, desde, hasta, ventana=12):
    """Busca en 1H, entre 'desde' y 'hasta', un TBS en dirección d (compra: vela que CIERRA con el cuerpo
    debajo de un mínimo viejo) y su Model #1 (cierre de vuelta por encima del origen del último tramo bajista).
    Devuelve (t_entrada, entrada, stop) o None."""
    h = mot.h1; i0 = mot.idx(desde); i1 = mot.idx(hasta)
    j = max(i0, 4)
    while j < min(i1, len(h) - 1):
        # pivotes confirmados antes de j (2 velas a cada lado)
        piv = None
        for p in range(j - 3, max(j - 60, 2), -1):
            if d == 1 and h[p]["l"] < min(h[p-1]["l"], h[p-2]["l"], h[p+1]["l"], h[p+2]["l"]): piv = h[p]["l"]; break
            if d == -1 and h[p]["h"] > max(h[p-1]["h"], h[p-2]["h"], h[p+1]["h"], h[p+2]["h"]): piv = h[p]["h"]; break
        v = h[j]
        if piv is not None and ((d == 1 and v["c"] < piv) or (d == -1 and v["c"] > piv)):
            # origen del último tramo: apertura de la primera vela de la racha en contra que termina en el TBS
            k = j
            while k - 1 >= 0 and ((d == 1 and h[k-1]["c"] < h[k-1]["o"]) or (d == -1 and h[k-1]["c"] > h[k-1]["o"])): k -= 1
            origen = h[k]["o"]; ext = v["l"] if d == 1 else v["h"]
            for q in range(j + 1, min(j + 1 + ventana, len(h))):
                w = h[q]
                ext = min(ext, w["l"]) if d == 1 else max(ext, w["h"])
                if (d == 1 and w["c"] > origen) or (d == -1 and w["c"] < origen):
                    return (w["t"] + 3600, w["c"], ext)
            j += 1; continue
        j += 1
    return None

if __name__ == "__main__":
    SOLO = sys.argv[2] if len(sys.argv) > 2 else None
    for sym, nom, tz, sh, clave in (("XAUUSD", "ORO (spot Dukascopy)", NY, 7, True), ("BTCUSD", "BTC (Dukascopy)", timezone.utc, 0, False)):
        if SOLO and sym != SOLO: continue
        h1 = duka.cargar(CARP, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
        t0, t1 = h1[0]["t"], h1[-1]["t"]
        print(f"\n================ {nom} · {datetime.date.fromtimestamp(t0)} → {datetime.date.fromtimestamp(t1)} · {len(h1)} velas de 1H")
        V = {tf: C.agrupar(h1, tf, tz, sh) for tf in ("4H", "D", "W")}
        V["1H"] = [{"ini": v["t"], "fin": v["t"] + 3600, "o": v["o"], "h": v["h"], "l": v["l"], "c": v["c"]} for v in h1]
        T = {tf: tipos_crt(V[tf], ahora) for tf in V}
        CR = {tf: [x for x in T[tf] if x["tipo"] == "3 velas"] for tf in T}
        CF = {tf: mot.resolver(CR[tf]) for tf in ("4H", "D", "W")}

        # ── 1) Cascadas
        print("1) CASCADAS (CRT de 3 velas · entrada cierre vela 2 · stop mecha · TP2)")
        for alto, bajo in (("W", "D"), ("D", "4H"), ("W", "4H"), ("4H", "1H")):
            G = {}
            for x in CR[bajo]:
                st = mot.activo(CR[alto], CF[alto], x["conf"])
                k = "sin HTF" if st is None else ("a favor" if st["dir"] == x["dir"] else "en contra")
                r = mot.operar(x["conf"], x["dir"], x["c2"], x["inv"], x["tgt"])
                if r is not None: G.setdefault(k, []).append((r, x["conf"]))
            for k in ("a favor", "en contra", "sin HTF"):
                print(fila(f"{alto}→{bajo} · {k}", G.get(k, []), t0, t1))

        # ── 2) Velas clave (oro) y TP1 vs TP2 en D→4H a favor
        print("2) D→4H A FAVOR: velas clave y objetivos")
        G = {}
        for x in CR["4H"]:
            st = mot.activo(CR["D"], CF["D"], x["conf"])
            if not st or st["dir"] != x["dir"]: continue
            hny = datetime.datetime.fromtimestamp(x["ini2"], NY).hour
            mid = (x["crh"] + x["crl"]) / 2
            for tn, tg in (("TP1 50%", mid), ("TP2", x["tgt"])):
                r = mot.operar(x["conf"], x["dir"], x["c2"], x["inv"], tg)
                if r is None: continue
                G.setdefault(("todos", tn), []).append((r, x["conf"]))
                if clave: G.setdefault(("vela clave 1/5/9 NY" if hny in (1, 5, 9) else "no clave", tn), []).append((r, x["conf"]))
        for k in sorted(G): print(fila(f"{k[0]} · {k[1]}", G[k], t0, t1))

        # ── 3) Tipos de CRT
        print("3) TIPOS DE CRT (entrada cierre de la vela que barre · TP2)")
        for tf in ("D", "4H"):
            G = {}
            for x in T[tf]:
                r = mot.operar(x["conf"], x["dir"], x["c2"], x["inv"], x["tgt"])
                if r is not None: G.setdefault(x["tipo"], []).append((r, x["conf"]))
            for k in sorted(G): print(fila(f"CRT {tf} · {k}", G[k], t0, t1))

        # ── 4) TBS + Model #1 en 1H
        print("4) ENTRADA TBS + MODEL #1 EN 1H (stop en el extremo del TBS)")
        for tf, horas in (("D", 72), ("4H", 24)):
            G = {}
            for x in CR[tf]:
                d = x["dir"]; mid = (x["crh"] + x["crl"]) / 2
                hasta = min(x["fin_act"], x["conf"] + horas * 3600)
                # base: entrada al cierre de la vela 2
                for tn, tg in (("TP1 50%", mid), ("TP2", x["tgt"])):
                    r = mot.operar(x["conf"], d, x["c2"], x["inv"], tg)
                    if r is not None: G.setdefault(("cierre vela 2 (base)", tn), []).append((r, x["conf"]))
                # TBS + Model #1 a favor del CRT
                e = tbs_m1(mot, x, d, x["conf"], hasta)
                if e:
                    te, ent, stop = e
                    for tn, tg in (("TP1 50%", mid), ("TP2", x["tgt"]), ("2R fijo", ent + d * 2 * abs(ent - stop)), ("3R fijo", ent + d * 3 * abs(ent - stop))):
                        r = mot.operar(te, d, ent, stop, tg)
                        if r is not None: G.setdefault(("TBS + Model #1 a favor", tn), []).append((r, te))
                # control: el mismo patrón EN CONTRA del CRT (2R fijo)
                e2 = tbs_m1(mot, x, -d, x["conf"], hasta)
                if e2:
                    te, ent, stop = e2
                    r = mot.operar(te, -d, ent, stop, ent - d * 2 * abs(ent - stop))
                    if r is not None: G.setdefault(("TBS + Model #1 EN CONTRA (control)", "2R fijo"), []).append((r, te))
            print(f" CRT {tf} → TBS en 1H")
            for k in sorted(G, key=lambda k: (k[0], k[1])): print(fila(f"{k[0]} · {k[1]}", G[k], t0, t1))
