"""BOT PARA PASAR LA PRUEBA (FundedNext Stellar 2-Step): no busca ganar a largo plazo, busca la MAYOR PROBABILIDAD de llegar
a +8 % (fase 1) y después a +5 % (fase 2) antes de tocar −10 %, respetando la pérdida diaria del 5 % y los 5 días mínimos.

Idea (matemática del "jugador audaz"): sin ventaja, cada operación cuesta un poco (spread). Menos operaciones = menos costo.
Por eso el bot arriesga fuerte y pone el objetivo justo en lo que falta para la meta, sin pasarse:
  · riesgo por operación = el menor entre RIESGO_MAX y lo que queda hasta −10 % (menos un colchón)
  · objetivo (en R) = lo que falta para la meta ÷ riesgo, con tope RR_MAX
  · una operación por día; si llega a la meta antes de 5 días, completa los días con operaciones mínimas (0.01)
Se mide con velas de 1 minuto reales (spread real + comisión), arrancando la prueba en CADA día de la historia.
Uso: python3 bot_fondeo.py SIMBOLO archivo_M1.zip"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrica4_m1 as F

STOP = {"NDX100": 100.0, "GER30": 80.0, "XAUUSD": 12.0, "EURUSD": 0.0025, "GBPUSD": 0.0030}
HORA = 9 * 60 + 30; CIERRE = 15 * 60 + 55
RRG = np.round(np.arange(0.25, 8.01, 0.25), 2)                 # objetivos posibles en R
COLCHON = 0.4; DIARIA = 5.0; PISO = -10.0; MIN_DIAS = 5

def resultados(DD, sym, lado_fijo):
    """R neto por día para cada objetivo de RRG. lado_fijo: +1 compra, -1 venta, 0 = moneda (al azar, semilla fija)."""
    S = STOP[sym]; com = F.COMISION.get(sym, 0.0); rng = np.random.default_rng(7); out = []; fechas = []
    for fe in sorted(DD):
        mn, o, h, l, c, sp = DD[fe]
        k = np.searchsorted(mn, HORA); e = np.searchsorted(mn, CIERRE)
        if k >= len(mn) or mn[k] - HORA > 5 or e <= k + 30: continue
        lado = lado_fijo if lado_fijo else (1 if rng.random() < 0.5 else -1)
        px = o[k]; costo = (sp[k] if sp[k] > 0 else np.median(sp)) + com
        fav = ((h[k:e] - px) if lado == 1 else (px - l[k:e])).copy(); adv = (px - l[k:e]) if lado == 1 else (h[k:e] - px)
        opn = (o[k:e] - px) * lado; fav[0] = -np.inf
        cA = np.maximum.accumulate(adv); cF = np.maximum.accumulate(fav)
        ts = np.argmax(cA >= S) if (cA >= S).any() else len(cA)
        fin = (c[e - 1] - px) * lado
        R = np.empty(len(RRG))
        for i, rr in enumerate(RRG):
            tt = np.argmax(cF >= rr * S) if (cF >= rr * S).any() else len(cF)
            if ts < len(cA) and ts <= tt: R[i] = min(-1.0, opn[ts] / S)
            elif tt < len(cF): R[i] = rr
            else: R[i] = fin / S
        out.append(R - costo / S); fechas.append(fe)
    return np.array(out), fechas

def jugar(R, inicio, riesgo_max, rr_max):
    """Corre la prueba desde el día 'inicio' sobre la secuencia R. Devuelve ('pasa'|'falla'|'abierta', días usados)."""
    i = inicio
    for meta in (8.0, 5.0):
        eq = 0.0; dias = 0
        while True:
            if eq >= meta and dias >= MIN_DIAS: break
            if i >= len(R): return "abierta", i - inicio
            if eq >= meta: dias += 1; i += 1; continue                   # ya llegó: solo completa días con 0.01 lote
            r = min(riesgo_max, eq - PISO - COLCHON, DIARIA - COLCHON)
            if r <= 0.05: return "falla", i - inicio
            falta = meta - eq
            j = min(np.searchsorted(RRG, falta / r - 1e-9), np.searchsorted(RRG, rr_max + 1e-9) - 1, len(RRG) - 1)
            eq += r * R[i, j]; dias += 1; i += 1
            if eq <= PISO: return "falla", i - inicio
    return "pasa", i - inicio

def evaluar(R, riesgo_max, rr_max, n_mc=3000, seed=0):
    hist = [jugar(R, s, riesgo_max, rr_max) for s in range(len(R))]
    fin = [x for x in hist if x[0] != "abierta"]; ph = np.mean([x[0] == "pasa" for x in fin]) if fin else np.nan
    dias = np.median([x[1] for x in fin if x[0] == "pasa"]) if any(x[0] == "pasa" for x in fin) else np.nan
    rng = np.random.default_rng(seed); mc = []
    for _ in range(n_mc):
        Rb = R[rng.integers(0, len(R), 400)]; mc.append(jugar(Rb, 0, riesgo_max, rr_max)[0])
    pm = mc.count("pasa") / max(1, mc.count("pasa") + mc.count("falla"))
    return 100 * ph, len(fin), dias, 100 * pm

if __name__ == "__main__":
    sym, f = sys.argv[1], sys.argv[2]
    DD = F.cargar(f)
    print(f"\n######## {sym} · entrada 9:30 NY · stop fijo {STOP[sym]:g} · cierre 15:55 · {len(DD)} días")
    # techo teórico sin ventaja y sin costo (moneda justa con el mismo plan)
    for nom, lado in (("compra", 1), ("venta", -1), ("moneda (lado al azar)", 0)):
        R, fe = resultados(DD, sym, lado)
        print(f"\n  Lado: {nom} · Ø por operación a 1R {R[:, 3].mean():+.3f}R · a 2R {R[:, 7].mean():+.3f}R")
        print("    riesgo máx · RR máx | HISTÓRICO pasa (arranques) · días mediana | MONTE CARLO pasa")
        for rmax in (1.0, 2.0, 3.0, 4.5):
            for rrm in (1.0, 2.0, 4.0, 8.0):
                ph, n, d, pm = evaluar(R, rmax, rrm)
                print(f"    {rmax:4.1f}%  · {rrm:3.0f}R    | {ph:5.1f}% ({n}) · {d:4.0f} días          | {pm:5.1f}%")
    # referencia: moneda justa sin costo con el mismo plan
    print("\n  REFERENCIA moneda justa SIN costo (techo de cualquier plan sin ventaja):")
    rng = np.random.default_rng(1)
    for rmax, rrm in ((1.0, 1.0), (2.0, 2.0), (4.5, 2.0), (4.5, 8.0)):
        Rm = np.where(rng.random((4000, len(RRG))) < 1 / (1 + RRG), RRG, -1.0)
        print(f"    riesgo {rmax}% · RR máx {rrm:g}: pasa {evaluar(Rm, rmax, rrm, n_mc=3000)[3]:.1f}%")

def ventaja_necesaria():
    """¿Cuánta ventaja por operación hace falta para pasar más de la mitad? Moneda 1:1 con acierto p y costo 0.02R."""
    print("\n  VENTAJA NECESARIA (operación 1:1, costo 0.02R, mismo plan del bot):")
    rng = np.random.default_rng(2)
    for edge in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
        p = (1 + edge) / 2
        fila = []
        for rmax in (1.0, 2.0, 3.0):
            Rm = np.where(rng.random((6000, len(RRG))) < p, 1.0, -1.0) - 0.02
            Rm = np.repeat(Rm[:, [3]], len(RRG), 1)                       # solo 1:1
            fila.append(f"riesgo {rmax:.0f}% → pasa {evaluar(Rm, rmax, 1.0, n_mc=3000)[3]:.0f}%")
        print(f"    ventaja {edge:+.2f}R por operación (acierto {100*p:.1f}%): " + " · ".join(fila))
