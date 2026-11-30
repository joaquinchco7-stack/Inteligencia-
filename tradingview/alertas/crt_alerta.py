#!/usr/bin/env python3
"""
Avisos CRT Ritmo · "Un CRT diario cada semana, un CRT de 4H cada día".

Revisa oro y BTC con velas públicas de Yahoo Finance y avisa cuando:
  · se confirma un CRT de 4H A FAVOR del CRT diario activo (alineado), o
  · se confirma un CRT diario nuevo (el plan de la semana).

Mismas reglas que el indicador CRT Ritmo de TradingView:
  · CRT alcista: la vela 2 barre el mínimo de la vela 1 (sin superar su máximo)
    y cierra dentro del rango. Bajista: al revés.
  · Objetivo: el extremo opuesto de la vela 1. Invalidación: cierre (de 1H)
    más allá de la mecha de la vela 2.
  · ★ si además hay un CRT semanal activo en la misma dirección.
  · Oro: solo CRT de 4H en velas clave (1 · 5 · 9 NY).
  · BTC: solo avisa los CRT con ★ (en los datos, BTC sin ★ dio resultado negativo).

Fuentes (aproximadas: los niveles pueden diferir un poco de tu broker):
  · Oro: GC=F (futuro COMEX). Velas de 4H/D/W ancladas a las 17:00 de NY,
    como el oro spot de OANDA.
  · BTC: BTC-USD. Velas ancladas a las 00:00 UTC, como Binance.

Uso: python3 crt_alerta.py [--ventana MINUTOS] [--historial]
Salida: líneas "ALERTA: ..." o "SIN NOVEDADES".
"""
import argparse
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
AR = ZoneInfo("America/Argentina/Buenos_Aires")

ACTIVOS = [
    # nombre, símbolo Yahoo, zona de anclaje, horas a sumar para que el día arranque a las 00
    {"nombre": "XAUUSD (oro)", "yahoo": "GC=F", "tz": NY, "shift": 7, "clave": True, "solo_estrella": False, "solo_clave": True},  # oro: solo velas clave 1/5/9 NY
    {"nombre": "BTCUSDT", "yahoo": "BTC-USD", "tz": timezone.utc, "shift": 0, "clave": False, "solo_estrella": True, "solo_clave": False},  # BTC: solo con ★ (semanal a favor)
]


def velas_1h(simbolo):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{simbolo}?interval=1h&range=60d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    out = []
    for i, t in enumerate(d["timestamp"]):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        out.append({"t": t, "o": o, "h": h, "l": l, "c": c})
    return out


def agrupar(h1, tf, tz, shift):
    """Agrupa velas de 1H en 4H / D / W. Devuelve velas con inicio y fin (epoch)."""
    grupos = {}
    for v in h1:
        loc = datetime.fromtimestamp(v["t"], tz) + timedelta(hours=shift)
        if tf == "4H":
            ini = loc.replace(hour=loc.hour - loc.hour % 4, minute=0, second=0, microsecond=0)
            dur = timedelta(hours=4)
        elif tf == "D":
            ini = loc.replace(hour=0, minute=0, second=0, microsecond=0)
            dur = timedelta(days=1)
        else:  # W, semana que arranca el lunes (domingo 17:00 NY en el oro)
            d0 = loc.replace(hour=0, minute=0, second=0, microsecond=0)
            ini = d0 - timedelta(days=d0.weekday())
            dur = timedelta(days=7)
        k = ini
        if k not in grupos:
            real_ini = ini - timedelta(hours=shift)
            grupos[k] = {"ini": real_ini.timestamp(), "fin": (real_ini + dur).timestamp(),
                         "o": v["o"], "h": v["h"], "l": v["l"], "c": v["c"]}
        else:
            g = grupos[k]
            g["h"] = max(g["h"], v["h"])
            g["l"] = min(g["l"], v["l"])
            g["c"] = v["c"]
    return [grupos[k] for k in sorted(grupos)]


def crt(v1, v2):
    """+1 alcista, -1 bajista, 0 nada."""
    if v2["l"] < v1["l"] and v2["h"] <= v1["h"] and v1["l"] < v2["c"] < v1["h"]:
        return 1
    if v2["h"] > v1["h"] and v2["l"] >= v1["l"] and v1["l"] < v2["c"] < v1["h"]:
        return -1
    return 0


def lista_crt(velas, ahora):
    """CRT confirmados (vela 2 cerrada) con su objetivo, invalidación y hora de confirmación."""
    out = []
    for i in range(1, len(velas)):
        v1, v2 = velas[i - 1], velas[i]
        if v2["fin"] > ahora:  # vela 2 todavía abierta
            continue
        d = crt(v1, v2)
        if d:
            out.append({"dir": d, "tgt": v1["h"] if d == 1 else v1["l"],
                        "inv": v2["l"] if d == 1 else v2["h"], "conf": v2["fin"],
                        "ini2": v2["ini"], "c2": v2["c"], "crh": v1["h"], "crl": v1["l"]})
    return out


def estado_en(crts, h1, T):
    """CRT activo en el momento T: el último confirmado antes de T que no tocó objetivo
    ni se invalidó (cierre de 1H) antes de T."""
    previos = [x for x in crts if x["conf"] <= T]
    if not previos:
        return None
    x = previos[-1]
    for v in h1:
        if v["t"] < x["conf"] or v["t"] + 3600 > T:
            continue
        if (x["dir"] == 1 and v["h"] >= x["tgt"]) or (x["dir"] == -1 and v["l"] <= x["tgt"]):
            return None
        if (x["dir"] == 1 and v["c"] < x["inv"]) or (x["dir"] == -1 and v["c"] > x["inv"]):
            return None
    return x


def flecha(d):
    return "▲" if d == 1 else "▼"


def fmt(p):
    return f"{p:,.2f}"


def revisar(a, ventana_min, historial=False):
    ahora = datetime.now(timezone.utc).timestamp()
    h1 = velas_1h(a["yahoo"])
    v4 = agrupar(h1, "4H", a["tz"], a["shift"])
    vd = agrupar(h1, "D", a["tz"], a["shift"])
    vw = agrupar(h1, "W", a["tz"], a["shift"])
    c4, cd, cw = lista_crt(v4, ahora), lista_crt(vd, ahora), lista_crt(vw, ahora)
    alertas = []

    def es_reciente(x):
        return ahora - ventana_min * 60 < x["conf"] <= ahora

    # CRT diario nuevo
    for x in cd:
        if es_reciente(x) or historial:
            w = estado_en(cw, h1, x["conf"])
            if a["solo_estrella"] and not (w and w["dir"] == x["dir"]):
                continue
            star = " · semanal a favor ★" if w and w["dir"] == x["dir"] else ""
            alertas.append(f"{a['nombre']} · CRT DIARIO {flecha(x['dir'])} · objetivo {fmt(x['tgt'])} · "
                           f"invalidación {fmt(x['inv'])}{star}")

    # CRT de 4H alineado con el diario
    for x in c4:
        if not (es_reciente(x) or historial):
            continue
        d = estado_en(cd, h1, x["conf"])
        if not d or d["dir"] != x["dir"]:
            continue
        w = estado_en(cw, h1, x["conf"])
        star = w is not None and w["dir"] == x["dir"]
        if a["solo_estrella"] and not star:
            continue
        ries = abs(x["c2"] - x["inv"])
        rr = abs(x["tgt"] - x["c2"]) / ries if ries > 0 else None
        mid = (x["crh"] + x["crl"]) / 2
        tp1 = mid if ((x["dir"] == 1 and mid > x["c2"]) or (x["dir"] == -1 and mid < x["c2"])) else (x["c2"] + x["tgt"]) / 2
        hny = datetime.fromtimestamp(x["ini2"], NY).hour
        har = datetime.fromtimestamp(x["ini2"], AR).hour
        clave = a["clave"] and hny in (1, 5, 9)
        if a.get("solo_clave") and not clave:
            continue
        alertas.append(
            f"{a['nombre']} · CRT 4H {flecha(x['dir'])} alineado con el diario"
            f"{' y el semanal ★' if star else ''}{' · vela clave' if clave else ''} · vela {har:02d}h AR · "
            f"Entrada 2 {fmt(x['c2'])} · Liquidez/SL {fmt(x['inv'])} · TP1 {fmt(tp1)} · TP2 {fmt(x['tgt'])}"
            f"{f' · R:R 1:{rr:.1f}' if rr else ''} · ✓ buscá tu entrada")

    # resumen del estado actual (para el informe, no es alerta)
    dA = estado_en(cd, h1, ahora)
    resumen = (f"{a['nombre']}: precio {fmt(h1[-1]['c'])} · "
               + (f"CRT D {flecha(dA['dir'])} activo, objetivo {fmt(dA['tgt'])}, invalidación {fmt(dA['inv'])}"
                  if dA else "sin CRT diario activo"))
    return alertas, resumen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ventana", type=int, default=125, help="minutos hacia atrás para considerar 'nuevo'")
    ap.add_argument("--historial", action="store_true", help="listar todos los CRT del historial (prueba)")
    args = ap.parse_args()
    todas, resumenes, errores = [], [], []
    for a in ACTIVOS:
        try:
            al, res = revisar(a, args.ventana, args.historial)
            todas += al
            resumenes.append(res)
        except Exception as e:  # una fuente caída no frena a la otra
            errores.append(f"{a['nombre']}: no pude leer precios ({e})")
    for x in todas:
        print("ALERTA:", x)
    if not todas:
        print("SIN NOVEDADES")
    for r in resumenes:
        print("ESTADO:", r)
    for e in errores:
        print("ERROR:", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
