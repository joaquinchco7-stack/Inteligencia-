"""Más operaciones: ¿qué pasa si se relajan filtros y se suman activos? Salida 1:1, stop en la Liquidez, entrada cierre vela 2.
Variantes: 'válido' (filtros del indicador) · 'todo 4H alineado' (sin filtros). Activos: oro, BTC, EURUSD, GBPUSD.
Costos ida y vuelta: oro 0.40 USD · BTC 0.04% (maker) · forex 0.7 pips. Uso: python3 frecuencia.py <carpeta_duka>"""
import sys, os, datetime, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from fondeo import salida, CORTE
from fondeo_rr import mc
from datetime import timezone
ACT=(("XAUUSD",C.NY,7,"oro",lambda p:0.40),("BTCUSD",timezone.utc,0,"btc",lambda p:p*0.0004),
     ("EURUSD",C.NY,7,"fx",lambda p:0.00007),("GBPUSD",C.NY,7,"fx",lambda p:0.00007))
ops=[]
for sym,tz,sh,tipo,costo in ACT:
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
    desde=datetime.datetime(2019,1,1,tzinfo=timezone.utc).timestamp()
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas" and x["conf"]>=desde]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    cnt={}
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        d=x["dir"]; rng=x["crh"]-x["crl"]; k=st["conf"]; cnt[k]=cnt.get(k,0)+1
        ent=x["c2"]; ries=abs(ent-x["inv"])
        if ries<=0 or rng<=0: continue
        okb=abs(x["inv"]-(x["crl"] if d==1 else x["crh"]))/rng<1/3
        clave=datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour in (1,5,9)
        valido = okb and (clave if tipo=="oro" else cnt[k]==1 if tipo=="btc" else True)
        r,tc=salida(mot,x["conf"],d,ent,x["inv"],ent+d*ries)
        if r is None: continue
        rn=r-costo(ent)/ries
        for var in (["válido"] if valido else [])+["todo 4H alineado"]:
            ops.append(dict(sym=sym,var=var,t=x["conf"],tc=tc,rn=rn,cR=costo(ent)/ries,oos=x["conf"]>=CORTE))
meses_dev=(CORTE-datetime.datetime(2019,1,1,tzinfo=timezone.utc).timestamp())/86400/30.4
meses_oos=(ahora-CORTE)/86400/30.4
def fila(n,s):
    if len(s)<20: return
    for per,f,m in (("2019-22",lambda o:not o["oos"],meses_dev),("2023-26",lambda o:o["oos"],meses_oos)):
        rs=[o["rn"] for o in s if f(o)]
        if len(rs)<15: continue
        print(f"  {n:34s} {per}: {len(rs)/m:4.1f} ops/mes · gana {100*sum(r>0 for r in rs)/len(rs):3.0f}% · costo {statistics.mean(o['cR'] for o in s if f(o)):.2f}R · Ø {statistics.mean(rs):+.3f}R · pasa F1+F2 0.5% {mc(rs,0.5,2000):3.0f}% · 1% {mc(rs,1,2000):3.0f}%",flush=True)
for var in ("válido","todo 4H alineado"):
    print(f"\n===== {var}")
    for sym,*_ in ACT: fila(sym,[o for o in ops if o["sym"]==sym and o["var"]==var])
    fila("CARTERA (los 4 activos)",[o for o in ops if o["var"]==var])
    fila("CARTERA sin oro",[o for o in ops if o["var"]==var and o["sym"]!="XAUUSD"])
