"""MISSION_002 / C6 — PRUEBA DE FACTIBILIDAD de la captura (MT5 en SOLO LECTURA). No es la captura.

Comprueba, sin guardar precios:
  1. que el paquete MetaTrader5 se conecta al terminal abierto (sin pasar credenciales);
  2. que existen los 3 símbolos y qué campos de costo informa symbol_info (spread, swap, contrato…);
  3. que copy_ticks_range devuelve ticks con BID y ASK separados (solo cuenta ticks y lista los campos, de los
     ÚLTIMOS 10 MINUTOS; no guarda ni imprime ningún precio);
  4. que el reloj del servidor es NY + 7 h (chequeo en vivo contra el reloj UTC de la PC);
  5. el tipo de cuenta (demo/real/concurso), el nombre del servidor y la moneda. NO lee usuario, nombre ni saldo.
Escribe `factibilidad_c6.json` en la carpeta indicada.

Uso: python -I factibilidad_mt5.py CARPETA_SALIDA"""
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import captura_c6 as c

def principal(argv, ahora_utc=None):
    out = argv[0]; os.makedirs(out, exist_ok=True); ahora = ahora_utc or dt.datetime.now(c.UTC)
    mt5 = c.cargar_mt5(); res = dict(ejecutado_utc=ahora.isoformat(timespec="seconds"))
    if not mt5.initialize(): raise SystemExit(f"No se pudo conectar al terminal MT5: {mt5.last_error()}")
    try:
        ti = mt5.terminal_info(); ai = mt5.account_info()
        res["terminal"] = {k: getattr(ti, k, None) for k in ("build", "connected", "company", "trade_allowed", "tradeapi_disabled")}
        res["cuenta"] = {k: getattr(ai, k, None) for k in ("server", "currency", "trade_mode", "margin_mode")}   # sin login, nombre ni saldo
        res["reloj"] = c.verificar_reloj(mt5, ahora)
        res["simbolos"] = {}
        for s in c.SIMBOLOS:
            i = mt5.symbol_info(s)
            if i is None: res["simbolos"][s] = "NO EXISTE"; continue
            mt5.symbol_select(s, True)
            tk = mt5.copy_ticks_range(s, ahora - dt.timedelta(minutes=10), ahora + dt.timedelta(hours=4), mt5.COPY_TICKS_ALL)
            campos = list(tk.dtype.names) if tk is not None and hasattr(tk, "dtype") else None
            res["simbolos"][s] = dict(symbol_info={k: getattr(i, k, None) for k in c.CAMPOS_SYMBOL_INFO if k not in ("spread",)},
                                      ticks_ultimos_10min=None if tk is None else len(tk), campos_tick=campos,
                                      tiene_bid_y_ask=bool(campos and "bid" in campos and "ask" in campos),
                                      error=None if tk is not None else str(mt5.last_error()))
    finally:
        mt5.shutdown()
    with open(os.path.join(out, "factibilidad_c6.json"), "w", encoding="utf-8") as fh: json.dump(res, fh, indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str)); return res

if __name__ == "__main__":
    principal(sys.argv[1:])
