"""SIMULADOR DE FONDEO v2 — auditoría pedida en la ronda 3 (Decisión 1). La v1 (simulador_fondeo.py) queda intacta.

Cambios respecto de v1 (todo explícito):
 1. SLIPPAGE con la forma medida en auditoria_slippage.py (M1 FundedNext 2024–26): casi siempre 0, y a veces un SALTO grande.
      S0 sin slippage
      S1 el supuesto de v1: |N(0; 0,1R)| en cada pérdida (media 0,080R)
      S2 minutos normales: salto con prob. 0,3 % por pérdida, tamaño exponencial de media 0,5R
      S3 minuto de noticia en oro: salto con prob. 2,5 % por pérdida, tamaño exponencial de media 1,75R, tope 6,6R
    El acierto se COMPENSA para que la expectativa neta (después de costo y slippage esperado) sea la pedida:
    así se aísla el efecto de la FORMA. El costo del slippage en sí se informa aparte (columna "cuesta").
 2. DEPENDENCIA entre operaciones (con el mismo acierto medio):
      D0 independientes, 1 por día
      D1 3 por día con correlación dentro del día (cópula gaussiana, rho 0,5): días "todo bien" o "todo mal"
      D2 régimen persistente: acierto p ± 0,08 según un régimen que dura en promedio 20 operaciones
 3. DRAWDOWN aclarado: se informan tres cosas distintas
      dd_p95       caída máxima desde el pico (pico reiniciado en cada fase), percentil 95, TODAS las trayectorias (como v1)
      dd_p95_ok    lo mismo, solo entre las que PASAN
      piso_p5      peor equity respecto del saldo INICIAL (lo que mira la regla de 10 % de FundedNext), percentil 5
 4. REGLA DIARIA según FundedNext (artículos leídos el 2026-12-05): límite = 5 % del saldo inicial, contando pérdidas
    cerradas y flotantes, medido desde el saldo al inicio del día (reinicio 00:00 hora del servidor). Ejemplo oficial:
    arranca el día con 110.000, pierde 5.000 → infracción aunque el equity siga arriba de 95.000.
    Como las operaciones no quedan abiertas de un día a otro, saldo y equity al inicio del día coinciden.
    Chequeo previo: no se abre si (pérdida del día + 1R + costo + 0,5R de colchón) ≥ 5 %. Un salto puede igual romper la diaria.
Riesgo fijo 1 % del saldo inicial. No se optimiza el riesgo.
Uso: python3 simulador_fondeo_v2.py"""
import numpy as np
from statistics import NormalDist

RIESGO = 1.0; DIARIA = 5.0; MAXIMA = 10.0; METAS = (8.0, 5.0); MIN_DIAS = 5; CORTE_DIAS = 1500
SLIP = {"S0": (0.0, 0.0, 0.0, "hn0"), "S1": (0.0, 0.0, 0.0, "hn"), "S2": (0.003, 0.5, 99.0, "salto"), "S3": (0.025, 1.75, 6.6, "salto")}

def costo_slip_esperado(nombre):
    q, m, tope, tipo = SLIP[nombre]
    if tipo == "hn": return 0.1 * np.sqrt(2 / np.pi)
    if tipo == "salto": return q * m * (1 - np.exp(-tope / m))          # media de la exponencial truncada (aprox. por arriba)
    return 0.0

def evaluar(G, En, c=0.02, slip="S0", dep="D0", n=10000, seed=1):
    """En = expectativa NETA objetivo (después de costo y slippage esperado). Devuelve dict de métricas."""
    rng = np.random.default_rng(seed)
    cs = costo_slip_esperado(slip)
    p = (1 + En + c + cs) / (1 + G)                                  # p·G − (1−p)·(1 + cs) − c ≈ En  (cs solo en pérdidas)
    p = (En + c + 1 + cs) / (G + 1 + cs)                              # forma exacta: p·G − (1−p)(1+cs) − c = En
    K = 3 if dep == "D1" else 1
    zc = NormalDist().inv_cdf(p); rho = 0.5
    q, m, tope, tipo = SLIP[slip]
    res = {"pasa": 0, "diaria": 0, "maxima": 0, "abierta": 0}; dd_all = []; dd_ok = []; piso = []; dias_ok = []
    for _ in range(n):
        estado = "pasa"; dias_tot = 0; ddm = 0.0; minimo = 0.0; reg = 1 if rng.random() < 0.5 else -1
        for meta in METAS:
            eq = 0.0; dias = 0; pico = 0.0
            while True:
                if eq >= meta and dias >= MIN_DIAS: break
                if dias >= CORTE_DIAS: estado = "abierta"; break
                dias += 1; dias_tot += 1
                if eq >= meta: continue
                dia = 0.0
                f = rng.standard_normal()
                for _k in range(K):
                    if max(0.0, -dia) + RIESGO * (1 + c + 0.5) >= DIARIA: break
                    if dep == "D1": gana = np.sqrt(rho) * f + np.sqrt(1 - rho) * rng.standard_normal() < zc
                    elif dep == "D2":
                        if rng.random() < 1 / 20: reg = -reg
                        gana = rng.random() < p + 0.08 * reg
                    else: gana = rng.random() < p
                    if gana: r = G - c
                    else:
                        if tipo == "hn": extra = abs(rng.normal(0, 0.1))
                        elif tipo == "salto": extra = min(rng.exponential(m), tope) if rng.random() < q else 0.0
                        else: extra = 0.0
                        r = -(1 + extra) - c
                    x = RIESGO * r; eq += x; dia += x
                    pico = max(pico, eq); ddm = max(ddm, pico - eq); minimo = min(minimo, eq if meta == METAS[0] else eq)
                    if -dia >= DIARIA: estado = "diaria"; break
                    if eq <= -MAXIMA: estado = "maxima"; break
                    if eq >= meta: break
                if estado != "pasa": break
            if estado != "pasa": break
        res[estado] += 1; dd_all.append(ddm); piso.append(minimo)
        if estado == "pasa": dd_ok.append(ddm); dias_ok.append(dias_tot)
    out = {k: 100 * v / n for k, v in res.items()}
    out.update(p=100 * p, cuesta=cs, dd_p95=np.percentile(dd_all, 95), dd_p95_ok=np.percentile(dd_ok, 95) if dd_ok else np.nan,
               piso_p5=np.percentile(piso, 5), dias=np.median(dias_ok) if dias_ok else np.nan)
    return out

if __name__ == "__main__":
    N = 10000
    print(f"Simulador v2 · {N:,} trayectorias por fila (error estándar ≈ 0,5 pts) · riesgo 1 % fijo · costo 0,02R\n")
    print("exp.neta perfil   esc.     acierto  cuesta | pasa   diaria máxima | días | dd_p95 dd_p95_ok piso_p5")
    for En in (0.03, 0.05):
        for G, nom in ((0.5, "+0,5/−1"), (1.0, "+1/−1  "), (2.0, "+2/−1  ")):
            for slip, dep in (("S0", "D0"), ("S1", "D0"), ("S2", "D0"), ("S3", "D0"), ("S0", "D1"), ("S0", "D2"), ("S3", "D2")):
                o = evaluar(G, En, slip=slip, dep=dep, n=N)
                print(f"{En:+.2f}R  {nom} {slip}+{dep}  {o['p']:5.1f}%  {o['cuesta']:.3f}R | {o['pasa']:5.1f}% {o['diaria']:5.2f}% {o['maxima']:5.1f}% | {o['dias']:4.0f} | {o['dd_p95']:5.1f}% {o['dd_p95_ok']:5.1f}%   {o['piso_p5']:6.1f}%")
            print()
