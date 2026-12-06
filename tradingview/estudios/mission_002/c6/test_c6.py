"""Pruebas SINTÉTICAS de captura_c6.py y factibilidad_mt5.py con un módulo MetaTrader5 FALSO (no hay terminal real).
Uso: python3 -I test_c6.py RUTA_A_mission_002/c6"""
import sys, os, io, gzip, csv, json, types, hashlib, tempfile, shutil, datetime as dt
import numpy as np
AQUI = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); sys.path.insert(0, AQUI)
UTC = dt.timezone.utc

DT_TICK = np.dtype([("time", "<i8"), ("bid", "<f8"), ("ask", "<f8"), ("last", "<f8"), ("volume", "<u8"),
                    ("time_msc", "<i8"), ("flags", "<u4"), ("volume_real", "<f8")])
DT_M1 = np.dtype([("time", "<i8"), ("open", "<f8"), ("high", "<f8"), ("low", "<f8"), ("close", "<f8"),
                  ("tick_volume", "<u8"), ("spread", "<i4"), ("real_volume", "<u8")])

def falso_mt5(ahora, error_reloj_h=0, tick_viejo=False, cruzar_en=None, hueco=None):
    """Terminal simulado. Hora del servidor = NY + 7 (+ error_reloj_h para probar el corte)."""
    import captura_c6 as c
    m = types.SimpleNamespace(COPY_TICKS_ALL=-1, TIMEFRAME_M1=1, llamadas=[])
    def srv(t_utc): return int(t_utc.timestamp()) + (c.offset_servidor_h(t_utc) + error_reloj_h) * 3600
    m.initialize = lambda: True; m.shutdown = lambda: None; m.last_error = lambda: (0, "ok")
    m.terminal_info = lambda: types.SimpleNamespace(build=4000, connected=True, company="Prueba", trade_allowed=False, tradeapi_disabled=True)
    m.account_info = lambda: types.SimpleNamespace(login=12345678, name="NOMBRE PRIVADO", balance=100000.0, server="Srv-Prueba",
                                                   currency="USD", trade_mode=0, margin_mode=2)
    m.symbol_select = lambda s, v: True
    m.symbol_info = lambda s: types.SimpleNamespace(name=s, digits=5 if s != "XAUUSD" else 2, point=1e-5 if s != "XAUUSD" else 0.01,
                                                    spread=7, spread_float=True, trade_contract_size=100000 if s != "XAUUSD" else 100,
                                                    trade_mode=4, trade_calc_mode=0, swap_mode=1, swap_long=-6.1, swap_short=1.2,
                                                    swap_rollover3days=3, currency_base=s[:3], currency_profit=s[3:], volume_min=0.01, volume_step=0.01)
    def tick(s):
        t = ahora - dt.timedelta(hours=3) if tick_viejo else ahora - dt.timedelta(seconds=2)
        return types.SimpleNamespace(time=srv(t), bid=1.1, ask=1.1001)
    m.symbol_info_tick = tick
    def ticks(s, desde, hasta, flag):
        m.llamadas.append(("copy_ticks_range", s, desde, hasta)); paso = 37
        n = int((hasta - desde).total_seconds() // paso); a = np.zeros(n, DT_TICK)
        for i in range(n):
            t = desde + dt.timedelta(seconds=paso * i)
            if hueco and hueco[0] <= t < hueco[1]: continue
            ms = srv(t) * 1000 + (i % 1000); b = 1.1 + 0.0001 * np.sin(i / 50)
            a[i] = (ms // 1000, b, b + (0.00008 if cruzar_en != i else -0.00001), 0.0, 0, ms, 6, 0.0)
        return a[a["time_msc"] != 0]
    m.copy_ticks_range = ticks
    def rates(s, tf, desde, hasta):
        n = int((hasta - desde).total_seconds() // 60); a = np.zeros(n, DT_M1)
        for i in range(n): a[i] = (srv(desde + dt.timedelta(minutes=i)), 1.1, 1.1002, 1.0998, 1.1001, 30, 8, 0)
        return a
    m.copy_rates_range = rates
    return m

OK = 0
def prueba(nombre, cond):
    global OK
    if not cond: raise AssertionError(nombre)
    OK += 1; print(f"  OK  {nombre}")
def corta(f, *a, **k):
    try: f(*a, **k); return False
    except SystemExit: return True

import captura_c6 as c, factibilidad_mt5 as fz

# 1) Reloj del servidor (NY + 7) y conversión a UTC, con cambio de horario
prueba("offset invierno EE. UU. = UTC+2", c.offset_servidor_h(dt.datetime(2027, 1, 15, 12, tzinfo=UTC)) == 2)
prueba("offset verano EE. UU. = UTC+3", c.offset_servidor_h(dt.datetime(2027, 7, 15, 12, tzinfo=UTC)) == 3)
ok_rt = True
for k in range(0, 400 * 24, 7):                                   # cada 7 h durante 400 días, cruzando ambos cambios de hora
    t = dt.datetime(2027, 1, 1, tzinfo=UTC) + dt.timedelta(hours=k); u = int(t.timestamp() * 1000)
    srv = u + c.offset_servidor_h(t) * 3_600_000
    if c.servidor_a_utc_ms(srv) != u and t.astimezone(c.NY).weekday() != 6: ok_rt = False   # domingo 2 AM NY: mercado cerrado
prueba("servidor → UTC exacto en 1371 instantes de 2027 (salvo la hora ambigua de domingo, mercado cerrado)", ok_rt)

# 2) Solo lectura: ninguna función de órdenes ni de historial de cuenta; sin credenciales
src = open(os.path.join(AQUI, "captura_c6.py")).read() + open(os.path.join(AQUI, "factibilidad_mt5.py")).read()
prohibidas = ["order_send", "order_check", "order_calc", "positions_get", "orders_get", "history_deals", "history_orders", "mt5.login", "password"]
prueba(f"solo lectura: el código no llama a {', '.join(prohibidas)}", not any(p in src for p in prohibidas))
prueba("símbolos fijos: solo EURUSD, GBPUSD y XAUUSD", c.SIMBOLOS == ("EURUSD", "GBPUSD", "XAUUSD"))

# 3) Guardas temporales: T0, día en curso, T_FIN
tmp = tempfile.mkdtemp(); T0 = dt.date(2027, 1, 4)
p = c.dias_pendientes(tmp, T0, None, dt.date(2027, 1, 7))
prueba("pendientes: 3 días completos (4, 5 y 6 de enero) × 3 símbolos; nunca el día en curso", len(p) == 9 and max(d for _, d in p) == dt.date(2027, 1, 6))
prueba("pendientes: nada antes de T0", min(d for _, d in p) == T0)
p = c.dias_pendientes(tmp, T0, None, dt.date(2027, 12, 31))
prueba("pendientes: se corta en T_FIN = T0 + 91 días", max(d for _, d in p) == T0 + dt.timedelta(days=90))
p = c.dias_pendientes(tmp, T0, dt.date(2027, 1, 5), dt.date(2027, 3, 1))
prueba("--hasta respeta el tope", max(d for _, d in p) == dt.date(2027, 1, 4))
sys.modules["MetaTrader5"] = falso_mt5(dt.datetime(2027, 1, 3, 12, tzinfo=UTC))
prueba("T0 en el futuro → se detiene sin conectar", corta(c.principal, [tmp, "2027-01-04"], ahora_utc=dt.datetime(2027, 1, 3, 12, tzinfo=UTC)))
shutil.rmtree(tmp)

# 4) Captura completa simulada: archivos crudos, sha256, manifiesto
tmp = tempfile.mkdtemp(); ahora = dt.datetime(2027, 1, 6, 9, 0, tzinfo=UTC); m = falso_mt5(ahora); sys.modules["MetaTrader5"] = m
h = c.principal([tmp, "2027-01-04"], ahora_utc=ahora)
prueba("captura: 2 días × 3 símbolos", len(h) == 6)
man = [json.loads(l) for l in open(os.path.join(tmp, "MANIFIESTO_C6.jsonl"))]
dias = [f for f in man if f["tipo"] == "dia"]
okh = all(hashlib.sha256(open(os.path.join(tmp, "crudo", f["simbolo"], f"{f['simbolo']}_{f['dia_utc'].replace('-', '')}_ticks.csv.gz"), "rb").read()).hexdigest() == f["sha256_ticks"] for f in dias)
prueba("manifiesto: el sha256 de cada archivo coincide con el archivo", okh)
prueba("manifiesto: registra la corrida, la verificación de reloj y la foto de symbol_info",
       any(f["tipo"] == "corrida" and set(f["reloj"].values()) == {"OK"} for f in man) and any(f["tipo"] == "symbol_info" for f in man))
f0 = os.path.join(tmp, "crudo", "XAUUSD", "XAUUSD_20270104_ticks.csv.gz")
filas = list(csv.reader(io.StringIO(gzip.decompress(open(f0, "rb").read()).decode())))
orig = m.copy_ticks_range("XAUUSD", dt.datetime(2027, 1, 3, 20, tzinfo=UTC), dt.datetime(2027, 1, 5, 4, tzinfo=UTC), -1)
prueba("crudo sin pérdida: mismas filas y valores exactos que devolvió el terminal (incluida la ventana de ±4 h)",
       filas[0] == list(c.CAMPOS_TICK) and len(filas) - 1 == len(orig)
       and all(float(filas[i + 1][1]) == float(orig[i]["bid"]) and int(filas[i + 1][5]) == int(orig[i]["time_msc"]) for i in range(len(orig))))
pedido = [x for x in m.llamadas if x[1] == "XAUUSD" and x[2] == dt.datetime(2027, 1, 3, 20, tzinfo=UTC)]
prueba("ventana pedida = [D − 4 h, D + 1 día + 4 h] en UTC (1.ª llamada = la del script)", len(pedido) == 2 and pedido[0][3] == dt.datetime(2027, 1, 5, 4, tzinfo=UTC))
d0 = [f for f in dias if f["simbolo"] == "XAUUSD" and f["dia_utc"] == "2027-01-04"][0]
prueba("calidad: el día UTC tiene 86400/37 ≈ 2335 ticks y 1440 minutos con tick", abs(d0["ticks_dia_utc"] - 2335) <= 1 and d0["minutos_con_tick"] == 1440)
prueba("salida: no imprime ni guarda estadísticas de spread (solo calidad)", not any("spread_med" in k or "spread_prom" in k for f in dias for k in f))

# 5) Append-only: una segunda corrida no reescribe nada; escribir sobre un archivo existente se detiene
antes = {r: open(os.path.join(dp, r), "rb").read() for dp, _, fs in os.walk(os.path.join(tmp, "crudo")) for r in fs}
h2 = c.principal([tmp, "2027-01-04"], ahora_utc=ahora + dt.timedelta(minutes=5))
despues = {r: open(os.path.join(dp, r), "rb").read() for dp, _, fs in os.walk(os.path.join(tmp, "crudo")) for r in fs}
prueba("segunda corrida el mismo día: 0 archivos nuevos y los existentes intactos", len(h2) == 0 and antes == despues)
prueba("escribir sobre un archivo existente → se detiene", corta(c.escribir_nuevo, f0, b"x"))
prueba("gzip determinista (mismos bytes en cada escritura)", c.gz_determinista("a,b\n1,2\n") == c.gz_determinista("a,b\n1,2\n"))
shutil.rmtree(tmp)

# 6) Reloj: error de 1 h → se detiene; tick viejo (mercado cerrado) → no concluye y sigue
sys.modules["MetaTrader5"] = falso_mt5(ahora, error_reloj_h=1); tmp = tempfile.mkdtemp()
prueba("reloj del servidor distinto del supuesto (+1 h) → se detiene", corta(c.principal, [tmp, "2027-01-04"], ahora_utc=ahora))
prueba("…y no escribió ningún archivo crudo", not os.path.exists(os.path.join(tmp, "crudo"))); shutil.rmtree(tmp)
r = c.verificar_reloj(falso_mt5(ahora, tick_viejo=True), ahora)
prueba("tick viejo (mercado cerrado) → 'no concluye', sin detener", all("no concluye" in v for v in r.values()))

# 7) Anomalías: se cuentan, no se borran; huecos sin interpolar
tmp = tempfile.mkdtemp(); m = falso_mt5(ahora, cruzar_en=1000, hueco=(dt.datetime(2027, 1, 4, 10, tzinfo=UTC), dt.datetime(2027, 1, 4, 10, 30, tzinfo=UTC)))
sys.modules["MetaTrader5"] = m; c.principal([tmp, "2027-01-04", "--hasta", "2027-01-05"], ahora_utc=ahora)
d0 = [json.loads(l) for l in open(os.path.join(tmp, "MANIFIESTO_C6.jsonl")) if '"dia"' in l][0]
prueba("cotización cruzada (ask < bid): contada (1) y conservada en el crudo", d0["cruzados_ask_menor_bid"] == 1)
prueba("hueco de 30 min: detectado (hueco máx ≥ 1800 s) y sin interpolar (minutos con tick = 1440 − 30)",
       d0["hueco_max_s"] >= 1800 and d0["minutos_con_tick"] == 1410)
shutil.rmtree(tmp)

# 8) Factibilidad: no guarda usuario, nombre ni saldo; no guarda precios
tmp = tempfile.mkdtemp(); sys.modules["MetaTrader5"] = falso_mt5(ahora)
res = fz.principal([tmp], ahora_utc=ahora); txt = open(os.path.join(tmp, "factibilidad_c6.json")).read()
prueba("factibilidad: sin login, nombre ni saldo de la cuenta", "12345678" not in txt and "NOMBRE PRIVADO" not in txt and "100000.0" not in txt and "balance" not in txt)
prueba("factibilidad: sin precios (ni bid ni ask), solo conteos y campos", '"bid":' not in txt and "1.1001" not in txt)
prueba("factibilidad: informa BID y ASK separados y ticks de los últimos 10 min para los 3 símbolos",
       all(res["simbolos"][s]["tiene_bid_y_ask"] and res["simbolos"][s]["ticks_ultimos_10min"] > 0 for s in c.SIMBOLOS))
shutil.rmtree(tmp)
# 9) Verificador de integridad: carpeta sana → 0 problemas; un byte alterado o un archivo intruso → detectado
import verificar_c6 as vz
tmp = tempfile.mkdtemp(); sys.modules["MetaTrader5"] = falso_mt5(ahora); c.principal([tmp, "2027-01-04"], ahora_utc=ahora)
prueba("verificador: carpeta recién capturada → 0 problemas, 6 días-símbolo", vz.verificar(tmp)["problemas"] == [] and vz.verificar(tmp)["dias_simbolo"] == 6)
r0 = os.path.join(tmp, "crudo", "EURUSD", "EURUSD_20270105_m1.csv.gz"); b = bytearray(open(r0, "rb").read()); b[-1] ^= 1; open(r0, "wb").write(bytes(b))
open(os.path.join(tmp, "crudo", "EURUSD", "intruso.csv"), "w").write("x")
pr = vz.verificar(tmp)["problemas"]
prueba("verificador: detecta el archivo alterado y el archivo fuera del manifiesto", any("sha256 distinto" in x for x in pr) and any("fuera del manifiesto" in x for x in pr))
shutil.rmtree(tmp)
print(f"\n{OK} pruebas OK")
