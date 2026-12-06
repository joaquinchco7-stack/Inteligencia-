"""Pruebas de mde_c4.py (sin precios). Uso: python3 -I test_mde_c4.py RUTA_c4"""
import sys, os, math
sys.path.insert(0, os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")); import mde_c4 as c
OK = 0
def prueba(n, x):
    global OK
    if not x: raise AssertionError(n)
    OK += 1; print("  OK ", n)
prueba("MDE d con N = 100, alfa 0,01, potencia 0,8 = 0,3168", abs(c.mde_d(100) - 0.31679691) < 1e-6)
prueba("Kish: k = 3 independientes → 3M; idénticos → M", c.n_ef_indices(10, 3, 0) == 30 and abs(c.n_ef_indices(10, 3, 1) - 10) < 1e-9)
prueba("n_necesario invierte mde_d", abs(c.n_necesario(c.mde_d(50)) - 50) < 1e-9)
prueba("efectos de la literatura: d = t/√N", abs(c.LIT[0][1] - 3.78 / math.sqrt(228)) < 1e-12)
src = open(os.path.join(os.path.dirname(c.__file__), "mde_c4.py")).read()
prueba("sin acceso a precios ni red", not any(x in src for x in ("requests", "urllib", "socket", "MetaTrader5", "read_csv", "http")))
prueba("determinista", c.informe() == c.informe())
print(f"\n{OK} pruebas OK")
