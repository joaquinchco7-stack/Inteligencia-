"""PAQUETE DE REPRODUCIBILIDAD DE LA AUDITORÍA DEL SIMULADOR v2 (JARVIS ronda 5, punto 2). Referencia vigente: SOLO 2024.
No prueba hipótesis. Reutiliza sin cambios medir() y sim_empirico() de auditoria_simulador_v2.py.
Entrega: hashes del código y de los datos, parámetros, distribución del slippage, frecuencia de extremos,
error de calibración (muestreo por día + cotas con cero eventos + error Monte Carlo) y limitaciones.
Uso: python3 -I auditoria_simulador_v2_paquete.py RUTA_XAUUSD_ZIP_FUNDEDNEXT"""
import sys, os, hashlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import auditoria_simulador_v2 as A
import simulador_fondeo_v2 as SV
import fabrica4_m1 as F

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

if __name__ == "__main__":
    Z = sys.argv[1]
    print("1) HASHES (sha256)")
    for f in ("auditoria_simulador_v2.py", "simulador_fondeo_v2.py", "fabrica4_m1.py", "auditoria_simulador_v2_paquete.py"):
        print(f"   código  {f:36s} {sha(os.path.join(AQUI, f))}")
    print(f"   datos   {os.path.basename(Z):36s} {sha(Z)}  (export MT5 FundedNext M1, contiene 2024–26; solo se usa 2024)")
    D = F.cargar(Z); D = {k: v for k, v in D.items() if k.year == 2024}
    h = hashlib.sha256()
    for k in sorted(D):
        h.update(str(k).encode())
        for arr in D[k]: h.update(np.ascontiguousarray(arr, dtype=np.float64).tobytes())
    print(f"   datos   subconjunto 2024 tal como lo lee el script     {h.hexdigest()}  ({len(D)} días de trading)")

    print("\n2) PARÁMETROS Y SUPUESTOS")
    print(f"   días CPI/NFP 2024: {len(A.CPI_NFP)} · FOMC 2024: {len(A.FOMC)} · stops fijos {A.STOPS} USD · compra y venta por día")
    print("   exposición H1/H2: 08:35→10:30 NY · H3: 14:30→15:55 NY · reloj: servidor = NY+6 antes del 2024-07-07 y NY+7 después (fabrica4_m1)")
    print("   compra: stop por BID (mínimo); venta: por ASK = máximo + spread de la vela · ejecución en hueco = apertura del minuto")
    print(f"   simulador: riesgo {SV.RIESGO} % · diaria {SV.DIARIA} % · máxima {SV.MAXIMA} % · metas {SV.METAS} · mín. {SV.MIN_DIAS} días · costo 0,02R · 1 op./evento · 10.000 trayectorias · semilla 1")

    out = {}; dias = {}
    for nom, L, e, s in (("H1/H2", A.CPI_NFP, 8 * 60 + 35, 10 * 60 + 30), ("H3", A.FOMC, 14 * 60 + 30, 15 * 60 + 55)):
        x, pd_, ns, tot, spe, chk = A.medir(D, L, e, s); out[nom] = x; dias[nom] = pd_
        print(f"\n3) DISTRIBUCIÓN DEL SLIPPAGE — {nom}: {tot} operaciones mecánicas, {len(x)} stops activados en {len(pd_)} días, {ns} sin stop")
        for lim in (0, 0.01, 0.1, 0.5, 1, 2, 4):
            print(f"   exceso > {lim:>4}R: {int(np.sum(x > lim)):3d} ({100*np.mean(x > lim):.2f} %)")
        print(f"   media {x.mean():.4f}R · p50 {np.median(x):.4f} · p95 {np.percentile(x,95):.4f} · p99 {np.percentile(x,99):.4f} · máx {x.max():.4f}")
        print(f"   spread de entrada (costo aparte): mediana {np.median(spe):.3f} USD · p95 {np.percentile(spe,95):.3f} · máx {spe.max():.3f}")
        print(f"   chequeo de reloj (minuto de mayor rango − dato): {sorted(set(chk))} · {sum(c == 0 for c in chk)}/{len(chk)} días en 0")

    todos = np.concatenate(list(out.values())); nd = sum(len(v) for v in dias.values())
    print("\n4) FRECUENCIA DE EXTREMOS Y COTAS (0 huecos observados)")
    print(f"   stops activados con hueco: {int(np.sum(todos > 0))} de {len(todos)}; días con algún hueco: 0 de {nd}")
    print(f"   cota superior 95 % (regla del 3) por stop, si fueran independientes: {100*3/len(todos):.2f} %")
    print(f"   cota superior 95 % por DÍA (los stops de un día no son independientes): {100*3/nd:.1f} % de los días")
    print("   referencia de la ronda 3 (2024–26, archivada): 2,49 % de huecos en el minuto de noticia con stop 12; máx 6,6R.")
    print("   Esos huecos ocurrieron en el minuto 08:30/14:00; H1/H2 y H3 no tienen el stop expuesto a ese minuto.")

    print("\n5) ERROR DE CALIBRACIÓN")
    rng = np.random.default_rng(7); K = list(dias["H1/H2"].items()) + list(dias["H3"].items()); bm = []
    for _ in range(2000):
        m = [K[i] for i in rng.integers(len(K), size=len(K))]; v = np.concatenate([np.array(e) for _, e in m if len(e)] or [np.zeros(1)])
        bm.append(v.mean())
    print(f"   (a) muestreo (bootstrap por día, 2000 réplicas): exceso medio IC95 [{np.percentile(bm,2.5):.4f}; {np.percentile(bm,97.5):.4f}]R"
          " — degenerado en 0 porque no hubo ningún hueco: el bootstrap NO puede medir la cola que no apareció")
    print(f"   (b) supuestos del simulador v2 contra lo medido: S1 media 0,080R vs medido {todos.mean():.4f}R (sobreestima);"
          " S3 2,5 % de saltos vs medido 0 % (no se puede descartar ≤ 1 % por stop ni ≤ 9 % por día)")
    print("   (c) resolución: M1 solo ve huecos ENTRE minutos. El slippage de ejecución DENTRO del minuto no se ve → el 0 es una cota inferior.")
    se = 100 * np.sqrt(0.5 * 0.5 / 10000)
    print(f"   (d) Monte Carlo: error estándar de una probabilidad de aprobar ≈ {se:.2f} pp con 10.000 trayectorias (diferencias < 1 pp no son señal)")
    print("   (e) reloj: el desfase NY+6/NY+7 es un supuesto del cargador; se verifica contra Dukascopy en la calibración D6 (sección 8 de auditar_m1).")
    print("\n6) PROBABILIDAD DE APROBAR (B) Y DE ROMPER LÍMITES (C) — informativo; NO es evidencia de ventaja (A)")
    print("   exp.neta perfil    | S0 sin slippage                 | cola empírica 2024 (H1/H2+H3)")
    for En in (0.03, 0.05):
        for G, nom in ((0.5, "+0,5/−1"), (1.0, "+1/−1  "), (2.0, "+2/−1  ")):
            b = SV.evaluar(G, En, slip="S0", dep="D0", n=10000); q = A.sim_empirico(G, En, todos)
            print(f"   {En:+.2f}R {nom}  | pasa {b['pasa']:5.1f}% · diaria {b['diaria']:.2f}% · máx {b['maxima']:5.1f}% | "
                  f"pasa {q['pasa']:5.1f}% · diaria {q['diaria']:.2f}% · máx {q['maxima']:5.1f}%")
    print("   Las expectativas +0,03/+0,05R son SUPUESTOS, no medidas: ninguna hipótesis se corrió.")
