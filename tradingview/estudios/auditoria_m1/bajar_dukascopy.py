"""D6 paso 1 — descarga de datos ORIGINALES de Dukascopy (sin transformar). XAUUSD.
Modos:
  min    velas M1 diarias BID y ASK ({BID,ASK}_candles_min_1.bi5) de 2018-01-01 a 2022-12-31
  dias   lo mismo, solo para las fechas de una lista (AAAA-MM-DD por línea)
  ticks  archivos horarios de ticks (HHh_ticks.bi5) de una lista "AAAA-MM-DD HH" (hora UTC)
En la URL de Dukascopy el mes va de 00 a 11.
Guarda cada archivo tal cual (LZMA) y un registro CSV con url, bytes, sha256, código HTTP y hora de descarga.
Con 12 conexiones el servidor empezó a responder 503 y a cortar conexiones; con 2+4 conexiones respondió 429 (límite de solicitudes).
Por defecto 1 conexión, pausa de 1 s (variable PAUSA), y ante 429/503 espera 60 s × intento (hasta 8 intentos).
Variable LADOS (por defecto "BID,ASK"): lados a bajar en los modos min y dias.
Uso: python3 bajar_dukascopy.py {min|dias|ticks} CARPETA [lista]"""
import sys, os, time, hashlib, datetime as dt, subprocess, csv
from concurrent.futures import ThreadPoolExecutor
B = "https://datafeed.dukascopy.com/datafeed/XAUUSD"

def bajar(url, dest):
    if os.path.exists(dest): return None
    cod = ""; r = None
    for k in range(8):
        r = subprocess.run(["curl", "-sS", "--http1.1", "-m", "120", "-A", "Mozilla/5.0", "-o", dest + ".tmp", "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        cod = r.stdout.strip()
        if cod == "200" and os.path.exists(dest + ".tmp") and open(dest + ".tmp", "rb").read(6) == b"<html>":
            cod = "200-html"; time.sleep(10 * (k + 1)); continue
        if cod in ("200", "404"):
            if cod == "404": open(dest + ".tmp", "wb").close()
            os.replace(dest + ".tmp", dest)
            h = hashlib.sha256(open(dest, "rb").read()).hexdigest()
            time.sleep(float(os.environ.get("PAUSA", "1")))
            return [url, os.path.basename(dest), os.path.getsize(dest), h, cod, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")]
        time.sleep(60 * (k + 1) if cod in ("429", "503") else 5 * (k + 1))   # 429/503 = límite del servidor: esperar más
    return [url, os.path.basename(dest), -1, "", "FALLO:" + cod, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")]

def tareas(modo, out, lista=None):
    if modo in ("min", "dias"):
        if modo == "min":
            fechas = [dt.date(2018, 1, 1) + dt.timedelta(days=i) for i in range((dt.date(2022, 12, 31) - dt.date(2018, 1, 1)).days + 1)]
        else:
            fechas = [dt.date.fromisoformat(x.strip()) for x in open(lista) if x.strip()]
        for d in fechas:
            for lado in os.environ.get("LADOS", "BID,ASK").split(","):   # LADOS=BID: solo BID (referencia 2016–17 de H4)
                yield f"{B}/{d.year}/{d.month-1:02d}/{d.day:02d}/{lado}_candles_min_1.bi5", f"{out}/{lado}_{d:%Y%m%d}.bi5"
    else:
        for ln in open(lista):
            if not ln.strip(): continue
            f, h = ln.split(); d = dt.date.fromisoformat(f); h = int(h)
            yield f"{B}/{d.year}/{d.month-1:02d}/{d.day:02d}/{h:02d}h_ticks.bi5", f"{out}/T_{d:%Y%m%d}_{h:02d}.bi5"

if __name__ == "__main__":
    modo, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    reg = open(f"{out}/registro_descarga.csv", "a", newline=""); w = csv.writer(reg)
    with ThreadPoolExecutor(int(os.environ.get("HILOS", "1"))) as ex:
        for i, r in enumerate(ex.map(lambda t: bajar(*t), tareas(modo, out, sys.argv[3] if len(sys.argv) > 3 else None))):
            if r: w.writerow(r); reg.flush()
            if i % 50 == 0: print(i, flush=True)
    print("FIN", flush=True)
