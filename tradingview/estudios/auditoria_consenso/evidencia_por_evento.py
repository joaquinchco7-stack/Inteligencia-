"""Evidencia por evento del consenso de Forex Factory (pedido JARVIS ronda 4). No usa precios.
Para cada uno de los 120 eventos CPI/NFP 2018–2022:
  A  = snapshot de Wayback ANTERIOR a las 08:30 NY del día del dato, que muestra la fila del evento → forecast verificable antes del dato.
  B  = snapshot del MISMO día posterior al dato (forecast congelado + actual de primera publicación). Evidencia más débil.
  FALTANTE = sin snapshot utilizable. No se reconstruye nada.
Además compara: forecast del snapshot vs forecast que FF muestra hoy; actual FF vs primera publicación FRED (ALFRED).
Uso: python3 -I evidencia_por_evento.py EVENTOS_CSV PARSE_WAYBACK_CSV > evidencia.csv"""
import csv, sys, datetime as dt
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
ev = list(csv.DictReader(open(sys.argv[1])))
sn = list(csv.DictReader(open(sys.argv[2])))
w = csv.writer(sys.stdout)
w.writerow(["serie", "fecha", "fuente", "unidad", "nivel_evidencia", "snapshot_utc", "horas_antes_del_dato", "forecast_snapshot",
            "forecast_ff_hoy", "forecast_igual", "actual_ff_hoy", "primera_pub_fred", "actual_igual_primera_pub", "actual_en_snapshot_B", "nota"])
for e in ev:
    f = dt.date.fromisoformat(e["fecha"]); rel = dt.datetime.combine(f, dt.time(8, 30), NY)
    dia = f"{f:%b} {f.day}"
    c = []
    for s in sn:
        if s["evento"] != e["serie"] or s["dia_en_snapshot"] != dia: continue
        t = dt.datetime.strptime(s["snapshot"], "%Y%m%d%H%M%S").replace(tzinfo=UTC)
        if t.year != f.year and abs((t.date() - f).days) > 10: continue
        if abs((t.date() - f).days) > 8: continue
        c.append((t, s))
    pre = sorted([x for x in c if x[0] < rel], key=lambda x: x[0])
    pos = sorted([x for x in c if x[0] >= rel and x[0].astimezone(NY).date() == f], key=lambda x: x[0])
    unidad = "miles de empleos (K), cambio mensual" if e["serie"] == "NFP" else "% m/m, 1 decimal"
    act_ok = "sí" if e["actual_ff_hoy"] == e["primera_pub_fred"] else "NO"
    if pre:
        t, s = pre[-1]; nivel = "A"; fc = s["forecast_en_snapshot"]; aB = ""
        h = (rel - t).total_seconds() / 3600
    elif pos:
        t, s = pos[0]; nivel = "B"; fc = s["forecast_en_snapshot"]; aB = s["actual_en_snapshot"]
        h = (rel - t).total_seconds() / 3600
    else:
        w.writerow([e["serie"], e["fecha"], "Forex Factory vía Wayback", unidad, "FALTANTE", "", "", "", e["forecast_ff"], "",
                    e["actual_ff_hoy"], e["primera_pub_fred"], act_ok, "", "sin snapshot de la semana del dato"]); continue
    w.writerow([e["serie"], e["fecha"], "Forex Factory vía Wayback", unidad, nivel, t.strftime("%Y%m%d%H%M%S"), f"{h:.1f}", fc,
                e["forecast_ff"], "sí" if fc == e["forecast_ff"] else "NO", e["actual_ff_hoy"], e["primera_pub_fred"], act_ok, aB, ""])
