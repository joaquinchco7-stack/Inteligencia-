"""Patrón del trader de Instagram: en Nueva York el precio barre un máximo/mínimo cercano y se entra en la reversión,
stop 10 pips / objetivo 10 pips (1:1). Reglas fijadas antes de mirar resultados:
 · Niveles: máximo/mínimo de Asia (20-00 NY), de Londres (02-05 NY) y del día anterior (vela diaria 17:00 NY).
 · Ventana NY 07:00-11:00. Gatillo en M5: la vela pasa el nivel con la mecha y CIERRA de vuelta adentro
   (barrió el máximo → venta; barrió el mínimo → compra). Entrada al cierre; 1 trade por par y día (el primer barrido).
 · Gestión en M1, misma vela stop y objetivo → stop; cierre forzado 16:00 NY. Costo 0.7 pips ida y vuelta.
 · Filtros: ninguno · a favor del CRT diario · en contra del CRT diario.
 · Solo días con CRT diario activo a las 07 NY (los que hay en minutos).
Uso: python3 fx_barrido.py <carpeta_duka>"""
import sys, os, datetime, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from fx_ny import m5, ny, linea, mc, CORTE, PIP

def rango(m1, t0, t1):
    v=[x for x in m1 if t0<=x["t"]<t1]
    return (max(x["h"] for x in v), min(x["l"] for x in v)) if v else (None, None)

def gestion(m1, te, d, ent, ries, t16):
    sl=ent-d*ries; tp=ent+d*ries
    for v in m1:
        if v["t"]<te: continue
        if v["t"]>=t16: return d*(v["o"]-ent)/ries, v["t"]
        if (v["l"]<=sl if d==1 else v["h"]>=sl): return -1.0, v["t"]+60
        if (v["h"]>=tp if d==1 else v["l"]<=tp): return 1.0, v["t"]+60
    return None, None

def ops_par(carpeta, sym):
    h1=duka.cargar(carpeta,sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
    vd=C.agrupar(h1,"D",C.NY,7)
    cd=[x for x in tipos_crt(vd,ahora) if x["tipo"]=="3 velas"]; fd=mot.resolver(cd)
    out=[]; f=datetime.date(2020,1,1)
    while f<=datetime.date(2026,11,27):
        if f.weekday()<5:
            T7,T11,T16=ny(f,7),ny(f,11),ny(f,16)
            st=mot.activo(cd,fd,T7)
            m1=duka.cargar_min(carpeta,sym,f) if st else None
            if m1:
                prev=[x for x in vd if x["fin"]<=T7]
                niv={}
                niv["Asia"]=rango(m1, ny(f,0)-4*3600, ny(f,0))   # 20:00-00:00 NY (dentro del mismo día UTC)
                niv["Londres"]=rango(m1, ny(f,2), ny(f,5))
                niv["Día anterior"]=(prev[-1]["h"],prev[-1]["l"]) if prev else (None,None)
                vv=[v for v in m5(m1) if T7<=v["t"]<T11]
                for nom in ("Asia","Londres","Día anterior","Cualquiera"):
                    lst=[niv[nom]] if nom!="Cualquiera" else list(niv.values())
                    for v in vv:
                        d=0
                        for H,L in lst:
                            if H is None: continue
                            if v["h"]>H and v["c"]<H: d=-1; break
                            if v["l"]<L and v["c"]>L: d=1; break
                        if d:
                            r,tc=gestion(m1, v["t"]+300, d, v["c"], 10*PIP, T16)
                            if r is not None:
                                out.append(dict(sym=sym,niv=nom,d=d,crt=st["dir"],t=T7,tc=tc,r=r,stop=10.0,oos=T7>=CORTE))
                            break
        f+=datetime.timedelta(days=1)
    return out

if __name__=="__main__":
    ops=[]
    for sym in ("EURUSD","GBPUSD"): ops+=ops_par(sys.argv[1],sym)
    fil={"sin filtro":lambda o:True,"a favor del CRT D":lambda o:o["d"]==o["crt"],"en contra del CRT D":lambda o:o["d"]!=o["crt"]}
    for costo in (0.0,0.7):
        print(f"\n===== stop 10 / objetivo 10 pips · costo {costo} pips")
        for sym in ("EURUSD","GBPUSD"):
            for nom in ("Asia","Londres","Día anterior","Cualquiera"):
                for fn,fx in fil.items():
                    for per,pf in (("2020-22",lambda o:not o["oos"]),("2023-26",lambda o:o["oos"])):
                        print(linea(f"{sym} {nom:12s} {fn:19s} {per}",[o for o in ops if o["sym"]==sym and o["niv"]==nom and fx(o) and pf(o)],costo))
    print("\n===== Prueba de fondeo (F1 +10%, F2 +5%, diaria 5%, total 10%), costo 0.7 pips · Monte Carlo · moneda al aire ≈ 30-34%")
    for sym in ("EURUSD","GBPUSD"):
        for nom in ("Asia","Londres","Día anterior","Cualquiera"):
            for fn,fx in fil.items():
                for per,pf in (("2020-22",lambda o:not o["oos"]),("2023-26",lambda o:o["oos"])):
                    s=[o["r"]-0.7/10 for o in ops if o["sym"]==sym and o["niv"]==nom and fx(o) and pf(o)]
                    if len(s)>=20: print(f"  {sym} {nom:12s} {fn:19s} {per}: riesgo 0.5% → pasa {mc(s,0.5,2000):3.0f}% · 1% → {mc(s,1,2000):3.0f}%")
