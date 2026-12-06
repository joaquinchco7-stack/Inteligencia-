"""H3 — FOMC: reversión del primer impulso durante la conferencia. Ejecución CONFIRMATORIA, VERSIÓN 4 DEL SCRIPT.
Fuentes: v1 `PREREGISTRO_H1_H5.md` (sha256 343eeb10…), aclaraciones 1 (A), 2 (subperíodos), 3 (D) y 4 (costos), y
decisiones de JARVIS rondas 6, 7 y 8. Las versiones 1 (`correr_h3.py`, 5a120bd3…), 2 (`correr_h3_v2.py`, 4e4183be…) y
3 (`correr_h3_v3.py`, f5117566…) quedan archivadas e intactas; NINGUNA se ejecutó con datos reales.

QUÉ CAMBIA RESPECTO DE LA v3 (autorización limitada de JARVIS, ronda 8; antes de correr). ÚNICO CAMBIO: en la v3 el corte
por NO EVALUABLE ocurría dentro de estadistica(), después de que informe() imprimiera la descomposición de costos y las
salidas del análisis principal, y con los CSV ya escritos. La v4 agrega verificar_integridad(), que revisa las TRES
variantes evaluadas (principal, entrada 14:45, objetivo 0,5R; la sensibilidad N = 35 es un subconjunto de la principal)
inmediatamente después de evaluarlas, y detiene el proceso ANTES de escribir cualquier archivo o imprimir cualquier
resultado. Señales, entradas, stops, objetivos, salidas, ejecución BID/ASK, costos, eventos, estadística, escenarios y
parámetros: idénticos a la v3. NO TRADE sigue siendo solo impulso 0 o stop inválido; un dato incompleto nunca es 0R.

QUÉ CAMBIA RESPECTO DE LA v2 DEL SCRIPT (antes de correr; motivo: la autorización de JARVIS, punto 2, no coincidía con la v2):
  - Las reuniones sin operación por condiciones predefinidas (impulso 0 o stop inválido) se registran como NO TRADE y
    aportan R = 0 a la estrategia. La media, σ, t, permutación, DSR, MDE y "sin las 5 mejores" se calculan sobre las
    39 reuniones (35 en la sensibilidad), no solo sobre las operadas. La v2 las excluía del denominador.
  - Subperíodos: la media se calcula sobre todas las reuniones del subperíodo (NO TRADE = 0); la regla de la aclaración 2
    (< 10 operaciones = no positivo) se sigue aplicando al número de OPERACIONES.
  - Si alguna reunión del análisis principal queda NO EVALUABLE (datos), el script se detiene: no hay imputación.
  - Imprime el sha256 de cada archivo de datos leído y uno combinado.
  - Documenta el origen del 9,4 % del escenario C (sin cambiar el valor).
REGISTRADO CON HASH ANTES DE CORRERLO. Solo se corre con autorización expresa de JARVIS, UNA vez, sobre las 39 reuniones.

QUÉ CAMBIA RESPECTO DE LA v1 DEL SCRIPT: solo la contabilidad de costos y su informe (escenarios A/B/C, descomposición
del resultado, comisión por cantidad operada) y la documentación estadística. NO cambian la señal, la entrada, el stop,
el objetivo, los horarios, la muestra, el riesgo ni el contraste.

REGLA (literal v1): señal = dirección del oro entre 14:00 y 14:29 NY (cierre del minuto 14:29 contra apertura de 14:00).
  Entrada a la apertura de 14:30 EN CONTRA. Stop = extremo del rango 14:00–14:29 del lado del impulso. Objetivo 1R.
  Salida forzada 15:55. Sin reuniones de emergencia.

IMPLEMENTACIÓN (aceptada por JARVIS en la ronda 6; igual que la v1 del script):
  1. Gráfico = BID de Dukascopy M1: señal y rango 14:00–14:29 en BID.
  2. Compra a ASK y cierra a BID; vende a BID y cierra a ASK. Disparo estilo MT5: largo → stop si BID low ≤ stop, objetivo
     si BID high ≥ objetivo; corto → stop si ASK high ≥ stop, objetivo si ASK low ≤ objetivo.
     Si el minuto ABRE más allá del nivel, se llena a la apertura.
  3. Stop primero si stop y objetivo se alcanzan en el mismo minuto (sin ticks).
  4. Salida forzada a la apertura del minuto 15:55.
  5. R_usd = |entrada ejecutada − stop|. Impulso 0 o R_usd ≤ 0 → NO TRADE (0R, se informa).
  6. Faltante o relleno en algún minuto necesario → NO EVALUABLE (se informa). Nada se interpola.

CONTABILIDAD (cada componente en R; el spread se cuenta UNA sola vez):
  nivel nominal de salida = stop u objetivo (si se tocó dentro del minuto) o apertura de 15:55.
  r_bruto_mid   = (nominal_mid − entrada_mid)·lado/R_usd, con entrada_mid = (ASK+BID)/2 de la apertura de 14:30 y
                  nominal_mid = nominal + lado·spread_salida/2 (spread de la APERTURA del minuto de salida: el spread en el
                  instante exacto del disparo no es observable en M1; supuesto declarado).
  r_spread      = (spread_entrada/2 + spread_salida/2)/R_usd   (= costo de cruzar BID/ASK al entrar y al salir)
  r_hueco       = (nominal − ejecutado)·lado/R_usd  (slippage OBSERVADO en M1 cuando el minuto abre más allá del nivel;
                  > 0 es costo; en un objetivo con hueco es < 0, mejora)
  r_ejecutable  = (ejecutado − entrada)·lado/R_usd = r_bruto_mid − r_spread − r_hueco   (identidad exacta, se verifica)
  r_comision    = comisión_total / riesgo_usd. Tamaño: riesgo_usd = 1 % del saldo; onzas = riesgo_usd / R_usd;
                  comisión_total = 0,06 USD × onzas (ida y vuelta; = 6 USD por lote de 100 oz). En R da 0,06/R_usd, sin
                  depender del saldo ni del tamaño. Convención de la v1 ("comisión 0,06 USD (oro)"); NO verificada contra la
                  tabla de comisiones de FundedNext. Se informa aparte, como dato, el efecto de una comisión doble.
                  Sin redondeo a 0,01 lote (riesgo exactamente 1 %, como en la v1).
  r_estres      = slippage de estrés según el escenario (solo en salidas por stop).
  r_neto        = r_ejecutable − r_comision − r_estres.

ESCENARIOS DE SLIPPAGE (aclaración 4; se informan los TRES con la misma estadística):
  A. BASE: sin estrés adicional (r_estres = 0). El slippage observable en M1 (huecos de apertura) ya está en r_hueco.
     Componente NO observable: slippage dentro del minuto, rechazos y recotizaciones (requiere historial de órdenes).
  B. ESTRÉS MODERADO: +0,10R en cada salida por stop (costo de la v1).
  C. ESTRÉS DE COLA, basado en la única distribución empírica disponible: auditoría del simulador v2, feed FundedNext
     2024 (informe D6, 2.3): 0 huecos en 301 stops activados (77 en ventana H3, 8 FOMC; 224 en CPI/NFP), 32 días.
     Esa distribución es degenerada en 0 y NO mide la cola; tampoco es una medición específica de FOMC 2018–2022.
     Se usa su cota superior al 95 % (9,4 % por día) como probabilidad de un evento de cola, con severidad fija.
     ORIGEN DEL 9,4 %: denominador = 32 días de evento de 2024 (24 CPI/NFP + 8 FOMC), 0 días con hueco; método = "regla
     del tres" (3/32 = 9,4 %), aproximación de la cota unilateral al 95 % de una binomial con 0 éxitos (la exacta da
     1 − 0,05^(1/32) = 8,9 %). Es una COTA CONVENCIONAL de lo que 32 días no permiten descartar, NO una probabilidad
     empírica validada ni específica de FOMC. Se aplica por salida por stop (≤ 1 por reunión).
       C1: severidad 1R → +0,094R en cada salida por stop;   C2: severidad 4R → +0,376R en cada salida por stop.
     (4R = umbral más alto evaluado en 2.3 sin ningún caso.) Valores esperados deterministas: no se sortea nada.
  VEREDICTO DE APROBACIÓN: se calcula con el escenario B (costo literal de la v1), fijado ANTES de correr y pendiente de
  confirmación de JARVIS. A y C son informativos. Nunca se elige el escenario según el resultado.

ESTADÍSTICA:
  - Unidad: la reunión FOMC. Principal N = 39; sensibilidad N = 35 (con conferencia), que no reemplaza al principal.
  - Contraste unilateral preespecificado, H0: media de r_neto ≤ 0.
  - p de permutación por inversión de signo, 200 000 permutaciones, semilla 20181231.
    SUPUESTOS: (i) bajo H0 la distribución de r_neto de cada reunión es simétrica alrededor de 0; (ii) las reuniones son
    independientes, de modo que los signos son intercambiables (exchangeable). Con salidas acotadas (stop ≈ −1R,
    objetivo +1R, costos asimétricos) la simetría es un SUPUESTO, no un hecho; se informa también el t de una muestra.
  - Se informa el p original y la decisión con Bonferroni conservador (α = 0,05/5 = 0,01). NO es Holm completo.
  - DSR (18 pruebas = todas las especificaciones preregistradas) es COMPLEMENTARIO: no sustituye al contraste principal.
  - Criterio de aprobación v1 (todos): media ≥ +0,05R; p < 0,01; DSR > 0,95; positiva en ≥ 2 de 3 subperíodos
    (< 10 operaciones = no positivo); positiva sin las 5 mejores.
  - Potencia: MDE = (z0,99 + z0,80)·σ_obs/√N.
  - Sensibilidades v1 (todas informadas, con escenario B): N = 35, entrada 14:45, objetivo 0,5R. Desgloses descriptivos:
    SEP, 2020, jueves.
HOLDOUT: falla si alguna fecha está fuera de 2018-01-01…2022-12-31 (nunca abre un archivo de otro año).

Uso: python3 -I correr_h3_v4.py DUKA_MIN FOMC_CSV CARPETA_SALIDA"""
import sys, os, csv, lzma, struct, math, hashlib, datetime as dt
from statistics import NormalDist
from zoneinfo import ZoneInfo
import numpy as np

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
SALDO = 100_000.0; RIESGO = 0.01; COMISION_OZ = 0.06
ESTRES = {"A": 0.0, "B": 0.10, "C1": 0.094 * 1.0, "C2": 0.094 * 4.0}; ESC_VEREDICTO = "B"
NPERM = 200_000; SEMILLA = 20181231; ALFA = 0.01; N_PRUEBAS_DSR = 18
DESDE, HASTA = dt.date(2018, 1, 1), dt.date(2022, 12, 31); HASHES = {}

def ep(d, h, m, tz=NY): return int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp())

def control_holdout(d):
    if not (DESDE <= d <= HASTA): raise SystemExit(f"HOLDOUT: fecha fuera de 2018–2022: {d}")

def leer(carpeta, lado, d):
    control_holdout(d)
    f = os.path.join(carpeta, f"{lado}_{d:%Y%m%d}.bi5")
    if not os.path.exists(f): return None
    raw = open(f, "rb").read(); HASHES[os.path.basename(f)] = hashlib.sha256(raw).hexdigest()
    x = lzma.decompress(raw); base = ep(d, 0, 0, UTC); out = {}
    for i in range(len(x) // 24):
        t, o, c, l, h, v = struct.unpack(">5if", x[i * 24:(i + 1) * 24])
        out[base + t] = (o / 1000, h / 1000, l / 1000, c / 1000, v == 0 and o == c == l == h)
    return out

def comision_r(R_usd, saldo=SALDO, comision_oz=COMISION_OZ):
    riesgo_usd = saldo * RIESGO; onzas = riesgo_usd / R_usd
    return comision_oz * onzas / riesgo_usd

def operar(d, B, A, h_ent=(14, 30), obj_r=1.0):
    """B y A: dict epoch → (o, h, l, c, relleno). Devuelve la operación con su contabilidad completa."""
    S = [ep(d, 14, m) for m in range(30)]; E = ep(d, *h_ent); X = ep(d, 15, 55)
    nec = S + list(range(E, X + 60, 60))
    falt = [m for m in nec if m not in B or m not in A or B[m][4] or A[m][4]]
    if falt: return dict(estado="NO EVALUABLE", motivo=f"{len(falt)} minutos BID/ASK ausentes o de relleno")
    o0, c29 = B[S[0]][0], B[S[-1]][3]; hi = max(B[m][1] for m in S); lo = min(B[m][2] for m in S)
    if c29 == o0: return dict(estado="NO TRADE", motivo="impulso 0")
    imp = 1 if c29 > o0 else -1; lado = -imp
    ent = A[E][0] if lado == 1 else B[E][0]; sp_e = A[E][0] - B[E][0]; ent_mid = (A[E][0] + B[E][0]) / 2
    stop = lo if lado == 1 else hi
    R = (ent - stop) * lado
    if R <= 0: return dict(estado="NO TRADE", motivo="stop inválido (entrada del otro lado del stop)")
    obj = ent + lado * obj_r * R
    tipo = "tiempo"; tsal = X; nominal = ejec = (B[X][0] if lado == 1 else A[X][0])
    for m in range(E, X, 60):
        P = B[m] if lado == 1 else A[m]; o, h, l = P[0], P[1], P[2]
        toca_stop = (l <= stop) if lado == 1 else (h >= stop)
        toca_obj = (h >= obj) if lado == 1 else (l <= obj)
        if toca_stop:
            nominal = stop; ejec = min(o, stop) if lado == 1 else max(o, stop); tipo = "stop"; tsal = m; break
        if toca_obj:
            nominal = obj; ejec = max(o, obj) if lado == 1 else min(o, obj); tipo = "objetivo"; tsal = m; break
    sp_x = A[tsal][0] - B[tsal][0]; nominal_mid = nominal + lado * sp_x / 2
    r_bruto_mid = (nominal_mid - ent_mid) * lado / R
    r_spread = (sp_e / 2 + sp_x / 2) / R
    r_hueco = (nominal - ejec) * lado / R
    r_ejec = (ejec - ent) * lado / R
    assert abs(r_bruto_mid - r_spread - r_hueco - r_ejec) < 1e-9, "identidad contable rota"
    r_com = comision_r(R)
    out = dict(estado="OPERACIÓN", motivo="", impulso="arriba" if imp == 1 else "abajo", lado="largo" if lado == 1 else "corto",
               entrada=ent, stop=stop, objetivo=obj, R_usd=R, nominal_salida=nominal,          # precisión completa; el CSV redondea
               salida=ejec, hora_salida=dt.datetime.fromtimestamp(tsal, NY).strftime("%H:%M"), tipo_salida=tipo,
               spread_entrada_usd=sp_e, spread_salida_usd=sp_x, onzas_1pct=SALDO * RIESGO / R,
               comision_usd=COMISION_OZ * SALDO * RIESGO / R,
               r_bruto_mid=r_bruto_mid, r_spread=r_spread, r_hueco=r_hueco, r_ejecutable=r_ejec, r_comision=r_com)
    for k, v in ESTRES.items():
        out[f"r_estres_{k}"] = v if tipo == "stop" else 0.0
        out[f"r_neto_{k}"] = r_ejec - r_com - out[f"r_estres_{k}"]
    return out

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
    Z = NormalDist().inv_cdf; gam = 0.5772156649
    sr0 = math.sqrt(var_sr) * ((1 - gam) * Z(1 - 1 / n_pruebas) + gam * Z(1 - 1 / (n_pruebas * math.e)))
    return NormalDist().cdf((sr - sr0) / math.sqrt(var_sr))

def verificar_integridad(filas):
    """filas: dict variante → lista de reuniones evaluadas. Si alguna es NO EVALUABLE, se detiene sin producir nada."""
    noev = [(k, f["fecha"], f["motivo"]) for k, L in filas.items() for f in L if f["estado"] == "NO EVALUABLE"]
    if noev: raise SystemExit(f"INTEGRIDAD: reuniones NO EVALUABLES {noev}. Se detiene sin escribir ni imprimir resultados.")

def val(f, col): return f[col] if f["estado"] == "OPERACIÓN" else 0.0          # NO TRADE aporta 0R

def estadistica(filas, col, rng):
    if any(f["estado"] == "NO EVALUABLE" for f in filas): raise SystemExit("INTEGRIDAD: hay reuniones NO EVALUABLES")
    op = [f for f in filas if f["estado"] == "OPERACIÓN"]; x = np.array([val(f, col) for f in filas]); n = len(x)
    if len(op) < 2: return None
    m = x.mean(); sd = x.std(ddof=1); t = m / (sd / math.sqrt(n)); p = p_perm(x, rng); d = dsr(x, N_PRUEBAS_DSR)
    grupos = {"2018–19": lambda a: a <= 2019, "2020": lambda a: a == 2020, "2021–22": lambda a: a >= 2021}
    sub = {k: [val(f, col) for f in filas if g(f["anio"])] for k, g in grupos.items()}
    nop = {k: sum(1 for f in op if g(f["anio"])) for k, g in grupos.items()}
    pos = {k: bool(nop[k] >= 10 and np.mean(sub[k]) > 0) for k in sub}
    sin5 = float(np.sort(x)[:-5].mean()) if n > 5 else float("nan")
    crit = dict(media_ge_005=bool(m >= 0.05), p_lt_001=bool(p < ALFA), dsr_gt_095=bool(d > 0.95),
                subperiodos_2de3=bool(sum(pos.values()) >= 2), sin5_positiva=bool(sin5 > 0))
    return dict(n=n, n_op=len(op), nop=nop, media=m, sd=sd, t=t, p=p, dsr=d, sub=sub, pos=pos, sin5=sin5, mde=(2.3263 + 0.8416) * sd / math.sqrt(n),
                crit=crit, aprueba=all(crit.values()))

def informe(nom, filas, rng, escenarios=("A", "B", "C1", "C2"), veredicto=True):
    op = [f for f in filas if f["estado"] == "OPERACIÓN"]
    print(f"\n== {nom} ==  reuniones {len(filas)} · operaciones {len(op)} · NO TRADE (0R) {sum(f['estado'] == 'NO TRADE' for f in filas)}"
          f" · no evaluables {sum(f['estado'] == 'NO EVALUABLE' for f in filas)}")
    if len(op) < 2: print("   N insuficiente"); return
    mm = lambda k: np.mean([f[k] for f in op])                  # descomposición: media por OPERACIÓN
    print(f"   DESCOMPOSICIÓN (media en R): bruto MID {mm('r_bruto_mid'):+.4f} − spread {mm('r_spread'):.4f} − hueco observado {mm('r_hueco'):+.4f}"
          f" = ejecutable {mm('r_ejecutable'):+.4f} · comisión {mm('r_comision'):.4f} (×2 sería {2 * mm('r_comision'):.4f})")
    print(f"   salidas: {dict((k, sum(f['tipo_salida'] == k for f in op)) for k in ('objetivo', 'stop', 'tiempo'))} · "
          f"spread entrada mediano {np.median([f['spread_entrada_usd'] for f in op]):.3f} USD · R_usd mediano {np.median([f['R_usd'] for f in op]):.3f}")
    for e in escenarios:
        s = estadistica(filas, f"r_neto_{e}", rng)
        if s is None: print(f"   [{e}] N insuficiente"); continue
        etiqueta = "VEREDICTO" if (e == ESC_VEREDICTO and veredicto) else "informativo"
        print(f"   [{e}] estrés {mm(f'r_estres_{e}'):.4f} · R neto medio por reunión (N {s['n']}, NO TRADE = 0) {s['media']:+.4f} · σ {s['sd']:.4f} · t {s['t']:+.2f} · "
              f"p perm. {s['p']:.5f} (Bonferroni conservador α {ALFA}) · DSR {s['dsr']:.3f} (complementario) · ({etiqueta})")
        if e == ESC_VEREDICTO:
            for k, v in s["sub"].items():
                print(f"       subperíodo {k}: reuniones {len(v)} · operaciones {s['nop'][k]} · media por reunión {np.mean(v) if v else float('nan'):+.4f} · positivo: {'sí' if s['pos'][k] else 'no'}")
            print(f"       sin las 5 mejores {s['sin5']:+.4f} · MDE 80 % (α 0,01, σ obs.) {s['mde']:.3f}R · criterios {s['crit']}")
            if veredicto: print(f"       VEREDICTO v1 (escenario {ESC_VEREDICTO}): {'APRUEBA' if s['aprueba'] else 'NO APRUEBA'}")

if __name__ == "__main__":
    DK, FO, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(SEMILLA)
    reu = [r for r in csv.DictReader(open(FO)) if r["tipo"] == "programada" and r["incluida_H3_principal"] == "si"]
    assert len(reu) == 39, len(reu)
    for r in reu: control_holdout(dt.date.fromisoformat(r["fecha"]))
    filas = {"principal": [], "entrada_1445": [], "objetivo_05R": []}
    for r in reu:
        d = dt.date.fromisoformat(r["fecha"]); B = leer(DK, "BID", d); A = leer(DK, "ASK", d)
        base = dict(fecha=r["fecha"], anio=d.year, conferencia=r["conferencia"], SEP=r["SEP"], dia_semana=r["dia_semana"])
        for k, kw in (("principal", {}), ("entrada_1445", dict(h_ent=(14, 45))), ("objetivo_05R", dict(obj_r=0.5))):
            res = dict(estado="NO EVALUABLE", motivo="falta archivo") if B is None or A is None else operar(d, B, A, **kw)
            filas[k].append({**base, **res})
    campos = ["fecha", "anio", "conferencia", "SEP", "dia_semana", "estado", "motivo", "impulso", "lado", "entrada", "stop", "objetivo",
              "R_usd", "nominal_salida", "salida", "hora_salida", "tipo_salida", "spread_entrada_usd", "spread_salida_usd", "onzas_1pct",
              "comision_usd", "r_bruto_mid", "r_spread", "r_hueco", "r_ejecutable", "r_comision"] + \
             [f"r_estres_{k}" for k in ESTRES] + [f"r_neto_{k}" for k in ESTRES]
    verificar_integridad(filas)                                   # ANTES de cualquier escritura o impresión
    for k, L in filas.items():
        with open(os.path.join(OUT, f"h3_eventos_{k}.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=campos, restval=""); w.writeheader()
            w.writerows([{c: (round(v, 5) if isinstance(v, float) else v) for c, v in f.items()} for f in L])
    print(f"H3 FOMC (script v4) · generado {dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC · Dukascopy M1 BID/ASK · 2018–2022 · holdout 2025+ sin tocar")
    print(f"Veredicto con el escenario {ESC_VEREDICTO} (fijado antes de correr). A, C1 y C2: informativos.")
    informe("PRINCIPAL (N = 39, regla literal v1)", filas["principal"], rng)
    informe("SENSIBILIDAD N = 35 (con conferencia) — no reemplaza al principal", [f for f in filas["principal"] if f["conferencia"] == "si"], rng, veredicto=False)
    informe("SENSIBILIDAD entrada 14:45", filas["entrada_1445"], rng, ("B",), veredicto=False)
    informe("SENSIBILIDAD objetivo 0,5R", filas["objetivo_05R"], rng, ("B",), veredicto=False)
    P = filas["principal"]
    for nom, f in (("con SEP", lambda z: z["SEP"] == "si"), ("sin SEP", lambda z: z["SEP"] == "no"), ("2020", lambda z: z["anio"] == 2020),
                   ("jueves", lambda z: z["dia_semana"] == "Thu")):
        informe(f"DESGLOSE DESCRIPTIVO {nom}", [z for z in P if f(z)], rng, ("B",), veredicto=False)
    print(f"\nDATOS LEÍDOS: {len(HASHES)} archivos · sha256 combinado (nombre:hash ordenados) "
          f"{hashlib.sha256(''.join(f'{k}:{v}\n' for k, v in sorted(HASHES.items())).encode()).hexdigest()}")
    with open(os.path.join(OUT, "sha256_datos.txt"), "w") as fh: fh.writelines(f"{v}  {k}\n" for k, v in sorted(HASHES.items()))
    print("\nTodos los eventos, uno por uno (incluidos los NO TRADE): h3_eventos_principal.csv y los de cada sensibilidad.\nFIN")
