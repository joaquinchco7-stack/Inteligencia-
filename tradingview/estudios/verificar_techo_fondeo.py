"""Auditoría de la cuenta del fondeo (Stellar 2-Step: F1 +8 %, F2 +5 %, pérdida máx −10 %, diaria −5 %, 5 días mínimos).
1) Fórmula exacta de la ruina del jugador (paseo ±1 R) vs simulación.  2) Distintas formas de distribución con la MISMA expectativa.
Riesgo fijo 1 % por operación (sin agrandar el riesgo para forzar aprobaciones). Una operación por día.
Uso: python3 verificar_techo_fondeo.py"""
import numpy as np

def ruina(p, a, b):
    """P(llegar a +a antes de −b) con pasos ±1 y probabilidad p de subir (en unidades de riesgo)."""
    if abs(p - 0.5) < 1e-12: return b / (a + b)
    r = (1 - p) / p
    return (1 - r ** b) / (1 - r ** (a + b))

def simular(gen, riesgo=1.0, n=20000, nmax=3000, seed=0):
    rng = np.random.default_rng(seed); ok = 0; dias = []
    for _ in range(n):
        tot = 0; pasa = True
        for meta in (8.0, 5.0):
            eq = 0.0; d = 0
            while True:
                x = gen(rng) * riesgo; eq += x; d += 1; tot += 1
                if eq <= -10 or x <= -5: pasa = False; break
                if eq >= meta and d >= 5: break
                if tot > nmax: pasa = False; break
            if not pasa: break
        if pasa: ok += 1; dias.append(tot)
    return 100 * ok / n, (np.median(dias) if dias else np.nan)

print("1) FÓRMULA vs SIMULACIÓN — operación 1:1, riesgo 1 %, sin costo")
for p in (0.50, 0.525, 0.55, 0.575, 0.60):
    teo = ruina(p, 8, 10) * ruina(p, 5, 10)
    sim, d = simular(lambda g, p=p: 1.0 if g.random() < p else -1.0)
    print(f"   acierto {100*p:4.1f}% (expectativa {2*p-1:+.2f}R): fórmula {100*teo:5.1f}% · simulación {sim:5.1f}% · mediana {d:.0f} operaciones")

print("\n2) MISMA EXPECTATIVA, DISTINTA FORMA (riesgo 1 %, costo 0.02R ya restado)")
formas = {
    "1:1": lambda e: (lambda g: (1.0 if g.random() < (1 + e + 0.02) / 2 else -1.0) - 0.02),
    "1:2": lambda e: (lambda g: (2.0 if g.random() < (1 + e + 0.02) / 3 else -1.0) - 0.02),
    "2:1 (gana 0.5R, pierde 1R)": lambda e: (lambda g: (0.5 if g.random() < (1 + e + 0.02) / 1.5 else -1.0) - 0.02),
    "normal (σ 1R, salidas por tiempo)": lambda e: (lambda g: g.normal(e, 1.0)),
    "colas gordas (t de Student 3 gl, σ≈1R)": lambda e: (lambda g: e + g.standard_t(3) / np.sqrt(3)),
}
for e in (0.0, 0.05, 0.10, 0.15):
    fila = " · ".join(f"{k} {simular(f(e), n=8000)[0]:4.0f}%" for k, f in formas.items())
    print(f"   expectativa {e:+.2f}R neta: {fila}")
print("\n   Techo teórico sin ventaja ni costo: (10/18) × (10/15) = 37.0 %")
