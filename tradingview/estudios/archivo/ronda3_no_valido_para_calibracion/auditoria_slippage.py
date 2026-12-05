"""AUDITORÍA DEL SLIPPAGE EN EL STOP (Decisión 1 de la ronda 3). No prueba ninguna hipótesis: mide un costo.
Datos: M1 de FundedNext 2024–26 (ya usados antes; NO es el período 2018–22 de investigación).

Qué se mide: con velas de 1 minuto solo se ve el slippage por HUECO: el minuto en que se toca el stop abre
más allá del stop, y la orden se llena en la apertura, no en el stop. El slippage dentro del minuto (ejecución
del bróker) NO se ve en M1; para eso hace falta el historial real de órdenes de la cuenta (pedido vs. ejecución).

Método: entradas mecánicas sin señal (cada 30 min de 03:00 a 15:00 NY, compra y venta), stop fijo en puntos
(dos tamaños por activo), salida forzada 15:55. Para cada stop tocado: exceso = (apertura más allá del stop) / stop, en R.
Se separa el minuto de noticias de EE. UU. más típico (08:30–08:31) y el del FOMC (14:00–14:01) del resto.
Uso: python3 auditoria_slippage.py carpeta_m1"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrica4_m1 as F

STOPS = {"XAUUSD": (3.0, 12.0), "EURUSD": (0.0008, 0.0025), "GBPUSD": (0.0010, 0.0030),
         "NDX100": (25.0, 100.0), "GER30": (20.0, 80.0)}
CIERRE = 15 * 60 + 55
NOTICIA = {8 * 60 + 30, 8 * 60 + 31, 14 * 60, 14 * 60 + 1}

def medir(DD, S):
    ex = []; en_noticia = []
    for fe in sorted(DD):
        mn, o, h, l, c, sp = DD[fe]
        e = np.searchsorted(mn, CIERRE)
        for t in range(180, 15 * 60 + 1, 30):
            k = np.searchsorted(mn, t)
            if k >= e - 1 or mn[k] - t > 5: continue
            px = o[k]
            for lado in (1, -1):
                st = px - lado * S
                toca = (l[k:e] <= st) if lado == 1 else (h[k:e] >= st)
                if not toca.any(): continue
                j = k + int(np.argmax(toca))
                fill = min(o[j], st) if lado == 1 else max(o[j], st)
                if j == k: fill = st                       # minuto de entrada: se asume lleno en el stop
                ex.append(abs(fill - st) / S); en_noticia.append(mn[j] in NOTICIA)
    return np.array(ex), np.array(en_noticia, bool)

def resumen(x):
    if len(x) == 0: return "sin casos"
    return (f"n={len(x):6d} · con hueco {100*np.mean(x>0):5.2f}% · media {x.mean():.4f}R · p95 {np.percentile(x,95):.4f}R"
            f" · p99 {np.percentile(x,99):.4f}R · máx {x.max():.3f}R")

if __name__ == "__main__":
    carpeta = sys.argv[1]
    print("Slippage por hueco en el stop (M1 FundedNext 2024–26). Supuesto del simulador: |N(0; 0,1R)| → media 0,080R, p95 0,196R, p99 0,258R\n")
    for sym, stops in STOPS.items():
        DD = F.cargar(os.path.join(carpeta, sym + ".zip"))
        for S in stops:
            x, nz = medir(DD, S)
            print(f"{sym:7s} stop {S:g}")
            print(f"   todos      {resumen(x)}")
            print(f"   noticias   {resumen(x[nz])}")
            print(f"   resto      {resumen(x[~nz])}")
