"""AUDITORÍA DEL SIMULADOR v2 (pedido de JARVIS, ronda 4). No prueba hipótesis: mide un costo y lo pasa al simulador.

Corrige dos problemas de la ronda 3:
 (1) La medición anterior usó M1 FundedNext 2024–26: incluía 2025–26, que es período CERRADO. Aquí se usa SOLO 2024.
 (2) El escenario S3 aplicaba el slippage del minuto del dato (08:30/14:00) a todas las pérdidas. Pero H1/H2 entran a las
     08:35 y H3 a las 14:30: sus stops nunca están expuestos a ese minuto. Aquí se mide en las ventanas reales de exposición.

Diseño (fijado antes de correr):
  · Días: 2024, CPI y NFP (24 días, fechas verificadas en Forex Factory) y FOMC programadas (8 días).
  · Ventanas de exposición: CPI/NFP entrada 08:35 → salida 10:30 NY (H1/H2). FOMC entrada 14:30 → salida 15:55 NY (H3).
  · Entradas mecánicas SIN señal: compra y venta a la apertura del minuto de entrada; stops fijos S = 2, 3, 4, 6, 8, 12, 16, 20 USD.
  · Compra: el stop se activa por el BID (mínimo ≤ stop). Venta: por el ASK = bid + spread de la vela (máximo + spread ≥ stop).
    Precio de ejecución = apertura del minuto si ya abrió más allá del stop (hueco); si no, el stop. Exceso = |ejecución − stop| / S.
  · Denominador = stops ACTIVADOS (no operaciones, no minutos). Se informa también cuántas operaciones no tocaron el stop.
  · El spread de ENTRADA se informa aparte (es costo, no slippage): no se suma dos veces.
  · Agrupamiento: se informa por día, porque los 16 stops de un mismo día no son independientes (N efectivo = días).
Luego el simulador se corre con la distribución EMPÍRICA (remuestreo de los excesos medidos, incluidos los ceros), no con una normal ni una exponencial.
Limitación: M1 no muestra la ejecución dentro del minuto; para eso hace falta el historial real de órdenes de la cuenta.
Uso: python3 auditoria_simulador_v2.py RUTA_XAUUSD_ZIP_FUNDEDNEXT"""
import sys, os, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrica4_m1 as F
import simulador_fondeo_v2 as SV

CPI_NFP = "2024-01-05 2024-01-11 2024-02-02 2024-02-13 2024-03-08 2024-03-12 2024-04-05 2024-04-10 2024-05-03 2024-05-15 2024-06-07 2024-06-12 2024-07-05 2024-07-11 2024-08-02 2024-08-14 2024-09-06 2024-09-11 2024-10-04 2024-10-10 2024-11-01 2024-11-13 2024-12-06 2024-12-11".split()
FOMC = "2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18".split()
STOPS = (2, 3, 4, 6, 8, 12, 16, 20)

def medir(D, dias, ent, sal):
    exc = []; por_dia = {}; sin_stop = 0; total = 0; spread_ent = []; chequeo = []
    for d in dias:
        k = dt.date.fromisoformat(d)
        if k not in D: print(f"   aviso: {d} no está en el archivo"); continue
        mn, o, h, l, c, sp = D[k]
        # chequeo de reloj: el minuto de mayor rango alrededor de 08:30 / 14:00 debería ser 0
        hito = 8 * 60 + 30 if ent == 8 * 60 + 35 else 14 * 60
        sel = (mn >= hito - 10) & (mn <= hito + 15)
        if sel.any(): chequeo.append(int(mn[sel][np.argmax((h - l)[sel])] - hito))
        i = np.searchsorted(mn, ent); j = np.searchsorted(mn, sal)
        if i >= len(mn) or mn[i] != ent: print(f"   aviso: {d} sin vela de entrada"); continue
        spread_ent.append(sp[i]); px = o[i]; ed = []
        for S in STOPS:
            for lado in (1, -1):
                total += 1
                st = px - lado * S
                if lado == 1: toca = l[i:j] <= st
                else: toca = (h[i:j] + sp[i:j]) >= st
                if not toca.any(): sin_stop += 1; continue
                q = i + int(np.argmax(toca))
                if q == i: f = st
                elif lado == 1: f = min(o[q], st)
                else: f = max(o[q] + sp[q], st)
                e = abs(f - st) / S; exc.append(e); ed.append(e)
        por_dia[d] = ed
    return np.array(exc), por_dia, sin_stop, total, np.array(spread_ent), chequeo

def resumen(x):
    if not len(x): return "sin casos"
    return (f"stops activados {len(x):4d} · con hueco {100*np.mean(x>0):5.2f}% · media {x.mean():.4f}R · p95 {np.percentile(x,95):.4f}R"
            f" · p99 {np.percentile(x,99):.4f}R · máx {x.max():.3f}R")

def sim_empirico(G, En, exc, c=0.02, n=10000, seed=1):
    """Igual que SV.evaluar con D0, pero el exceso de cada pérdida se sortea de la distribución medida."""
    rng = np.random.default_rng(seed); cs = float(np.mean(exc))
    p = (En + c + 1 + cs) / (G + 1 + cs)
    res = {"pasa": 0, "diaria": 0, "maxima": 0, "abierta": 0}
    for _ in range(n):
        estado = "pasa"
        for meta in SV.METAS:
            eq = 0.0; dias = 0
            while True:
                if eq >= meta and dias >= SV.MIN_DIAS: break
                if dias >= SV.CORTE_DIAS: estado = "abierta"; break
                dias += 1
                if eq >= meta: continue
                r = G - c if rng.random() < p else -(1 + exc[rng.integers(len(exc))]) - c
                eq += SV.RIESGO * r
                if -SV.RIESGO * r >= SV.DIARIA: estado = "diaria"; break
                if eq <= -SV.MAXIMA: estado = "maxima"; break
            if estado != "pasa": break
        res[estado] += 1
    return {k: 100 * v / n for k, v in res.items()} | {"p": 100 * p, "cuesta": cs}

if __name__ == "__main__":
    D = F.cargar(sys.argv[1])
    D = {k: v for k, v in D.items() if k.year == 2024}            # SOLO 2024 — 2025+ cerrado
    print(f"Datos: M1 FundedNext XAUUSD, solo 2024 ({len(D)} días de trading). 2025 en adelante no se lee.\n")
    out = {}
    for nom, dias, ent, sal in (("H1/H2 (CPI/NFP, 08:35→10:30)", CPI_NFP, 8 * 60 + 35, 10 * 60 + 30),
                                ("H3 (FOMC, 14:30→15:55)", FOMC, 14 * 60 + 30, 15 * 60 + 55)):
        x, pd_, ns, tot, spe, chk = medir(D, dias, ent, sal); out[nom] = x
        print(nom)
        print(f"   chequeo de reloj (minuto de mayor rango − minuto del dato, por día): {chk}")
        print(f"   operaciones mecánicas {tot} · no tocaron el stop {ns} · {resumen(x)}")
        con = [d for d, e in pd_.items() if any(v > 0 for v in e)]
        print(f"   días con al menos un hueco: {len(con)} de {len(pd_)} {con}")
        print(f"   spread de ENTRADA (costo aparte, no slippage): mediana {np.median(spe):.3f} USD · máx {spe.max():.3f}\n")
    todos = np.concatenate(list(out.values()))
    print("Supuestos de v2 comparados: S1 |N(0;0,1R)| media 0,080R · S3 'noticia' media 0,043R con 2,5 % de saltos hasta 6,6R\n")
    print("SIMULADOR CON LA COLA EMPÍRICA MEDIDA (remuestreo; riesgo 1 %; costo 0,02R; 1 operación por evento):")
    print("exp.neta perfil    | S0 sin slippage | empírico H1/H2 | empírico H3 | empírico juntos")
    for En in (0.03, 0.05):
        for G, nom in ((0.5, "+0,5/−1"), (1.0, "+1/−1  "), (2.0, "+2/−1  ")):
            base = SV.evaluar(G, En, slip="S0", dep="D0", n=10000)
            r = [sim_empirico(G, En, v) for v in (out["H1/H2 (CPI/NFP, 08:35→10:30)"], out["H3 (FOMC, 14:30→15:55)"], todos)]
            print(f"{En:+.2f}R  {nom}   | {base['pasa']:5.1f}%          | " + " | ".join(f"{q['pasa']:5.1f}% (diaria {q['diaria']:.2f}%)" for q in r))
