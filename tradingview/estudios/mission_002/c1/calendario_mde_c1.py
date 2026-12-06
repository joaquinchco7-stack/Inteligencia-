"""MISSION_002 / C1 — calendario de fin de mes y potencia teórica (MDE). NO USA NI DESCARGA PRECIOS.

Genera:
  calendario_c1.csv : para cada mes 2003-05..2015-12, el último día hábil de Londres (T), el anterior (T-1),
                      el bloque temporal y las marcas de ambigüedad de calendario.
  mde_c1.txt        : MDE teórico por bloque, con supuestos explícitos y sensibilidad.
Uso: python3 -I calendario_mde_c1.py CARPETA_SALIDA
"""
import sys, os, math, datetime as dt, statistics

D = dt.date
# --- feriados bancarios de Inglaterra y Gales (reglas + excepciones documentadas), 2003-2015 ---------------
def pascua(y):                                   # algoritmo anónimo gregoriano (Meeus/Jones/Butcher)
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31; dia = ((h + l - 7 * m + 114) % 31) + 1
    return D(y, mes, dia)

def primer_lunes(y, m):
    d = D(y, m, 1)
    return d + dt.timedelta(days=(0 - d.weekday()) % 7)

def ultimo_lunes(y, m):
    d = (D(y, m + 1, 1) if m < 12 else D(y + 1, 1, 1)) - dt.timedelta(days=1)
    return d - dt.timedelta(days=d.weekday())

def feriados_uk(y):
    f = set()
    ny = D(y, 1, 1)
    f.add(ny if ny.weekday() < 5 else ny + dt.timedelta(days=7 - ny.weekday()))
    p = pascua(y); f |= {p - dt.timedelta(days=2), p + dt.timedelta(days=1)}
    f.add(primer_lunes(y, 5))
    f.add(D(2012, 6, 4) if y == 2012 else ultimo_lunes(y, 5))            # 2012: Spring BH movido al 4 de junio
    if y == 2012: f.add(D(2012, 6, 5))                                     # Diamond Jubilee
    if y == 2011: f.add(D(2011, 4, 29))                                    # Royal Wedding
    f.add(ultimo_lunes(y, 8))
    nav, box = D(y, 12, 25), D(y, 12, 26)
    if nav.weekday() == 5: f |= {D(y, 12, 27), D(y, 12, 28)}              # sáb/dom -> lun/mar
    elif nav.weekday() == 6: f |= {D(y, 12, 26), D(y, 12, 27)}            # dom/lun -> lun(26)/mar(27)
    elif box.weekday() == 5: f |= {nav, D(y, 12, 28)}                     # vie/sáb -> vie/lun
    else: f |= {nav, box}
    return f

def feriados_nyse_fin_de_mes(y):
    """Solo los cierres de NYSE que pueden caer en el último día hábil del mes: Viernes Santo y Memorial Day."""
    p = pascua(y)
    return {p - dt.timedelta(days=2), ultimo_lunes(y, 5)}

def habil_uk(d): return d.weekday() < 5 and d not in feriados_uk(d.year)

def ultimo_habil(y, m, habil):
    d = (D(y, m + 1, 1) if m < 12 else D(y + 1, 1, 1)) - dt.timedelta(days=1)
    while not habil(d): d -= dt.timedelta(days=1)
    return d

def habil_anterior(d, habil):
    d -= dt.timedelta(days=1)
    while not habil(d): d -= dt.timedelta(days=1)
    return d

# --- bloques temporales (por fecha T) ----------------------------------------------------------------------
INICIO_DATOS = D(2003, 5, 5)          # GBPUSD Dukascopy declarado 2003-05-05 (EURUSD 2003-05-04 21:00): primer fin de mes cubierto = mayo 2003
BLOQUES = [  # (código, desde, hasta, descripción)
    ("B0_previo_literatura", D(2003, 5, 1), D(2004, 3, 31), "anterior a la muestra de Melvin y Prins (empieza 2004-04-28)"),
    ("B1_muestra_literatura", D(2004, 4, 1), D(2013, 12, 31), "estudiado por Melvin y Prins (WP 2004-04..2012-12; publicado 2004-2013)"),
    ("B2_post_publicacion_pre_reforma", D(2014, 1, 1), D(2015, 2, 14), "posterior a la muestra publicada, ventana del fix de 1 min"),
    ("B3_post_reforma", D(2015, 2, 15), D(2015, 12, 31), "fix con ventana de 5 min (desde 2015-02-15); 2016+ PROHIBIDO"),
]
def bloque(t):
    for c, a, b, _ in BLOQUES:
        if a <= t <= b: return c
    raise ValueError(t)

def calendario():
    filas = []
    y, m = 2003, 5
    while (y, m) <= (2015, 12):
        t = ultimo_habil(y, m, habil_uk)
        t1 = habil_anterior(t, habil_uk)
        t_semana = ultimo_habil(y, m, lambda d: d.weekday() < 5)
        t_nyse = ultimo_habil(y, m, lambda d: d.weekday() < 5 and d not in feriados_nyse_fin_de_mes(d.year))
        marcas = []
        if t != t_semana: marcas.append(f"ultimo_dia_semana_{t_semana}_es_feriado_UK")
        if t_nyse != t: marcas.append(f"ultimo_habil_NYSE_{t_nyse}")
        if t in feriados_nyse_fin_de_mes(t.year): marcas.append("T_es_feriado_NYSE")
        if m == 12: marcas.append("diciembre_liquidez_baja")
        if (y, m) == (2013, 6): marcas.append("informe_Bloomberg_2013-06-12_sobre_manipulacion_del_fix")
        if (y, m) == (2015, 2): marcas.append("primer_fin_de_mes_con_ventana_5min")
        filas.append(dict(mes=f"{y}-{m:02d}", T=t.isoformat(), T_menos_1=t1.isoformat(), dia_semana_T=t.strftime("%a"),
                          bloque=bloque(t), marcas=";".join(marcas)))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return filas

# --- potencia teórica ----------------------------------------------------------------------------------------
def z(p): return statistics.NormalDist().inv_cdf(p)

def mde_rho(n_ef, alfa_una_cola, potencia):
    """MDE en unidades de correlación (Fisher z), prueba de una cola."""
    if n_ef <= 3: return float("nan")
    return math.tanh((z(1 - alfa_una_cola) + z(potencia)) / math.sqrt(n_ef - 3))

def n_efectivo(meses, rho_pares):
    """Dos pares con correlación rho_pares entre sus observaciones: N_ef = 2M / (1 + rho) (Kish, diseño simétrico)."""
    return 2 * meses / (1 + rho_pares)

R2_LIT = 0.03                         # Melvin y Prins (2013, WP), ec. (4), panel de 10 monedas, demeaned
RHO_LIT = math.sqrt(R2_LIT)           # |rho| ≈ 0.173
BETA_LIT = -0.0142                    # 10 % de suba accionaria relativa -> 14 pb de depreciación en la hora previa al fix
ALFA, POT = 0.01, 0.80                # estándar del proyecto: alfa 0,01 (una cola, una sola prueba primaria), potencia 80 %
CONTRACCIONES = [(1.00, "efecto publicado sin contraer"), (0.74, "−26 % (McLean y Pontiff 2016, fuera de muestra)"),
                 (0.42, "−58 % (McLean y Pontiff 2016, post-publicación)")]
RHO_PARES = [0.5, 0.7, 0.8]           # supuesto: correlación entre las observaciones EURUSD y GBPUSD (no estimada con datos)

def informe_mde(filas):
    cuenta = {c: sum(1 for f in filas if f["bloque"] == c) for c, *_ in BLOQUES}
    grupos = [("independiente de la literatura (B0+B2+B3)", cuenta["B0_previo_literatura"] + cuenta["B2_post_publicacion_pre_reforma"] + cuenta["B3_post_reforma"]),
              ("solo replicación (B1)", cuenta["B1_muestra_literatura"]),
              ("todo 2003-05..2015-12", len(filas)),
              ("post-reforma sola (B3)", cuenta["B3_post_reforma"])]
    out = ["MDE TEÓRICO C1 — sin datos de precios", "",
           f"Efecto de la literatura: R² = {R2_LIT} → |rho| = {RHO_LIT:.3f}; beta = {BETA_LIT} (Melvin y Prins 2013 WP, ec. 4).",
           f"Prueba: una cola, alfa = {ALFA}, potencia = {POT:.0%}; MDE en correlación por transformación de Fisher.",
           "N_ef = 2·meses / (1 + rho_pares)  (2 pares correlacionados; supuesto, no estimado).", "",
           "Meses por bloque: " + ", ".join(f"{c} = {n}" for c, n in cuenta.items()), ""]
    out.append(f"{'muestra':44s} {'meses':>5s} {'rho_pares':>9s} {'N_ef':>6s} {'MDE |rho|':>9s} " +
               " ".join(f"{'MDE/efecto x' + format(k, '.2f'):>17s}" for k, _ in CONTRACCIONES))
    veredictos = {}
    for nombre, meses in grupos:
        for rp in RHO_PARES:
            ne = n_efectivo(meses, rp); mde = mde_rho(ne, ALFA, POT)
            razones = [mde / (RHO_LIT * k) for k, _ in CONTRACCIONES]
            out.append(f"{nombre:44s} {meses:5d} {rp:9.2f} {ne:6.1f} {mde:9.3f} " + " ".join(f"{r:17.2f}" for r in razones))
            veredictos.setdefault(nombre, []).append(razones)
    out += ["", "Contracción del efecto: " + "; ".join(f"x{k:.2f} = {t}" for k, t in CONTRACCIONES), "",
            "Regla de JARVIS: si MDE > 2 × efecto esperado de la literatura → NO TESTEABLE.", ""]
    for nombre, lista in veredictos.items():
        peor = max(r[0] for r in lista); mejor = min(r[0] for r in lista)
        out.append(f"{nombre}: MDE/efecto publicado entre {mejor:.2f} y {peor:.2f} → "
                   + ("NO TESTEABLE" if mejor > 2 else ("TESTEABLE solo con el efecto publicado sin contraer" if peor <= 2 else "DEPENDE del supuesto de correlación")))
    return "\n".join(out) + "\n", cuenta

def principal(argv):
    out = argv[0]; os.makedirs(out, exist_ok=True)
    filas = calendario()
    with open(os.path.join(out, "calendario_c1.csv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("mes,T,T_menos_1,dia_semana_T,bloque,marcas\n")
        for f in filas: fh.write(",".join(f[k] for k in ("mes", "T", "T_menos_1", "dia_semana_T", "bloque", "marcas")) + "\n")
    txt, _ = informe_mde(filas)
    open(os.path.join(out, "mde_c1.txt"), "w", encoding="utf-8").write(txt)
    print(txt); return filas

if __name__ == "__main__":
    principal(sys.argv[1:])
