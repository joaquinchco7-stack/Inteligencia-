"""SIMULADOR DE TRAYECTORIAS COMPLETAS — FundedNext Stellar 2-Step (reglas oficiales leídas el 2026-12-05 en help.fundednext.com).
Reproduce cada evaluación operación por operación, sin fórmulas cerradas.

REGLAS MODELADAS
  · Fase 1: objetivo +8 % · Fase 2: objetivo +5 % (cuenta nueva desde 100 %).
  · Pérdida diaria máxima 5 % del saldo INICIAL, contando pérdidas flotantes: antes de cada operación se exige que
    (pérdida cerrada del día + peor pérdida posible de la operación, con slippage) < 5 %. Si no entra, no opera más ese día.
    Igual se chequea el realizado: si la pérdida del día llega a 5 % → FALLA (por saltos de slippage).
  · Pérdida máxima 10 % del saldo inicial (saldo o equity bajo 90 % → FALLA). Se chequea con la peor pérdida posible.
  · Mínimo 5 días operados por fase. Si llega al objetivo antes, completa días con una operación mínima (0,01 lote, P&L ≈ 0).
  · Sin límite de tiempo (corte técnico: 1.500 días hábiles por fase → "abierta", se informa aparte).
SUPUESTOS DE LA OPERACIÓN (explícitos, nada escondido)
  · Riesgo FIJO 1 % del saldo inicial por operación. No se agranda para forzar aprobaciones.
  · Perfil de pago: gana +G R o pierde −1 R. El acierto p se fija para que la expectativa BRUTA sea E: p = (1 + E) / (1 + G).
  · Costo fijo c R por operación (spread + comisión) restado siempre.
  · Slippage: en las pérdidas el stop se ejecuta peor: pérdida = 1 + |N(0, s)| R (s = desvío del slippage). Las ganancias no tienen slippage positivo.
  · K operaciones por día como máximo, independientes entre sí (supuesto optimista: en la realidad pueden estar correlacionadas).
  · Una operación nunca está abierta de un día para otro.
Uso: python3 simulador_fondeo.py"""
import numpy as np

RIESGO = 1.0; DIARIA = 5.0; MAXIMA = 10.0; METAS = (8.0, 5.0); MIN_DIAS = 5; CORTE_DIAS = 1500

def evaluar(G, E, c=0.02, s=0.0, K=1, n=20000, seed=1):
    """Devuelve dict con % pasa, % falla por pérdida diaria, % falla por pérdida máxima, % abierta, días y racha."""
    rng = np.random.default_rng(seed); p = (1 + E) / (1 + G)
    res = {"pasa": 0, "diaria": 0, "maxima": 0, "abierta": 0}; dias_ok = []; rachas = []; dd_max = []
    peor = RIESGO * (1 + c + 3 * s)                       # peor pérdida "razonable" de una operación para el chequeo previo
    for _ in range(n):
        estado = "pasa"; dias_tot = 0; racha = rmax = 0; ddm = 0.0
        for meta in METAS:
            eq = 0.0; dias = 0; pico = 0.0
            while True:
                if eq >= meta and dias >= MIN_DIAS: break
                if dias >= CORTE_DIAS: estado = "abierta"; break
                dias += 1; dias_tot += 1
                if eq >= meta: continue                       # día de relleno con 0,01 lote
                dia_pnl = 0.0
                for _k in range(K):
                    if max(0.0, -dia_pnl) + peor >= DIARIA: break        # no abre si el stop podría romper la diaria
                    if rng.random() < p: r = G - c; racha = 0
                    else: r = -(1 + abs(rng.normal(0, s)) if s else 1.0) - c; racha += 1; rmax = max(rmax, racha)
                    x = RIESGO * r; eq += x; dia_pnl += x; perd_dia = max(0.0, -dia_pnl)
                    pico = max(pico, eq); ddm = max(ddm, pico - eq)
                    if perd_dia >= DIARIA: estado = "diaria"; break
                    if eq <= -MAXIMA: estado = "maxima"; break
                    if eq >= meta: break
                if estado != "pasa": break
            if estado != "pasa": break
        res[estado] += 1; rachas.append(rmax); dd_max.append(ddm)
        if estado == "pasa": dias_ok.append(dias_tot)
    out = {k: 100 * v / n for k, v in res.items()}
    out["dias_mediana"] = float(np.median(dias_ok)) if dias_ok else np.nan
    out["dias_p90"] = float(np.percentile(dias_ok, 90)) if dias_ok else np.nan
    out["racha_p95"] = float(np.percentile(rachas, 95)); out["dd_p95"] = float(np.percentile(dd_max, 95)); out["p"] = 100 * p
    return out

if __name__ == "__main__":
    N = 20000
    print(f"Simulaciones por configuración: {N:,} · riesgo 1 % fijo · Stellar 2-Step (8 % / 5 %, diaria 5 %, máxima 10 %, 5 días mínimos)\n")
    print("1) VERIFICACIÓN de lo que dije (expectativa NETA +0,05R → E bruta 0,07R con costo 0,02R; 1 operación por día, sin slippage):")
    for G, nom in ((0.5, "+0,5R / −1R"), (1.0, "+1R / −1R"), (2.0, "+2R / −1R")):
        o = evaluar(G, 0.07, c=0.02, n=N)
        print(f"   {nom:12s} acierto {o['p']:.1f}% → pasa {o['pasa']:.1f}% · falla máx {o['maxima']:.1f}% · diaria {o['diaria']:.1f}% · abierta {o['abierta']:.1f}% · días mediana {o['dias_mediana']:.0f} (p90 {o['dias_p90']:.0f})")
    print("\n2) SENSIBILIDAD — perfiles con la MISMA expectativa neta (costo 0,02R), slippage y operaciones por día:")
    print("   exp. neta | perfil       | slip 0 · 1/día | slip 0,1R · 1/día | slip 0,1R · 3/día | racha p95 | DD p95")
    for En in (0.0, 0.03, 0.05, 0.10):
        for G, nom in ((0.5, "+0,5/−1"), (1.0, "+1/−1"), (2.0, "+2/−1")):
            a = evaluar(G, En + 0.02, c=0.02, s=0.0, K=1, n=N // 2)
            # con slippage la expectativa NETA baja: se informa tal cual (no se compensa)
            b = evaluar(G, En + 0.02, c=0.02, s=0.1, K=1, n=N // 2)
            d = evaluar(G, En + 0.02, c=0.02, s=0.1, K=3, n=N // 2)
            print(f"   {En:+.2f}R    | {nom:12s} | {a['pasa']:5.1f}% ({a['dias_mediana']:4.0f} d) | {b['pasa']:5.1f}% ({b['dias_mediana']:4.0f} d)    | {d['pasa']:5.1f}% ({d['dias_mediana']:4.0f} d)    | {a['racha_p95']:4.0f}      | {a['dd_p95']:4.1f}%")
    print("\n3) COSTOS: perfil +1/−1, expectativa BRUTA 0 y +0,05R, costo 0 / 0,02 / 0,05 / 0,10R:")
    for Eb in (0.0, 0.05):
        print("   bruta %+.2fR: " % Eb + " · ".join(f"costo {c:.2f}R → pasa {evaluar(1.0, Eb, c=c, n=N // 2)['pasa']:.1f}%" for c in (0.0, 0.02, 0.05, 0.10)))
