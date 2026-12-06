"""Pruebas SINTÉTICAS / de reglas de calendario_mde_c1.py (no usan precios). Uso: python3 -I test_calendario_mde_c1.py RUTA_c1"""
import sys, os, math, tempfile, hashlib, datetime as dt
sys.path.insert(0, os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."))
import calendario_mde_c1 as c
D = dt.date; OK = 0
def prueba(n, cond):
    global OK
    if not cond: raise AssertionError(n)
    OK += 1; print("  OK ", n)

prueba("Pascua: 2003-04-20, 2008-03-23, 2011-04-24, 2013-03-31, 2014-04-20",
       [c.pascua(y) for y in (2003, 2008, 2011, 2013, 2014)] == [D(2003,4,20), D(2008,3,23), D(2011,4,24), D(2013,3,31), D(2014,4,20)])
f = set().union(*(c.feriados_uk(y) for y in range(2003, 2016)))
prueba("feriados UK especiales: 2011-04-29, 2012-06-04, 2012-06-05; 2012-05-28 NO es feriado",
       {D(2011,4,29), D(2012,6,4), D(2012,6,5)} <= f and D(2012,5,28) not in f)
prueba("Navidad con sustitutos: 2004 (sáb) → 27 y 28; 2005 (dom) → 26 y 27; 2009 (vie) → 25 y 28",
       {D(2004,12,27), D(2004,12,28), D(2005,12,26), D(2005,12,27), D(2009,12,25), D(2009,12,28)} <= f and D(2004,12,25) not in f)
prueba("13 años × 8 feriados + 2 extra (boda 2011, jubileo 2012) = 106", len(f) == 13 * 8 + 2)
cal = {r["mes"]: r for r in c.calendario()}
prueba("152 meses (2003-05..2015-12)", len(cal) == 152)
prueba("T con feriado UK al final del mes: 2004-05 → 05-28, 2009-08 → 08-28, 2010-05 → 05-28, 2013-03 → 03-28 (Viernes Santo), 2015-08 → 08-28",
       [cal[m]["T"] for m in ("2004-05", "2009-08", "2010-05", "2013-03", "2015-08")] == ["2004-05-28", "2009-08-28", "2010-05-28", "2013-03-28", "2015-08-28"])
prueba("T es siempre lunes a viernes y T-1 < T", all(D.fromisoformat(r["T"]).weekday() < 5 and r["T_menos_1"] < r["T"] for r in cal.values()))
prueba("T-1 salta fines de semana: 2014-06 T = lun 30 → T-1 = vie 27", cal["2014-06"]["T"] == "2014-06-30" and cal["2014-06"]["T_menos_1"] == "2014-06-27")
prueba("bloques: 11 / 117 / 13 / 11", [sum(r["bloque"] == b[0] for r in cal.values()) for b in c.BLOQUES] == [11, 117, 13, 11])
prueba("2015-01 (T = 30 ene) en B2; 2015-02 (T = 27 feb) en B3 con marca de ventana 5 min",
       cal["2015-01"]["bloque"].startswith("B2") and cal["2015-02"]["bloque"].startswith("B3") and "5min" in cal["2015-02"]["marcas"])
prueba("ningún mes de 2016 o posterior", max(cal) == "2015-12")
prueba("MDE: Fisher exacto para N_ef = 103, alfa 0,01, potencia 0,8 → tanh(3.168/10)",
       abs(c.mde_rho(103, 0.01, 0.80) - math.tanh((2.3263479 + 0.8416212) / 10)) < 1e-6)
prueba("MDE decrece con N y crece al exigir alfa menor", c.mde_rho(200, .01, .8) < c.mde_rho(100, .01, .8) < c.mde_rho(100, .001, .8))
prueba("N_ef: 2 pares independientes = 2M; idénticos = M", c.n_efectivo(50, 0) == 100 and c.n_efectivo(50, 1) == 50)
src = open(os.path.join(os.path.dirname(c.__file__), "calendario_mde_c1.py")).read()
prueba("sin acceso a precios ni red: no importa requests/urllib/socket/MetaTrader5 ni lee csv de precios",
       not any(x in src for x in ("requests", "urllib", "socket", "MetaTrader5", "read_csv", ".bi5", "http")))
t1, t2 = tempfile.mkdtemp(), tempfile.mkdtemp(); c.principal([t1]); c.principal([t2])
h = lambda d, n: hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest()
prueba("determinismo: dos corridas → mismos sha256 de calendario y MDE", h(t1, "calendario_c1.csv") == h(t2, "calendario_c1.csv") and h(t1, "mde_c1.txt") == h(t2, "mde_c1.txt"))
print(f"\n{OK} pruebas OK")
