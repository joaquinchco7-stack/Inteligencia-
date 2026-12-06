"""MISSION_002 — búsqueda documental de candidatos: MDE teórico (SIN DATOS DE PRECIOS).
Unidad: día hábil. Efectos de la literatura en d = t / √N (media / desvío diario) o en rho (R² de una regresión).
Uso: python3 -I mde_m002.py CARPETA_SALIDA"""
import sys, os, math, statistics

def z(p): return statistics.NormalDist().inv_cdf(p)
def zs(alfa=0.01, pot=0.80): return z(1 - alfa) + z(pot)
def mde_d(n, alfa=0.01, pot=0.80): return zs(alfa, pot) / math.sqrt(n) if n > 0 else float("inf")
def mde_rho(n_ef, alfa=0.01, pot=0.80): return math.tanh(zs(alfa, pot) / math.sqrt(n_ef - 3)) if n_ef > 3 else float("inf")
def n_ef(m, k, rho): return k * m / (1 + (k - 1) * rho)                     # Kish, k series con correlación rho
def dias_para_d(d_obj, alfa=0.01, pot=0.80): return (zs(alfa, pot) / d_obj) ** 2
def dias_para_rho(r_obj, k=1, rho_k=0.0, alfa=0.01, pot=0.80):
    ne = (zs(alfa, pot) / math.atanh(r_obj)) ** 2 + 3
    return ne * (1 + (k - 1) * rho_k) / k

DIAS_ANIO = 250
DIAS_2003_2015 = round(DIAS_ANIO * (12 + 8 / 12))                         # 2003-05..2015-12 ≈ 3167 días hábiles
CONTR = [(1.00, "sin contraer"), (0.74, "−26 % (McLean-Pontiff, fuera de muestra)"), (0.42, "−58 % (McLean-Pontiff, post-publicación)")]
UMBRAL = 2.0                                                              # regla JARVIS: MDE > 2 × efecto → NO TESTEABLE

# Efectos publicados (supuesto N = 20 años × 250 días = 5000 para Krohn et al. 1999-2018; portafolio DOL, no un par suelto)
KROHN = [("Krohn-Mueller-Whelan: post fix Londres (1,9 pb/día, t ≈ 5,5)", 5.5 / math.sqrt(5000)),
         ("Krohn-Mueller-Whelan: pre fix Londres (1,7 pb/día, t ≈ 4,1)", 4.1 / math.sqrt(5000))]
MP_RHO = math.sqrt(0.019)                                                 # Melvin-Prins 2013 WP, ec. 5, R² = 1,9 %

# Días hábiles de 2003-05..2015-12 que NO están en la muestra de ninguna publicación del mismo efecto
INDEPENDIENTES = {"A_krohn_fix": 0,          # Krohn 1999-2018 cubre todo
                  "B_ranaldo_hora": 0,       # Ranaldo 1993-2005; Krohn 1999-2018 cubre 2006-2015
                  "C_reversion_post_fix": 0, # Melvin-Prins 2004-2012; Krohn (post fix Londres) 1999-2018
                  "D_oro_noche_dia": 0,      # Blose-Gondhalekar 1985-2012 (+ extensión 2018, muestra no verificada)
                  "E_fixing_oro": 0}         # régimen terminó 2015-03-20; antes cubierto por Caminschi-Heaney

def informe():
    L = ["MDE TEÓRICO MISSION_002 — búsqueda documental de candidatos — sin datos de precios",
         f"Prueba primaria única, una cola, alfa 0,01, potencia 80 % (z sumado = {zs():.3f}). Regla: MDE > {UMBRAL} × efecto → NO TESTEABLE.", ""]
    L.append("1) Días históricos independientes de la literatura (2003-05..2015-12, único tramo limpio del registro de contaminación):")
    for k, v in INDEPENDIENTES.items(): L.append(f"   {k}: {v} días → MDE = {mde_d(v)} → NO TESTEABLE en histórico (criterio 8)")
    L.append("")
    L.append(f"2) Solo informativo — si 2003-2015 ({DIAS_2003_2015} días) fuera independiente (NO lo es: es replicación):")
    for nombre, d in KROHN:
        for k, r in ((1, 0.0), (2, 0.7)):
            m = mde_d(n_ef(DIAS_2003_2015, k, r))
            L.append(f"   {nombre}; k = {k} pares, rho = {r}: MDE d = {m:.4f}; razón MDE/efecto " +
                     "  ".join(f"x{c:.2f}: {m / (d * c):.2f}" for c, _ in CONTR))
    for k, r in ((1, 0.0), (2, 0.7)):
        m = mde_rho(n_ef(DIAS_2003_2015, k, r))
        L.append(f"   Melvin-Prins ec. 5 (|rho| = {MP_RHO:.3f}); k = {k}, rho = {r}: MDE rho = {m:.4f}; razón " +
                 "  ".join(f"x{c:.2f}: {m / (MP_RHO * c):.2f}" for c, _ in CONTR))
    L.append("")
    L.append(f"3) Días PROSPECTIVOS necesarios para MDE ≤ {UMBRAL} × efecto (única confirmación limpia según el registro):")
    for nombre, d in KROHN:
        for c, t in CONTR:
            n = dias_para_d(UMBRAL * d * c)
            L.append(f"   {nombre}, {t}: {n:.0f} días ≈ {n / DIAS_ANIO:.1f} años (k = 1)")
    for c, t in CONTR:
        n1 = dias_para_rho(UMBRAL * MP_RHO * c); n2 = dias_para_rho(UMBRAL * MP_RHO * c, 2, 0.7)
        L.append(f"   Melvin-Prins ec. 5, {t}: k = 1: {n1:.0f} días ≈ {n1 / DIAS_ANIO:.1f} años; k = 2 (rho 0,7): {n2:.0f} días ≈ {n2 / DIAS_ANIO:.1f} años")
    L += ["", "Advertencias: d de Krohn et al. es del portafolio DOL (9 monedas); un par solo tiene más ruido → d menor y más días.",
          "El efecto de Krohn et al. está medido en precios medios; no descuenta spread/comisión de FundedNext (≈ 2 pb/día bruto).",
          "Ranaldo (B) y oro noche/día (D): magnitud por día no verificada en texto completo → sin MDE numérico."]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); t = informe()
    open(os.path.join(out, "mde_m002.txt"), "w", encoding="utf-8").write(t); print(t)
