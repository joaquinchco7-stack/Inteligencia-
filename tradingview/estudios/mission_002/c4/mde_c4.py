"""MISSION_002 / C4 — MDE teórico del efecto de cambio de mes (sin datos de precios).
Unidad: mes. Efecto en d = media / desvío del rendimiento mensual de la ventana (≈ t / √N de la literatura).
Uso: python3 -I mde_c4.py CARPETA_SALIDA"""
import sys, os, math, statistics

def z(p): return statistics.NormalDist().inv_cdf(p)
def mde_d(n_ef, alfa_una_cola=0.01, potencia=0.80): return (z(1 - alfa_una_cola) + z(potencia)) / math.sqrt(n_ef)
def n_ef_indices(meses, k, rho): return k * meses / (1 + (k - 1) * rho)       # k índices con correlación rho (Kish)
def n_necesario(d, alfa_una_cola=0.01, potencia=0.80): return ((z(1 - alfa_una_cola) + z(potencia)) / d) ** 2

# Efecto de la literatura, en d por mes (t / √meses), CRSP VW:
LIT = [("McConnell y Xu 1987-2005 (t = 3,78, 228 meses)", 3.78 / math.sqrt(228)),
       ("McConnell y Xu mediados 1996-2005 (t = 2,00, ~114 meses)", 2.00 / math.sqrt(114))]
CONTR = [(1.00, "sin contraer"), (0.74, "−26 % (McLean y Pontiff 2016)"), (0.42, "−58 % (McLean y Pontiff 2016)")]
MUESTRAS = [("independiente: 2014-01..2015-12 (Dash for Cash termina en 2013-12; 2016+ prohibido)", 24),
            ("solo replicación: 1987-01..2015-12 (casi todo ya publicado)", 348)]

def informe():
    L = ["MDE TEÓRICO C4 — sin datos de precios", "Prueba primaria única, una cola, alfa 0,01, potencia 80 %.", ""]
    for nombre, d in LIT: L.append(f"Efecto literatura: {nombre}: d = {d:.3f}")
    L.append("")
    L.append(f"{'muestra':86s} {'k':>2s} {'rho':>4s} {'N_ef':>6s} {'MDE d':>6s}  razón MDE/efecto (min–max entre fuentes, por contracción)")
    for nombre, meses in MUESTRAS:
        for k, rho in ((1, 0.0), (3, 0.7), (3, 0.85)):
            ne = n_ef_indices(meses, k, rho); m = mde_d(ne)
            raz = "  ".join(f"x{c:.2f}: {m / (max(d for _, d in LIT) * c):.2f}–{m / (min(d for _, d in LIT) * c):.2f}" for c, _ in CONTR)
            L.append(f"{nombre:86s} {k:2d} {rho:4.2f} {ne:6.1f} {m:6.3f}  {raz}")
    L.append("")
    L.append("Con 3 variantes de ventana (TOM −1..+3; T−3..T+3; T..T+3) y Bonferroni (alfa 0,01/3):")
    for nombre, meses in MUESTRAS:
        m = mde_d(meses, 0.01 / 3); L.append(f"  {nombre}: MDE d = {m:.3f}")
    L.append("")
    L.append("Meses prospectivos necesarios para MDE = efecto (k = 1):")
    for nombre, d in LIT:
        for c, t in CONTR:
            L.append(f"  {nombre}, {t}: {n_necesario(d * c):.0f} meses ≈ {n_necesario(d * c) / 12:.1f} años")
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); t = informe()
    open(os.path.join(out, "mde_c4.txt"), "w", encoding="utf-8").write(t); print(t)
