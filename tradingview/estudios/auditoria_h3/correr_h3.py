"""H3 — FOMC: reversión del primer impulso durante la conferencia. Ejecución CONFIRMATORIA según:
  v1 `PREREGISTRO_H1_H5.md` (sha256 343eeb10…), aclaración 1 (punto A) y aclaración 3 (punto D).
REGISTRADO CON HASH ANTES DE CORRERLO. Solo se corre con autorización escrita de JARVIS (checklist punto 17).

REGLA (literal v1): señal = dirección del oro entre 14:00 y 14:29 NY (cierre del minuto 14:29 contra apertura de 14:00).
  Entrada a la apertura de 14:30 EN CONTRA. Stop = extremo del rango 14:00–14:29 del lado del impulso. Objetivo 1R.
  Salida forzada 15:55. Sin reuniones de emergencia.
DETALLES DE IMPLEMENTACIÓN fijados aquí, ANTES de correr (la v1 no los fija; ninguno se ajusta después):
  1. Gráfico = BID de Dukascopy M1 (como MT5): la señal y el rango 14:00–14:29 se miden en BID.
  2. Ejecución con BID/ASK reales del minuto: compra a ASK y sale a BID; venta a BID y sale a ASK (spread real en entrada y salida).
     Disparo como en MT5: largo → stop si BID low ≤ stop, objetivo si BID high ≥ objetivo; corto → stop si ASK high ≥ stop,
     objetivo si ASK low ≤ objetivo. Si el minuto ABRE más allá del nivel, se llena a la apertura (peor precio).
  3. Stop primero (aclaración 3, D.4): si stop y objetivo se alcanzan en el mismo minuto, cuenta el stop. Sin ticks (0 de 39).
  4. Salida forzada = apertura del minuto 15:55 (BID para largos, ASK para cortos), si no se cerró antes.
  5. R = |precio de entrada − stop|. Si el impulso es 0 (cierre 14:29 = apertura 14:00) → SIN OPERACIÓN.
     Si R ≤ 0 (la entrada ya está del otro lado del stop) → SIN OPERACIÓN (stop inválido). Ambos se informan.
  6. Costos (aclaración 3, D.5): spread real incluido por la ejecución BID/ASK; comisión 0,06 USD por onza ida y vuelta
     (= 6 USD por lote de 100 oz) → 0,06/R en R; slippage de estrés +0,10R SOLO en salidas por stop.
     Se informan aparte: R bruto a precio MID (sin spread), costo de spread, comisión y slippage. R NETO = métrica principal.
  7. Si falta o es de relleno algún minuto BID/ASK necesario (14:00–15:55) → NO EVALUABLE, se informa; nada se interpola.
  8. Estadística (N < 100 → rama de permutación de la v1): media de R neto; t; p de permutación unilateral (H0: media ≤ 0)
     por inversión de signos, 200 000 permutaciones, semilla 20181231. Umbral: p < 0,01 = Bonferroni conservador sobre 5
     hipótesis (confirmación de JARVIS); NO es Holm completo.
  9. Criterio de aprobación v1 (todos): media ≥ +0,05R; p < 0,01; Deflated Sharpe > 0,95; positiva en ≥ 2 de 3 subperíodos
     (2018–19, 2020, 2021–22; < 10 operaciones = no positivo, aclaración 2); positiva sin las 5 mejores operaciones.
     DSR (Bailey y López de Prado) con 18 pruebas = todas las especificaciones preregistradas en la v1 y aclaraciones
     (H1 6, H2 6, H3 4 incl. N=35, H4 1, H5 1); varianza del SR entre pruebas aproximada por la varianza del estimador
     del SR de esta muestra (supuesto declarado).
 10. Potencia (aclaración 3, D.8–9): MDE = (z0,99 + z0,80)·σ_obs/√N con el N y σ observados.
 11. Sensibilidades (se informan TODAS, ninguna reemplaza al principal): N = 35 (con conferencia); entrada 14:45 (mismo
     stop y señal); objetivo 0,5R. Desgloses descriptivos (no filtros): SEP sí/no, 2020, jueves. El desglose por cambio de
     tasa no se calcula porque la lista oficial no tiene esa columna (no se agrega después de ver resultados).
 12. HOLDOUT: falla si alguna fecha está fuera de 2018-01-01…2022-12-31 o si se pide un archivo de 2023 en adelante.

Uso: python3 -I correr_h3.py DUKA_MIN FOMC_CSV CARPETA_SALIDA"""
import sys, os, csv, lzma, struct, math, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
COMISION = 0.06; SLIP_STOP = 0.10; NPERM = 200_000; SEMILLA = 20181231; ALFA = 0.01; N_PRUEBAS_DSR = 18

def ep(d, h, m, tz=NY): return int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp())

def leer(carpeta, lado, d):
    if not (dt.date(2018, 1, 1) <= d <= dt.date(2022, 12, 31)): raise SystemExit(f"HOLDOUT: fecha fuera de 2018–2022: {d}")
    f = os.path.join(carpeta, f"{lado}_{d:%Y%m%d}.bi5")
    if not os.path.exists(f): return None
    x = lzma.decompress(open(f, "rb").read()); base = ep(d, 0, 0, UTC); out = {}
    for i in range(len(x) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", x[i * 24:(i + 1) * 24])
        out[base + t] = (o / 1000, h / 1000, l / 1000, c / 1000, v == 0 and o == c == l == h)
    return out

def operar(d, B, A, h_ent=(14, 30), obj_r=1.0):
    """→ dict con el resultado de un evento (o estado SIN OPERACIÓN / NO EVALUABLE)."""
    S = [ep(d, 14, m) for m in range(30)]; E = ep(d, *h_ent); X = ep(d, 15, 55)
    nec = S + list(range(E, X + 60, 60))
    falt = [m for m in nec if m not in B or m not in A or B[m][4] or A[m][4]]
    if falt: return dict(estado="NO EVALUABLE", motivo=f"{len(falt)} minutos BID/ASK ausentes o de relleno")
    o0, c29 = B[S[0]][0], B[S[-1]][3]; hi = max(B[m][1] for m in S); lo = min(B[m][2] for m in S)
    if c29 == o0: return dict(estado="SIN OPERACIÓN", motivo="impulso 0")
    imp = 1 if c29 > o0 else -1; lado = -imp                     # en contra del impulso
    ent = A[E][0] if lado == 1 else B[E][0]; ent_mid = (A[E][0] + B[E][0]) / 2
    stop = lo if lado == 1 else hi                               # extremo del lado del impulso
    R = (ent - stop) * lado
    if R <= 0: return dict(estado="SIN OPERACIÓN", motivo="stop inválido (entrada del otro lado del stop)")
    obj = ent + lado * obj_r * R
    sal = None; tipo = "tiempo"
    for m in range(E, X, 60):
        P = B[m] if lado == 1 else A[m]                          # precios con los que sale la posición
        o, h, l = P[0], P[1], P[2]
        toca_stop = (l <= stop) if lado == 1 else (h >= stop)
        toca_obj = (h >= obj) if lado == 1 else (l <= obj)
        if toca_stop:                                            # stop primero (incluye el caso de ambos en el minuto)
            sal = min(o, stop) if lado == 1 else max(o, stop); tipo = "stop"; tsal = m; break
        if toca_obj:
            sal = max(o, obj) if lado == 1 else min(o, obj); tipo = "objetivo"; tsal = m; break
    if sal is None: sal = B[X][0] if lado == 1 else A[X][0]; tsal = X
    sal_mid = sal + lado * (A[tsal][0] - B[tsal][0]) / 2         # equivalente MID: medio spread (apertura del minuto de salida)
    r_ejec = (sal - ent) * lado / R
    r_bruto_mid = (sal_mid - ent_mid) * lado / R
    r_com = COMISION / R; r_slip = SLIP_STOP if tipo == "stop" else 0.0
    return dict(estado="OPERACIÓN", motivo="", impulso="arriba" if imp == 1 else "abajo", lado="largo" if lado == 1 else "corto",
                entrada=round(ent, 3), stop=round(stop, 3), objetivo=round(obj, 3), R_usd=round(R, 3), salida=round(sal, 3),
                hora_salida=dt.datetime.fromtimestamp(tsal, NY).strftime("%H:%M"), tipo_salida=tipo,
                spread_entrada_usd=round(A[E][0] - B[E][0], 3),
                r_bruto_mid=round(r_bruto_mid, 4), r_costo_spread=round(r_bruto_mid - r_ejec, 4),
                r_comision=round(r_com, 4), r_slippage=round(r_slip, 4), r_neto=round(r_ejec - r_com - r_slip, 4))

def p_perm(x, rng):
    x = np.asarray(x); obs = x.mean(); hits = 0; tanda = 20_000
    for _ in range(NPERM // tanda):
        s = rng.choice((-1.0, 1.0), size=(tanda, len(x))); hits += int(((s * np.abs(x)).mean(axis=1) >= obs - 1e-12).sum())
    return (hits + 1) / (NPERM + 1)

def dsr(x, n_pruebas):
    x = np.asarray(x); T = len(x); sd = x.std(ddof=1)
    if sd == 0 or T < 3: return float("nan")
    sr = x.mean() / sd; g3 = float(((x - x.mean()) ** 3).mean() / x.std() ** 3); g4 = float(((x - x.mean()) ** 4).mean() / x.std() ** 4)
    var_sr = (1 - g3 * sr + (g4 - 1) / 4 * sr ** 2) / (T - 1)
    from statistics import NormalDist
    Z = NormalDist().inv_cdf; e = math.e; gam = 0.5772156649
    sr0 = math.sqrt(var_sr) * ((1 - gam) * Z(1 - 1 / n_pruebas) + gam * Z(1 - 1 / (n_pruebas * e)))
    return NormalDist().cdf((sr - sr0) / math.sqrt(var_sr))

def resumen(nom, filas, rng, completo):
    r = [f["r_neto"] for f in filas if f["estado"] == "OPERACIÓN"]; n = len(r)
    print(f"\n== {nom} ==  eventos {len(filas)} · operaciones {n} · sin operación {sum(f['estado'] == 'SIN OPERACIÓN' for f in filas)}"
          f" · no evaluables {sum(f['estado'] == 'NO EVALUABLE' for f in filas)}")
    if n < 2: print("   N insuficiente"); return
    x = np.array(r); m = x.mean(); sd = x.std(ddof=1); t = m / (sd / math.sqrt(n))
    op = [f for f in filas if f["estado"] == "OPERACIÓN"]
    print(f"   R neto medio {m:+.4f} · σ {sd:.4f} · t {t:+.2f} · mediana {np.median(x):+.4f} · ganadoras {np.mean(x > 0) * 100:.1f} %")
    print(f"   R bruto MID medio {np.mean([f['r_bruto_mid'] for f in op]):+.4f} · costo spread {np.mean([f['r_costo_spread'] for f in op]):.4f}"
          f" · comisión {np.mean([f['r_comision'] for f in op]):.4f} · slippage {np.mean([f['r_slippage'] for f in op]):.4f}"
          f" · spread de entrada mediano {np.median([f['spread_entrada_usd'] for f in op]):.3f} USD")
    print(f"   salidas: {dict((k, sum(f['tipo_salida'] == k for f in op)) for k in ('objetivo', 'stop', 'tiempo'))}")
    if not completo: return
    p = p_perm(x, rng); d = dsr(x, N_PRUEBAS_DSR)
    sub = {"2018–19": [f["r_neto"] for f in op if f["anio"] <= 2019], "2020": [f["r_neto"] for f in op if f["anio"] == 2020],
           "2021–22": [f["r_neto"] for f in op if f["anio"] >= 2021]}
    pos = {k: (len(v) >= 10 and np.mean(v) > 0) for k, v in sub.items()}
    sin5 = np.sort(x)[:-5].mean() if n > 5 else float("nan")
    print(f"   p de permutación unilateral {p:.5f} (Bonferroni conservador: umbral {ALFA}) · Deflated Sharpe {d:.3f} ({N_PRUEBAS_DSR} pruebas)")
    for k, v in sub.items(): print(f"   subperíodo {k}: N {len(v)} · media {np.mean(v) if v else float('nan'):+.4f} · cuenta como positivo: {'sí' if pos[k] else 'no'}")
    print(f"   sin las 5 mejores: media {sin5:+.4f}")
    mde = (2.3263 + 0.8416) * sd / math.sqrt(n)
    print(f"   potencia: MDE 80 % (α = 0,01) con σ observado y N = {n}: {mde:.3f}R. Un nulo no descarta efectos menores.")
    crit = {k: bool(v) for k, v in dict(media_ge_005=m >= 0.05, p_lt_001=p < ALFA, dsr_gt_095=d > 0.95,
                                         subperiodos_2de3=sum(pos.values()) >= 2, sin5_positiva=sin5 > 0).items()}
    print(f"   CRITERIOS v1: {crit}")
    print(f"   VEREDICTO: {'APRUEBA' if all(crit.values()) else 'NO APRUEBA'}")

if __name__ == "__main__":
    DK, FO, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(SEMILLA)
    reu = [r for r in csv.DictReader(open(FO)) if r["tipo"] == "programada" and r["incluida_H3_principal"] == "si"]
    assert len(reu) == 39, len(reu)
    filas = {"principal": [], "entrada_1445": [], "objetivo_05R": []}
    for r in reu:
        d = dt.date.fromisoformat(r["fecha"]); B = leer(DK, "BID", d); A = leer(DK, "ASK", d)
        base = dict(fecha=r["fecha"], anio=d.year, conferencia=r["conferencia"], SEP=r["SEP"], dia_semana=r["dia_semana"])
        for k, kw in (("principal", {}), ("entrada_1445", dict(h_ent=(14, 45))), ("objetivo_05R", dict(obj_r=0.5))):
            res = dict(estado="NO EVALUABLE", motivo="falta archivo") if B is None or A is None else operar(d, B, A, **kw)
            filas[k].append({**base, **res})
    campos = ["fecha", "anio", "conferencia", "SEP", "dia_semana", "estado", "motivo", "impulso", "lado", "entrada", "stop", "objetivo",
              "R_usd", "salida", "hora_salida", "tipo_salida", "spread_entrada_usd", "r_bruto_mid", "r_costo_spread", "r_comision",
              "r_slippage", "r_neto"]
    for k, L in filas.items():
        with open(os.path.join(OUT, f"h3_eventos_{k}.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=campos, restval=""); w.writeheader(); w.writerows(L)
    print(f"H3 FOMC · generado {dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC · Dukascopy M1 BID/ASK · 2018–2022 · holdout 2025+ sin tocar")
    resumen("PRINCIPAL (N = 39, regla literal v1)", filas["principal"], rng, True)
    resumen("SENSIBILIDAD N = 35 (con conferencia) — no reemplaza al principal", [f for f in filas["principal"] if f["conferencia"] == "si"], rng, True)
    resumen("SENSIBILIDAD entrada 14:45", filas["entrada_1445"], rng, False)
    resumen("SENSIBILIDAD objetivo 0,5R", filas["objetivo_05R"], rng, False)
    P = filas["principal"]
    for nom, f in (("con SEP", lambda z: z["SEP"] == "si"), ("sin SEP", lambda z: z["SEP"] == "no"), ("2020", lambda z: z["anio"] == 2020),
                   ("jueves", lambda z: z["dia_semana"] == "Thu")):
        resumen(f"DESGLOSE DESCRIPTIVO {nom}", [z for z in P if f(z)], rng, False)
    print("\nTodos los eventos, uno por uno: h3_eventos_principal.csv (y los de cada sensibilidad).\nFIN")
