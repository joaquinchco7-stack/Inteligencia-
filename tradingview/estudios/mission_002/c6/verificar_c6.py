"""MISSION_002 / C6 — VERIFICADOR DE INTEGRIDAD de la carpeta de captura (solo lee; no conecta a MT5; no calcula spreads).
Recalcula el sha256 de cada archivo del manifiesto, busca archivos crudos que no estén en el manifiesto,
días-símbolo duplicados y fallas del chequeo de reloj. Sale con código 1 si encuentra cualquier problema.
Uso: python -I verificar_c6.py CARPETA_CAPTURA"""
import sys, os, json, hashlib, datetime as dt

def sha(r): return hashlib.sha256(open(r, "rb").read()).hexdigest()

def verificar(carpeta):
    problemas, vistos, esperados = [], set(), set()
    filas = [json.loads(l) for l in open(os.path.join(carpeta, "MANIFIESTO_C6.jsonl"), encoding="utf-8")]
    for f in filas:
        if f["tipo"] == "dia":
            s, d = f["simbolo"], f["dia_utc"].replace("-", "")
            if (s, d) in vistos: problemas.append(f"día-símbolo duplicado en el manifiesto: {s} {d}")
            vistos.add((s, d))
            for tipo, clave in (("ticks", "sha256_ticks"), ("m1", "sha256_m1")):
                r = os.path.join(carpeta, "crudo", s, f"{s}_{d}_{tipo}.csv.gz"); esperados.add(os.path.normpath(r))
                if not os.path.exists(r): problemas.append(f"falta el archivo {r}")
                elif sha(r) != f[clave]: problemas.append(f"sha256 distinto: {r}")
        elif f["tipo"] == "symbol_info":
            t = dt.datetime.fromisoformat(f["capturado_utc"])
            r = os.path.join(carpeta, "symbol_info", f"symbol_info_{t:%Y%m%dT%H%M%SZ}.json"); esperados.add(os.path.normpath(r))
            if not os.path.exists(r): problemas.append(f"falta el archivo {r}")
            elif sha(r) != f["sha256"]: problemas.append(f"sha256 distinto: {r}")
        elif f["tipo"] == "corrida":
            malos = {k: v for k, v in f["reloj"].items() if v != "OK" and "no concluye" not in v}
            if malos: problemas.append(f"corrida {f['inicio_utc']}: reloj {malos}")
    for sub in ("crudo", "symbol_info"):
        for dp, _, fs in os.walk(os.path.join(carpeta, sub)):
            for x in fs:
                if os.path.normpath(os.path.join(dp, x)) not in esperados: problemas.append(f"archivo fuera del manifiesto: {os.path.join(dp, x)}")
    return dict(filas_manifiesto=len(filas), dias_simbolo=len(vistos), problemas=problemas)

if __name__ == "__main__":
    r = verificar(sys.argv[1]); print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(1 if r["problemas"] else 0)
