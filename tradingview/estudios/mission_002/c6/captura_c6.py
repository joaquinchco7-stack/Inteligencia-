"""MISSION_002 / C6 — CAPTURA PROSPECTIVA de cotizaciones BID/ASK de FundedNext (MT5 en SOLO LECTURA).

QUÉ HACE: para cada día UTC ya terminado D, con T0 ≤ D < T_FIN, y para cada símbolo autorizado (EURUSD, GBPUSD,
XAUUSD), pide al terminal MT5 abierto en la PC del usuario TODOS los ticks del día (COPY_TICKS_ALL: cada cambio de
cotización, sin muestreo periódico) y las velas M1. Los guarda SIN MODIFICAR, calcula su sha256 y agrega una línea a un
manifiesto append-only. Además guarda una foto diaria de symbol_info (spread actual, swap, tamaño de contrato).
QUÉ NO HACE: no envía, chequea ni modifica órdenes; no lee usuario, nombre, saldo ni historial de la cuenta; no calcula
estadísticas de spread (se calculan recién en el análisis, al cerrar la captura); no interpola; no lee días anteriores a T0
(ni ningún dato del holdout histórico) ni días sin terminar.

RELOJ: MT5 entrega la hora del SERVIDOR. Regla (verificada en D6 para 2024): servidor = hora de Nueva York + 7 h
(UTC+2 en invierno de EE. UU., UTC+3 en verano). Se convierte a UTC con zoneinfo, fecha por fecha. En cada corrida se
verifica en vivo contra el reloj UTC de la PC (si el mercado está abierto); si no coincide, se detiene.
Pedido de ticks: se pide la ventana [D − 4 h, D + 1 día + 4 h] y el archivo crudo guarda TODO lo que devolvió el terminal;
el filtro al día UTC se hace en el análisis. Así no depende de cómo interprete el terminal la hora del pedido.

Uso (en la PC con MT5 abierto y la cuenta ya conectada; nunca se pasan credenciales):
    python -I captura_c6.py CARPETA_DATOS T0 [--hasta AAAA-MM-DD]
T0 = fecha de inicio autorizada (AAAA-MM-DD, UTC). T_FIN = T0 + DURACION_DIAS (fijo en el preregistro)."""
import sys, os, io, csv, json, gzip, hashlib, datetime as dt
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
SIMBOLOS = ("EURUSD", "GBPUSD", "XAUUSD")       # no se agregan instrumentos sin autorización
SERVIDOR_MAS_NY_H = 7                           # servidor = NY + 7 h
DURACION_DIAS = 91                              # 13 semanas
MARGEN_H = 4                                    # ventana de pedido: ± 4 h alrededor del día UTC
TOL_RELOJ_S = 300                               # tolerancia del chequeo de reloj en vivo
CAMPOS_TICK = ("time", "bid", "ask", "last", "volume", "time_msc", "flags", "volume_real")
CAMPOS_M1 = ("time", "open", "high", "low", "close", "tick_volume", "spread", "real_volume")
CAMPOS_SYMBOL_INFO = ("name", "digits", "point", "spread", "spread_float", "trade_contract_size", "trade_mode",
                      "trade_calc_mode", "swap_mode", "swap_long", "swap_short", "swap_rollover3days",
                      "currency_base", "currency_profit", "volume_min", "volume_step")

def cargar_mt5():
    import MetaTrader5 as mt5                   # solo funciona en Windows con el terminal MT5 abierto
    return mt5

def offset_servidor_h(t_utc):
    """Horas que hay que sumar a UTC para obtener la hora del servidor en el instante t_utc."""
    return int(t_utc.astimezone(NY).utcoffset().total_seconds() // 3600) + SERVIDOR_MAS_NY_H

def servidor_a_utc_ms(t_srv_ms):
    """Hora del servidor (ms, como la entrega MT5) → UTC (ms). Dos pasadas para resolver el offset del instante."""
    g = t_srv_ms - offset_servidor_h(dt.datetime.fromtimestamp(t_srv_ms / 1000, UTC)) * 3_600_000
    return t_srv_ms - offset_servidor_h(dt.datetime.fromtimestamp(g / 1000, UTC)) * 3_600_000

def gz_determinista(texto):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g: g.write(texto.encode("utf-8"))
    return buf.getvalue()

def a_csv(arr, campos):
    s = io.StringIO(); w = csv.writer(s, lineterminator="\n"); w.writerow(campos)
    for r in arr: w.writerow([repr(r[c].item() if hasattr(r[c], "item") else r[c]) for c in campos])  # repr: sin pérdida
    return s.getvalue()

def escribir_nuevo(ruta, datos):
    """Nunca sobrescribe: si el archivo ya existe, se detiene (append-only)."""
    if os.path.exists(ruta): raise SystemExit(f"INTEGRIDAD: {ruta} ya existe; no se sobrescribe")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "xb") as fh: fh.write(datos)
    return hashlib.sha256(datos).hexdigest()

def anexar_manifiesto(carpeta, fila):
    with open(os.path.join(carpeta, "MANIFIESTO_C6.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(fila, ensure_ascii=False, sort_keys=True) + "\n")

def verificar_reloj(mt5, ahora_utc):
    """Compara la hora del último tick con el reloj UTC de la PC. Si el mercado está cerrado, no concluye."""
    resultados = {}
    for s in SIMBOLOS:
        t = mt5.symbol_info_tick(s)
        if t is None: resultados[s] = "sin tick"; continue
        dif = t.time - int(ahora_utc.timestamp())                  # ≈ offset del servidor (s) si el tick es reciente
        esperado = offset_servidor_h(ahora_utc) * 3600
        if abs(dif - esperado) <= TOL_RELOJ_S: resultados[s] = "OK"
        elif dif - esperado < -TOL_RELOJ_S: resultados[s] = "tick viejo (mercado cerrado o sin cotización): no concluye"
        else: raise SystemExit(f"INTEGRIDAD: reloj del servidor distinto del supuesto en {s}: dif {dif} s, esperado {esperado} s")
    return resultados

def calidad(arr, d):
    """Solo controles de calidad (conteos y anomalías); NO calcula estadísticas de spread."""
    ini = int(dt.datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp() * 1000); fin = ini + 86_400_000
    t = [servidor_a_utc_ms(int(r["time_msc"])) for r in arr]
    en = [i for i, x in enumerate(t) if ini <= x < fin]
    bid = [float(arr[i]["bid"]) for i in en]; ask = [float(arr[i]["ask"]) for i in en]; tt = [t[i] for i in en]
    gaps = [(b - a) / 1000 for a, b in zip(tt, tt[1:])]
    return dict(ticks_ventana=len(arr), ticks_dia_utc=len(en),
                cruzados_ask_menor_bid=sum(a < b for a, b in zip(ask, bid)), bloqueados_ask_igual_bid=sum(a == b for a, b in zip(ask, bid)),
                sin_bid_o_ask=sum((a <= 0 or b <= 0) for a, b in zip(ask, bid)),
                tiempo_no_monotono=sum(b < a for a, b in zip(tt, tt[1:])), duplicados=len(tt) - len(set(zip(tt, bid, ask))),
                minutos_con_tick=len({x // 60000 for x in tt}), hueco_max_s=max(gaps) if gaps else None)

def capturar_dia(mt5, carpeta, s, d, ahora_utc):
    desde = dt.datetime(d.year, d.month, d.day, tzinfo=UTC) - dt.timedelta(hours=MARGEN_H)
    hasta = desde + dt.timedelta(days=1, hours=2 * MARGEN_H)
    ticks = mt5.copy_ticks_range(s, desde, hasta, mt5.COPY_TICKS_ALL)
    if ticks is None: raise SystemExit(f"INTEGRIDAD: copy_ticks_range devolvió None para {s} {d}: {mt5.last_error()}")
    m1 = mt5.copy_rates_range(s, mt5.TIMEFRAME_M1, desde, hasta)
    if m1 is None: raise SystemExit(f"INTEGRIDAD: copy_rates_range devolvió None para {s} {d}: {mt5.last_error()}")
    base = os.path.join(carpeta, "crudo", s)
    h_t = escribir_nuevo(os.path.join(base, f"{s}_{d:%Y%m%d}_ticks.csv.gz"), gz_determinista(a_csv(ticks, CAMPOS_TICK)))
    h_m = escribir_nuevo(os.path.join(base, f"{s}_{d:%Y%m%d}_m1.csv.gz"), gz_determinista(a_csv(m1, CAMPOS_M1)))
    fila = dict(tipo="dia", simbolo=s, dia_utc=str(d), capturado_utc=ahora_utc.isoformat(timespec="seconds"),
                ventana_pedido_utc=[desde.isoformat(), hasta.isoformat()], sha256_ticks=h_t, sha256_m1=h_m, velas_m1=len(m1),
                **calidad(ticks, d))
    anexar_manifiesto(carpeta, fila); return fila

def foto_symbol_info(mt5, carpeta, ahora_utc):
    foto = {}
    for s in SIMBOLOS:
        i = mt5.symbol_info(s)
        if i is None: raise SystemExit(f"INTEGRIDAD: symbol_info({s}) devolvió None")
        foto[s] = {c: getattr(i, c, None) for c in CAMPOS_SYMBOL_INFO}
    datos = json.dumps(dict(capturado_utc=ahora_utc.isoformat(timespec="seconds"), simbolos=foto), sort_keys=True, indent=1).encode()
    h = escribir_nuevo(os.path.join(carpeta, "symbol_info", f"symbol_info_{ahora_utc:%Y%m%dT%H%M%SZ}.json"), datos)
    anexar_manifiesto(carpeta, dict(tipo="symbol_info", capturado_utc=ahora_utc.isoformat(timespec="seconds"), sha256=h))

def dias_pendientes(carpeta, t0, hasta, hoy_utc):
    t_fin = t0 + dt.timedelta(days=DURACION_DIAS)
    hechos = set()
    ruta = os.path.join(carpeta, "MANIFIESTO_C6.jsonl")
    if os.path.exists(ruta):
        for l in open(ruta, encoding="utf-8"):
            f = json.loads(l)
            if f.get("tipo") == "dia": hechos.add((f["simbolo"], f["dia_utc"]))
    tope = min(hasta or hoy_utc, hoy_utc, t_fin)                    # nunca el día en curso ni después de T_FIN
    d = t0; out = []
    while d < tope:
        for s in SIMBOLOS:
            if (s, str(d)) not in hechos: out.append((s, d))
        d += dt.timedelta(days=1)
    return out

def principal(argv, ahora_utc=None):
    carpeta, t0 = argv[0], dt.date.fromisoformat(argv[1])
    hasta = dt.date.fromisoformat(argv[argv.index("--hasta") + 1]) if "--hasta" in argv else None
    ahora_utc = ahora_utc or dt.datetime.now(UTC); hoy = ahora_utc.date()
    if t0 > hoy: raise SystemExit("T0 todavía no llegó: no hay nada que capturar")
    mt5 = cargar_mt5()
    if not mt5.initialize(): raise SystemExit(f"No se pudo conectar al terminal MT5: {mt5.last_error()}")
    try:
        reloj = verificar_reloj(mt5, ahora_utc)
        os.makedirs(carpeta, exist_ok=True)
        anexar_manifiesto(carpeta, dict(tipo="corrida", inicio_utc=ahora_utc.isoformat(timespec="seconds"), t0=str(t0), reloj=reloj))
        foto_symbol_info(mt5, carpeta, ahora_utc)
        hechos = [capturar_dia(mt5, carpeta, s, d, ahora_utc) for s, d in dias_pendientes(carpeta, t0, hasta, hoy)]
    finally:
        mt5.shutdown()
    print(f"C6 captura · {len(hechos)} archivos-día nuevos · reloj {reloj}")
    for f in hechos: print(f"  {f['simbolo']} {f['dia_utc']}: ticks día {f['ticks_dia_utc']} · minutos con tick {f['minutos_con_tick']}"
                           f" · cruzados {f['cruzados_ask_menor_bid']} · hueco máx {f['hueco_max_s']} s")
    return hechos

if __name__ == "__main__":
    principal(sys.argv[1:])
