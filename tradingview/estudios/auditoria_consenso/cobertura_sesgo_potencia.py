"""D6 / JARVIS ronda 5, punto 1 — cobertura del consenso FF, sesgo de selección, comparabilidad FF–ALFRED y potencia.
NO lee precios. NO calcula señales de precio, entradas ni resultados. Solo usa: fecha, serie, pronóstico, primera publicación.

Clases (aclaración 2): VERIFICADO = captura A con el mismo pronóstico; DISCREPANCIA = captura A con otro pronóstico; FALTANTE = sin captura.
Sorpresa = primera publicación − pronóstico. Para VERIFICADO el pronóstico es el de la captura (= el de hoy).
Para DISCREPANCIA/FALTANTE se usa el pronóstico de FF de HOY solo para DESCRIBIR el sesgo de selección (nunca entra al análisis).

Potencia (aproximación normal, una cola): R neto por operación con desvío σ = 1,0R (operaciones +1R/−1R con salidas por tiempo; supuesto
declarado, no medido). α = 0,01 (el escalón más exigente de Holm con 5 hipótesis) y α = 0,05 (el más laxo). Se informa:
  · potencia para medias verdaderas de +0,05R / +0,10R / +0,20R / +0,30R
  · efecto mínimo detectable con 80 % de potencia
H4 es un contraste de dos grupos (con vs. sin compresión): se supone mitad y mitad, σ = 1,0R en cada grupo.
H4 y la referencia de 20 eventos anteriores: la v1 dice "mediana de los 20 eventos anteriores del mismo tipo". JARVIS (ronda 5):
"exclusivamente los 20 eventos anteriores válidos; si no hay 20, no se evalúa ese evento". Se cuentan dos lecturas:
  (a) válido = evento anterior del mismo tipo con datos de precio APTOS (el rango 07:30–08:29 no usa consenso);
      cota superior: se supone que todos los anteriores tienen datos aptos y que no hay datos antes de 2018.
  (b) válido = evento anterior del mismo tipo VERIFICADO.
Uso: python3 -I cobertura_sesgo_potencia.py EVIDENCIA_CSV EVENTOS_CSV"""
import sys, csv, math
from collections import Counter, defaultdict
from statistics import NormalDist

N = NormalDist()

def num(x):
    x = (x or "").strip().replace("%", "").replace("K", "").replace(",", "")
    return float(x) if x not in ("", "-") else None

def clase(r):
    if r["nivel_evidencia"] != "A": return "FALTANTE"
    return "VERIFICADO" if r["forecast_igual"] == "sí" else "DISCREPANCIA"

def potencia(mu, n, alfa, sigma=1.0):
    if n <= 1: return float("nan")
    return 1 - N.cdf(N.inv_cdf(1 - alfa) - mu * math.sqrt(n) / sigma)

def mde(n, alfa, pot=0.8, sigma=1.0):
    return (N.inv_cdf(1 - alfa) + N.inv_cdf(pot)) * sigma / math.sqrt(n) if n > 0 else float("nan")

def fisher_2x2(a, b, c, d):
    """p bilateral exacto de Fisher para [[a,b],[c,d]]."""
    def h(x):
        return math.comb(a + b, x) * math.comb(c + d, a + c - x) / math.comb(a + b + c + d, a + c)
    p0 = h(a); lo = max(0, a + c - (c + d)); hi = min(a + b, a + c)
    return min(1.0, sum(h(x) for x in range(lo, hi + 1) if h(x) <= p0 * (1 + 1e-9)))

def mann_whitney(x, y):
    """p bilateral, aproximación normal con corrección por empates."""
    t = sorted([(v, 0) for v in x] + [(v, 1) for v in y]); r = [0.0] * len(t); i = 0; emp = 0
    while i < len(t):
        j = i
        while j + 1 < len(t) and t[j + 1][0] == t[i][0]: j += 1
        for k in range(i, j + 1): r[k] = (i + j) / 2 + 1
        emp += (j - i + 1) ** 3 - (j - i + 1); i = j + 1
    n1, n2 = len(x), len(y); R1 = sum(r[k] for k in range(len(t)) if t[k][1] == 0)
    U = R1 - n1 * (n1 + 1) / 2; m = n1 * n2 / 2
    s = math.sqrt(n1 * n2 / 12 * ((n1 + n2 + 1) - emp / ((n1 + n2) * (n1 + n2 - 1))))
    return U, 2 * (1 - N.cdf(abs(U - m) / s)) if s > 0 else float("nan")

if __name__ == "__main__":
    E = list(csv.DictReader(open(sys.argv[1])))
    EV = {(r["serie"], r["fecha"]): r for r in csv.DictReader(open(sys.argv[2]))}
    for r in E:
        r["clase"] = clase(r); ev = EV[(r["serie"], r["fecha"])]
        r["anio"] = int(r["fecha"][:4])
        fc = num(r["forecast_snapshot"]) if r["clase"] == "VERIFICADO" else num(r["forecast_ff_hoy"])
        r["sorpresa"] = None if fc is None or num(r["primera_pub_fred"]) is None else num(r["primera_pub_fred"]) - fc
        r["umbral"] = 0.1 if r["serie"] == "CPI" else 50.0
        r["sobre_umbral"] = r["sorpresa"] is not None and abs(r["sorpresa"]) >= r["umbral"] - 1e-9
        r["sin_redondeo"] = ev.get("primera_pub_fred_sin_redondeo", "")

    print("1) COBERTURA DEL CONSENSO POR AÑO Y TIPO (VERIFICADO / DISCREPANCIA / FALTANTE)")
    print("   año    CPI          NFP          total")
    for y in range(2018, 2023):
        c = {s: Counter(r["clase"] for r in E if r["anio"] == y and r["serie"] == s) for s in ("CPI", "NFP")}
        t = Counter(r["clase"] for r in E if r["anio"] == y)
        f = lambda k: f"{k['VERIFICADO']:2d}/{k['DISCREPANCIA']:2d}/{k['FALTANTE']:2d}"
        print(f"   {y}  {f(c['CPI'])}     {f(c['NFP'])}     {f(t)}   ({100*t['VERIFICADO']/sum(t.values()):.0f} % verificado)")
    print("   subperíodos de aprobación (verificados):")
    for nom, ys in (("2018–19", (2018, 2019)), ("2020", (2020,)), ("2021–22", (2021, 2022))):
        print(f"     {nom}: CPI {sum(1 for r in E if r['anio'] in ys and r['serie']=='CPI' and r['clase']=='VERIFICADO')} · "
              f"NFP {sum(1 for r in E if r['anio'] in ys and r['serie']=='NFP' and r['clase']=='VERIFICADO')}")

    print("\n2) SESGO POTENCIAL DE SELECCIÓN (verificados vs. excluidos; sin precios)")
    V = [r for r in E if r["clase"] == "VERIFICADO"]; X = [r for r in E if r["clase"] != "VERIFICADO"]
    a = sum(r["serie"] == "CPI" for r in V); b = len(V) - a; c = sum(r["serie"] == "CPI" for r in X); d = len(X) - c
    print(f"   tipo: verificados CPI {a} / NFP {b} · excluidos CPI {c} / NFP {d} · Fisher p = {fisher_2x2(a, b, c, d):.3f}")
    for s in ("CPI", "NFP"):
        v = [abs(r["sorpresa"]) for r in V if r["serie"] == s and r["sorpresa"] is not None]
        x = [abs(r["sorpresa"]) for r in X if r["serie"] == s and r["sorpresa"] is not None]
        U, p = mann_whitney(v, x)
        sv = sum(r["sobre_umbral"] for r in V if r["serie"] == s); sx = sum(r["sobre_umbral"] for r in X if r["serie"] == s)
        nv = sum(1 for r in V if r["serie"] == s); nx = sum(1 for r in X if r["serie"] == s)
        md = lambda z: sorted(z)[len(z) // 2] if z else float("nan")
        print(f"   {s}: |sorpresa| mediana verificados {md(v):.3g} (n={len(v)}) vs excluidos {md(x):.3g} (n={len(x)}) · Mann-Whitney p = {p:.3f}")
        print(f"        sobre el umbral de la v1: verificados {sv}/{nv} ({100*sv/nv:.0f} %) · excluidos {sx}/{nx} ({100*sx/nx:.0f} %) · "
              f"Fisher p = {fisher_2x2(sv, nv-sv, sx, nx-sx):.3f}")
    print("   (la |sorpresa| de los excluidos usa el pronóstico de FF de HOY: es solo descriptiva y nunca entra al análisis)")
    print("   régimen: excluidos por año → " + ", ".join(f"{y}: {sum(1 for r in X if r['anio']==y)}" for y in range(2018, 2023)))
    print("   lectura: la exclusión no es aleatoria en el tiempo (depende de qué capturas guardó Wayback). 2019 queda casi vacío,")
    print("   así que la muestra verificada representa sobre todo 2018, 2020–22 (inflación alta 2021–22, pandemia 2020).")

    print("\n3) COMPARABILIDAD FF vs. ALFRED (definiciones)")
    print("   CPI: FF 'CPI m/m' = variación mensual del IPC-U, todos los ítems, desestacionalizado (BLS), redondeada a 0,1.")
    print("        ALFRED CPIAUCSL = índice IPC-U todos los ítems, desestacionalizado (1982-84=100), vintage del día del dato;")
    print("        la variación se calcula con el índice del mes y el del mes anterior DEL MISMO vintage y se redondea a 0,1.")
    print("   NFP: FF 'Non-Farm Employment Change' = cambio mensual de nóminas no agrícolas totales, desestacionalizado, en miles.")
    print("        ALFRED PAYEMS = nivel de nóminas no agrícolas totales, desestacionalizado, en miles; cambio = nivel(t) − nivel(t−1) del mismo vintage.")
    ig = Counter(r["actual_igual_primera_pub"] for r in E)
    print(f"   coincidencia empírica actual FF = primera publicación ALFRED: {dict(ig)} (de {len(E)})")
    borde = [r for r in E if r["serie"] == "CPI" and r["sin_redondeo"] not in ("", None)
             and abs((float(r["sin_redondeo"]) * 100) % 10 - 5) < 0.5]
    print(f"   CPI con variación sin redondear a menos de 0,005 pp de un borde de redondeo: {len(borde)} "
          + (str([(r['fecha'], r['sin_redondeo'], r['clase']) for r in borde]) if borde else ""))
    print("   en esos casos un redondeo distinto podría mover la sorpresa 0,1 pp; se usa el valor publicado (redondeado), igual que FF.")

    print("\n4) N EFECTIVO POR HIPÓTESIS (eventos VERIFICADOS con |sorpresa| ≥ umbral de la v1; sin precios)")
    nH = {}
    for h, s in (("H1", "CPI"), ("H2", "NFP")):
        n = sum(1 for r in V if r["serie"] == s and r["sobre_umbral"])
        por = {nom: sum(1 for r in V if r["serie"] == s and r["sobre_umbral"] and r["anio"] in ys)
               for nom, ys in (("2018–19", (2018, 2019)), ("2020", (2020,)), ("2021–22", (2021, 2022)))}
        nH[h] = n
        print(f"   {h} ({s}): {n} eventos con señal de sorpresa de {sum(1 for r in V if r['serie']==s)} verificados · por subperíodo {por}"
              + ("  ← algún subperíodo < 10: cuenta como no positivo (aclaración 2)" if min(por.values()) < 10 else ""))
    # H4: referencia de 20 eventos anteriores del mismo tipo
    print("   H4 — referencia de compresión = mediana de los 20 eventos ANTERIORES del mismo tipo:")
    for lect, cond in (("(a) anteriores con datos de precio (todos los de la lista, sin datos previos a 2018)", lambda r: True),
                       ("(b) anteriores VERIFICADOS", lambda r: r["clase"] == "VERIFICADO")):
        ok = []
        for s in ("CPI", "NFP"):
            L = sorted([r for r in E if r["serie"] == s], key=lambda r: r["fecha"]); prev = 0
            for r in L:
                if prev >= 20 and r["clase"] == "VERIFICADO" and r["sobre_umbral"]: ok.append(r)
                if cond(r): prev += 1
        por = Counter(r["serie"] for r in ok); pa = Counter(r["anio"] for r in ok)
        print(f"     {lect}: {len(ok)} eventos evaluables con señal (CPI {por['CPI']}, NFP {por['NFP']}) · por año {dict(sorted(pa.items()))}")
    nH["H4a"] = None
    print("     con datos de 2016–17 (solo como referencia del rango previo; no amplía el período de prueba) la lectura (a) recuperaría")
    print("     los eventos de 2018–2019. Requiere bajar ~40 días más de Dukascopy. Decisión de JARVIS.")

    print("\n5) POTENCIA (σ = 1,0R supuesto; aproximación normal, una cola)")
    print("   hipótesis              N    MDE80% α=0,01  MDE80% α=0,05  | potencia α=0,01 para μ = 0,05 / 0,10 / 0,20 / 0,30R")
    filas = [("H1 CPI (principal)", nH["H1"]), ("H2 NFP (principal)", nH["H2"]), ("H3 FOMC (39 programadas)", 39),
             ("H1 si N fuera 60", 60), ("H2 si N fuera 60", 60)]
    for nom, n in filas:
        print(f"   {nom:24s} {n:3d}   {mde(n, 0.01):.2f}R          {mde(n, 0.05):.2f}R          | "
              + " / ".join(f"{100*potencia(m, n, 0.01):4.0f}%" for m in (0.05, 0.10, 0.20, 0.30)))
    print("   H4 (contraste de dos grupos, mitad y mitad): MDE80% α=0,01 de la DIFERENCIA ≈ "
          + ", ".join(f"N={n}: {mde(n/4, 0.01):.2f}R" for n in (20, 30, 40)))
    print("   Lectura: con estos N solo se podría detectar un efecto grande (≥ ~0,4–0,6R por operación). Un borde real de +0,05–0,10R")
    print("   tendría potencia < 15 %: un resultado NO significativo NO es evidencia de que no hay borde, y uno significativo con N chico")
    print("   tiene alta probabilidad de estar inflado (maldición del ganador).")
