"""Indicador de BIAS: ¿qué predice la dirección del día?
Pregunta: en la vela diaria de hoy, ¿se toma primero el máximo de ayer (PDH) o el mínimo de ayer (PDL)?
(primer toque en velas de 1H; si los dos se tocan en la misma vela → ambiguo, se informa aparte; si ninguno → sin resultado).
Señales (fijadas antes de mirar; todas conocidas al ABRIR el día):
  CRT D   · dirección del CRT diario activo
  Cierre  · cierre de ayer en el tercio superior (+1) / inferior (−1) de su rango
  Color   · vela de ayer alcista / bajista
  SMA20   · cierre de ayer sobre / bajo la media de 20 cierres
  Sem     · cierre de ayer sobre / bajo la apertura de la semana
  CRT W   · dirección del CRT semanal activo
  Votos   · suma de las 6 (≥3 a favor de un lado, ≥4, ≥5 …)
Base: porcentaje de días en que gana el lado alcista sin ninguna señal.
Uso: python3 bias.py <carpeta_duka>"""
import sys, os, bisect, statistics, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone
CORTE = datetime.datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp()
ACT = [("XAUUSD", C.NY, 7), ("BTCUSD", timezone.utc, 0), ("XAGUSD", C.NY, 7), ("ETHUSD", timezone.utc, 0), ("EURUSD", C.NY, 7), ("GBPUSD", C.NY, 7)]
SEN = ["CRT D", "Cierre", "Color", "SMA20", "Sem", "CRT W"]

def activo(crts, confs, T):
    k = bisect.bisect_right(confs, T) - 1
    if k < 0: return 0
    x = crts[k]
    return x["dir"] if x["fin_act"] > T else 0

def dias(carpeta, sym, tz, sh):
    h1 = duka.cargar(carpeta, sym); mot = Motor(h1); ahora = h1[-1]["t"] + 3600
    vd = C.agrupar(h1, "D", tz, sh); vw = C.agrupar(h1, "W", tz, sh)
    cd = [x for x in tipos_crt(vd, ahora) if x["tipo"] == "3 velas"]; fd = mot.resolver(cd)
    cw = [x for x in tipos_crt(vw, ahora) if x["tipo"] == "3 velas"]; fw = mot.resolver(cw)
    wini = [w["ini"] for w in vw]
    out = []
    for k in range(21, len(vd)):
        D, P = vd[k], vd[k - 1]
        if D["fin"] > ahora or P["h"] <= P["l"]: continue
        T = D["ini"]
        # resultado: primer toque de PDH / PDL dentro del día
        res = 0
        for v in mot.h1[mot.idx(T):]:
            if v["t"] >= D["fin"]: break
            up, dn = v["h"] >= P["h"], v["l"] <= P["l"]
            if up and dn: res = 9; break
            if up: res = 1; break
            if dn: res = -1; break
        # objetivo simétrico: ±0.5 ATR14 desde la apertura de hoy (sin ventaja de distancia)
        tr = [max(vd[j]["h"] - vd[j]["l"], abs(vd[j]["h"] - vd[j - 1]["c"]), abs(vd[j]["l"] - vd[j - 1]["c"])) for j in range(k - 14, k)]
        a = 0.5 * statistics.mean(tr); arriba, abajo = D["o"] + a, D["o"] - a
        res2 = 0
        for v in mot.h1[mot.idx(T):]:
            if v["t"] >= D["fin"]: break
            up, dn = v["h"] >= arriba, v["l"] <= abajo
            if up and dn: res2 = 9; break
            if up: res2 = 1; break
            if dn: res2 = -1; break
        cerca = 1 if (P["h"] - D["o"]) < (D["o"] - P["l"]) else -1
        pos = (P["c"] - P["l"]) / (P["h"] - P["l"])
        sma = statistics.mean(x["c"] for x in vd[k - 20:k])
        kw = bisect.bisect_right(wini, T) - 1
        wo = vw[kw]["o"] if kw >= 0 else None
        s = {"CRT D": activo(cd, fd, T),
             "Cierre": 1 if pos > 2 / 3 else -1 if pos < 1 / 3 else 0,
             "Color": 1 if P["c"] > P["o"] else -1 if P["c"] < P["o"] else 0,
             "SMA20": 1 if P["c"] > sma else -1,
             "Sem": 0 if wo is None or abs(P["c"] - wo) < 1e-12 else (1 if P["c"] > wo else -1),
             "CRT W": activo(cw, fw, T)}
        out.append(dict(t=T, res=res, res2=res2, cerca=cerca, s=s, v=sum(s.values())))
    return out

OBJ = "res"
def acierto(ds, f):
    """f(d) → +1 / −1 / 0. Devuelve aciertos, decididos, cobertura."""
    ok = n = sen = amb = 0
    for d in ds:
        b = f(d)
        if b == 0: continue
        sen += 1
        if d[OBJ] == 9: amb += 1; continue
        if d[OBJ] == 0: continue
        n += 1; ok += d[OBJ] == b
    return ok, n, sen, amb

def fila(nom, ds, f):
    ok, n, sen, amb = acierto(ds, f)
    if n < 20: return f"    {nom:28s} pocos casos (n={n})"
    p = ok / n; ee = (p * (1 - p) / n) ** 0.5
    return f"    {nom:28s} acierta {100*p:5.1f}% ± {196*ee:4.1f} · días con señal {100*sen/len(ds):3.0f}% · decididos {n} · ambiguos {amb}"

if __name__ == "__main__":
  todos = {sym: dias(sys.argv[1], sym, tz, sh) for sym, tz, sh in ACT}
  for OBJ, titulo in (("res", "OBJETIVO 1: ¿se toma primero el PDH o el PDL?"), ("res2", "OBJETIVO 2 (simétrico): ¿llega primero a +0,5 ATR o a −0,5 ATR desde la apertura de hoy?")):
    print("\n" + "#" * 100 + "\n" + titulo + "\n" + "#" * 100)
    for sym, tz, sh in ACT:
        ds = todos[sym]
        print(f"\n== {sym}: {len(ds)} días")
        for per, flt in (("2016/19–2022", lambda d: d["t"] < CORTE), ("2023–2026", lambda d: d["t"] >= CORTE)):
            sub = [d for d in ds if flt(d)]
            dec = [d for d in sub if d[OBJ] in (1, -1)]
            print(f"  {per}: {len(sub)} días · con resultado: {100*len(dec)/len(sub):.0f}% · ambiguos {sum(d[OBJ]==9 for d in sub)} · gana el lado alcista {100*sum(d[OBJ]==1 for d in dec)/len(dec):.1f}% (base)")
            print(fila("Nivel más cercano (control)", sub, lambda d: d["cerca"]))
            for s in SEN:
                print(fila(s, sub, lambda d, s=s: d["s"][s]))
            for k in (3, 4, 5, 6):
                print(fila(f"Votos ≥{k} de 6", sub, lambda d, k=k: 1 if d["v"] >= k else -1 if d["v"] <= -k else 0))
