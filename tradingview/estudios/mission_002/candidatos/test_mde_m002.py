"""Pruebas de mde_m002.py (sin precios). Uso: python3 -I test_mde_m002.py RUTA_candidatos"""
import sys, os, math
sys.path.insert(0, os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")); import mde_m002 as c
OK = 0
def prueba(n, x):
    global OK
    if not x: raise AssertionError(n)
    OK += 1; print("  OK ", n)
prueba("z sumado alfa 0,01 una cola + potencia 0,8 = 3,168", abs(c.zs() - 3.1679691) < 1e-6)
prueba("MDE d con N = 100 = 0,3168", abs(c.mde_d(100) - 0.31679691) < 1e-6)
prueba("MDE con 0 días independientes = infinito", c.mde_d(0) == float("inf"))
prueba("Kish: 2 pares idénticos → M; independientes → 2M", abs(c.n_ef(10, 2, 1) - 10) < 1e-9 and c.n_ef(10, 2, 0) == 20)
prueba("dias_para_d invierte mde_d", abs(c.dias_para_d(c.mde_d(400)) - 400) < 1e-6)
prueba("dias_para_rho invierte mde_rho (k = 1)", abs(c.mde_rho(c.dias_para_rho(0.2)) - 0.2) < 1e-9)
prueba("efecto Krohn post fix: d = 5,5/√5000", abs(c.KROHN[0][1] - 5.5 / math.sqrt(5000)) < 1e-12)
prueba("ningún candidato tiene días históricos independientes", all(v == 0 for v in c.INDEPENDIENTES.values()))
src = open(os.path.join(os.path.dirname(c.__file__), "mde_m002.py")).read()
prueba("sin acceso a precios ni red", not any(x in src for x in ("requests", "urllib", "socket", "MetaTrader5", "read_csv", "http")))
prueba("una sola apertura de archivo (la escritura de la salida)", src.count("open(") == 1 and '"w"' in src)
prueba("determinista", c.informe() == c.informe())
print(f"\n{OK} pruebas OK")
