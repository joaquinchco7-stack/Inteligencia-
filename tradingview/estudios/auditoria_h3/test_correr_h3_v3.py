"""Pruebas unitarias de la contabilidad de correr_h3_v3.py, con minutos SINTÉTICOS escritos a mano (ningún precio real).
Uso: python3 -I test_correr_h3_v3.py RUTA_A_auditoria_h3"""
import sys, datetime as dt, math, random
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else ".")
import correr_h3_v3 as h

D = dt.date(2019, 1, 30); SP = 0.30
def m(hh, mm): return h.ep(D, hh, mm)

def dia(precio=100.0, sp=SP):
    """Día plano: todos los minutos 13:00–16:59 con o=h=l=c=precio (rango 0,01 para que no sean relleno)."""
    B, A = {}, {}
    for k in range(h.ep(D, 13, 0), h.ep(D, 17, 0), 60):
        B[k] = (precio, precio + 0.01, precio - 0.01, precio, False); A[k] = tuple(v + sp for v in B[k][:4]) + (False,)
    return B, A

def pon(B, A, t, o, hi, lo, c, sp=SP):
    B[t] = (o, hi, lo, c, False); A[t] = (o + sp, hi + sp, lo + sp, c + sp, False)

def cerca(a, b, tol=1e-9): return abs(a - b) < tol

def impulso(B, A, o0, c29, hi=None, lo=None):
    """Fija la ventana de señal 14:00–14:29 en BID: apertura 14:00 = o0, cierre 14:29 = c29, extremos hi/lo."""
    for k in range(30):
        p = o0 + (c29 - o0) * k / 29; pon(B, A, m(14, k), p, p + 0.01, p - 0.01, p)
    pon(B, A, m(14, 0), o0, max(o0, c29) + 0.01, min(o0, c29) - 0.01, o0 + (c29 - o0) / 29)
    pon(B, A, m(14, 29), c29 - (c29 - o0) / 29, max(o0, c29), min(o0, c29), c29)
    if hi is not None: t = m(14, 10); b = B[t]; pon(B, A, t, b[0], hi, b[2], b[3])
    if lo is not None: t = m(14, 10); b = B[t]; pon(B, A, t, b[0], b[1], lo, b[3])

def plano_desde(B, A, desde, precio):
    for k in range(desde, h.ep(D, 17, 0), 60): pon(B, A, k, precio, precio + 0.01, precio - 0.01, precio)

OK = 0
def prueba(nombre, cond):
    global OK
    if not cond: raise AssertionError(nombre)
    OK += 1; print(f"  OK  {nombre}")

# 1) COMPRA (impulso abajo) que llega al OBJETIVO
B, A = dia(); impulso(B, A, 100.0, 99.0, lo=98.5); plano_desde(B, A, m(14, 30), 99.0)
pon(B, A, m(15, 0), 99.0, 100.2, 98.99, 100.0)
r = h.operar(D, B, A)
prueba("compra: lado largo, entrada a ASK 99,30", r["lado"] == "largo" and cerca(r["entrada"], 99.3))
prueba("compra: stop 98,50 y R 0,80", cerca(r["stop"], 98.5) and cerca(r["R_usd"], 0.8))
prueba("compra: sale por objetivo a 100,10", r["tipo_salida"] == "objetivo" and cerca(r["salida"], 100.1))
prueba("compra: ejecutable = (100,10−99,30)/0,80 = +1,000R", cerca(r["r_ejecutable"], 1.0))
prueba("compra: spread = (0,15+0,15)/0,80 = 0,375R", cerca(r["r_spread"], 0.375))
prueba("compra: bruto MID = 1,375R", cerca(r["r_bruto_mid"], 1.375))
prueba("compra: comisión = 0,06×1250 oz / 1000 USD = 0,075R", cerca(r["r_comision"], 0.075) and cerca(r["onzas_1pct"], 1250) and cerca(r["comision_usd"], 75))
prueba("compra: neto A = B = 0,925R (sin stop no hay estrés)", cerca(r["r_neto_A"], 0.925) and cerca(r["r_neto_B"], 0.925))

# 2) VENTA (impulso arriba) que toca el STOP dentro del minuto (ASK high ≥ stop)
B, A = dia(); impulso(B, A, 100.0, 101.0, hi=101.5); plano_desde(B, A, m(14, 30), 101.0)
pon(B, A, m(14, 40), 101.0, 101.3, 100.99, 101.0)            # ASK high = 101,60 ≥ 101,50; ASK open 101,30 < stop
r = h.operar(D, B, A)
prueba("venta: lado corto, entrada a BID 101,00, R 0,50", r["lado"] == "corto" and cerca(r["entrada"], 101.0) and cerca(r["R_usd"], 0.5))
prueba("venta: stop por ASK, lleno al nivel 101,50", r["tipo_salida"] == "stop" and cerca(r["salida"], 101.5) and cerca(r["r_hueco"], 0))
prueba("venta: ejecutable −1,000R", cerca(r["r_ejecutable"], -1.0))
prueba("venta: spread 0,30/0,50 = 0,600R; bruto MID −0,400R", cerca(r["r_spread"], 0.6) and cerca(r["r_bruto_mid"], -0.4))
prueba("venta: comisión 0,12R", cerca(r["r_comision"], 0.12))
prueba("venta: neto A −1,12 · B −1,22 · C1 −1,214 · C2 −1,496",
       cerca(r["r_neto_A"], -1.12) and cerca(r["r_neto_B"], -1.22) and cerca(r["r_neto_C1"], -1.214) and cerca(r["r_neto_C2"], -1.496))

# 3) COMPRA con HUECO: el minuto abre debajo del stop → se llena a la apertura; el hueco se informa aparte
B, A = dia(); impulso(B, A, 100.0, 99.0, lo=98.5); plano_desde(B, A, m(14, 30), 99.0)
pon(B, A, m(14, 50), 98.3, 98.4, 98.2, 98.3)
r = h.operar(D, B, A)
prueba("hueco: lleno a 98,30 (no a 98,50)", r["tipo_salida"] == "stop" and cerca(r["salida"], 98.3) and cerca(r["nominal_salida"], 98.5))
prueba("hueco: r_hueco = 0,20/0,80 = 0,25R", cerca(r["r_hueco"], 0.25))
prueba("hueco: ejecutable = (98,30−99,30)/0,80 = −1,25R", cerca(r["r_ejecutable"], -1.25))

# 4) STOP y OBJETIVO en el mismo minuto → cuenta el stop
B, A = dia(); impulso(B, A, 100.0, 99.0, lo=98.5); plano_desde(B, A, m(14, 30), 99.0)
pon(B, A, m(14, 45), 99.0, 100.5, 98.4, 99.0)
r = h.operar(D, B, A)
prueba("ambos en el minuto: stop primero", r["tipo_salida"] == "stop" and cerca(r["r_ejecutable"], -1.0))

# 5) Salida por TIEMPO a la apertura de 15:55 (largo sale a BID)
B, A = dia(); impulso(B, A, 100.0, 99.0, lo=98.5); plano_desde(B, A, m(14, 30), 99.0)
pon(B, A, m(15, 55), 99.5, 99.6, 99.4, 99.5)
r = h.operar(D, B, A)
prueba("tiempo: sale 15:55 a BID 99,50; ejecutable (99,50−99,30)/0,8 = 0,25R",
       r["tipo_salida"] == "tiempo" and r["hora_salida"] == "15:55" and cerca(r["r_ejecutable"], 0.25) and cerca(r["r_hueco"], 0))

# 6) Impulso 0, 7) stop inválido, 8) minuto faltante
B, A = dia(); r = h.operar(D, B, A)
prueba("impulso 0 → NO TRADE", r["estado"] == "NO TRADE" and r["motivo"] == "impulso 0")
B, A = dia(); impulso(B, A, 100.0, 101.0, hi=101.5); plano_desde(B, A, m(14, 30), 101.0); pon(B, A, m(14, 30), 101.6, 101.7, 101.5, 101.6)
r = h.operar(D, B, A)
prueba("venta con entrada por encima del stop → NO TRADE (stop inválido)", r["estado"] == "NO TRADE" and "inválido" in r["motivo"])
B, A = dia(); impulso(B, A, 100.0, 99.0); del A[m(15, 10)]; r = h.operar(D, B, A)
prueba("minuto ASK faltante → NO EVALUABLE", r["estado"] == "NO EVALUABLE")
B, A = dia(); impulso(B, A, 100.0, 99.0); B[m(14, 5)] = (99.9, 99.9, 99.9, 99.9, True); r = h.operar(D, B, A)
prueba("minuto de relleno → NO EVALUABLE", r["estado"] == "NO EVALUABLE")

# 9) Sin doble conteo del spread: 2000 operaciones aleatorias (compras y ventas, todas las salidas)
random.seed(7); n = 0; tipos = set(); lados = set()
for i in range(2000):
    sp = random.choice([0.1, 0.3, 0.6]); B, A = dia(sp=sp); up = random.random() < 0.5
    o0 = 100.0; c29 = o0 + (1 if up else -1) * random.uniform(0.2, 2)
    impulso(B, A, o0, c29, **({"hi": c29 + random.uniform(0.1, 1.5)} if up else {"lo": c29 - random.uniform(0.1, 1.5)}))
    p = c29
    for k in range(h.ep(D, 14, 30), h.ep(D, 17, 0), 60):
        o = p; p += random.gauss(0, 0.25); hi = max(o, p) + abs(random.gauss(0, 0.1)); lo = min(o, p) - abs(random.gauss(0, 0.1))
        pon(B, A, k, o, hi, lo, p, sp=sp + random.choice([0, 0, 0.1]))
    r = h.operar(D, B, A)
    if r["estado"] != "OPERACIÓN": continue
    n += 1; tipos.add(r["tipo_salida"]); lados.add(r["lado"]); s = 1 if r["lado"] == "largo" else -1
    onzas = h.SALDO * h.RIESGO / ((r["entrada"] - r["stop"]) * s)                     # tamaño para arriesgar el 1 %
    pnl_usd = (r["salida"] - r["entrada"]) * s * onzas - h.COMISION_OZ * onzas        # P&L real de la cuenta, en USD
    assert abs(pnl_usd / (h.SALDO * h.RIESGO) - r["r_neto_A"]) < 1e-6, (i, r)          # neto A = P&L USD / riesgo
    assert abs(r["r_bruto_mid"] - r["r_spread"] - r["r_hueco"] - r["r_ejecutable"]) < 1e-9
    assert r["r_spread"] > 0 and abs(r["r_neto_B"] - r["r_neto_A"] + (0.10 if r["tipo_salida"] == "stop" else 0)) < 1e-12
prueba(f"sin doble conteo: neto A = P&L en USD de la cuenta / riesgo, en {n} operaciones aleatorias "
       f"(lados {sorted(lados)}, salidas {sorted(tipos)})", n > 500 and lados == {"largo", "corto"} and tipos == {"objetivo", "stop", "tiempo"})

# 9b) NO TRADE aporta 0R y queda en el denominador; NO EVALUABLE detiene la estadística
import numpy as np
fil = [dict(estado="OPERACIÓN", anio=2018, r_neto_B=1.0)] * 3 + [dict(estado="NO TRADE", anio=2018)] * 2
s = h.estadistica(fil, "r_neto_B", np.random.default_rng(1))
prueba("NO TRADE = 0R: N 5 y media 3/5 = 0,6 (no 1,0)", s["n"] == 5 and s["n_op"] == 3 and cerca(s["media"], 0.6))
prueba("subperíodo: media por reunión 0,6 y 3 operaciones (< 10 → no positivo)",
       cerca(np.mean(s["sub"]["2018–19"]), 0.6) and s["nop"]["2018–19"] == 3 and s["pos"]["2018–19"] is False)
try: h.estadistica(fil + [dict(estado="NO EVALUABLE", anio=2019)], "r_neto_B", np.random.default_rng(1)); corta = False
except SystemExit: corta = True
prueba("NO EVALUABLE en la muestra → se detiene", corta)

# 10) Comisión: depende solo de R_usd, no del saldo ni del tamaño
prueba("comisión en R independiente del saldo", cerca(h.comision_r(0.8, saldo=50_000), h.comision_r(0.8, saldo=200_000)))

# 11) Holdout
for f in (dt.date(2017, 12, 31), dt.date(2023, 1, 2), dt.date(2025, 1, 2)):
    try: h.control_holdout(f); corta = False
    except SystemExit: corta = True
    prueba(f"holdout: corta con {f}", corta)
try: h.leer("/no/existe", "BID", dt.date(2025, 3, 19)); corta = False
except SystemExit: corta = True
prueba("holdout: leer() corta antes de abrir un archivo de 2025", corta)
print(f"\n{OK} pruebas OK")
