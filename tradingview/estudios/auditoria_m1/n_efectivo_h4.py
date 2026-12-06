"""N EFECTIVO DE H4 según la aclaración 3 (A.1–A.4) y la confirmación de JARVIS. NO calcula rangos, compresión,
señales, entradas ni resultados: solo decide qué eventos son válidos y documenta las 20 referencias de cada evaluado.

Evento de referencia válido (A.1): CPI/NFP con fecha oficial · hora 08:30 ET · archivo M1 BID de Dukascopy presente
  · los 60 minutos 07:30–08:29 NY con operaciones reales (ni ausentes ni de relleno: volumen 0 y precio plano).
  No requiere consenso. Fuentes: 2016–17 FRED/ALFRED vintage dates; 2018–22 lista de eventos del estudio.
Evento evaluado válido (A.2): 2018–2022 · cumple A.1 · ventana crítica H4 COMPLETO/INCOMPLETO en cobertura_detallada
  · consenso FF VERIFICADO · |sorpresa| ≥ umbral de H1/H2 (CPI 0,1 pp; NFP 50K) · 20 referencias válidas del MISMO tipo,
  todas con fecha anterior (nunca él mismo). Si una referencia no es válida se saltea y se sigue hacia atrás; si no hay 20,
  NO EVALUABLE. El lookback nunca se reduce.
Hora: zoneinfo America/New_York fecha por fecha (horario de verano incluido), nunca un desfase fijo.

Uso: python3 -I n_efectivo_h4.py DUKA_MIN_2018_22 DUKA_BID_2016_17 EVENTOS_2018_22_CSV EVENTOS_REF_2016_17_CSV
                                 EVIDENCIA_CSV COBERTURA_POR_EVENTO_CSV CARPETA_SALIDA"""
import sys, os, csv, lzma, struct, hashlib, datetime as dt
from collections import Counter
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
LOOKBACK = 20

def ep(d, h, m, tz=NY): return int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp())

def num(x):
    x = (x or "").strip().replace("%", "").replace("K", "").replace(",", "")
    return float(x) if x not in ("", "-") else None

def clase(r):
    if r["nivel_evidencia"] != "A": return "FALTANTE"
    return "VERIFICADO" if r["forecast_igual"] == "sí" else "DISCREPANCIA"

def calidad_bid(carpeta, d):
    """→ (archivo, sha256 o '', minutos reales 07:30–08:29, ausentes, rellenos). No devuelve precios."""
    f = os.path.join(carpeta, f"BID_{d:%Y%m%d}.bi5")
    if not os.path.exists(f): return ("falta", "", 0, 60, 0)
    raw = open(f, "rb").read(); h = hashlib.sha256(raw).hexdigest()
    if not raw: return ("vacío", h, 0, 60, 0)
    x = lzma.decompress(raw); base = ep(d, 0, 0, UTC); rec = {}
    for i in range(len(x) // 24):
        t, o, c, l, hi, v = struct.unpack(">5if", x[i * 24:(i + 1) * 24])
        rec[base + t] = (v == 0 and o == c == l == hi)
    W = [ep(d, 7, 30) + 60 * k for k in range(60)]
    aus = sum(1 for m in W if m not in rec); rel = sum(1 for m in W if m in rec and rec[m])
    return ("ok", h, 60 - aus - rel, aus, rel)

if __name__ == "__main__":
    DK, DR, EV, ER, EVI, COB, OUT = sys.argv[1:8]; os.makedirs(OUT, exist_ok=True)
    todos = []
    for r in csv.DictReader(open(ER)):
        todos.append(dict(serie=r["serie"], fecha=dt.date.fromisoformat(r["fecha"]), hora=r["hora_ny"], fuente=r["fuente"], carpeta=DR))
    for r in csv.DictReader(open(EV)):
        todos.append(dict(serie=r["serie"], fecha=dt.date.fromisoformat(r["fecha"]), hora=r["hora_ff_ny"],
                          fuente="lista del estudio 2018–22 (FF + primera publicación FRED/ALFRED)", carpeta=DK))
    for e in todos:
        a, h, real, aus, rel = calidad_bid(e["carpeta"], e["fecha"])
        e.update(archivo=a, sha256=h, min_reales=real, ausentes=aus, rellenos=rel,
                 ref_valida=(e["hora"] == "08:30" and a == "ok" and real == 60))
    evi = {(r["serie"], r["fecha"]): r for r in csv.DictReader(open(EVI))}
    cob = {(r["serie"], r["fecha"]): r["estado"] for r in csv.DictReader(open(COB)) if r["hipotesis"] == "H4"}

    filas, refs = [], []
    for e in sorted(todos, key=lambda z: (z["serie"], z["fecha"])):
        if e["fecha"].year < 2018: continue
        k = (e["serie"], str(e["fecha"])); r = evi[k]; cl = clase(r)
        fc = num(r["forecast_snapshot"]) if cl == "VERIFICADO" else None
        act = num(r["primera_pub_fred"]); s = None if fc is None or act is None else act - fc
        umb = 0.1 if e["serie"] == "CPI" else 50.0
        previas = sorted([z for z in todos if z["serie"] == e["serie"] and z["fecha"] < e["fecha"]], key=lambda z: z["fecha"], reverse=True)
        usadas, salteadas = [], []
        for z in previas:
            if len(usadas) == LOOKBACK: break
            (usadas if z["ref_valida"] else salteadas).append(z)
        motivos = []
        if cl != "VERIFICADO": motivos.append(f"consenso {cl}")
        elif s is None or abs(s) < umb - 1e-9: motivos.append(f"|sorpresa| {abs(s):g} < umbral {umb:g}" if s is not None else "sin sorpresa")
        if cob.get(k) not in ("COMPLETO", "INCOMPLETO"): motivos.append(f"cobertura H4 {cob.get(k)}")
        if not e["ref_valida"]: motivos.append(f"07:30–08:29 BID sin 60 min reales ({e['min_reales']})")
        if len(usadas) < LOOKBACK: motivos.append(f"solo {len(usadas)} referencias válidas")
        if cl == "VERIFICADO" and s is not None and abs(s) >= umb - 1e-9:
            estado = "EVALUABLE" if not motivos else "NO EVALUABLE"
        else:
            estado = "NO CANDIDATO"          # no cumple la condición de consenso/sorpresa de la v1: no es un evento de H4
        filas.append(dict(serie=e["serie"], fecha=str(e["fecha"]), anio=e["fecha"].year, consenso=cl,
                          sorpresa="" if s is None else round(s, 4), umbral=umb, cobertura_h4=cob.get(k),
                          min_reales_0730_0829=e["min_reales"], referencias_validas=len(usadas),
                          referencias_salteadas=len(salteadas), ref_mas_antigua=str(usadas[-1]["fecha"]) if usadas else "",
                          estado=estado, motivo="; ".join(motivos)))
        if estado == "EVALUABLE":
            for i, z in enumerate(usadas, 1):
                refs.append(dict(evento=f"{e['serie']} {e['fecha']}", orden=i, ref_serie=z["serie"], ref_fecha=str(z["fecha"]),
                                 ref_hora_ny=z["hora"], fuente=z["fuente"], archivo_bid=z["archivo"], sha256_bid=z["sha256"],
                                 min_reales=z["min_reales"], ausentes=z["ausentes"], rellenos=z["rellenos"]))
            for z in salteadas:
                refs.append(dict(evento=f"{e['serie']} {e['fecha']}", orden="salteada", ref_serie=z["serie"], ref_fecha=str(z["fecha"]),
                                 ref_hora_ny=z["hora"], fuente=z["fuente"], archivo_bid=z["archivo"], sha256_bid=z["sha256"],
                                 min_reales=z["min_reales"], ausentes=z["ausentes"], rellenos=z["rellenos"]))
    for nom, L in (("h4_eventos_evaluados.csv", filas), ("h4_referencias_usadas.csv", refs)):
        with open(os.path.join(OUT, nom), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(L[0])); w.writeheader(); w.writerows(L)

    print(f"N EFECTIVO DE H4 (aclaración 3) · generado {dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC · sin rangos ni resultados")
    R = [e for e in todos if e["fecha"].year < 2018]
    print(f"\n1) REFERENCIAS 2016–17 (solo BID): {len(R)} eventos · válidas {sum(e['ref_valida'] for e in R)} · "
          f"archivo falta {sum(e['archivo'] != 'ok' for e in R)} · con minutos faltantes/relleno {sum(e['archivo'] == 'ok' and e['min_reales'] < 60 for e in R)}")
    for e in R:
        if not e["ref_valida"]: print(f"   no válida: {e['serie']} {e['fecha']} archivo {e['archivo']} · reales {e['min_reales']} · ausentes {e['ausentes']} · relleno {e['rellenos']}")
    T = [e for e in todos if e["fecha"].year >= 2018]
    print(f"   referencias 2018–22 válidas: {sum(e['ref_valida'] for e in T)} de {len(T)}; no válidas: "
          f"{[(e['serie'], str(e['fecha']), e['min_reales']) for e in T if not e['ref_valida']]}")
    print("\n2) EVENTOS 2018–22 POR ESTADO")
    for s in ("CPI", "NFP"):
        print(f"   {s}: {dict(Counter(f['estado'] for f in filas if f['serie'] == s))}")
    print("\n3) N EFECTIVO (EVALUABLE) POR TIPO Y AÑO")
    E = [f for f in filas if f["estado"] == "EVALUABLE"]
    for s in ("CPI", "NFP"):
        print(f"   {s}: {sum(f['serie'] == s for f in E)} · por año {dict(sorted(Counter(f['anio'] for f in E if f['serie'] == s).items()))}")
    print(f"   TOTAL: {len(E)} · por subperíodo 2018–19 {sum(f['anio'] <= 2019 for f in E)} · 2020 {sum(f['anio'] == 2020 for f in E)} · 2021–22 {sum(f['anio'] >= 2021 for f in E)}")
    print("   (los grupos con/sin compresión NO se calculan aquí: requieren los rangos, que se calculan solo al correr H4 autorizada)")
    print("\n4) NO EVALUABLES (candidatos con consenso y sorpresa válidos que quedan afuera)")
    for f in filas:
        if f["estado"] == "NO EVALUABLE": print(f"   {f['serie']} {f['fecha']}: {f['motivo']}")
    print(f"\n5) Referencias por evento evaluable: ver h4_referencias_usadas.csv ({sum(1 for x in refs if x['orden'] != 'salteada')} filas usadas,"
          f" {sum(1 for x in refs if x['orden'] == 'salteada')} salteadas)")
    print("\nFIN")
